# Reviewed Moment + Habit Beta - Pipeline Execution Guide

## Freshness Guard - 2026-05-08

This pipeline is a historical Reviewed Moment + Habit Beta planning pipeline. The active repo has moved to the whole-product `lol-coach-product-pipeline`, implemented monorepo code exists, and the current execution lane is Batch 12 `audit-fix` after a `CRITICAL_GAPS` completion audit.

Do not use stale statements in this folder that say the repo is greenfield, has no app code, has no `.beads/`, or should start at repo initialization. For current continuation, use:

- `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/lol-coach-product-fix-beads-push.md`
- `/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/audit-report-batch-12.md`
- `/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/13-execute-fix-beads.md`
- `br list --status open --label audit-fix --json`

## Entry Point

Pattern B: existing plan/spec. Start with `01-validate-spec.md`.

`PLAN.md` is the source document. The pipeline converts it into:

1. Spec and architecture (SOT #1)
2. TDD and bootstrap (SOT #2)
3. Strategy (SOT #3)
4. Beads
5. Bead audit
6. Kickoff/push/status for implementation
7. Completion audit and fix loop

## Handoff Order

| Step | File | Depends On | Output |
|---|---|---|---|
| 1 | `01-validate-spec.md` | `PLAN.md` | Spec + architecture |
| 2 | `02-optimize-spec.md` | Step 1 | Improved spec + architecture |
| 3 | `03-create-tdd.md` | Step 2 | TDD + bootstrap |
| 4 | `04-optimize-tdd.md` | Step 3 | Improved TDD + bootstrap |
| 5 | `05-create-strategy.md` | Step 4 | Strategy |
| 6 | `06-optimize-strategy.md` | Step 5 | Improved strategy |
| 7 | `07-create-beads.md` | Step 6 | Bead graph |
| 8 | `08-optimize-beads.md` | Step 7 | Improved bead graph |
| 9 | `09-audit-beads.md` | Step 8 | Audited bead graph |
| 10 | `10-generate-kickoff.md` | Step 9 | Kickoff + push + status |
| 11 | `11-push.md` | Step 10 | Continuation prompt |
| 12 | `12-completion-audit.md` | Implementation complete | Fix beads or pass report |
| 13 | `13-fix-beads-kickoff.md` | Step 12 fix beads | Fix execution onboarding |
| 14 | `14-fix-beads-push.md` | Step 13 | Fix continuation prompt |
| 15 | `15-archive.md` | Audit pass + user approval | Final archive record |

## Mandatory Stops

- Stop after step 10. Human authorization is required before bead execution begins.
- Stop after main implementation. Human authorization should trigger completion audit.
- Stop before archive moves. User must explicitly approve any move plan.

## Quick Reference

- Project: `/Users/elias/Desktop/LoL_Coach_Project`
- Source plan: `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`
- Spec: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md`
- Architecture: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-architecture.md`
- TDD: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md`
- Bootstrap: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-bootstrap.md`
- Strategy: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-strategy.md`
- Kickoff: `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/reviewed-moment-habit-beta-kickoff.md`
- Push: `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/reviewed-moment-habit-beta-push.md`
- Status: `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/status/reviewed-moment-habit-beta.yaml`
- Bead prefix: `lol-beta`
- Bead CLI: `br`

## Enrichment Passes

After each creation batch, update later handoffs with newly discovered metadata.

### After Step 1 or 2

Read the spec and architecture. Extract requirement ID ranges, subsystem count, requirement count, and section names. Update steps 03-14 with exact requirement metadata.

### After Step 3 or 4

Read the TDD. Extract test ID ranges, test counts by level, fixture inventory, and coverage matrix summary. Update steps 05-14 with exact test metadata.

### After Step 5 or 6

Read the strategy. Extract phase names, phase count, dependencies, gates, and expected bead groups. Update steps 07-14.

### After Step 7 or 8

Read bead inventory. Extract bead prefix, total count, ready count, blocked count, phase distribution, and major file surfaces. Update steps 09-14.

## Scope Gates

Every step must preserve all `PLAN.md` Layer 0-5 requirements for the Reviewed Moment + Habit Beta. In particular:

- Web-first, post-game-only product.
- One reviewed moment, Coach Card, positive behavior, next-game habit.
- Current Habit as post-review home.
- Riot PUUID identity and route-aware API handling.
- Manual lookup as unverified preview only.
- Evidence spine, claim-level labels, citations, compatibility validators, and quality gates.
- Selected-window VOD contract and server-side `.rofl` replay render canary.
- Fallback upload for the same selected-window scope.
- Source lifecycle, retention, deletion, export, share-link revocation, model artifact redaction.
- Mistake memory and next-three-games habit attempts.
- Entitlements, review-unit holds, Stripe, credits, restoration/refund semantics.

## Verification Baseline

Once scaffold exists, use scoped commands from the active bead. The expected full baseline is:

```bash
pnpm install
pnpm lint
pnpm typecheck
pnpm test
pnpm build
ruff check .
ruff format --check .
pyright
pytest
ubs <changed-files>
```

## Notes From Detection

- No git repository was detected during pipeline generation.
- No `.beads/` directory was detected.
- `br` is installed, `bd` is not.
- `bv` is installed; use robot flags only.
- `pnpm` and `uv` were not found in PATH during detection, so bootstrap should install or document them.
- Current repo contains docs and planmaxer artifacts only.
