# VOD review pipeline — executed 2026-07-03 (fast pipeline same day)

> Status: LIVE (dev-worker mode, maintainer's Mac)
> One-line: the coach now literally watches replays — rendered frames of the
> user's own `.rofl`, vision-analyzed into evidence-gated visual observations
> that merge into the minute notebook and the synthesized report.
> Fast pipeline: verified 8x playback + streaming vision + report pre-warm cut
> a fresh review from ~game length + ~10 min to **~game_length/8 + ~1.5 min**
> with zero change to frames, models, prompts, or gates (identical coaching
> quality — only wall-clock engineering).

## What runs where

| Piece | Location | Role |
| --- | --- | --- |
| `scripts/vod_worker.py` | capture host (machine with League installed) | claims jobs, launches the replay, runs capture + vision CONCURRENTLY, holds the replay at verified 8x (guardian thread), posts measured speed/ETA progress, ingests evidence |
| `scripts/vod_capture.py` | capture host | samples a RUNNING replay: window-scoped frames every ~8 game-seconds (atomic tmp→rename publish, shot thread keeps telemetry cadence), telemetry ticks (level/items/deaths/scores/on-screen pixel positions) + event feed; prints measured playback speed |
| `scripts/vod_vision.py` | capture host | `--follow` streams: analyzes each frame the moment it is published (capture end = `manifest.json`), 429/5xx retry with backoff, strict observation schema (per-claim visible-basis + confidence), HUD-clock wrong-frame guard; emits `vod-observation-evidence-v1`. One-shot mode + `--provider stub` remain for dev |
| `POST /vod-replay/vod-observation-evidence` | API | validates + stores evidence (in-process keyed by match+puuid; durable storage arrives with hosted workers) |
| `app/vod_observations.py` | API | merge into minute notebook: `basis:"vod_frame"` facts with exact clocks, `vod_coverage` pattern, honesty data note |
| synthesis prompt v7/v8 | workers | VOD OBSERVATION RULES: positioning/wave/fight-geometry claims allowed only when a vod_frame fact shows them; frames are samples — absence proves nothing |
| `/review/api/vod-review/warm` | web | pre-builds the deep report (model synthesis included) into the server report cache while the progress panel shows "Writing the coach's report" — the post-ready reload renders in under a second |
| report UI | web | live stepper with measured speed + honest ETA, then "VOD-verified" chip on watched minutes, "· seen on replay" tag on vod facts, coverage in receipts; PDF inherits |

## Fast pipeline: where the time goes

For a G-second game (typical 1,500–2,100 s):

| Stage | Wall time | Notes |
| --- | --- | --- |
| claim + replay launch | ~20–40 s | worker polls every 2 s; game API up ~5 s after launch, rendering ~15–30 s |
| capture at verified 8x | ~G/8 | speed ratchet: focus + settle 0.8 s + press, measure against game clock, re-press adaptively (max 12), guardian re-ratchets on drops; capture starts BEFORE the speed-up so 0:00 coverage is intact |
| vision | ~0 (overlapped) | `--follow` at `--parallel 12` outpaces ~1 frame/s production; drains within seconds of capture end |
| ingest | ~2 s | one POST |
| deep synthesis (pre-warm) | ~20–60 s | visible "Writing the coach's report" step; reload then hits the cache (<1 s) |

Floor: macOS has no replay seeking, so a fresh review can never beat
game_length/8 + ~1.5 min. Re-requesting an analyzed game is instant (runs
cache). If the 8x keystrokes are blocked (Accessibility permission), the job
continues at measured speed and the progress detail says exactly what to do.

## Replay session mechanics (macOS, patch 16.12)

- Direct-launch skips the patcher (keeps install patch == replay patch):
  `cd ".../LoL/Game" && "./LeagueofLegends.app/Contents/MacOS/LeagueofLegends" "<path>.rofl"`
- Local API on `https://127.0.0.1:2999` is up ~5s after launch.
- **/replay/* control does not exist on the macOS build** (all enablement
  paths tried; routes absent from the server's own OpenAPI). Consequence: no
  seeking. Playback SPEED, however, is controllable via keystrokes: replays
  step 1x→2x→4x→8x on `+` (verified live: `keystroke "+"` and numpad
  `key code 69` both work through System Events with Accessibility granted).
  The worker ratchets adaptively — focus the game, wait 0.8 s for focus to
  settle (presses before focus lands go to the user's frontmost app), press,
  re-measure the game clock, repeat — then a guardian re-checks every 8 s for
  the whole capture and re-ratchets if the speed drops. Windows workers may
  regain seeking; unverified.
- `screencapture` REFUSES dot-prefixed (hidden) output paths — exit code 0,
  "cannot write file to intended destination", no file. Atomic frame publish
  therefore uses a visible `tmp_f_*.png` temp name before the rename; frame
  consumers must glob `f_*.png` only.
- `liveclientdata` in replays: `playerlist` (items/level/isDead/respawn/
  scores/runes + **screenPositionCenter pixel coords for on-camera champs**),
  `eventdata`, `gamestats` all work; `activePlayer` is refused.
- Window-scoped capture (`screencapture -x -o -l <windowID>`) grabs the full
  game window at retina resolution even while the window is backgrounded —
  the user can keep using the machine. Never capture the desktop: a
  full-screen capture during this build caught the user's private apps and
  was deleted; window-ID capture is the only sanctioned mode.
- Frame cost: ~1.8 MB PNG at 1600px downscale; vision ≈ 1,700 tokens/frame
  with `detail: high` (≈ $0.005/frame on gpt-4o).

## Dev-mode run (one game, end to end)

The worker is the whole pipeline now — launch, verified 8x, streaming vision,
ingest, progress posts:

```
# capture venv (one-time): ~/.lolcoach/capture-venv with pyobjc for Quartz
uv venv ~/.lolcoach/capture-venv --python 3.12
uv pip install --python ~/.lolcoach/capture-venv/bin/python pyobjc-framework-Quartz

# process the queued deep-review job (created by the web app's popup)
python3 -u scripts/vod_worker.py --once \
  --python-bin ~/.lolcoach/capture-venv/bin/python
```

Manual stage-by-stage runs remain possible (`vod_capture.py` alone, then
`vod_vision.py` without `--follow` for a bounded `--max-frames` pass, then the
curl ingest below), and `--provider stub` exercises the pipeline offline:

```
curl -X POST localhost:8000/vod-replay/vod-observation-evidence \
  -H 'Content-Type: application/json' -H 'X-Tenant-Id: beta-tenant' \
  -H 'X-User-Id: beta-user' \
  -d "{\"evidence\": $(cat <run_dir>/observations.json)}"
```

## Honesty model

`vod_frame` facts are the strongest evidence tier: literally seen on the
rendered replay at the stated clock. They are still SAMPLES — the data note
and prompt rule both state that absence of an observation is never evidence
of absence. Vision anti-hallucination: strict schema, per-claim visible
basis, confidence floor 0.5, roster provided (never guess champions), and
frames whose in-frame HUD clock disagrees with the expected game time by
>30s are discarded wholesale. Frames themselves never reach the backend or
storage — only the observation JSON does.

## Next rungs (unchanged)

Camera control + seeking (Windows worker or macOS fix) → subject-locked
full-game coverage; continuous mechanics analysis (Rung 3); hosted workers
via the existing render-job lease contracts; durable evidence storage +
entitlement gating for the paid tier.
