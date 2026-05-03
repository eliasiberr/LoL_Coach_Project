# Audit Report Batch 5

Date: 2026-05-03

Scope: dedicated `/bead-plan-audit` follow-up pass for AI LoL Coach Beads.

## Executive Summary

PASS after follow-up fixes.

The graph remains executable and focused:

- Total beads: 179
- Ready beads: 12
- Open beads: 179 uncapped (`br list --status open --json` returns 50 because of default pagination)
- Dependency cycles: 0 by `br dep cycles --json`
- `bv --robot-insights | jq '.Cycles'`: `null`; `bv --robot-triage` reports `has_cycles: false`
- `bv --robot-triage` actionable count: 12
- L0-L4 bead count: 157, within the 110-180 strategy expectation

## Coverage Matrix

| Matrix | Before First Audit Fixes | After Batch 5 |
| --- | ---: | ---: |
| Total beads | 177 | 179 |
| PLAN FR IDs | 2433 | 2433 |
| PLAN FR IDs missing from beads | 0 | 0 |
| TDD test IDs | 2725 | 2725 |
| TDD test IDs missing from beads | 0 | 0 |
| PLAN state-transition IDs | 42 | 42 |
| State-transition IDs missing from TDD | 0 | 0 |
| State-transition IDs missing from beads | 0 | 0 |
| Dependency cycles | 0 | 0 |

## Findings And Fixes

| Category | Count | Disposition |
| --- | ---: | --- |
| FRs found uncovered | 0 | No `deferred_frs.yaml` needed; no FRs were absent. |
| Tests found unassigned | 0 | No test-assignment bead update required. |
| Structural/gate beads created | 2 | Created `lolc-wozg` and `lolc-sjsi`. |
| Dependency drift rewired | 14 beads | Rewired L8 entry gate, L0-5 isolation gate dependents, and OpenAI horizontal dependents. |
| Existing beads content-tightened | 1 | Tightened `lolc-task-L3B-002` render cost controls. |
| Total beads added/modified | 17 | 2 added, 15 modified. |
| Deferred items | 0 | None. |

## Beads Created

| Bead | Why |
| --- | --- |
| `lolc-wozg` | Canonical title `lolc-task-L0-cross-layer-isolation-test: Layer 0-5 cross-layer migration isolation CI gate`; covers the required L0-5 future-layer production migration isolation gate. |
| `lolc-sjsi` | Canonical title `lolc-task-L2-openai-prompt-cassette-contract: OpenAI prompt-versioning and cassette-replay envelope`; makes the Strategy OpenAI Horizontal Dependency explicit in one L2 bead. |

## Beads Modified

Modified by dependency or content/label changes:

- `lolc-epic-L0`
- `lolc-epic-L1`
- `lolc-epic-L2`
- `lolc-epic-L2.5`
- `lolc-epic-L3A`
- `lolc-epic-L3B`
- `lolc-epic-L3.5`
- `lolc-epic-L4`
- `lolc-epic-L5`
- `lolc-epic-L6`
- `lolc-epic-L8`
- `lolc-epic-L9`
- `lolc-epic-L10`
- `lolc-task-L8-000-entry-criteria-check`
- `lolc-task-L3B-002`

All created or modified beads are labeled `audit-fix`.

## Dependency Drift

Fixed:

- `lolc-task-L8-000-entry-criteria-check` now has no predecessors.
- `lolc-epic-L8` depends on `lolc-task-L8-000-entry-criteria-check`.
- `lolc-wozg` gates L0, L1, L2, L2.5, L3A, L3B, L3.5, L4, and L5 epics.
- `lolc-sjsi` gates later OpenAI-using layer epics: L2, L3A, L3B, L4, L6, L9, and L10.

Verification query:

```text
sqlite3 .beads/beads.db "select issue_id, depends_on_id from dependencies where depends_on_id in ('lolc-sjsi','lolc-wozg','lolc-task-L8-000-entry-criteria-check') order by depends_on_id, issue_id;"
```

## Replay World VOD Versus Uploaded Player POV

Status: PASS.

The catastrophic drift candidate was re-grepped with the requested pattern across the full uncapped bead inventory:

```bash
jq -r '.[].description // empty' /tmp/lolc-beads-followup-after.json | grep -i "vod_confirmed.*camera\|camera.*vod_confirmed"
```

Matches all enforce the boundary:

- Canonical support label text says replay-world/spectator VOD supports visible world state, positioning, wave state, spacing, target selection, and visible actions, while uploaded player-POV VOD is required for camera-awareness, screen-attention, cursor-visible mechanics, and UI-visible claims.
- `T-L3B-CC-900` explicitly inserts a camera-awareness/cursor/screen-attention claim with `replay_world_vod` and asserts `vod_confirmed` is downgraded; the uploaded player-POV repeat case is the only one where `vod_confirmed` is upheld.

No bead was found that allows `vod_confirmed` for camera-awareness claims using `replay_world_vod`.

## Render Canary Cost Controls

Status: FIXED.

Existing bead `lolc-task-L3B-002` covered the right FRs but was too fluffy on the hard concurrency cap. It now explicitly requires:

- `REPLAY_RENDER_MAX_CONCURRENT=2` for the private canary.
- CI failure if no cap is configured.
- Queue/reject behavior above the cap.
- Queue-depth/saturation metrics.
- One render profile: 720p/30fps WebM first.
- No audio by default.
- `T-L3B-PERF-014` must assert cap value, config behavior, and saturation behavior.

This tightens existing PLAN requirements: FR-§16-L3B-009, FR-§16-L3B-010, FR-§16-L3B-011, FR-§13.2-007, FR-§13.2-008, FR-§13.2-009, and render metrics/capability requirements.

## OpenAI Integration

Status: FIXED.

Created `lolc-sjsi` to be the single L2 owner for:

- OpenAI Responses API contract.
- Prompt/model/generator versioning.
- Structured-output cassette replay.
- Model-attempt artifact reference.
- Cost metadata.
- Quality-gate result IDs.

Downstream OpenAI-using epics now depend on `lolc-sjsi`: L2, L3A, L3B, L4, L6, L9, and L10.

This implements the Strategy OpenAI Horizontal Dependency without adding new product scope.

## Audit Drift Check

Status: PASS.

The audit did not introduce new product requirements. The added/tightened beads map to existing requirements:

- L0-5 isolation: PLAN migration boundary and future-layer isolation rules.
- OpenAI contract: PLAN OpenAI Responses API and Strategy OpenAI Horizontal Dependency.
- Render cap specificity: PLAN hard concurrency cap, one render profile, no audio by default, cost/metrics controls.

No spec expansion was performed. No `harmonymaxer`-style source document changes were made by this follow-up pass.

## Pre-Execution Gate

Commands run:

```bash
bv --robot-insights | jq '.Cycles'
br ready --json | jq 'length'
br list --status open --json | jq 'length'
br list --status open --json --limit 0 | jq 'length'
bv --robot-triage
br dep cycles --json
br sync --status --json
```

Results:

- `br ready --json | jq 'length'`: 12
- `br list --status open --json | jq 'length'`: 50 due default pagination
- `br list --status open --json --limit 0 | jq 'length'`: 179
- `bv --robot-triage`: actionable count 12, blocked count 167, `has_cycles: false`
- Top triage pick: `lolc-task-L3B-000-procure-render-host`
- `br sync --status --json`: `dirty_count: 0`

Ready count is within the expected 10-15 band, so the graph is neither broken nor too sparse.
