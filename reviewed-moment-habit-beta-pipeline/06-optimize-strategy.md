# Reviewed Moment + Habit Beta - Optimize Strategy

## Your Mission

Audit and improve `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-strategy.md`. The strategy must be a clear routing table for implementation agents: what comes first, what can run in parallel, what gates each phase, and which requirement/test IDs prove completion.

## What To Read

- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-strategy.md` - target - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md` - SOT #1 - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md` - SOT #2 - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` Section 16 and Section 17 - VERIFY ORDER

## Audit Dimensions

1. Coverage: every requirement and TDD group is assigned.
2. Dependency accuracy: scaffold before code, schemas before consumers, source lifecycle before retrieval/memory, VOD contract before render canary, useful habit before paid prompts.
3. Parallelism: independent surfaces are identified without causing file conflicts.
4. Gates: every phase has build/lint/test/UX/compliance evidence.
5. Later-phase depth: Layer 3B, 4, and 5 get the same specificity as early scaffold work.
6. Greenfield realism: strategy accounts for creating repo structure, package managers, Docker Compose, migrations, and fake providers.
7. Compliance: active-match lockout and no-live-help gates appear before any chat/report/model behavior.
8. Privacy: deletion/export/retrieval-disablement gates appear before publishing evidence-backed reports, memory, or chat chunks.

## Scope Drift Detection

The strategy cannot reduce the spec. Search for red-flag wording and verify every spec feature appears in a phase. Later phases must not be vague summaries while early phases are detailed.

## Step-by-Step Workflow

1. Read the strategy fully.
2. Create a coverage matrix: requirement IDs -> test IDs -> phase -> gate.
3. Identify dependency inversions and fix phase ordering.
4. Add explicit parallel lanes where file surfaces are separate, such as web UI, shared schemas, API routes, workers, migrations, replay worker contracts, and docs/legal surfaces.
5. Add phase gates using the actual expected commands from `AGENTS.md` after scaffold.
6. Ensure the strategy says `br` is preferred for beads once `.beads/` exists.
7. Ensure the strategy does not require `bv` bare interactive mode; only robot flags may be used.

## Follow-Up Pass

Re-read the fixes and answer:

- Can a bead generator create self-contained beads from this strategy without reading your mind?
- Does each phase identify file surfaces or future directories such as `apps/web`, `services/api`, `services/workers`, `services/replay-renderer`, `packages/coaching-schema`, `packages/shared`, `packages/ui`, `infra/docker`, and `docs/specs`?
- Does the strategy keep replay rendering server-side and avoid local/native capture scaffolding?
- Does the strategy include manual verification gates for external policy unknowns such as Riot replay automation approval and render environment feasibility?
- Does each phase have tests from the TDD as acceptance gates?

Fix anything that remains ambiguous.
