# AI LoL Coach — Execute Fix Beads

## Your Mission

Execute the fix beads created by the completion audit (step 12). For each fix bead:
1. Read the bead — it's self-contained with spec refs and TDD test IDs
2. Implement the fix
3. Run the specific TDD tests referenced in the bead
4. Verify acceptance criteria
5. Commit, mark bead complete

This step continues until ALL fix beads are closed OR you are BLOCKED on a SPEC_QUESTION.

---

## Source Documents

```
/Users/elias/Desktop/LoL_Coach_Project/PLAN.md                                  — SOT #1 — Tiebreaker if a fix bead is ambiguous
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md      — SOT #2 — Test definitions for verification
/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md                                — Project conventions
/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/audit-report-batch-12.md — Audit findings
```

### Fix Beads
```bash
br list --label audit-fix --json     # All fix beads from completion audit
br ready --label audit-fix --json    # Ready fix beads (no deps blocking)
```

---

## Fix Bead Workflow

For each ready fix bead:

```bash
# Pick the highest-priority ready fix bead
ID=$(br ready --label audit-fix --json | jq -r '.[0].id')

# Reserve edit surface (AgentMail)
# file_reservation_paths(project_key="...", paths=[...], reason="$ID")

# Mark in progress
br update $ID --status=in_progress

# Read the bead fully
br show $ID

# Open the file:line referenced in the bead
# Implement the fix exactly as the bead specifies
# Do NOT exceed the scope of the bead

# Run the specific tests referenced in the bead
pytest services/api/tests/integration/test_xxx.py::test_yyy   # or pnpm test --filter yyy

# Run the bug scanner
ubs <changed-files>

# Verify acceptance criteria from the bead checklist

# Mark complete
br close $ID --reason "Fix applied per bead AC; tests pass."

# Sync and commit
br sync --flush-only
git add .beads/ <files>
git commit -m "$ID: <one-line summary>"
git push
```

---

## Quality Gates Per Fix

Per AGENTS.md "Quality Checks":

```bash
# TS / Web / Packages
pnpm install
pnpm lint
pnpm typecheck
pnpm test
pnpm build

# Python API / Workers
ruff check .
ruff format --check .
pyright
pytest

# Per-file before commit
ubs <changed-files>
```

If quality gates fail, fix the issue before committing. Do NOT bypass with `--no-verify` (per AGENTS.md).

---

## When To Stop / Re-Audit

Continue executing fix beads until ONE of:

1. **All fix beads closed** — proceed to step 14 (archive)
2. **You hit a SPEC_QUESTION** — file a `lolc-question-NNN` bead with the question, BLOCK the fix bead on it, send AgentMail to project owner, and pick another ready fix bead
3. **A fix bead reveals a deeper gap not in the audit** — file a NEW fix bead, add it to dependencies, continue with current
4. **You've closed N fix beads, and want to re-verify** — re-run `/bead-completion-audit` to confirm no new gaps emerged

---

## Mini Push (After Each Fix)

After committing a fix:
- `git status` must show "up to date with origin"
- `br ready --label audit-fix --json | jq 'length'` to see remaining
- If remaining > 0, pick the next bead and continue
- If remaining = 0, run completion audit one more time to confirm 100% coverage

If new gaps remain after a re-audit pass, **go back to step 12 and re-audit**. Loop:

```
step 12 (audit) → step 13 (fix execution) → step 12 (re-audit)
```

Until step 12 returns VERDICT: COMPLETE.

---

## Hard Constraints During Fix Execution

- DO NOT delete files (RULE 1 from AGENTS.md)
- DO NOT bypass tests with `xfail` or `skip` to make CI green
- DO NOT downgrade test assertions to make tests pass
- DO NOT change spec FR text in PLAN.md to match incorrect implementation
- DO NOT silently broaden scope of a fix bead (if you find a related bug, file a NEW bead)
- DO update AGENTS.md / docs if discovered drift is REAL (e.g., the chosen worker queue changed from "Celery|Dramatiq|RQ" to specifically "Dramatiq" — update doc)

---

## Final Step

When all fix beads are closed and re-audit returns COMPLETE:

```bash
br list --status open --label audit-fix --json | jq 'length'   # should be 0
```

Then proceed to step 14 (archive).
