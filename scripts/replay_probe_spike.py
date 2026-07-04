"""R1-M0 spike: answer the six Rung-1 questions against one real replay.

Runs on the machine with the League client installed (Windows gaming PC).
Self-contained: Python 3.10+ standard library only — copy this single file to
the PC if the repo isn't cloned there.

Usage (League client running and logged in):

    python replay_probe_spike.py --game-id 7888989026
    python replay_probe_spike.py --game-id 7888989026 --lockfile "C:/Riot Games/League of Legends/lockfile"
    python replay_probe_spike.py --skip-launch          # replay already open

It will: download + launch the replay via the LCU (community endpoints),
wait for the local Replay/Live Client Data APIs on https://127.0.0.1:2999
(official), then run the spike checks and write findings + raw JSON samples
to ./spike_out/.

Spike questions answered (see docs/specs/lol-coach-rung1-replay-telemetry-probe.md §4):
  Q1  does /liveclientdata activePlayer populate in replay mode?
  Q2  seek latency + accuracy of POST /replay/playback
  Q3  polling coherence of allgamedata at speed 2.0 (4 Hz)
  Q4  do the LCU lol-replays download/watch endpoints work on this patch?
  Q5  (manual, printed instructions) direct-launch of the .rofl without LCU
  Q6  Replay API enablement state (EnableReplayApi in game.cfg)
"""

from __future__ import annotations

import argparse
import base64
import json
import ssl
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

GAME_API = "https://127.0.0.1:2999"
OUT_DIR = Path("spike_out")

# The game/LCU APIs are loopback-only with a Riot self-signed cert; skipping
# verification for 127.0.0.1 is the standard, documented approach.
_INSECURE = ssl.create_default_context()
_INSECURE.check_hostname = False
_INSECURE.verify_mode = ssl.CERT_NONE

DEFAULT_LOCKFILE_CANDIDATES = (
    Path("C:/Riot Games/League of Legends/lockfile"),
    Path("D:/Riot Games/League of Legends/lockfile"),
)

DEFAULT_GAME_CFG_CANDIDATES = (
    Path("C:/Riot Games/League of Legends/Config/game.cfg"),
    Path("D:/Riot Games/League of Legends/Config/game.cfg"),
)


def _request(
    url: str,
    *,
    method: str = "GET",
    body: dict | None = None,
    auth_header: str | None = None,
    timeout: float = 5.0,
) -> tuple[int, object]:
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(url, data=data, method=method)
    request.add_header("Accept", "application/json")
    if data is not None:
        request.add_header("Content-Type", "application/json")
    if auth_header is not None:
        request.add_header("Authorization", auth_header)
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=_INSECURE) as response:
            raw = response.read()
            payload = json.loads(raw) if raw.strip() else None
            return response.status, payload
    except urllib.error.HTTPError as error:
        raw = error.read()
        try:
            payload = json.loads(raw) if raw.strip() else None
        except json.JSONDecodeError:
            payload = raw.decode(errors="replace")
        return error.code, payload
    except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
        return 0, f"unreachable: {error}"


def _save(name: str, payload: object) -> None:
    OUT_DIR.mkdir(exist_ok=True)
    (OUT_DIR / name).write_text(json.dumps(payload, indent=2, default=str))


class Findings:
    def __init__(self) -> None:
        self.rows: list[tuple[str, str, str]] = []

    def add(self, question: str, verdict: str, detail: str) -> None:
        self.rows.append((question, verdict, detail))
        print(f"  [{verdict}] {question} — {detail}")

    def dump(self) -> None:
        lines = ["# Rung 1 spike findings (raw)", ""]
        for question, verdict, detail in self.rows:
            lines.append(f"- **{question}**: `{verdict}` — {detail}")
        OUT_DIR.mkdir(exist_ok=True)
        (OUT_DIR / "findings.md").write_text("\n".join(lines) + "\n")
        print(f"\nFindings + raw samples written to {OUT_DIR.resolve()}/")


# ---------------------------------------------------------------- LCU (Q4)


def read_lockfile(explicit: str | None) -> tuple[str, str] | None:
    """Return (base_url, auth_header) for the LCU, or None if not found."""

    candidates = [Path(explicit)] if explicit else list(DEFAULT_LOCKFILE_CANDIDATES)
    for candidate in candidates:
        if candidate.is_file():
            # name:pid:port:password:protocol
            parts = candidate.read_text().strip().split(":")
            if len(parts) >= 5:
                port, password, protocol = parts[2], parts[3], parts[4]
                token = base64.b64encode(f"riot:{password}".encode()).decode()
                return f"{protocol}://127.0.0.1:{port}", f"Basic {token}"
    return None


