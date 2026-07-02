# Role Test Runbook — Reviewed-Moment Coach MVP

How to run an end-to-end role test of the coaching product for each of the five
roles (top, jungle, mid, ADC, support) against real ranked matches.

A role test answers: *does the product deliver a serious, evidence-honest,
role/rank-calibrated reviewed-moment Coach Card for this role?*

---

## 1. Prerequisites

- `uv` (Python 3.12) and `pnpm` installed.
- Repo root `.env` populated (gitignored, already present):
  - `RIOT_API_KEY` — **development keys expire every 24h.** Regenerate at
    <https://developer.riotgames.com> before a live session. A `401` from any
    `/riot/*` call usually means the key expired.
  - `OPENAI_API_KEY` — required for model-synthesized in-depth cards. Without
    it the pipeline still works and publishes the deterministic timeline card
    with `model_synthesis_status: model_unavailable` (honest fallback).
- Optional (not required for role tests): `docker compose -f
  infra/docker/docker-compose.yml up -d` for Postgres/Redis/MinIO. The current
  review chain is stateless and does not need them.

## 2. Launch

Terminal A — API (from repo root):

```bash
cd services/api
PYTHONPATH=../workers/src uv run uvicorn --app-dir src app.main:app --port 8000
```

Terminal B — web app (from repo root):

```bash
pnpm --filter web dev        # http://localhost:3000
```

Environment knobs (all optional):

| Variable | Default | Meaning |
|---|---|---|
| `COACH_API_BASE_URL` | `http://localhost:8000` | Web → API base URL |
| `COACH_API_MODE` | `live` | `fixture` = deterministic sample flow, no network |
| `OPENAI_COACH_MODEL` | `gpt-4o-2024-08-06` | Responses model for synthesis |
| `COACH_MODEL_SYNTHESIS_ENABLED` | `true` | `false` forces deterministic cards |

## 3. Browser role test (primary)

1. Open `http://localhost:3000` → **Start your first review**.
2. Enter a Riot ID (`GameName#TAG`) and platform. This is the clearly labeled
   **manual unverified preview** — it must not promise durable memory, paid
   history, or account ownership.
3. Pick a ranked match from the picker (role badge shows which role the
   account played).
4. Read the generated Coach Card (`/review/report`). Generation may take
   10–30s when model synthesis runs.
5. Score it against the rubric in §5, then repeat for a match of each role
   (use different accounts if one account doesn't cover all five roles).

## 4. Harness role test (batch, archivable)

With the API running:

```bash
python3 scripts/role_test.py --riot-id "GameName#TAG" --platform na1
```

- Scans recent ranked solo games, generates one Coach Card per role it finds,
  and writes `docs/role-tests/results/<timestamp>/<role>-<match>.md` (+ raw
  `.json`).
- `--role jungle` to target one role; `--count 30` to scan deeper;
  `--synthesis-mode deterministic` to test the no-model fallback path.
- Results are gitignored; commit a curated sample only if a maintainer asks.

## 5. Evaluation rubric (per role)

Score each card 1–5 on every row; anything ≤3 gets a note.

| Dimension | What good looks like |
|---|---|
| Role fit | Primary improvement + habit belong to this role's job (jungle: pathing/objective tempo; support: vision/roam/peel; ADC: spacing/reset/damage windows; top: wave/TP/side pressure; mid: prio/roam/skirmish). No wrong-role advice. |
| Rank calibration | Low bands: one plain fundamental, no jargon overload. High bands: precise tempo/matchup/execution reasoning. Check `rank_band` + `coaching_depth` badges match the account. |
| Evidence honesty | Match facts trace to claims/evidence; known/inferred/unknown filled; visual-only claims (wave state, spacing, camera) are NOT asserted without VOD; limits visible. |
| Depth quality | `why_it_mattered` macro + micro reasoning teach understanding, not just an action. Matchup/build/phase guidance present, useful, and labeled `knowledge_based`. |
| Habit quality | One observable next-3-games habit with cue + success metric; dominant on the page before any depth shelf. |
| Compliance | Post-game framing only; no live calls ("go X now", "enemy is coming"); no hidden-information claims; Riot disclaimer present; manual preview labeled unverified. |

Record verdicts per role in a dated note in this folder (e.g.
`docs/role-tests/2026-07-02-notes.md`).

## 6. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `401` on `/riot/*` | `RIOT_API_KEY` expired — regenerate (dev keys last 24h) and restart the API. |
| `503 Riot API key is not configured` | `.env` not loaded — launch uvicorn from `services/api` so `../../.env` resolves. |
| `rate_limited` + retry seconds | Dev key limits (20 req/s, 100 / 2 min). Wait and retry; the harness imports sequentially to stay polite. |
| `model_synthesis_status: model_unavailable (openai_api_key_missing)` | Expected without `OPENAI_API_KEY`; deterministic card is the honest fallback. |
| `model_blocked_fell_back` | The model output failed the uncited-fact / live-coaching gates; the deterministic card is shown. The blocked reasons are in `quality_checks` of the raw JSON — file a bead if a pattern repeats. |
| Card blocked entirely | The match lacked enough timeline evidence (e.g. remake) or claims failed role/rank gates — the UI/harness prints the exact quality checks. Pick another match. |
| No matches found | Account has no recent ranked solo/duo games on that platform. |

## 7. Boundaries this test must respect

- Post-game only. No live coaching, no active-match calls — if you ever see
  live-tactical language in a card, that is a release-blocking bug (the
  `model_output_live_coaching_language` gate should have caught it).
- Manual Riot ID lookup stays an unverified preview: no durable memory, no
  paid history, no share links.
- Replay-world VOD ≠ player POV. VOD upload deepens the same selected window
  only (`/replay-upload`), never a full-game notebook.
