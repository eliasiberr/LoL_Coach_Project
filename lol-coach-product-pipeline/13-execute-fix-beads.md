# AI LoL Coach - Execute Batch 12 Fix Beads

## Current Fix Plan

Execute the fix beads created by the Batch 12 completion audit. The audit verdict is `CRITICAL_GAPS`, so this is not normal phase work. Do not return to `phase-*` beads until the `audit-fix` set is closed and a follow-up completion audit returns `COMPLETE`.

The dedicated continuation prompt for later sessions is:

```text
/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/lol-coach-product-fix-beads-push.md
```

## Source Documents

```text
/Users/elias/Desktop/LoL_Coach_Project/PLAN.md
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md
/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md
/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/audit-report-batch-12.md
```

Treat `audit-report-batch-12.md` plus the live Beads descriptions/notes as the fix-beads plan. If a bead and the report disagree, trust the live bead first, then use the report for context. If either conflicts with `PLAN.md`, stop and file a `SPEC_QUESTION` bead.

## Batch 12 Fix Beads

Use only the `audit-fix` label for this execution pass:

```bash
br ready --label audit-fix --json
br list --status open --label audit-fix --json
br show <fix-bead-id>
```

The initial Batch 12 set is:

```text
lolc-n1uv  P1 critical  FR-CC-008 canonical support labels only
lolc-urdq  P1 critical  FR-CC-001/006 finalized post-game source-session gates
lolc-zuno  P1 critical  FR-CC-002 / route-aware Riot 429 retry handling
lolc-mayu  P1           executable exact-searchable TDD ID coverage
lolc-ah9m  P1           Current Habit live canonical L4 attempt data
lolc-5ngr  P1           first external beta success metrics
lolc-r8uj  P1           real current-patch selected-window .rofl render canary
lolc-gcj1  P1           real DB introspection for migration boundary gate
lolc-25cy  P1           publication quality gate-chain integrity
lolc-k718  P1           real OpenAI Responses provider path
lolc-5p4z  P1           monitored real render canary metrics artifact
lolc-rhj3  P1           CS/min trend by champion and role
lolc-puf9  P1           timeline-only memory promotion clarity fields
lolc-oqvw  P2 docs      docs reflect implemented monorepo reality
```

Prefer critical/compliance beads first when they are ready: `lolc-n1uv`, `lolc-urdq`, and `lolc-zuno`.

## Per-Bead Execution

For each ready fix bead:

```bash
# Pick the top ready audit fix
br ready --label audit-fix --json | jq '.[0]'

# Mark it in progress only after you are ready to work it
br update <id> --status=in_progress

# Read the full live bead, including notes
br show <id>
```

Then:

1. Re-read the bead's spec refs, current implementation anchors, notes, and acceptance criteria.
2. Reserve the exact edit surface with Agent Mail using `reason="<bead-id>"`.
3. Implement only the bead scope. If you find adjacent scope, file or update a separate fix bead and keep moving.
4. Add or repair the exact TDD IDs named in the bead as executable, searchable test literals.
5. Run the bead-specific tests first.
6. Run `ubs <changed-files>` before commit.
7. Run the relevant stack gates for touched code.
8. Close the bead only after implementation, acceptance criteria, tests, and scan pass.

## Quality Gates

Run the narrowest meaningful commands first, then the relevant service/package gates:

```bash
# Per-bead targeted tests from the bead acceptance criteria
uv run --directory services/api pytest <test-node>
pnpm --filter <package> test -- <test-node>

# Per-file bug scan before commit
ubs <changed-files>

# TypeScript / web / packages when touched
pnpm lint
pnpm typecheck
pnpm test
pnpm build

# Python API / workers / replay-renderer when touched
ruff check .
ruff format --check .
pyright
pytest
```

Do not bypass failing gates with `--no-verify`, `skip`, `xfail`, weakened assertions, stale cassettes, or fake provider/render success paths.

## Land Each Fix

After a bead passes:

```bash
br close <id> --reason "Fix applied per audit-fix acceptance criteria; tests and ubs pass."
br sync --flush-only
git add .beads/ <changed-files>
git commit -m "<id>: <summary>"
git push
git status
```

`git status` must report that `main` is up to date with origin before the session is considered landed.

## Blockers And New Gaps

If a bead is ambiguous, do not guess. File a `SPEC_QUESTION` bead, block the fix bead on it, send Agent Mail on thread `<fix-bead-id>`, and choose another ready `audit-fix` bead.

If a fix reveals a deeper implementation gap:

```bash
br create --title="lolc-bug-AC-<scope>: <summary>" --type=bug --priority=1 --label audit-fix --label batch-12 --label completion-audit
br dep add <current-fix-id> <new-fix-id>   # if the current fix depends on the new gap
```

Use the same self-contained bead format: spec source, current implementation snippet, what is wrong, concrete acceptance criteria, and tests.

## Re-Audit Loop

Do not proceed to archive just because all current beads are closed. First run the completion audit again.

```bash
br list --status open --label audit-fix --json | jq 'length'
```

When the count is zero, run step 12 again with `/bead-completion-audit`.

Loop until the audit report says `VERDICT: COMPLETE`:

```text
step 12 completion audit -> step 13 fix execution -> step 12 re-audit
```

If the re-audit creates more `audit-fix` beads, execute those too.

## Hard Constraints

- Never delete files or run destructive cleanup commands without explicit written permission.
- Use `main` only.
- Do not run script-based code rewrites in this repo.
- Do not broaden a bead silently.
- Do not change `PLAN.md` FR text to make incorrect implementation look correct.
- Keep Riot behavior post-game-only and evidence-backed.
- Keep Riot/OpenAI/Supabase secrets server-side only.
- Preserve the evidence spine and synchronous deletion-aware retrieval requirements.
- Canonical support labels only: `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, `limited_data`.

## Done Criteria

Step 13 is complete only when:

1. `br list --status open --label audit-fix --json | jq 'length'` returns `0`.
2. `br sync --flush-only` has been run and `.beads/` is committed.
3. The final completion audit returns `VERDICT: COMPLETE`.
4. `git status` is clean and up to date with `origin/main`.

Then proceed to step 14 archive.
