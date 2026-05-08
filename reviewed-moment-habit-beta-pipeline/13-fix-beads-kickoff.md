# Reviewed Moment + Habit Beta - Fix Beads Kickoff

Use this after the completion audit creates fix beads.

## Mission

Execute fix beads for gaps between the Reviewed Moment + Habit Beta spec and implementation. Each fix bead is a targeted correction. Work from the fix bead graph; each fix bead must be completed fully before moving on.

## Source of Truth Loading

1. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - rules and coordination.
2. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md` - SOT #1.
3. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md` - SOT #2.
4. Completion audit report from step 12.
5. Fix bead graph:

```bash
br list --json
br ready --json
```

## Core Contracts

- Spec wins over implementation when they conflict.
- Fix beads correct gaps; they do not redefine the product.
- Preserve web-first, post-game-only, evidence-backed Coach Card + Current Habit flow.
- Do not introduce native/local capture, full-game VOD, full-history chat, role expansion, or automation as part of a fix unless the fix bead explicitly points to a gated interface required by the spec.
- No file deletion without explicit written user permission.

## AgentMail Setup

Register with the project, check inbox, acknowledge relevant messages, reserve files before editing, and announce each fix bead claim and completion in a bead-ID thread.

## Fix Bead Completion Policy

A fix bead is complete when:

1. All code/doc changes in the fix bead are implemented.
2. The referenced tests exist and pass.
3. Relevant build/lint/type/test checks pass.
4. `ubs <changed-files>` passes for changed code.
5. Changes are committed with the fix bead ID prefix.
6. Changes are pushed.
7. The fix bead is closed and synced.
8. Completion is announced through AgentMail.
9. File reservations are released.

## Work Loop

1. Check AgentMail inbox.
2. Run `br ready --json`.
3. Pick the highest-priority ready fix bead.
4. Read the fix bead and referenced spec/TDD sections.
5. Reserve files and announce claim.
6. Write/fix tests first.
7. Implement the fix.
8. Verify all relevant commands.
9. Commit and push.
10. Close/sync bead, announce completion, release reservations.
11. Repeat until no fix beads remain.

## Verification

Use the fix bead's scoped commands. Escalate to full checks when shared surfaces are touched:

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

When all fix beads are closed, re-run the completion audit. The loop ends only when the audit finds no remaining spec/TDD/code gaps.
