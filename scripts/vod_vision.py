"""VOD vision worker: turn captured replay frames into structured visual observations.

Reads a vod_capture.py output directory and sends frames to a vision model
with the matching telemetry tick as context. The model must fill a strict
schema where every claim carries what it was visibly based on; frames whose
in-frame HUD clock disagrees with the expected game time are discarded
wholesale (wrong-frame guard). Output is a `vod-observation-evidence-v1`
payload ready for the coach backend.

Two modes:

  one-shot (default)  analyze an already-finished capture: event-anchored
                      frames first plus an even coverage sample, capped at
                      --max-frames (0 = every captured frame).
  --follow            stream: analyze frames AS THE CAPTURE IS STILL RUNNING,
                      picking up each frame the moment it is published and
                      finishing seconds after the capture ends. Capture
                      completion is signaled by manifest.json appearing in the
                      run directory. Every frame is analyzed (--max-frames is
                      ignored). This is what the vod worker uses so vision
                      wall-time hides entirely under the 8x replay playback.

Transient provider failures (429/5xx/timeouts) are retried with backoff so
higher --parallel never silently drops frames; only non-retryable failures
or exhausted retries discard a frame, and every discard is recorded.

The frames never leave this machine except as individual images sent to the
vision API for analysis; they are not stored server-side.

Usage:
  python scripts/vod_vision.py --run <capture_dir> --subject Riven \
      --riot-match-id EUW1_78... --subject-puuid <puuid> \
      [--max-frames 24] [--out observations.json] \
      [--parallel 12] [--provider openai|anthropic|stub] [--follow]

Provider selection: --provider or VOD_VISION_PROVIDER (default openai).
openai needs OPENAI_API_KEY, anthropic needs ANTHROPIC_API_KEY (env or repo
.env); stub needs no key and fabricates deterministic observations (pipeline
tests only — never coaching). VOD_VISION_MODEL overrides the per-provider
default model (gpt-4o-2024-08-06 / claude-opus-4-8).
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import random
import time
import urllib.error
import urllib.request
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path

DEFAULT_MODEL_BY_PROVIDER = {
    "openai": "gpt-4o-2024-08-06",
    "anthropic": "claude-opus-4-8",
    "stub": "stub-vision-v0",
}
CLOCK_TOLERANCE_S = 30.0

_RETRYABLE_HTTP_STATUSES = frozenset({408, 409, 425, 429, 500, 502, 503, 504})
_MAX_PROVIDER_ATTEMPTS = 4

OBSERVATION_SCHEMA: dict = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "hud_clock": {
            "type": "string",
            "description": "game clock read from the HUD, m:ss, empty if unreadable",
        },
        "subject_on_screen": {"type": "boolean"},
        "observations": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "category": {
                        "type": "string",
                        "enum": [
                            "positioning",
                            "fight",
                            "wave",
                            "objective",
                            "vision",
                            "hud",
                            "minimap",
                        ],
                    },
                    "claim": {
                        "type": "string",
                        "description": "one visual fact, plain language, champions by name",
                    },
                    "visible_basis": {
                        "type": "string",
                        "description": "what exactly on screen supports the claim",
                    },
                    "confidence": {"type": "number"},
                },
                "required": ["category", "claim", "visible_basis", "confidence"],
            },
        },
        "minimap_read": {
            "type": "string",
            "description": "where champions cluster per the minimap; empty if unreadable",
        },
    },
    "required": ["hud_clock", "subject_on_screen", "observations", "minimap_read"],
}

SYSTEM_PROMPT = (
    "You are analyzing one rendered frame of a finished League of Legends "
    "replay for a post-game coaching report. Report ONLY what is visibly on "
    "screen in THIS frame. Never guess champion identity — use the provided "
    "on-screen roster; if you cannot match a model to a named champion, say "
    "'an unidentified champion'. Read the HUD clock exactly. Useful "
    "observations: where the subject stands relative to allies/enemies/terrain, "
    "minion wave positions and sizes if lanes are visible, HP bar states "
    "(rough fractions), ongoing fights and who is in them, objective pit "
    "activity, the minimap's picture of the map. Each claim must cite its "
    "visible basis. Confidence below 0.5 means do not include the claim."
)


class ProviderRequestError(Exception):
    """Transport-level provider failure, tagged for the retry loop."""

    def __init__(self, message: str, *, retryable: bool, retry_after_s: float | None = None) -> None:
        super().__init__(message)
        self.retryable = retryable
        self.retry_after_s = retry_after_s


def _load_env_key(name: str) -> str:
    key = os.environ.get(name, "")
    if key:
        return key
    env_path = Path(__file__).resolve().parents[1] / ".env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if line.startswith(f"{name}="):
                value = line.split("=", 1)[1].strip()
                if value:
                    return value
    raise SystemExit(f"{name} not found (env or repo .env)")


def _clock_to_seconds(clock: str) -> float | None:
    if ":" not in clock:
        return None
    try:
        minutes, seconds = clock.split(":", 1)
        return int(minutes) * 60 + int(seconds)
    except ValueError:
        return None


def _nearest_tick(ticks: list[dict], game_s: float) -> dict | None:
    best, best_delta = None, None
    for tick in ticks:
        delta = abs(float(tick["game_s"]) - game_s)
        if best_delta is None or delta < best_delta:
            best, best_delta = tick, delta
    return best


def select_frames(
    frames: list[Path], events: list[dict], subject: str, max_frames: int
) -> list[tuple[Path, str]]:
    """Return (frame, reason) pairs: event-anchored frames first, then an even
    coverage sample, deduplicated, capped at max_frames. max_frames <= 0 means
    full-game coverage: every captured frame is selected (event-anchored
    frames keep their reasons)."""

    def frame_s(path: Path) -> float:
        return int(path.stem.split("_")[1]) / 1000.0

    chosen: dict[Path, str] = {}
    subject_lower = subject.lower()
    for event in events:
        name = str(event.get("EventName", ""))
        involved = " ".join(
            str(event.get(k, "")) for k in ("KillerName", "VictimName", "Assisters")
        ).lower()
        anchor = None
        if name in {"ChampionKill", "FirstBlood"} and subject_lower in involved:
            anchor = float(event.get("EventTime", -1))
            reason = f"subject_{name}"
        elif name in {"DragonKill", "HeraldKill", "BaronKill", "TurretKilled"}:
            anchor = float(event.get("EventTime", -1))
            reason = name
        if anchor is None or anchor < 0:
            continue
        near = sorted(frames, key=lambda p: abs(frame_s(p) - anchor))[:2]
        for path in near:
            chosen.setdefault(path, reason)

    if max_frames <= 0:
        for path in frames:
            chosen.setdefault(path, "full_game_coverage")
        return sorted(chosen.items(), key=lambda kv: frame_s(kv[0]))

    remaining = max_frames - len(chosen)
    if remaining > 0:
        unchosen = [p for p in frames if p not in chosen]
        step = max(1, len(unchosen) // max(1, remaining))
        for path in unchosen[::step][:remaining]:
            chosen.setdefault(path, "coverage_sweep")

    ordered = sorted(chosen.items(), key=lambda kv: frame_s(kv[0]))[:max_frames]
    return ordered


def _frame_context(
    game_s: float, tick: dict | None, subject: str, recent_events: list[dict]
) -> dict:
    onscreen = []
    roster = []
    if tick:
        for player in tick.get("players", []):
            roster.append(f"{player['champion']} ({player['team']}, {player['position']})")
            if player.get("screen"):
                onscreen.append(f"{player['champion']} at screen {player['screen']}")
    return {
        "expected_game_clock_s": round(game_s, 1),
        "subject_champion": subject,
        "full_roster": roster,
        "telemetry_onscreen_champions": onscreen or ["none reported on camera"],
        "recent_events": [
            {k: e.get(k) for k in ("EventName", "EventTime", "KillerName", "VictimName")}
            for e in recent_events
        ],
    }


def _retry_after_seconds(error: urllib.error.HTTPError) -> float | None:
    raw = error.headers.get("Retry-After") if error.headers else None
    if raw is None:
        return None
    try:
        return max(0.0, float(raw))
    except ValueError:
        return None


def _analyze_frame_openai(
    api_key: str, model: str, image_b64: str, context: dict
) -> dict | None:
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": json.dumps(context)},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{image_b64}",
                            "detail": "high",
                        },
                    },
                ],
            },
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "vod_frame_observation",
                "strict": True,
                "schema": OBSERVATION_SCHEMA,
            },
        },
        "temperature": 0.2,
    }
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as error:
        raise ProviderRequestError(
            f"openai HTTP {error.code}",
            retryable=error.code in _RETRYABLE_HTTP_STATUSES,
            retry_after_s=_retry_after_seconds(error),
        ) from error
    except Exception as error:  # noqa: BLE001 - timeouts/conn resets are retryable transport noise
        raise ProviderRequestError(str(error)[:200], retryable=True) from error
    usage = payload.get("usage", {})
    try:
        parsed = json.loads(payload["choices"][0]["message"]["content"])
    except (KeyError, IndexError, json.JSONDecodeError) as error:
        raise ProviderRequestError("unparseable model output", retryable=True) from error
    parsed["_usage"] = {
        "input_tokens": usage.get("prompt_tokens"),
        "output_tokens": usage.get("completion_tokens"),
    }
    return parsed


def _analyze_frame_anthropic(
    api_key: str, model: str, image_b64: str, context: dict
) -> dict | None:
    # Claude Messages API with structured outputs. No temperature: Opus 4.8
    # and newer reject sampling parameters.
    body = {
        "model": model,
        "max_tokens": 2048,
        "system": SYSTEM_PROMPT,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": json.dumps(context)},
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": image_b64,
                        },
                    },
                ],
            }
        ],
        "output_config": {"format": {"type": "json_schema", "schema": OBSERVATION_SCHEMA}},
    }
    request = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as error:
        raise ProviderRequestError(
            f"anthropic HTTP {error.code}",
            retryable=error.code in _RETRYABLE_HTTP_STATUSES,
            retry_after_s=_retry_after_seconds(error),
        ) from error
    except Exception as error:  # noqa: BLE001 - timeouts/conn resets are retryable transport noise
        raise ProviderRequestError(str(error)[:200], retryable=True) from error
    if payload.get("stop_reason") == "refusal":
        return {"error": "provider refused the frame"}
    text = next(
        (
            block.get("text", "")
            for block in payload.get("content", [])
            if isinstance(block, dict) and block.get("type") == "text"
        ),
        "",
    )
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as error:
        raise ProviderRequestError("unparseable model output", retryable=True) from error
    usage = payload.get("usage", {})
    parsed["_usage"] = {
        "input_tokens": usage.get("input_tokens"),
        "output_tokens": usage.get("output_tokens"),
    }
    return parsed


def _analyze_frame_stub(game_s: float, context: dict) -> dict:
    """Deterministic offline provider for pipeline tests — never for coaching."""

    clock = f"{int(game_s // 60)}:{int(game_s % 60):02d}"
    subject = str(context.get("subject_champion", "the subject"))
    return {
        "hud_clock": clock,
        "subject_on_screen": True,
        "observations": [
            {
                "category": "positioning",
                "claim": f"{subject} is visible near mid lane at {clock}.",
                "visible_basis": "stub provider fixture",
                "confidence": 0.9,
            }
        ],
        "minimap_read": "",
        "_usage": {"input_tokens": 0, "output_tokens": 0},
    }


def analyze_frame(
    api_key: str,
    frame_path: Path,
    game_s: float,
    tick: dict | None,
    subject: str,
    recent_events: list[dict],
    provider: str = "openai",
    model: str | None = None,
) -> dict | None:
    context = _frame_context(game_s, tick, subject, recent_events)
    if provider == "stub":
        return _analyze_frame_stub(game_s, context)
    image_b64 = base64.b64encode(frame_path.read_bytes()).decode()
    resolved_model = model or DEFAULT_MODEL_BY_PROVIDER[provider]
    call = _analyze_frame_anthropic if provider == "anthropic" else _analyze_frame_openai
    last_error = "no attempts made"
    for attempt in range(_MAX_PROVIDER_ATTEMPTS):
        try:
            return call(api_key, resolved_model, image_b64, context)
        except ProviderRequestError as error:
            last_error = str(error)
            if not error.retryable or attempt == _MAX_PROVIDER_ATTEMPTS - 1:
                break
            delay = error.retry_after_s if error.retry_after_s is not None else float(2**attempt)
            time.sleep(min(delay, 30.0) + random.uniform(0.0, 0.5))
    return {"error": last_error}


class _JsonlTail:
    """Incremental reader for a jsonl file that is still being appended to."""

    def __init__(self, path: Path) -> None:
        self._path = path
        self._offset = 0
        self._partial = ""

    def read_new(self) -> list[dict]:
        if not self._path.exists():
            return []
        rows: list[dict] = []
        with self._path.open() as handle:
            handle.seek(self._offset)
            chunk = handle.read()
            self._offset = handle.tell()
        buffered = self._partial + chunk
        lines = buffered.split("\n")
        # The final element is either "" (chunk ended on a newline) or an
        # incomplete line to keep for the next read.
        self._partial = lines.pop()
        for line in lines:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return rows


def _frame_game_s(path: Path) -> float:
    return int(path.stem.split("_")[1]) / 1000.0


class _EvidenceCollector:
    """Shared post-processing: clock guard, confidence floor, usage totals."""

    def __init__(self, total_hint: int) -> None:
        self.frame_results: list[dict] = []
        self.discarded: list[dict] = []
        self.total_in = 0
        self.total_out = 0
        self.total_hint = total_hint

    def done(self) -> int:
        return len(self.frame_results) + len(self.discarded)

    def add(self, frame_path: Path, reason: str, result: dict | None) -> None:
        game_s = _frame_game_s(frame_path)
        if result is None or "error" in result:
            self.discarded.append(
                {"frame": frame_path.name, "reason": (result or {}).get("error", "no result")}
            )
            return
        usage = result.pop("_usage", {})
        self.total_in += usage.get("input_tokens") or 0
        self.total_out += usage.get("output_tokens") or 0
        clock_s = _clock_to_seconds(result.get("hud_clock", ""))
        if clock_s is not None and abs(clock_s - game_s) > CLOCK_TOLERANCE_S:
            self.discarded.append(
                {
                    "frame": frame_path.name,
                    "reason": f"clock mismatch hud={clock_s} expected={game_s}",
                }
            )
            return
        observations = [
            o for o in result.get("observations", []) if float(o.get("confidence", 0)) >= 0.5
        ]
        self.frame_results.append(
            {
                "frame": frame_path.name,
                "game_s": round(game_s, 1),
                "selection_reason": reason,
                "hud_clock": result.get("hud_clock", ""),
                "subject_on_screen": result.get("subject_on_screen"),
                "minimap_read": result.get("minimap_read", ""),
                "observations": observations,
            }
        )
        print(
            f"  {frame_path.name} [{reason}] -> {len(observations)} observations "
            f"({self.done()}/{self.total_hint})",
            flush=True,
        )

    def evidence(
        self, args: argparse.Namespace, vision_model: str, frames_captured: int
    ) -> dict:
        self.frame_results.sort(key=lambda row: row["game_s"])
        return {
            "vod_schema_version": "vod-observation-evidence-v1",
            "riot_match_id": args.riot_match_id,
            "subject_puuid": args.subject_puuid,
            "subject_champion": args.subject,
            "vision_model": vision_model,
            "vision_provider": args.provider,
            "frames_captured": frames_captured,
            "frames_analyzed": len(self.frame_results),
            "frames_discarded": self.discarded,
            "frame_observations": self.frame_results,
            "usage": {"input_tokens": self.total_in, "output_tokens": self.total_out},
            "data_limitations": [
                "Observations come from sampled rendered frames, not continuous video.",
                "The replay camera does not always show the subject; the minimap read covers the map when the main view does not.",
            ],
        }


def run_follow(args: argparse.Namespace, api_key: str, vision_model: str) -> int:
    """Streaming mode: analyze frames while the capture is still writing them.

    Completion: manifest.json exists (capture finished), the frames directory
    has no unsubmitted frames, and every in-flight analysis has landed.
    """

    run_dir = Path(args.run)
    frames_dir = run_dir / "frames"
    manifest_path = run_dir / "manifest.json"
    tick_tail = _JsonlTail(run_dir / "telemetry.jsonl")
    event_tail = _JsonlTail(run_dir / "events.jsonl")
    ticks: list[dict] = []
    events: list[dict] = []
    collector = _EvidenceCollector(total_hint=0)
    futures: dict[Path, Future] = {}
    processed: set[Path] = set()
    deadline = time.monotonic() + args.follow_timeout_minutes * 60
    manifest_announced = False

    def _analyze_one(frame_path: Path) -> dict | None:
        game_s = _frame_game_s(frame_path)
        # Snapshots: the shared lists only ever grow, and the matching tick and
        # events are on disk before the frame's atomic rename publishes it.
        local_ticks = ticks[:]
        local_events = events[:]
        tick = _nearest_tick(local_ticks, game_s)
        recent = [
            e for e in local_events if 0 <= game_s - float(e.get("EventTime", -1e9)) <= 20
        ][-5:]
        return analyze_frame(
            api_key,
            frame_path,
            game_s,
            tick,
            args.subject,
            recent,
            provider=args.provider,
            model=vision_model,
        )

    print(f"following {frames_dir} (parallel={args.parallel}) until manifest.json appears")
    with ThreadPoolExecutor(max_workers=max(1, args.parallel)) as executor:
        while time.monotonic() < deadline:
            ticks.extend(tick_tail.read_new())
            events.extend(event_tail.read_new())
            for frame in sorted(frames_dir.glob("f_*.png")):
                if frame not in futures:
                    futures[frame] = executor.submit(_analyze_one, frame)
            collector.total_hint = len(futures)
            for frame, future in list(futures.items()):
                if frame in processed or not future.done():
                    continue
                processed.add(frame)
                try:
                    result = future.result()
                except Exception as error:  # noqa: BLE001 - a crashed analysis discards one frame
                    result = {"error": str(error)[:200]}
                collector.add(frame, "stream_full_coverage", result)
            capture_finished = manifest_path.exists()
            if capture_finished and not manifest_announced:
                manifest_announced = True
                print(
                    f"capture finished — {len(futures)} frames discovered, "
                    f"{len(futures) - len(processed)} still analyzing"
                )
            if capture_finished and len(processed) == len(futures):
                # One last scan: the manifest is written after the final frame,
                # but a slow rename could still race the previous glob.
                stragglers = [
                    f for f in sorted(frames_dir.glob("f_*.png")) if f not in futures
                ]
                if not stragglers:
                    break
                for frame in stragglers:
                    futures[frame] = executor.submit(_analyze_one, frame)
            time.sleep(args.follow_poll)
        else:
            print("follow timeout reached before the capture finished — writing partial evidence")

    if not futures:
        print("no frames ever appeared in the run directory")
        return 1
    evidence = collector.evidence(args, vision_model, frames_captured=len(futures))
    out_path = Path(args.out) if args.out else run_dir / "observations.json"
    out_path.write_text(json.dumps(evidence, indent=2))
    print(
        f"wrote {out_path} — {len(collector.frame_results)} analyzed, "
        f"{len(collector.discarded)} discarded, "
        f"tokens in/out {collector.total_in}/{collector.total_out}"
    )
    return 0


def run_one_shot(args: argparse.Namespace, api_key: str, vision_model: str) -> int:
    run_dir = Path(args.run)
    frames = sorted((run_dir / "frames").glob("f_*.png"))
    ticks = [json.loads(line) for line in (run_dir / "telemetry.jsonl").open()]
    events_path = run_dir / "events.jsonl"
    events = (
        [json.loads(line) for line in events_path.open()] if events_path.exists() else []
    )
    if not frames:
        raise SystemExit("no frames in run directory")

    selected = select_frames(frames, events, args.subject, args.max_frames)
    print(f"{len(frames)} frames captured, {len(selected)} selected for vision analysis")
    collector = _EvidenceCollector(total_hint=len(selected))

    def _analyze(entry: tuple[Path, str]) -> dict | None:
        frame_path, _reason = entry
        game_s = _frame_game_s(frame_path)
        tick = _nearest_tick(ticks, game_s)
        recent = [
            e for e in events if 0 <= game_s - float(e.get("EventTime", -1e9)) <= 20
        ][-5:]
        return analyze_frame(
            api_key,
            frame_path,
            game_s,
            tick,
            args.subject,
            recent,
            provider=args.provider,
            model=vision_model,
        )

    workers = max(1, args.parallel)
    with ThreadPoolExecutor(max_workers=workers) as executor:
        # executor.map preserves selection order, so results stay chronological.
        for (frame_path, reason), result in zip(selected, executor.map(_analyze, selected)):
            collector.add(frame_path, reason, result)

    evidence = collector.evidence(args, vision_model, frames_captured=len(frames))
    out_path = Path(args.out) if args.out else run_dir / "observations.json"
    out_path.write_text(json.dumps(evidence, indent=2))
    print(
        f"wrote {out_path} — {len(collector.frame_results)} analyzed, "
        f"{len(collector.discarded)} discarded, "
        f"tokens in/out {collector.total_in}/{collector.total_out}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, help="vod_capture output directory")
    parser.add_argument("--subject", required=True)
    parser.add_argument("--riot-match-id", required=True)
    parser.add_argument("--subject-puuid", required=True)
    parser.add_argument("--max-frames", type=int, default=24, help="0 = every captured frame")
    parser.add_argument("--out", default=None)
    parser.add_argument("--parallel", type=int, default=4, help="concurrent vision requests")
    parser.add_argument(
        "--provider",
        choices=("openai", "anthropic", "stub"),
        default=os.environ.get("VOD_VISION_PROVIDER", "openai"),
    )
    parser.add_argument(
        "--follow",
        action="store_true",
        help="stream: analyze frames while the capture is still running",
    )
    parser.add_argument(
        "--follow-poll", type=float, default=0.5, help="seconds between frame-dir scans"
    )
    parser.add_argument(
        "--follow-timeout-minutes",
        type=float,
        default=90.0,
        help="give up following if the capture manifest never appears",
    )
    args = parser.parse_args()

    if args.provider == "stub":
        api_key = "stub"
    else:
        key_name = "ANTHROPIC_API_KEY" if args.provider == "anthropic" else "OPENAI_API_KEY"
        api_key = _load_env_key(key_name)
    vision_model = os.environ.get("VOD_VISION_MODEL") or DEFAULT_MODEL_BY_PROVIDER[args.provider]

    if args.follow:
        return run_follow(args, api_key, vision_model)
    return run_one_shot(args, api_key, vision_model)


if __name__ == "__main__":
    raise SystemExit(main())
