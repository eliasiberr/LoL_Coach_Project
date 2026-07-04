"""Capture-host worker for the in-depth analysis (full VOD review) tier.

Runs on the machine with League of Legends installed (the dev worker). Polls
the coach API for requested VOD review jobs and, for each claim:

  1. resolves the .rofl replay (local Replays folder, else an LCU download
     request when the League client is running),
  2. direct-launches the replay (skips the patcher so the install patch stays
     matched) and waits for the Live Client Data API on :2999,
  3. starts scripts/vod_capture.py AND scripts/vod_vision.py --follow at the
     same time: frames are vision-analyzed the moment they are captured, so
     the vision stage finishes seconds after the capture does instead of
     serially afterwards,
  4. while the capture warms up, sets the replay to 8x with verified
     keystrokes (measured against the game clock, several key candidates,
     honest fallback message when macOS Accessibility permission is missing).
     Sampling is by game time, so 8x playback captures a full game in ~1/8
     wall time with identical frame cadence and coaching quality,
  5. posts the vod-observation-evidence to the API, which flips the job (and
     the user's waiting deep report) to ready.

Total wall time for a fresh game is about game_length/8 plus ~1 minute of
fixed overhead. The replay window closes as soon as the capture ends.

Completed runs are cached under --runs-dir keyed by riot match id, so
re-requesting an already-analyzed game skips capture and vision entirely and
re-ingests the stored observations (the API store is in-process and empties on
restart).

Progress (measured replay speed, ETA, frames captured/read) is reported to
POST /vod-review/progress continuously so the web report page can show an
honest live stepper.

Usage:
  python3 scripts/vod_worker.py [--once] [--no-auto-speed] \
      [--api-base http://localhost:8000] [--provider openai|anthropic]
"""

from __future__ import annotations

import argparse
import json
import re
import ssl
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from base64 import b64encode
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_REPLAYS_DIR = Path.home() / "Documents" / "League of Legends" / "Replays"
DEFAULT_RUNS_DIR = Path.home() / ".lolcoach" / "vod_runs"
DEFAULT_GAME_DIR = Path("/Applications/League of Legends.app/Contents/LoL/Game")
GAME_BINARY_RELATIVE = "LeagueofLegends.app/Contents/MacOS/LeagueofLegends"
LOCKFILE_PATH = Path("/Applications/League of Legends.app/Contents/LoL/lockfile")
GAME_API = "https://127.0.0.1:2999"

_INSECURE = ssl.create_default_context()
_INSECURE.check_hostname = False
_INSECURE.verify_mode = ssl.CERT_NONE

# vod_capture.py progress lines: "t=  312.4s frames=39 ticks=312 speed=7.8x"
_CAPTURE_PROGRESS = re.compile(
    r"t=\s*([0-9.]+)s frames=(\d+) ticks=\d+(?: speed=([0-9.]+)x)?"
)
# vod_vision.py per-frame lines end with "(done/total)"
_VISION_PROGRESS = re.compile(r"\((\d+)/(\d+)\)\s*$")

# Replay playback tops out at 8x; a measured >=5.5x means the presses landed
# (rendering under load reads slightly below the nominal multiplier).
_SPEED_TARGET_X = 5.5
# Rough per-frame vision latency used for drain ETAs.
_VISION_SECONDS_PER_FRAME = 8.0


