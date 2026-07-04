"""VOD capture harness: record frames + telemetry from a running League replay.

Runs on the machine rendering the replay (macOS dev worker). The harness
samples a running replay, without ever focusing or touching the game window:

  - a PNG frame of the game window every --frame-interval seconds of GAME time
    (window-scoped capture: never the desktop, never other apps), and
  - a telemetry tick every --poll-interval wall seconds from the official
    Live Client Data API: gameTime, per-player level/items/isDead/respawn/
    scores plus on-screen pixel positions (screenPositionCenter), and the
    event feed delta.

Sampling is by game time, so the replay can run at any playback speed (the
worker sets 8x): frame cadence in game-seconds stays identical, only the wall
clock shrinks. Each progress line reports the measured playback speed so the
worker can compute an honest ETA.

Frames are published atomically (written to a hidden temp name, downscaled,
then renamed to f_<gameMs>.png), so a streaming consumer (vod_vision.py
--follow) can safely analyze frames while the capture is still running.
manifest.json is written only after every pending frame is on disk — its
existence is the "capture finished" sentinel for followers.

Output layout (one directory per run):
  frames/f_<gameMs>.png
  telemetry.jsonl        one JSON object per poll tick
  events.jsonl           one JSON object per new game event
  manifest.json          run metadata + coverage summary (written at the end)

Usage:
  python scripts/vod_capture.py --out <dir> [--subject Riven]
      [--frame-interval 8] [--poll-interval 0.15] [--max-minutes 75]
      [--scale 1600]

Requires: pyobjc-framework-Quartz in the running interpreter (window lookup);
capture itself shells out to `screencapture`, downscaling to `sips`.
Stops when the game API disappears, gameTime stops advancing for
--stall-seconds of wall time (replay ended), or --max-minutes elapses.
Honest coverage: skipped/failed frames are counted in the manifest.
"""

from __future__ import annotations

import argparse
import json
import ssl
import subprocess
import threading
import time
import urllib.request
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GAME_API = "https://127.0.0.1:2999"

_INSECURE = ssl.create_default_context()
_INSECURE.check_hostname = False
_INSECURE.verify_mode = ssl.CERT_NONE

# League reports off-camera champions at FLT_MAX.
OFFSCREEN_SENTINEL = 1e30

# How many frame shots may be pending before new triggers are skipped: at 8x a
# frame fires every wall-second and a shot takes ~0.5-1.0s, so a small buffer
# absorbs bursts without letting staleness grow unbounded.
_MAX_PENDING_SHOTS = 4


def _get(path: str, timeout: float = 3.0) -> object | None:
    try:
        with urllib.request.urlopen(f"{GAME_API}{path}", timeout=timeout, context=_INSECURE) as r:
            return json.load(r)
    except Exception:
        return None


def _game_time_now() -> float | None:
    stats = _get("/liveclientdata/gamestats", timeout=1.5)
    if isinstance(stats, dict):
        try:
            return float(stats.get("gameTime", -1))
        except (TypeError, ValueError):
            return None
    return None


def find_game_window_id() -> int | None:
    import Quartz  # local import: only needed on the capture host

    windows = Quartz.CGWindowListCopyWindowInfo(
        Quartz.kCGWindowListOptionAll, Quartz.kCGNullWindowID
    )
    best: tuple[float, int] | None = None
    for w in windows:
        owner = str(w.get("kCGWindowOwnerName", "")).lower()
        name = str(w.get("kCGWindowName") or "")
        if "league" not in owner:
            continue
        bounds = w.get("kCGWindowBounds", {})
        area = float(bounds.get("Width", 0)) * float(bounds.get("Height", 0))
        if "client" in name.lower() or (area >= 800 * 600 and w.get("kCGWindowLayer", 1) == 0):
            if best is None or area > best[0]:
                best = (area, int(w["kCGWindowNumber"]))
    return best[1] if best else None


def _screen_pos(raw: object) -> tuple[float, float] | None:
    if not isinstance(raw, str) or "," not in raw:
        return None
    try:
        x, y = (float(part) for part in raw.split(",", 1))
    except ValueError:
        return None
    if abs(x) > OFFSCREEN_SENTINEL or abs(y) > OFFSCREEN_SENTINEL:
        return None
    return round(x, 1), round(y, 1)


