# Reviewed Moment + Habit Beta - Fix Beads Push

## Re-Orient

1. Re-read `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md`.
2. You are executing fix beads from the Reviewed Moment + Habit Beta completion audit.
3. Spec: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md`.
4. TDD: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md`.
5. Work orders: `br ready --json`.

## Compact Contracts

- Complete every fix bead fully.
- Spec and TDD are the authority.
- No partial work.
- No file deletion without explicit written permission.
- No live coaching, no frontend secrets, no manual-preview ownership leaks.
- Replay rendering remains server-side selected-window infrastructure.
- Privacy/deletion and credit trust failures are production blockers.

## Work Loop

1. Check inbox.
2. Pick next ready fix bead with `br ready --json`.
3. Read it fully.
4. Reserve files and announce claim.
5. Write/fix tests first.
6. Implement all acceptance criteria.
7. Verify scoped checks plus `ubs <changed-files>`.
8. Commit with fix bead ID prefix and push.
9. Close bead, run `br sync --flush-only`, announce completion, release files.
10. Loop.

## Verification

Run the bead's commands. For shared or uncertain surfaces, include:

```bash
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

## Completion Gate

When all fix beads are done, trigger `12-completion-audit.md` again. Keep looping until the audit reaches 100% spec completion.