def lcu_download_and_watch(findings: Findings, lockfile: str | None, game_id: int) -> None:
    lcu = read_lockfile(lockfile)
    if lcu is None:
        findings.add(
            "Q4 LCU download/watch",
            "BLOCKED",
            "lockfile not found — is the League client running? Pass --lockfile.",
        )
        return
    base, auth = lcu
    status, meta = _request(f"{base}/lol-replays/v1/metadata/{game_id}", auth_header=auth)
    _save("q4_metadata_initial.json", {"status": status, "payload": meta})
    status, payload = _request(
        f"{base}/lol-replays/v1/rofls/{game_id}/download",
        method="POST",
        body={"componentType": "replay-button_match-history"},
        auth_header=auth,
        timeout=10,
    )
    print(f"  download request → HTTP {status}")
    deadline = time.monotonic() + 180
    state = "unknown"
    while time.monotonic() < deadline:
        status, meta = _request(f"{base}/lol-replays/v1/metadata/{game_id}", auth_header=auth)
        state = (meta or {}).get("state") if isinstance(meta, dict) else "unknown"
        if state in {"watch", "incompatible", "missing", "unsupported"}:
            break
        time.sleep(2)
    _save("q4_metadata_final.json", {"state": state})
    if state != "watch":
        findings.add("Q4 LCU download/watch", "FAIL", f"metadata state = {state}")
        return
    status, _ = _request(
        f"{base}/lol-replays/v1/rofls/{game_id}/watch",
        method="POST",
        body={"componentType": "replay-button_match-history"},
        auth_header=auth,
        timeout=10,
    )
    findings.add(
        "Q4 LCU download/watch",
        "PASS" if status in {200, 204} else "PARTIAL",
        f"download state=watch, watch → HTTP {status}",
    )


# ------------------------------------------------------- game API (Q1-Q3, Q6)


def wait_for_game_api(findings: Findings, timeout_s: float = 150) -> bool:
    print(f"  waiting up to {timeout_s:.0f}s for {GAME_API} …")
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        status, _ = _request(f"{GAME_API}/liveclientdata/gamestats", timeout=3)
        if status == 200:
            findings.add("game API reachable", "PASS", "liveclientdata answering on :2999")
            return True
        time.sleep(3)
    findings.add("game API reachable", "FAIL", "nothing on :2999 — replay not running?")
    return False


def check_replay_api_enabled(findings: Findings) -> bool:
    status, payload = _request(f"{GAME_API}/replay/playback")
    _save("q6_replay_playback.json", {"status": status, "payload": payload})
    if status == 200:
        findings.add("Q6 Replay API enabled", "PASS", "/replay/playback answered")
        return True
    hint = " | ".join(str(p) for p in DEFAULT_GAME_CFG_CANDIDATES)
    findings.add(
        "Q6 Replay API enabled",
        "FAIL",
        f"HTTP {status} — add EnableReplayApi=1 under [General] in game.cfg ({hint}) and relaunch",
    )
    return False


def q1_active_player(findings: Findings) -> None:
    status, all_data = _request(f"{GAME_API}/liveclientdata/allgamedata", timeout=6)
    _save("q1_allgamedata.json", {"status": status, "payload": all_data})
    if status != 200 or not isinstance(all_data, dict):
        findings.add("Q1 activePlayer in replay", "FAIL", f"allgamedata → HTTP {status}")
        return
    active = all_data.get("activePlayer") or {}
    champion_stats = active.get("championStats") or {}
    populated = bool(champion_stats.get("maxHealth"))
    players = all_data.get("allPlayers") or []
    sample = players[0] if players else {}
    findings.add(
        "Q1 activePlayer in replay",
        "PASS" if populated else "FAIL",
        (
            f"championStats.maxHealth={champion_stats.get('maxHealth')!r}, "
            f"currentGold={active.get('currentGold')!r}"
        ),
    )
    findings.add(
        "Q1b allPlayers coverage",
        "PASS" if sample else "FAIL",
        "fields: " + ", ".join(sorted(sample.keys())) if sample else "empty",
    )