def compact_players(playerlist: object) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    if not isinstance(playerlist, list):
        return rows
    for p in playerlist:
        if not isinstance(p, dict):
            continue
        scores = p.get("scores") or {}
        items = p.get("items") or []
        rows.append(
            {
                "champion": p.get("championName"),
                "riot_id": p.get("riotId") or p.get("summonerName"),
                "team": p.get("team"),
                "position": p.get("position"),
                "level": p.get("level"),
                "is_dead": p.get("isDead"),
                "respawn_s": p.get("respawnTimer"),
                "scores": {
                    "k": scores.get("kills"),
                    "d": scores.get("deaths"),
                    "a": scores.get("assists"),
                    "cs": scores.get("creepScore"),
                    "wards": scores.get("wardScore"),
                },
                "item_ids": [i.get("itemID") for i in items if isinstance(i, dict)],
                "screen": _screen_pos(p.get("screenPositionCenter")),
            }
        )
    return rows


class FrameRecorder:
    """Runs window shots off the poll loop so telemetry cadence holds at 8x.

    Each shot re-reads gameTime right before `screencapture` fires, names the
    frame with that fresh clock (bounded drift even at 8x), downscales, then
    atomically renames the temp file into place for streaming consumers.
    """

    def __init__(self, frames_dir: Path, scale_width: int | None) -> None:
        self.frames_dir = frames_dir
        self.scale_width = scale_width
        self._pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix="frame-shot")
        self._lock = threading.Lock()
        self._pending = 0
        self._named_ms: set[int] = set()
        self.frames = 0
        self.failures = 0
        self.skipped_backlog = 0
        self.window_id: int | None = None

    def pending(self) -> int:
        with self._lock:
            return self._pending

    def submit(self, scheduled_game_s: float) -> bool:
        """Queue one shot; returns False when the backlog guard skipped it."""

        with self._lock:
            if self._pending >= _MAX_PENDING_SHOTS:
                self.skipped_backlog += 1
                return False
            self._pending += 1
        self._pool.submit(self._shot, scheduled_game_s)
        return True

    def _claim_name(self, game_s: float) -> Path:
        with self._lock:
            ms = int(game_s * 1000)
            # Collisions are near-impossible; nudge forward rather than clobber.
            while ms in self._named_ms or (self.frames_dir / f"f_{ms:08d}.png").exists():
                ms += 37
            self._named_ms.add(ms)
        return self.frames_dir / f"f_{ms:08d}.png"

    def _shot(self, scheduled_game_s: float) -> None:
        try:
            fresh = _game_time_now()
            game_s = fresh if fresh is not None and fresh > 0 else scheduled_game_s
            final_path = self._claim_name(game_s)
            # No leading dot: `screencapture` refuses to write hidden paths
            # (exit 0, no file). The tmp_ prefix keeps the unfinished frame
            # invisible to consumers globbing f_*.png until the rename.
            temp_path = final_path.with_name(f"tmp_{final_path.name}")
            window_id = self.window_id
            if window_id is None:
                window_id = find_game_window_id()
                self.window_id = window_id
            if window_id is None:
                raise RuntimeError("no game window")
            result = subprocess.run(
                ["screencapture", "-x", "-o", "-l", str(window_id), str(temp_path)],
                capture_output=True,
                timeout=15,
            )
            if result.returncode != 0 or not temp_path.exists():
                # The window id can go stale if the game recreates its window.
                self.window_id = find_game_window_id()
                raise RuntimeError("screencapture failed")
            if self.scale_width:
                subprocess.run(
                    ["sips", "-Z", str(self.scale_width), str(temp_path)],
                    capture_output=True,
                    timeout=15,
                )
            temp_path.rename(final_path)
            with self._lock:
                self.frames += 1
        except Exception:
            with self._lock:
                self.failures += 1
        finally:
            with self._lock:
                self._pending -= 1

    def close(self) -> None:
        self._pool.shutdown(wait=True)
        # Never leave half-written temp files behind for a follower to trip on.
        for stray in self.frames_dir.glob("tmp_f_*.png"):
            try:
                stray.unlink()
            except OSError:
                pass