class WorkerApi:
    """Tiny urllib client for the coach API with the beta tenant headers."""

    def __init__(self, base_url: str, tenant_id: str, user_id: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.headers = {
            "Content-Type": "application/json",
            "X-Tenant-Id": tenant_id,
            "X-User-Id": user_id,
        }

    def post(self, path: str, body: dict) -> dict:
        request = urllib.request.Request(
            f"{self.base_url}{path}",
            data=json.dumps(body).encode(),
            headers=self.headers,
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)

    def get(self, path: str, params: dict[str, str]) -> dict:
        query = urllib.parse.urlencode(params)
        request = urllib.request.Request(
            f"{self.base_url}{path}?{query}", headers=self.headers
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)


def _progress(
    api: WorkerApi,
    job: dict,
    status: str,
    detail: str = "",
    progress: dict | None = None,
    failure_code: str | None = None,
) -> None:
    try:
        api.post(
            "/vod-review/progress",
            {
                "riot_match_id": job["riot_match_id"],
                "subject_puuid": job["subject_puuid"],
                "status": status,
                "detail": detail,
                "progress": progress or {},
                "failure_code": failure_code,
            },
        )
    except Exception as error:  # noqa: BLE001 - progress loss must not kill the job
        print(f"    (progress post failed: {error})")


def _split_match_id(riot_match_id: str) -> tuple[str, str]:
    platform, _, game_id = riot_match_id.partition("_")
    if not platform or not game_id:
        raise ValueError(f"unexpected riot match id shape: {riot_match_id}")
    return platform.upper(), game_id


def _rofl_path(replays_dir: Path, riot_match_id: str) -> Path:
    platform, game_id = _split_match_id(riot_match_id)
    return replays_dir / f"{platform}-{game_id}.rofl"


def _lcu_request_replay_download(game_id: str) -> str | None:
    """Ask the running League client to download a replay. Returns an error
    string when the request could not be made (client closed, endpoint error);
    None on success."""

    if not LOCKFILE_PATH.exists():
        return "League client is not running (no lockfile)"
    try:
        _name, _pid, port, password, _proto = LOCKFILE_PATH.read_text().split(":")
    except ValueError:
        return "unreadable LCU lockfile"
    auth = b64encode(f"riot:{password}".encode()).decode()
    request = urllib.request.Request(
        f"https://127.0.0.1:{port}/lol-replays/v1/rofls/{game_id}/download",
        data=json.dumps({"componentType": "replay-button_match-details"}).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Basic {auth}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=15, context=_INSECURE):
            return None
    except urllib.error.HTTPError as error:
        # 204 has no body and raises nothing; real errors land here.
        if error.code in (200, 201, 202, 204):
            return None
        return f"LCU download request failed with HTTP {error.code}"
    except Exception as error:  # noqa: BLE001 - report, do not crash the worker
        return f"LCU download request failed: {str(error)[:120]}"


def _ensure_replay(api: WorkerApi, job: dict, replays_dir: Path, wait_s: int) -> Path | None:
    rofl = _rofl_path(replays_dir, job["riot_match_id"])
    if rofl.exists():
        return rofl
    _, game_id = _split_match_id(job["riot_match_id"])
    _progress(
        api,
        job,
        "downloading_replay",
        "replay not on disk — asking the League client to download it",
    )
    error = _lcu_request_replay_download(game_id)
    if error is not None:
        _progress(
            api,
            job,
            "failed",
            f"{error}. Replays only exist for games on the current patch, in the "
            "region the client is logged into. Open the League client (or drop "
            f"the file at {rofl}) and retry.",
            failure_code="replay_unavailable",
        )
        return None
    deadline = time.monotonic() + wait_s
    while time.monotonic() < deadline:
        if rofl.exists() and rofl.stat().st_size > 1_000_000:
            time.sleep(2)  # let the client finish writing
            return rofl
        time.sleep(2)
    _progress(
        api,
        job,
        "failed",
        "the League client did not produce the replay file in time — the game "
        "is likely on an older patch (Riot only serves current-patch replays)",
        failure_code="replay_patch_mismatch",
    )
    return None


def _game_time_now() -> float | None:
    try:
        with urllib.request.urlopen(
            f"{GAME_API}/liveclientdata/gamestats", timeout=2, context=_INSECURE
        ) as response:
            stats = json.load(response)
        return float(stats.get("gameTime", -1))
    except Exception:  # noqa: BLE001 - the game API flaps while loading
        return None


def _wait_for_game_api(timeout_s: int) -> bool:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if _game_time_now() is not None:
            return True
        time.sleep(1)
    return False


def _osascript(script: str) -> tuple[bool, str]:
    try:
        result = subprocess.run(
            ["osascript", "-e", script], capture_output=True, text=True, timeout=15
        )
        return result.returncode == 0, (result.stderr or "").strip()
    except Exception as error:  # noqa: BLE001 - keystroke automation is best-effort
        return False, str(error)[:160]


def _frontmost_app_name() -> str | None:
    try:
        result = subprocess.run(
            [
                "osascript",
                "-e",
                'tell application "System Events" to get name of first application '
                "process whose frontmost is true",
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )
        name = result.stdout.strip()
        return name or None
    except Exception:  # noqa: BLE001
        return None


def _focus_league() -> tuple[bool, str]:
    return _osascript(
        'tell application "System Events"\n'
        '  set frontmost of first process whose name contains "League" to true\n'
        "end tell"
    )


def _restore_focus(app_name: str | None) -> None:
    if not app_name or "league" in app_name.lower():
        return
    escaped = app_name.replace("\\", "\\\\").replace('"', '\\"')
    _osascript(
        f'tell application "System Events" to set frontmost of process "{escaped}" to true'
    )


# Replay speed-up key candidates: the character "+" (layout-aware), the numpad
# plus, and the ANSI =/+ key with shift. Which one the game build honors is
# verified empirically against the measured game-clock rate. Verified live on
# macOS patch 16.12: 'keystroke "+"' and numpad plus both step the speed.
_SPEED_KEY_CANDIDATES = (
    'keystroke "+"',
    "key code 69",
    "key code 24 using shift down",
)


def _send_speed_key(candidate: str) -> tuple[bool, str]:
    return _osascript(f'tell application "System Events"\n  {candidate}\nend tell')


def _measure_playback_speed(sample_s: float = 1.4) -> float | None:
    """Game-seconds per wall-second, measured against the live game clock."""

    t0 = _game_time_now()
    if t0 is None or t0 < 0:
        return None
    w0 = time.monotonic()
    time.sleep(sample_s)
    t1 = _game_time_now()
    if t1 is None or t1 < 0:
        return None
    elapsed = time.monotonic() - w0
    if elapsed <= 0:
        return None
    return max(0.0, (t1 - t0) / elapsed)


def _wait_for_playback(timeout_s: float, should_stop) -> bool:
    """True once the replay's game clock is actually advancing (rendering)."""

    deadline = time.monotonic() + timeout_s
    previous: float | None = None
    while time.monotonic() < deadline and not should_stop():
        current = _game_time_now()
        if current is not None and previous is not None and current > previous + 0.2:
            return True
        previous = current if current is not None else previous
        time.sleep(1)
    return False


def _ratchet_replay_speed(should_stop) -> tuple[float, str]:
    """Press verified speed-up keys until the measured speed reaches the
    target. Returns (final measured speed, permission error or ""). Each press
    is preceded by a focus + settle pause — keystrokes sent before the game
    window has focus land in whatever app the user is using (this exact
    failure left the first live run at 1x)."""

    speed = _measure_playback_speed() or 1.0
    if speed >= _SPEED_TARGET_X:
        return speed, ""
    previous_app = _frontmost_app_name()
    permission_error = ""
    attempts = 0
    while speed < _SPEED_TARGET_X and attempts < 12 and not should_stop():
        _focus_league()
        time.sleep(0.8)  # settle: presses before focus lands go to the wrong app
        ok, stderr = _send_speed_key(_SPEED_KEY_CANDIDATES[attempts % len(_SPEED_KEY_CANDIDATES)])
        if not ok and stderr:
            permission_error = stderr
            if "assistive" in stderr.lower() or "not allowed" in stderr.lower():
                break
        attempts += 1
        time.sleep(0.6)
        measured = _measure_playback_speed(sample_s=1.2)
        if measured is not None:
            speed = measured
    _restore_focus(previous_app)
    return speed, permission_error


def _speed_hint(permission_error: str) -> str:
    if permission_error and (
        "assistive" in permission_error.lower() or "not allowed" in permission_error.lower()
    ):
        return (
            "macOS blocked the speed keystrokes — grant Accessibility permission to "
            "your terminal (System Settings → Privacy & Security → Accessibility) "
            "or click the 8x button on the replay's bottom bar"
        )
    return (
        "the speed keystrokes had no effect — click the 8x button on the "
        "replay's bottom bar to finish this review sooner"
    )


def _ensure_replay_speed(api: WorkerApi, job: dict, should_stop) -> None:
    """Keep the running replay at 8x for the whole capture, verified against
    the game clock.

    Runs in a thread beside the capture (sampling is by game time, so frames
    taken before the speed-up keep full quality — only the wall clock changes).
    A guardian loop re-measures every few seconds and re-ratchets if the speed
    ever drops mid-replay. Never fatal: when keystrokes cannot land, the job
    continues at the measured speed with an honest instruction to click 8x
    manually.
    """

    if not _wait_for_playback(timeout_s=90, should_stop=should_stop):
        return
    reported_ok = False
    while not should_stop():
        speed, permission_error = _ratchet_replay_speed(should_stop)
        if speed >= _SPEED_TARGET_X:
            if not reported_ok:
                reported_ok = True
                print(f"  replay speed verified at {speed:.1f}x")
                _progress(
                    api,
                    job,
                    "capturing",
                    f"watching the replay at {speed:.1f}x speed",
                    progress={"speed_x": round(speed, 1)},
                )
        else:
            hint = _speed_hint(permission_error)
            print(f"  replay speed stuck at {speed:.1f}x — {hint}")
            _progress(
                api,
                job,
                "capturing",
                f"replay is playing at {speed:.1f}x. {hint}",
                progress={"speed_x": round(speed, 1)},
            )
            if permission_error:
                return  # keystrokes are blocked outright; re-pressing cannot help
        # Guardian: watch for mid-replay speed drops and re-ratchet. A near-zero
        # reading means the replay ended or paused — not a reason to press keys.
        while not should_stop():
            time.sleep(8)
            measured = _measure_playback_speed(sample_s=1.2)
            if measured is not None and 0.2 <= measured < _SPEED_TARGET_X:
                print(f"  replay speed dropped to {measured:.1f}x — re-ratcheting")
                reported_ok = False
                break


class _PipelineState:
    """Counters shared between the capture/vision pumps and the poster loop."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.game_time_s = 0.0
        self.frames_captured = 0
        self.speed_x: float | None = None
        self.frames_analyzed = 0
        self.frames_total = 0

    def snapshot(self) -> dict:
        with self.lock:
            return {
                "game_time_s": self.game_time_s,
                "frames_captured": self.frames_captured,
                "speed_x": self.speed_x,
                "frames_analyzed": self.frames_analyzed,
                "frames_total": self.frames_total,
            }


def _pump_capture(process: subprocess.Popen, state: _PipelineState) -> None:
    assert process.stdout is not None
    for line in process.stdout:
        line = line.rstrip()
        if line:
            print(f"    capture: {line}")
        match = _CAPTURE_PROGRESS.search(line)
        if match:
            with state.lock:
                state.game_time_s = float(match.group(1))
                state.frames_captured = int(match.group(2))
                if match.group(3):
                    state.speed_x = float(match.group(3))


def _pump_vision(process: subprocess.Popen, state: _PipelineState) -> None:
    assert process.stdout is not None
    for line in process.stdout:
        line = line.rstrip()
        if line:
            print(f"    vision: {line}")
        match = _VISION_PROGRESS.search(line)
        if match:
            with state.lock:
                state.frames_analyzed = int(match.group(1))
                state.frames_total = int(match.group(2))


def _eta_seconds(
    snapshot: dict,
    expected_duration_s: float | None,
    parallel: int,
    capturing: bool,
    read_rate_fps: float | None = None,
) -> int | None:
    """ETA from measured replay speed plus the vision backlog drain. The drain
    uses the MEASURED read rate when available — vision throughput is often
    bound by the OpenAI account's rate limits, not by --parallel."""

    pending = max(0, snapshot["frames_captured"] - snapshot["frames_analyzed"])
    if read_rate_fps and read_rate_fps > 0.01:
        drain_s = pending / read_rate_fps
    else:
        drain_s = pending * _VISION_SECONDS_PER_FRAME / max(1, parallel)
    if capturing:
        if not expected_duration_s:
            return None
        speed = snapshot["speed_x"] or 1.0
        remaining_game_s = max(0.0, expected_duration_s - snapshot["game_time_s"])
        return int(remaining_game_s / max(speed, 0.5) + drain_s)
    return int(drain_s)


def _run_capture_and_vision(
    api: WorkerApi,
    job: dict,
    run_dir: Path,
    game_process: subprocess.Popen,
    args: argparse.Namespace,
) -> bool:
    """Capture and vision run CONCURRENTLY; returns True when observations.json
    exists. The replay window is closed the moment the capture finishes."""

    capture_command = [
        args.python_bin,
        "-u",  # progress lines must reach the pump (and the UI) unbuffered
        str(REPO_ROOT / "scripts" / "vod_capture.py"),
        "--out",
        str(run_dir),
        "--subject",
        job["subject_champion"],
        "--frame-interval",
        str(args.frame_interval),
        # Fast wall polls keep telemetry near two game-seconds per tick at 8x.
        "--poll-interval",
        str(args.poll_interval),
        "--max-minutes",
        str(args.capture_timeout_minutes),
        "--scale",
        str(args.scale),
    ]
    vision_command = [
        args.python_bin,
        "-u",  # progress lines must reach the pump (and the UI) unbuffered
        str(REPO_ROOT / "scripts" / "vod_vision.py"),
        "--run",
        str(run_dir),
        "--subject",
        job["subject_champion"],
        "--riot-match-id",
        job["riot_match_id"],
        "--subject-puuid",
        job["subject_puuid"],
        "--parallel",
        str(args.parallel),
        "--provider",
        args.provider,
        "--follow",
        "--follow-timeout-minutes",
        str(args.capture_timeout_minutes + 10),
    ]

    capture_process = subprocess.Popen(
        capture_command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    vision_process = subprocess.Popen(
        vision_command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    state = _PipelineState()
    pumps = [
        threading.Thread(target=_pump_capture, args=(capture_process, state), daemon=True),
        threading.Thread(target=_pump_vision, args=(vision_process, state), daemon=True),
    ]
    for pump in pumps:
        pump.start()

    if args.auto_speed:
        speed_thread = threading.Thread(
            target=_ensure_replay_speed,
            args=(api, job, lambda: capture_process.poll() is not None),
            daemon=True,
        )
        speed_thread.start()

    expected_duration = job.get("expected_game_duration_s")
    expected_duration = float(expected_duration) if expected_duration else None
    capture_finished = False
    last_post = 0.0
    # (wall time, frames_analyzed) samples for the measured read rate.
    read_samples: list[tuple[float, int]] = []
    while vision_process.poll() is None:
        time.sleep(1)
        if not capture_finished and capture_process.poll() is not None:
            capture_finished = True
            # The replay has served its purpose — free the machine right away.
            if not args.keep_game_open:
                game_process.terminate()
            captured_ok = capture_process.returncode == 0 and any(
                (run_dir / "frames").glob("f_*.png")
            )
            if not captured_ok:
                vision_process.terminate()
                try:
                    vision_process.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    vision_process.kill()
                return False
            _progress(
                api,
                job,
                "analyzing",
                "capture finished — vision reading the last frames",
                progress=state.snapshot(),
            )
        if time.monotonic() - last_post >= 5:
            last_post = time.monotonic()
            snapshot = state.snapshot()
            capturing = not capture_finished
            now = time.monotonic()
            read_samples.append((now, snapshot["frames_analyzed"]))
            while read_samples and now - read_samples[0][0] > 90:
                read_samples.pop(0)
            read_rate = None
            if len(read_samples) >= 2:
                (t0, a0), (t1, a1) = read_samples[0], read_samples[-1]
                if t1 - t0 >= 20 and a1 > a0:
                    read_rate = (a1 - a0) / (t1 - t0)
            eta = _eta_seconds(
                snapshot, expected_duration, args.parallel, capturing, read_rate
            )
            progress = {
                "game_time_s": snapshot["game_time_s"],
                "frames_captured": snapshot["frames_captured"],
                "frames_analyzed": snapshot["frames_analyzed"],
                "frames_total": snapshot["frames_total"] or snapshot["frames_captured"],
            }
            if snapshot["speed_x"] is not None:
                progress["speed_x"] = snapshot["speed_x"]
            if eta is not None:
                progress["eta_s"] = eta
            if capturing:
                speed_note = (
                    f" at {snapshot['speed_x']:.1f}x" if snapshot["speed_x"] else ""
                )
                detail = f"watching the replay{speed_note} — vision reads frames as they land"
            else:
                detail = "vision finishing the last captured frames"
            _progress(
                api,
                job,
                "capturing" if capturing else "analyzing",
                detail,
                progress=progress,
            )

    for pump in pumps:
        pump.join(timeout=10)
    if not capture_finished:
        if capture_process.poll() is None:
            # Vision exited first (crash or timeout); stop the capture too.
            capture_process.terminate()
            try:
                capture_process.wait(timeout=30)
            except subprocess.TimeoutExpired:
                capture_process.kill()
            if not args.keep_game_open:
                game_process.terminate()
            return False
        # Capture and vision ended inside the same poll tick — finish the
        # capture bookkeeping the loop never got to run.
        if not args.keep_game_open:
            game_process.terminate()
        if capture_process.returncode != 0 or not any(
            (run_dir / "frames").glob("f_*.png")
        ):
            return False
    return vision_process.returncode == 0 and (run_dir / "observations.json").exists()


def _ingest(api: WorkerApi, job: dict, observations_path: Path) -> bool:
    _progress(api, job, "ingesting", "posting visual observations to the coach API")
    evidence = json.loads(observations_path.read_text())
    try:
        api.post("/vod-replay/vod-observation-evidence", {"evidence": evidence})
    except Exception as error:  # noqa: BLE001 - report an honest ingest failure
        _progress(
            api,
            job,
            "failed",
            f"evidence ingest failed: {str(error)[:160]}",
            failure_code="ingest_error",
        )
        return False
    frames = evidence.get("frame_observations") or []
    _progress(
        api,
        job,
        "ready",
        "full VOD review evidence stored — the in-depth report is ready",
        progress={"frames_analyzed": len(frames)},
    )
    return True


def process_job(api: WorkerApi, job: dict, args: argparse.Namespace) -> None:
    match_id = job["riot_match_id"]
    print(f"\n=== job {match_id} · {job['subject_champion']} ===")
    run_dir = Path(args.runs_dir) / match_id
    observations_path = run_dir / "observations.json"

    if observations_path.exists():
        print("  cached run found — skipping capture and vision")
        _ingest(api, job, observations_path)
        return

    rofl = _ensure_replay(api, job, Path(args.replays_dir), wait_s=180)
    if rofl is None:
        return

    game_binary = Path(args.game_dir) / GAME_BINARY_RELATIVE
    if not game_binary.exists():
        _progress(
            api,
            job,
            "failed",
            f"League game binary not found at {game_binary}",
            failure_code="capture_host_error",
        )
        return

    print(f"  launching replay: {rofl.name}")
    _progress(api, job, "capturing", "launching the replay on the capture host")
    game_process = subprocess.Popen(
        [str(game_binary), str(rofl)],
        cwd=str(args.game_dir),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        if not _wait_for_game_api(timeout_s=120):
            _progress(
                api,
                job,
                "failed",
                "the replay did not expose the local game API within 120s",
                failure_code="capture_host_error",
            )
            return

        run_dir.mkdir(parents=True, exist_ok=True)
        completed = _run_capture_and_vision(api, job, run_dir, game_process, args)
    finally:
        # Safety net: _run_capture_and_vision already closes the replay as soon
        # as the capture ends; this covers exceptions and early returns.
        if not args.keep_game_open and game_process.poll() is None:
            game_process.terminate()
    if not completed:
        if not any((run_dir / "frames").glob("f_*.png")):
            _progress(
                api,
                job,
                "failed",
                "frame capture produced no frames (window not found or replay ended early)",
                failure_code="capture_host_error",
            )
        else:
            _progress(
                api,
                job,
                "failed",
                "vision analysis failed to produce observations",
                failure_code="vision_error",
            )
        return

    _ingest(api, job, observations_path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-base", default="http://localhost:8000")
    parser.add_argument("--worker-id", default="mac-capture-host")
    parser.add_argument("--tenant", default="beta-tenant")
    parser.add_argument("--user", default="beta-user")
    parser.add_argument("--poll-seconds", type=float, default=2.0)
    parser.add_argument("--once", action="store_true", help="process one job, then exit")
    parser.add_argument("--runs-dir", default=str(DEFAULT_RUNS_DIR))
    parser.add_argument("--replays-dir", default=str(DEFAULT_REPLAYS_DIR))
    parser.add_argument("--game-dir", default=str(DEFAULT_GAME_DIR))
    parser.add_argument("--python-bin", default=sys.executable)
    parser.add_argument("--frame-interval", type=float, default=8.0)
    parser.add_argument("--poll-interval", type=float, default=0.15)
    parser.add_argument("--scale", type=int, default=1600)
    parser.add_argument(
        "--parallel",
        type=int,
        default=12,
        help="concurrent vision requests (must outpace ~1 frame/s at 8x)",
    )
    parser.add_argument(
        "--max-frames",
        type=int,
        default=0,
        help="deprecated: streaming vision analyzes every captured frame",
    )
    parser.add_argument(
        "--provider",
        choices=("openai", "anthropic"),
        default="openai",
        help="vision provider passed through to vod_vision.py",
    )
    parser.add_argument("--capture-timeout-minutes", type=float, default=75.0)
    parser.add_argument(
        "--auto-speed",
        action="store_true",
        help="deprecated: verified 8x auto-speed is now the default",
    )
    parser.add_argument(
        "--no-auto-speed",
        action="store_true",
        help="skip the verified 8x speed-up keystrokes (replay plays at 1x)",
    )
    parser.add_argument("--keep-game-open", action="store_true")
    args = parser.parse_args()
    args.auto_speed = not args.no_auto_speed

    Path(args.runs_dir).mkdir(parents=True, exist_ok=True)
    api = WorkerApi(args.api_base, args.tenant, args.user)
    print(
        f"vod worker polling {args.api_base} every {args.poll_seconds:.0f}s "
        f"(runs cached in {args.runs_dir}, provider={args.provider}, "
        f"parallel={args.parallel}, auto-speed={'on' if args.auto_speed else 'OFF'})"
    )

    while True:
        try:
            claim = api.post("/vod-review/claims", {"worker_id": args.worker_id})
        except Exception as error:  # noqa: BLE001 - API may be restarting; keep polling
            print(f"claim poll failed: {error}")
            time.sleep(args.poll_seconds)
            continue
        job = claim.get("job")
        if not job:
            if args.once:
                print("no requested jobs — exiting (--once)")
                return 0
            time.sleep(args.poll_seconds)
            continue
        try:
            process_job(api, job, args)
        except Exception as error:  # noqa: BLE001 - one bad job must not kill the loop
            print(f"job crashed: {error}")
            _progress(
                api,
                job,
                "failed",
                f"worker crashed: {str(error)[:160]}",
                failure_code="capture_host_error",
            )
        if args.once:
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
