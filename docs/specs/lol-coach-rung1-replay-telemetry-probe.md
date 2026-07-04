# Rung 1 — Replay Telemetry Probe (VOD-depth without video)

> Status: SUPERSEDED IN PART — 2026-07-03 the full VOD pipeline (Rungs 1+2+3 MVP)
> was built and executed on the maintainer's Mac (League is installed there).
> See `docs/specs/lol-coach-vod-review-executed.md` for what actually shipped and
> the empirical findings that amend this spec:
>   - The macOS 16.12 game build never registers the /replay API routes
>     (EnableReplayApi via game.cfg, PersistedSettings.json and CLI arg all
>     ineffective; module strings exist in the binary). Playback control is
>     therefore unavailable on macOS — the pipeline runs the replay at 1x and
>     captures continuously instead of seeking.
>   - `activePlayer` liveclientdata is refused in replay mode ("Spectator mode
>     doesn't currently support this feature") — spike Q1 answered: NO.
>   - `playerlist` in replays exposes `screenPositionCenter`/`screenPositionBottom`
>     (on-camera champions' pixel coordinates; FLT_MAX sentinel when off camera) —
>     positions without CV, not in any public doc.
> Windows workers may still enable /replay seeking (untested); the telemetry
> probe plan below remains valid for that path.
> Date: 2026-07-02
> Depends on: shipped timeline coach (synthesis v6, minute notebook), existing L3 vod-replay planning contracts (`render_status.py`)
> Supersedes: the "desktop companion" framing from the 2026-07-02 chat discussion — see §2.

## 1. What Rung 1 is

Rung 1 turns the coach's existing flagged moments into **measured moments**. A worker
machine with the League client loads the game's `.rofl` replay, drives Riot's official
local Replay API to seek to exactly the timestamps the coach already flagged (deaths,
the game-deciding window, critical/major minute notes), and polls Riot's official
Live Client Data API there at ~2–4 Hz. The extracted telemetry — exact item builds,
levels, respawn states, event ordering, and (pending spike confirmation) exact
HP/gold/ability ranks at those moments — is shipped back as versioned **probe
evidence**, merged into the minute notebook at sub-second resolution, and the
synthesis model coaches from measurements instead of once-per-minute inferences.

No video is rendered, captured, stored, or uploaded in Rung 1. No computer vision.
That is deliberate: telemetry is the highest depth-per-effort rung and it de-risks
the full render canary (phase-3b) that the master plan already defers.

**Before/after on a real flagged moment** (from EUW1_7888074233, Riven jungle vs Quinn):

- Today (timeline only): "Died at 11:34 in the bottom river — your last position
  sample (11:00) was own jungle."
- After Rung 1: "You entered the river at 11:29 at level 9 against a level 10 Quinn
  who had completed Youmuu's 40 seconds earlier; two of your laners were dead
  (respawning in 8s and 14s) when the fight started — the collapse was already
  mathematically lost before the first exchange."

## 2. Architecture decision — reconciling with PLAN.md

PLAN.md is explicit: the product is **zero-install web-first** (FR-§1.0-032/033/041).
Users upload a `.rofl` through `/replay-upload`; *backend workers* run compatible
League client environments; native/local capture is a later expansion only.

Rung 1 keeps that architecture. The probe runs in a **replay worker agent** whose
code is written once and runs in two modes:

- **Dev mode (now):** the agent runs on the maintainer's own Windows gaming PC —
  the same machine that already has League installed on the live patch. No hosted
  infra, no cost, no user-facing install (the maintainer is the operator, not a
  customer). The `.rofl` comes straight from the client's replay download.
- **Hosted mode (later):** the same agent runs on managed Windows workers and
  plugs into the already-contracted render-job machinery — worker capabilities,
  leases, patch/client compatibility checks, admission (`render_status.py`:
  `evaluate_replay_control_readiness`, `plan_selected_window_replay_launch_control`).
  Those contracts already model exactly what the probe needs (window-scoped launch,
  target participant, patch matching); Rung 1 becomes their first real executor.

This resolves the desktop-companion question from the design chat: there is no
user-facing desktop app in Rung 1. The "companion" is the worker agent, and during
the prototype the worker happens to be the maintainer's PC.

## 3. The Riot local APIs (mechanics, concretely)

All of this is per-machine, loopback-only (`https://127.0.0.1:2999`, self-signed
cert — trust Riot's published `riotgames.pem` or pin the host).

### 3.1 Getting and launching the replay

Two supported paths; the spike picks the primary:

- **LCU path (dev mode):** the League client exposes the LCU REST API (port +
  password in the `lockfile` at the install root; basic auth `riot:<password>`).
  Community-documented endpoints:
  - `POST /lol-replays/v1/rofls/{gameId}/download` — fetch replay for a game id
    (numeric part of `EUW1_7888074233` → `7888074233`).
  - `GET /lol-replays/v1/metadata/{gameId}` — download state + patch info.
  - `POST /lol-replays/v1/rofls/{gameId}/watch` — launch the replay.
- **Direct-launch path (hosted mode):** launch the game executable directly with
  the `.rofl` path as argument from the matching-patch install (standard render-farm
  technique; no LCU session needed). Required for headless workers; verify in spike.

Constraints (hard, product-visible):
- Replays play **only on the patch they were recorded on**; Riot serves downloads
  for a limited recent window. Expired patch → honest block, surfaced through the
  existing patch-compatibility contract (`render_patch_client_compatibility`),
  never a silent failure.
- One replay per game-client instance at a time.

### 3.2 Driving playback — official Replay API

Enable once per install: `EnableReplayApi=1` under `[General]` in
`Config/game.cfg`. Endpoints (official, developer.riotgames.com):

| Endpoint | Use in Rung 1 |
| --- | --- |
| `GET/POST /replay/playback` | `{time, speed, paused, seeking, length}` — seek to window start, set speed 2.0, detect `seeking:false` |
| `GET/POST /replay/render` | turn fog of war off, camera follow target participant (cosmetic in Rung 1; mandatory in Rung 2) |
| `GET /replay/game` | process liveness check |

### 3.3 Reading state — official Live Client Data API

| Endpoint | Fields Rung 1 uses |
| --- | --- |
| `/liveclientdata/allgamedata` | everything below in one call |
| `allPlayers[]` | championName, level, items[], isDead, respawnTimer, scores (k/d/a/cs/wardScore), summonerSpells, runes — **known to populate in replays** |
| `events` | ChampionKill, DragonKill, BaronKill, HeraldKill, TurretKilled, InhibKilled, Multikill, Ace — with `EventTime` at playback resolution |
| `gameData.gameTime` | authoritative clock for aligning samples |
| `activePlayer` | currentHealth, resource, currentGold, championStats, ability ranks — **documented for live games; replay behavior is THE spike question** |

### 3.4 What is knowably absent (stays out of Rung 1 claims)

- Champion x/y positions (not in either API → Rung 2 minimap CV).
- Ability cooldown timers (not exposed anywhere — even for `activePlayer` you get
  ranks and stats, not remaining cooldowns; coaching must not claim "Q was down"
  unless derivable from an observed cast → out of scope for Rung 1).
- Wave states, spacing, camera, cursor (Rung 2/3).

The honesty gates already model this: probe facts extend `known`; the
`unknown` list shrinks only where measurements actually exist.

## 4. R1-M0 — the spike (do this first, everything forks on it)

Half a day on the dev PC, one already-downloaded replay (use EUW1_7888989026,
current-patch Riven game). Script: `scripts/replay_probe_spike.py` — raw requests,
no product code. Questions, each answered with a saved JSON sample:

1. **Does `activePlayer` populate in replay mode?** If yes → exact HP/gold/stats
   per probed moment for the spectated champion; probe plan then locks camera to
   the subject. If no → Rung 1 ships the `allPlayers` + `events` depth (still a
   60× resolution win) and HP moves to Rung 2.
2. **Seek behavior:** latency of `POST /replay/playback {time}` to `seeking:false`;
   accuracy vs requested time; behavior seeking backwards.
3. **Polling coherence at speed 2.0:** does `allgamedata` tick consistently at 4 Hz
   wall clock; do `events` arrive with correct `EventTime` ordering.
4. **LCU download/watch endpoints** work as documented on the current patch.
5. **Direct-launch** (`League of Legends.exe <path.rofl>`) works without LCU.
6. **Config check:** Replay API reachable with `EnableReplayApi=1`; error shape when disabled.

Deliverable: `docs/specs/rung1-spike-findings.md` — a field-coverage table
(populates-in-replay: yes/no/partial per field) + timings. The probe evidence
schema below has an `active_player` slot that stays `null` if Q1 fails; nothing
else in the design changes.

## 5. Probe plan — derived from what the coach already flagged

A probe plan is computed server-side from the already-published report (no new
analysis): source moments, in priority order —

1. The selected review window (`review_window.start_ms..end_ms`).
2. Every subject death (timeline `CHAMPION_KILL` victim events).
3. Minute notes with severity `critical`, then `major` (their exact `timestamp`).
4. `game_deciding_moment` window if distinct from (1).

Window shaping: deaths → `[t−20s, t+5s]`; review windows → `[start−10s, end+5s]`;
minute notes → `[t−15s, t+10s]`. Overlaps merge. Caps: ≤ 8 windows, ≤ 90s each,
≤ 6 minutes total game-time (≈ 3 min wall at 2× + seeks + boot ≈ **5–7 min per
game end-to-end**). Anything dropped by the caps is listed in the plan as
`not_probed` (no silent truncation — the report's data receipt shows coverage).

Plan is served by a new endpoint (§7) as `replay-probe-plan-v1`:

```json
{
  "probe_plan_schema_version": "replay-probe-plan-v1",
  "riot_match_id": "EUW1_7888074233",
  "subject_puuid": "…",
  "subject_participant_id": 7,
  "game_version_required": "15.13.…",
  "windows": [
    {"window_id": "death-694000", "source": "death", "start_ms": 674000, "end_ms": 699000, "priority": 2}
  ],
  "playback": {"speed": 2.0, "poll_hz": 4},
  "not_probed": []
}
```

## 6. Worker agent (`services/replay-worker/`)

Python (same toolchain as `services/*`; runs on Windows via `uv`). MVP is a CLI —
no queue, no daemon:

```
uv run replay-probe --match EUW1_7888074233 \
  --api http://<backend>:8000 --tenant beta-tenant --user beta-user
```

Execution loop:

1. `GET` probe plan from backend; verify local client patch == `game_version_required`
   (else exit with `replay_patch_expired`, reported to backend).
2. Ensure `EnableReplayApi=1` (offer to patch `game.cfg`, idempotent).
3. LCU: download replay if absent → `watch` → wait for `:2999` (timeout 120s).
4. Fog of war off; camera on subject (prep for Q1-yes worlds and Rung 2).
5. Per window (chronological, forward-only seeks): seek → wait `seeking:false` →
   speed 2.0 → poll `allgamedata` at 4 Hz until window end → compact.
6. Compaction: per player keep last-known `{level, items, isDead, respawnTimer,
   scores}`; emit a keyframe every 1s of game time **plus** a delta record on any
   change (item bought/sold, level-up, death, respawn, event). `activePlayer`
   block captured per keyframe when populated.
7. `POST` the probe evidence (§7) to the backend; print coverage summary; exit
   non-zero on partial capture.

Failure handling is honest and total: every window ends in `captured`,
`skipped_seek_failed`, `skipped_api_down`, or `skipped_patch_expired`, and the
aggregate lands in `coverage` — the report will say what was and wasn't measured.

## 7. Backend contract (new, small; tagged `vod-replay`)

- `POST /vod-replay/telemetry-probe-plans` `{riot_match_id, platform_route,
  subject_puuid}` → derives the plan from the stored/latest report for that match
  (report must exist; post-game gate applies). Idempotent per match+subject.
- `POST /vod-replay/telemetry-probe-evidence` — body `replay-probe-evidence-v1`:

```json
{
  "probe_schema_version": "replay-probe-evidence-v1",
  "probe_plan_id": "…",
  "riot_match_id": "EUW1_7888074233",
  "subject_puuid": "…",
  "worker": {"agent_version": "…", "client_version": "15.13.…", "mode": "dev_pc"},
  "windows": [
    {
      "window_id": "death-694000",
      "status": "captured",
      "playback": {"speed": 2.0, "poll_hz": 4},
      "keyframes": [
        {
          "game_ms": 689000,
          "players": {
            "7": {"level": 9, "items": [3142, 1036, 3158], "is_dead": false,
                   "respawn_s": 0, "scores": {"k": 3, "d": 1, "a": 2, "cs": 118}},
            "2": {"level": 10, "items": [3142, 3814, 3158], "is_dead": false, "…": "…"}
          },
          "active_player": null
        }
      ],
      "deltas": [
        {"game_ms": 691250, "participant": "4", "change": "died", "respawn_s": 22}
      ],
      "events": [{"game_ms": 694100, "name": "ChampionKill", "victim": "7", "killer": "2", "assists": []}]
    }
  ],
  "coverage": {"planned": 7, "captured": 7, "skipped": []}
}
```

Validation: schema version, match/subject must match an existing report scope,
post-game-only gate, window ids must come from the issued plan (no free-form
injection into the evidence spine). Stored as evidence items with a new support
label **`replay_observed`** — stronger than `timeline_supported`, still short of
video (`data_limitations`: "measured from replay telemetry at ~0.5s resolution;
no visual evidence").

## 8. Notebook merge + synthesis v7 + report surfacing

- **Notebook:** probed windows inject facts with `basis: "replay_probe"` and exact
  sub-second clocks ("At 11:29.0 you were level 9 with Tiamat + Boots; Quinn was
  level 10 and had completed Youmuu's at 10:49."). Each covered minute gets
  `replay_depth: true`. `flatten_notebook_text` picks the text up automatically,
  so the uncited-fact term gate authorizes the new vocabulary with zero gate
  changes.
- **Synthesis prompt v7** (one added section, REPLAY PROBE RULES): when
  `replay_probe` facts exist for a moment, they are measurements — prefer them
  over inferences, quote the exact values and clocks, and recompute the
  why-it-matters from them (e.g. numbers-down fights, item-spike differentials).
  Still forbidden: positions, spacing, cooldown claims, anything visual.
- **Report UI:** notes on probed minutes get a "Replay-verified" chip
  (`data-ui="review-replay-verified"`); the data receipt lists probe coverage
  ("7 of 7 flagged windows measured from your replay"); un-probed reports change
  nothing. PDF inherits automatically.
- **Fixtures/e2e:** the support seed gains a fixture probe payload for the 4:22
  death window so the chip and receipt render in fixture mode and e2e can assert
  them.

## 9. Milestones

| ID | Deliverable | Acceptance |
| --- | --- | --- |
| R1-M0 | Spike findings doc + raw samples | All six §4 questions answered on current patch |
| R1-M1 | Worker CLI end-to-end on dev PC | Given a plan JSON, produces valid probe evidence for a real replay; honest per-window statuses |
| R1-M2 | Plan + ingest endpoints, storage, notebook merge, gates, unit tests | Probe evidence visibly enriches notebook facts; invalid/foreign payloads rejected |
| R1-M3 | Synthesis v7 + UI chip + fixtures + e2e | Fixture report shows Replay-verified moments; live re-synthesis consumes probe facts |
| R1-M4 | Real-game canary on the maintainer's account | One Riven game probed end-to-end in ≤ 8 min wall; report demonstrably deeper on ≥ 80% of flagged windows |
| R1-M5 | (Bridge) wire agent to render-job lease contracts | Same agent runs from a leased job — first step toward hosted workers/phase-3b |

## 10. Risks

- **`activePlayer` in replays (Q1)** — the single biggest unknown; the design
  degrades gracefully (schema slot stays null) but the marketing depth of Rung 1
  halves without it. Answer before writing any product code.
- **Patch churn** — replays expire on patch rollover; probing is only offered for
  current-patch matches (plan endpoint enforces; UI copy must say so).
- **LCU endpoint drift** — `lol-replays/v1` is community-documented, not a
  published contract; pin known-good client versions, fail honest.
- **Policy** — Replay + Live Client Data APIs are official and local; hosted-mode
  workers at scale need Riot production approval before commercialization
  (already flagged in PLAN.md for the render canary; same posture).
- **Throughput** — ~5–7 min per game means probe-on-demand (per reviewed match),
  not probe-everything; entitlement scaffolding already models per-review units.

## 11. Explicitly out of scope for Rung 1

Positions/minimap CV (Rung 2), any video rendering/capture/storage (phase-3b),
mechanics/spacing/skillshot judgments (Rung 3), live-game anything (post-game
boundary is untouched), user-facing desktop installs (hosted workers are the
product path; the dev PC is an operator tool).