class SpeedMeter:
    """Measured playback speed: game-seconds per wall-second over a window."""

    def __init__(self, window_s: float = 3.0) -> None:
        self._samples: deque[tuple[float, float]] = deque()
        self._window_s = window_s

    def add(self, wall_s: float, game_s: float) -> None:
        self._samples.append((wall_s, game_s))
        while self._samples and wall_s - self._samples[0][0] > self._window_s:
            self._samples.popleft()

    def speed(self) -> float | None:
        if len(self._samples) < 2:
            return None
        (w0, g0), (w1, g1) = self._samples[0], self._samples[-1]
        if w1 - w0 < 0.4:
            return None
        return max(0.0, (g1 - g0) / (w1 - w0))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--subject", default=None, help="champion name of the reviewed player")
    parser.add_argument("--frame-interval", type=float, default=8.0, help="game-seconds per frame")
    parser.add_argument("--poll-interval", type=float, default=0.15, help="wall-seconds per telemetry tick")
    parser.add_argument("--max-minutes", type=float, default=75.0)
    parser.add_argument("--scale", type=int, default=1600, help="downscale frames to this width (0 = keep native)")
    parser.add_argument(
        "--stall-seconds",
        type=float,
        default=18.0,
        help="wall-seconds of frozen gameTime that mean the replay ended",
    )
    parser.add_argument(
        "--start-grace-seconds",
        type=float,
        default=120.0,
        help="wall-seconds to wait for playback to start advancing",
    )
    args = parser.parse_args()

    out = Path(args.out)
    frames_dir = out / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    telemetry_f = (out / "telemetry.jsonl").open("a")
    events_f = (out / "events.jsonl").open("a")

    window_id = find_game_window_id()
    if window_id is None:
        print("no League game window found — is the replay running?")
        return 1
    print(f"game window id: {window_id}")

    recorder = FrameRecorder(frames_dir, args.scale or None)
    recorder.window_id = window_id
    speed_meter = SpeedMeter()

    started_wall = time.monotonic()
    last_frame_game_s = -1e9
    last_game_time = -1.0
    playback_started = False
    last_advance_wall = time.monotonic()
    api_gone_since: float | None = None
    seen_events = 0
    ticks = 0

    while (time.monotonic() - started_wall) < args.max_minutes * 60:
        loop_started = time.monotonic()
        stats = _get("/liveclientdata/gamestats")
        game_time = float(stats.get("gameTime", -1)) if isinstance(stats, dict) else -1.0
        now = time.monotonic()
        if game_time < 0:
            if api_gone_since is None:
                api_gone_since = now
            elif now - api_gone_since > 12:
                print("game API gone — stopping")
                break
            time.sleep(1)
            continue
        api_gone_since = None

        if game_time > last_game_time + 0.01:
            playback_started = True
            last_advance_wall = now
            speed_meter.add(now, game_time)
        else:
            frozen_for = now - last_advance_wall
            if playback_started and frozen_for > args.stall_seconds:
                print(f"gameTime stalled at {game_time:.1f}s for {frozen_for:.0f}s — replay ended, stopping")
                break
            if not playback_started and frozen_for > args.start_grace_seconds:
                print("playback never started advancing — stopping")
                break
        last_game_time = max(last_game_time, game_time)

        players = compact_players(_get("/liveclientdata/playerlist"))
        tick = {"game_s": round(game_time, 2), "players": players}
        telemetry_f.write(json.dumps(tick) + "\n")
        ticks += 1

        event_data = _get("/liveclientdata/eventdata")
        if isinstance(event_data, dict):
            events = event_data.get("Events", [])
            for event in events[seen_events:]:
                events_f.write(json.dumps(event) + "\n")
            seen_events = max(seen_events, len(events))

        if playback_started and game_time - last_frame_game_s >= args.frame_interval:
            if recorder.submit(game_time):
                last_frame_game_s = game_time

        if ticks % 60 == 0:
            speed = speed_meter.speed()
            speed_note = f" speed={speed:.1f}x" if speed is not None else ""
            print(f"t={game_time:7.1f}s frames={recorder.frames} ticks={ticks}{speed_note}", flush=True)
        telemetry_f.flush()
        events_f.flush()

        elapsed = time.monotonic() - loop_started
        time.sleep(max(0.02, args.poll_interval - elapsed))

    # All pending shots must land before manifest.json announces completion:
    # followers treat the manifest as the end-of-capture sentinel.
    recorder.close()
    telemetry_f.close()
    events_f.close()

    manifest = {
        "capture_schema_version": "vod-capture-v1",
        "subject_champion": args.subject,
        "frames": recorder.frames,
        "telemetry_ticks": ticks,
        "events": seen_events,
        "frame_failures": recorder.failures,
        "frames_skipped_backlog": recorder.skipped_backlog,
        "last_game_time_s": round(last_game_time, 2),
        "frame_interval_s": args.frame_interval,
        "measured_speed_x": round(speed_meter.speed() or 0.0, 2) or None,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
