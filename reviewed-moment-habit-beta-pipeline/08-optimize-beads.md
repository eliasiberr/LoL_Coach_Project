# Reviewed Moment + Habit Beta - Optimize Beads

## Your Mission

Fresh-eyes audit all beads created for Reviewed Moment + Habit Beta. Improve issue descriptions, dependencies, file surfaces, test requirements, and acceptance criteria until agents can safely execute the graph in parallel.

## What To Read

- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md` - SOT #1
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md` - SOT #2
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-strategy.md` - SOT #3
- Bead graph via `br list --json` and `br show <id> --json`
- `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - coordination and validation rules

## Audit Dimensions

1. Complete spec coverage: every requirement has beads.
2. Complete TDD coverage: every test ID is assigned.
3. Dependency correctness: no bead depends on artifacts not yet built.
4. Atomicity: each bead can be fully completed in one focused implementation pass.
5. File-surface clarity: each bead names expected directories/files or creation surfaces.
6. AgentMail readiness: beads include enough surface detail for reservations.
7. Test-first behavior: each bead names tests to write or run.
8. Compliance safety: no bead introduces live coaching, hidden-information use, frontend secrets, or manual preview ownership leaks.
9. Replay safety: no bead shifts `.rofl` conversion/recording work to users.
10. Privacy/deletion: derived artifacts never outlive source lifecycle in bead requirements.

## Scope Drift Detection

Search every bead for language implying a spec feature is unimplemented or weakened. Then verify the coverage matrix. This is blocking: 100% spec coverage is mandatory.

## Step-by-Step Workflow

1. Export/read the full bead graph.
2. Build a matrix: requirement ID -> bead IDs -> test IDs -> strategy phase.
3. Fix beads with missing spec excerpts, missing TDD excerpts, vague AC, overly broad scope, or bad dependencies.
4. Split beads that touch too many unrelated surfaces.
5. Merge beads only when separate execution would create unavoidable churn and the combined bead remains atomic.
6. Re-run `br ready --json` after changes.
7. Run `br sync --flush-only` if the bead tool requires export after edits.

## Follow-Up Pass

After fixes, run these checks:

- `br ready --json` should return sensible initial work.
- If available, `bv --robot-triage` should show no obvious blocker/cycle surprise.
- No bead mentions native/local capture implementation before Layer 8.
- No bead treats full-game VOD or full Ask-the-Coach chat as part of the beta path.
- No bead uses package managers outside pnpm for TS or uv for Python.
- Every bead's verification includes the relevant subset of lint/type/test/build and `ubs <changed-files>` once code exists.

If any check fails, fix the beads and re-run.
