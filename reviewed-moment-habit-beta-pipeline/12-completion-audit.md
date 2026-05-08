# Reviewed Moment + Habit Beta - Completion Audit

## First Action

Invoke the `/bead-completion-audit` skill.

## Your Mission

After implementation, deep-read the spec, TDD, beads, and codebase. Find every gap between what the Reviewed Moment + Habit Beta requires and what the code actually does. Create fix beads for gaps. Do not execute fix beads in this step.

## Source Documents

- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md` - SOT #1
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md` - SOT #2
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-bootstrap.md` - environment
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-strategy.md` - order
- `br list --json` and `br show <id> --json` - bead graph and completion status
- Current implementation files under `apps/`, `packages/`, `services/`, `infra/`, and `docs/` as created during execution

## Audit Methodology

For every spec requirement:

1. Find the implementing files.
2. Verify behavior matches acceptance criteria.
3. Find corresponding tests.
4. Run or review test results.
5. If missing, wrong, weakly tested, or not wired, create a fix bead.

Do not accept "intentionally skipped" as an explanation for missing spec behavior. If the spec requires it, a missing implementation is a gap.

## Feature-Specific Audit Checks

- Web first-screen flow ends in a visible habit.
- Riot manual preview limits hold at DB, API, worker, and UX levels.
- Evidence items, claim refs, claims, findings, reports, quality checks, and support labels are durable and linked.
- Timeline-only claims are capped and blocked where visual evidence is required.
- VOD/replay selected-window contract exists before render canary assumptions.
- Render canary has states, leases, heartbeats, failures, alignment, object storage, and fallback.
- Source deletion disables retrieval/share/model context immediately.
- Habit attempts classify next three games correctly.
- Credits are held/released/consumed only under allowed states.
- No native/local capture or full-game VOD surfaces leaked into beta unless explicitly gated and inert.

## Follow-Up Pass

After creating fix beads:

- Re-read every fix bead.
- Ensure each one references exact spec requirement IDs and TDD test IDs.
- Ensure each one names expected files and verification commands.
- Ensure no fix bead is a vague "clean up" task.
- Recompute coverage: implemented requirements plus fix-bead requirements equals 100% of the spec.

## Output

Produce an audit report naming:

- Requirements fully implemented.
- Requirements missing or incomplete.
- Tests missing, weak, or failing.
- Fix beads created.
- Residual risks requiring user/product decisions.