def q2_seek(findings: Findings) -> None:
    status, playback = _request(f"{GAME_API}/replay/playback")
    if status != 200 or not isinstance(playback, dict):
        findings.add("Q2 seek", "FAIL", f"/replay/playback → HTTP {status}")
        return
    length = float(playback.get("length") or 0)
    target = min(600.0, max(60.0, length / 3))
    started = time.monotonic()
    _request(
        f"{GAME_API}/replay/playback",
        method="POST",
        body={"time": target, "paused": False, "speed": 1.0},
        timeout=6,
    )
    landed_at: float | None = None
    for _ in range(60):
        status, playback = _request(f"{GAME_API}/replay/playback", timeout=3)
        if status == 200 and isinstance(playback, dict) and not playback.get("seeking"):
            landed_at = float(playback.get("time") or -1)
            break
        time.sleep(0.5)
    elapsed = time.monotonic() - started
    _save("q2_seek.json", {"target_s": target, "landed_s": landed_at, "elapsed_s": elapsed})
    if landed_at is None:
        findings.add("Q2 seek", "FAIL", "still seeking after 30s")
        return
    drift = abs(landed_at - target)
    findings.add(
        "Q2 seek",
        "PASS" if drift < 12 else "PARTIAL",
        f"target {target:.0f}s → landed {landed_at:.1f}s in {elapsed:.1f}s wall (drift {drift:.1f}s)",
    )


def q3_polling_at_2x(findings: Findings) -> None:
    _request(
        f"{GAME_API}/replay/playback",
        method="POST",
        body={"paused": False, "speed": 2.0},
        timeout=6,
    )
    samples: list[dict[str, object]] = []
    started = time.monotonic()
    while time.monotonic() - started < 10:
        status, stats = _request(f"{GAME_API}/liveclientdata/gamestats", timeout=3)
        if status == 200 and isinstance(stats, dict):
            samples.append({"wall": time.monotonic() - started, "game_time": stats.get("gameTime")})
        time.sleep(0.25)
    _save("q3_polling_2x.json", samples)
    times = [float(s["game_time"]) for s in samples if isinstance(s.get("game_time"), (int, float))]
    monotonic = all(b >= a for a, b in zip(times, times[1:], strict=False))
    span = (times[-1] - times[0]) if len(times) >= 2 else 0.0
    findings.add(
        "Q3 polling @2x",
        "PASS" if monotonic and 15 <= span <= 25 and len(samples) >= 30 else "PARTIAL",
        f"{len(samples)} samples in 10s wall, game-time advanced {span:.1f}s, monotonic={monotonic}",
    )
    status, events = _request(f"{GAME_API}/liveclientdata/eventdata", timeout=4)
    _save("q3_eventdata.json", {"status": status, "payload": events})
    count = len((events or {}).get("Events", [])) if isinstance(events, dict) else 0
    findings.add("Q3b events in replay", "PASS" if count > 0 else "FAIL", f"{count} events at playhead")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-id", type=int, help="numeric game id (EUW1_78... -> 78...)")
    parser.add_argument("--lockfile", help="path to the League client lockfile")
    parser.add_argument("--skip-launch", action="store_true", help="replay already open")
    args = parser.parse_args()

    findings = Findings()
    print("Rung 1 spike — see docs/specs/lol-coach-rung1-replay-telemetry-probe.md §4\n")

    if not args.skip_launch:
        if not args.game_id:
            print("--game-id is required unless --skip-launch is set", file=sys.stderr)
            return 2
        print("Q4: LCU replay download + watch")
        lcu_download_and_watch(findings, args.lockfile, args.game_id)

    print("\nWaiting for the replay game client …")
    if not wait_for_game_api(findings):
        findings.dump()
        return 1

    print("\nQ6: Replay API enablement")
    replay_api = check_replay_api_enabled(findings)

    print("\nQ1: activePlayer / allPlayers field coverage")
    q1_active_player(findings)

    if replay_api:
        print("\nQ2: seek latency + accuracy")
        q2_seek(findings)
        print("\nQ3: polling coherence at speed 2.0")
        q3_polling_at_2x(findings)

    print(
        "\nQ5 (manual): from the Game directory run:\n"
        '  "League of Legends.exe" "C:/path/to/replay.rofl"\n'
        "and note whether the replay boots without the LCU.\n"
    )
    findings.dump()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
