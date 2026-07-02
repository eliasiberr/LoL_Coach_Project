# AI League of Legends Coach - Feature Optimization: Role/Rank VOD-Depth Reviewed Moment MVP

## Run State - Completed

This is a historical featuremaxxer prompt from the role/rank VOD-depth run. It has already been executed:

- Feature source produced: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-role-rank-vod-mvp.md`
- Strategy produced: `/Users/elias/Desktop/LoL_Coach_Project/docs/featuremaxxer/active/implementation-strategy.md`
- Beads created, optimized, executed, audited, and closed: `lolc-ofbg.1` through `lolc-ofbg.9`
- Parent feature bead closed: `lolc-ofbg`

Do not rerun this prompt unless the maintainer explicitly starts a new featuremaxxer cycle. For continuation work, use the Beads queue and the project status handoff; as of this completed run, the next normal lane is Layer 5 (`phase-5`) work, not more role/rank implementation.

## Your Mission

You are performing a deep architecture review and implementation strategy analysis for the role/rank VOD-depth reviewed-moment MVP in `/Users/elias/Desktop/LoL_Coach_Project`.

You have two deliverables:

1. Improved feature doc: edit `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-role-rank-vod-mvp.md` in place with targeted improvements only.
2. Implementation and testing strategy: save `/Users/elias/Desktop/LoL_Coach_Project/docs/featuremaxxer/active/implementation-strategy.md`.

You are not implementing code in this pass. You are reading, stress-testing, improving, and strategizing.

## Governing Principle

This project is early-stage and explicitly does not value backwards compatibility over clean architecture. If the role/rank VOD-depth feature requires replacing ADC-only assumptions directly, do that in the strategy. Do not propose compatibility shims.

Cardinal rule: zero scope drift. The feature spec requires serious selected-window VOD-review-style coaching for top, jungle, mid, ADC, and support across all ranked skill bands. Do not reduce this to enum support, UI copy, or "later role expansion." Phases are execution order, not optionality.

## Source Of Truth

```text
Feature doc: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-role-rank-vod-mvp.md
Primary plan: /Users/elias/Desktop/LoL_Coach_Project/PLAN.md
Architecture context: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-architecture.md
TDD context: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md
Strategy context: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md
Bootstrap context: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md
```

For this feature domain, the feature doc and updated `PLAN.md` override old ADC-first generated language.

## What To Read First

Read fully:

- `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md`
- `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-role-rank-vod-mvp.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-architecture.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md`

Study these code surfaces carefully:

- `/Users/elias/Desktop/LoL_Coach_Project/packages/coaching-schema/src/index.ts`
- `/Users/elias/Desktop/LoL_Coach_Project/packages/coaching-schema/tests/evidence-spine.test.ts`
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/riot.py`
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/role_expansion.py`
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/review_window_selection.py`
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/tests/unit/test_l1_derived_metrics_windows.py`
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/tests/integration/test_l1_derived_metrics_windows.py`
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/tests/unit/test_l7_role_expansion.py`
- `/Users/elias/Desktop/LoL_Coach_Project/apps/web/app/current-habit/current-habit-data.ts`
- `/Users/elias/Desktop/LoL_Coach_Project/apps/web/app/current-habit/page.tsx`
- `/Users/elias/Desktop/LoL_Coach_Project/apps/web/app/page.tsx`
- `/Users/elias/Desktop/LoL_Coach_Project/apps/web/tests/e2e/layer0_shell.spec.ts`

## Current Implementation Context

At the time this prompt was generated, the worktree contained partial uncommitted movement from ADC-only to ranked role support. After execution, that draft movement was turned into the closed `lolc-ofbg` feature work. Treat this file as historical context, not as live implementation direction.

If a fresh agent is auditing or continuing from the completed run, inspect the current code and Beads state directly:

- `br show lolc-ofbg.9 --json` for the final coverage matrix and verification record.
- `git diff --stat` and targeted diffs for the uncommitted implementation.
- `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/status/lol-coach-product.yaml` for the current project lane.

Existing evidence-spine and VOD compatibility logic already live in `packages/coaching-schema/src/index.ts` and `packages/coaching-schema/tests/evidence-spine.test.ts`. Do not create a parallel truth store.

## Architecture Tensions To Investigate

- Depth versus wedge: the user wants in-depth VOD-review-style analysis, but the product wedge is still one reviewed moment and one habit. Find the clean shape that allows depth behind the card without turning the first screen into a full report.
- All ranks versus cognitive load: high-rank players need intricate explanations; low-rank players need one concrete practice cue. Determine where rank calibration belongs in schemas, gates, prompt context, and UI.
- Replay-world VOD versus player POV: the system wants VOD depth, but replay-world VOD cannot prove camera, cursor, comms, intent, or screen attention. Stress-test every role taxonomy against this boundary.
- Role taxonomy versus evidence reuse: all five roles need deep modules, but they must share evidence/finding/claim infrastructure instead of forking five coaching engines.
- L7 as MVP depth versus old phase order: old docs treated role expansion as future. Updated docs make role/rank selected-window depth part of MVP. Determine the least disruptive sequencing that respects existing Beads and P3B render readiness.

## Non-Negotiables

- Post-game only.
- No live tactical advice.
- Riot keys and provider secrets stay backend-only.
- PUUID is canonical player identity.
- `PLAN.md` and this feature doc are authoritative for the all-role/rank decision.
- Selected-window review ships before full-game VOD notebooks.
- Native/local capture remains later.
- Every major claim needs source label, confidence, evidence refs, and known/inferred/unknown limits.
- Role/rank mismatch blocks or regenerates before publication.

## Required Strategy Deliverable

Create `/Users/elias/Desktop/LoL_Coach_Project/docs/featuremaxxer/active/implementation-strategy.md` with:

1. Integration surface map.
2. Sequencing analysis.
3. Dependency spine.
4. Testing strategy.
5. Risk assessment.

The strategy must name exact files, functions, schemas, tests, and E2E flows. It must say which existing tests to update and which new tests to add. It must include all five roles and low/mid/high rank-band coverage.

## Follow-Up Pass

After producing the improved feature doc and implementation strategy, re-read both with fresh eyes and verify:

- no feature from the original spec was removed or deferred
- every role has taxonomy, evidence rules, quality gates, and habit coverage
- rank-band calibration appears in candidate selection, model context, gates, prose, habits, and memory matching
- VOD source compatibility is preserved
- implementation surfaces are real files in this repo
- testing strategy has unit, integration, and E2E coverage
