# AI League of Legends Coach - Execution Push: Role/Rank VOD-Depth Reviewed Moment MVP

## Run State - Completed

The role/rank VOD-depth execution lane is complete. All implementation beads `lolc-ofbg.1` through `lolc-ofbg.9` and the parent feature `lolc-ofbg` are closed.

Use this push prompt only if the maintainer creates a follow-up audit-fix bead or explicitly reopens the feature. Otherwise, the next useful work is final repo hygiene: review the large uncommitted diff, rerun requested verification, then stage/commit/push when authorized.

Before doing anything, check:

```bash
br show lolc-ofbg.9 --json
br ready --json
git status --short
git diff --stat
```

Re-orient on:

- `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-role-rank-vod-mvp.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/featuremaxxer/active/implementation-strategy.md`
- `br ready --json`

## Keep The Shape

This feature is about serious selected-window VOD-review-style coaching for every role and rank band. Do not collapse it into copy changes or enum support.

Every completed bead should preserve:

- one reviewed moment
- one positive behavior
- one next-game habit
- claim-level evidence and limits
- role-specific coaching
- rank-calibrated coaching depth
- replay-world versus player-POV boundaries
- post-game-only compliance

## Push Loop

1. Check inbox/Beads state.
2. If no role/rank audit-fix bead is ready, do not invent more role/rank work.
3. If a follow-up bead is ready, reserve exact files before editing.
4. Implement the whole bead; no partial completion or TODO handoff.
5. Verify with scoped tests and `ubs <changed-files>`.
6. Close bead and run `br sync --flush-only`.
7. Report concise summary, verification, and next ready bead.

## Watch For Drift

Stop and fix if you see:

- old ADC-only assumptions
- high-rank and low-rank coaching with identical depth
- VOD-only claims from timeline-only evidence
- player-POV claims from replay-world VOD
- broad dashboard/report sprawl
- live-match advice language
- native/local capture scaffolding
