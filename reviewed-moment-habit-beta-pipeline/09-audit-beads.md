# Reviewed Moment + Habit Beta - Bead Audit

## First Action

Invoke the `/bead-plan-audit` skill.

## Your Mission

Perform the final systematic bead audit before implementation. Verify zero spec drift, complete TDD assignment, correct dependencies, and executable bead quality.

## Source Documents

Beads target:

```bash
br list --json
br show <id> --json
```

Verify against:

- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md` - SOT #1
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md` - SOT #2
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-strategy.md` - SOT #3

Codebase/context:

- `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`
- `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md`

## Audit Methodology

Use `/bead-plan-audit` and add these feature-specific checks:

- Every Layer 0-5 beta surface is implemented through beads.
- Every evidence-spine entity, claim label, compatibility validator, and quality gate has code and test beads.
- Manual Riot ID preview enforcement appears at schema, API, worker, and UX levels.
- Replay/VOD beads distinguish Layer 3A selected-window contract from Layer 3B render canary.
- Render failure states, worker leases, heartbeats, capability registration, alignment, object storage, deletion, and credit restoration all have beads.
- Current Habit and habit attempts are not replaced by a broad dashboard.
- Subscription/credits beads do not precede useful Coach Card + habit + real VOD states.
- Later-layer native/local capture, full-game VOD, full-history chat, role expansion, and automation are gated out of the beta implementation.

## Scope Drift Detection

This is the main blocking dimension.

For every feature/subsystem in the spec:

- Identify the bead or beads that implement it.
- Identify the TDD test IDs attached to it.
- If any spec feature has zero corresponding beads, the audit fails.
- If any TDD test has no bead, the audit fails.
- If later phases are much thinner than early phases, investigate and fix.

## Step-by-Step Workflow

1. Read every bead, not a sample.
2. Build the full coverage matrix.
3. Run dependency/cycle checks with `br` and `bv --robot-triage` if available.
4. Create or edit beads for any gap.
5. Re-run coverage after every bead change.
6. Write an audit summary naming total beads, ready beads, blocked beads, coverage percentage, and any remaining risks.

## Follow-Up Pass

Re-read all bead changes you made. Did fixing one dependency create another blocker? Does the matrix still show 100% coverage? Does the graph include enough verification commands for pnpm, uv/Python, migrations, E2E, privacy/deletion, replay workers, and UBS? If not, fix the beads before approving execution.
