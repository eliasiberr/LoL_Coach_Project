# AI League of Legends Coach - Execution Kickoff: Role/Rank VOD-Depth Reviewed Moment MVP

## Run State - Completed

This execution kickoff was already used for the role/rank VOD-depth implementation. The featuremaxxer execution lane is complete:

- `lolc-ofbg.1` through `lolc-ofbg.9` are closed.
- Parent feature bead `lolc-ofbg` is closed.
- Final audit bead `lolc-ofbg.9` records the coverage matrix and verification results.
- The implementation is still in the worktree until staged/committed/pushed.

Fresh agents must not start another implementation pass from this prompt unless the maintainer explicitly reopens the feature. The correct continuation posture is:

1. Inspect `git status`, `git diff --stat`, and `br show lolc-ofbg.9 --json`.
2. Review the uncommitted diff for accidental scope mixing.
3. Run any requested final verification.
4. Stage/commit/push only when instructed by the maintainer.

## Completed Dependency Chain

```text
lolc-ofbg.1  shared schema/contracts
  -> lolc-ofbg.2  API L1/L2 propagation
  -> lolc-ofbg.4  role/rank taxonomy policy

lolc-ofbg.2 + lolc-ofbg.4
  -> lolc-ofbg.3  structured quality gates
  -> lolc-ofbg.5  selected-window VOD compatibility
  -> lolc-ofbg.6  habit memory role/rank matching

lolc-ofbg.3 + lolc-ofbg.2
  -> lolc-ofbg.8  worker prompt contracts

lolc-ofbg.5 + lolc-ofbg.6
  -> lolc-ofbg.7  web Coach Card/current habit

lolc-ofbg.1 through lolc-ofbg.8
  -> lolc-ofbg.9  final coherence audit
```

The final audit reported passing `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build`, focused API and worker checks, web E2E, and `ubs` over changed files. Do not rely on this summary if the worktree changes again; rerun the relevant checks.

## Mission

Implement the role/rank VOD-depth reviewed-moment MVP from the optimized Beads. Claim task beads, not epics. Complete each bead fully before moving on.

## Read First

- `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md`
- `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-role-rank-vod-mvp.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/featuremaxxer/active/implementation-strategy.md`
- `br ready --json`

## Core Contracts

- All work happens on `main`.
- No file deletion without explicit user permission.
- No native/local capture.
- No live coaching.
- No full-game VOD notebook.
- All roles are first-class: top, jungle, mid, ADC, support.
- Rank-band calibration is implementation behavior, not only copy.
- Evidence spine remains the truth path.

## Work Loop

1. Pick the highest-priority ready task bead for this feature.
2. Read the bead fully.
3. Reserve files through Agent Mail if available.
4. Implement TDD-first.
5. Run scoped checks.
6. Run `ubs <changed-files>`.
7. Close the bead only when implementation and verification are complete.
8. Run `br sync --flush-only`.

If this prompt is deliberately reused for a reopened or follow-up bead, restore full coordination discipline before editing:

- register with Agent Mail
- reserve exact file paths with the bead ID as the reason
- announce start/completion in the bead thread
- avoid touching unrelated dirty files
- never delete files without explicit written permission

## Expected Verification

Use scoped commands from each bead. Typical gates:

```bash
uv run --directory services/api pytest tests/unit/test_l1_derived_metrics_windows.py -q
uv run --directory services/api pytest tests/integration/test_l1_derived_metrics_windows.py -q
uv run --directory services/api pytest tests/unit/test_l7_role_expansion.py -q
pnpm --filter web test:e2e -- --grep "role|habit|Coach Card"
ubs <changed-files>
```

Escalate to broader checks when schemas, shared packages, or public UI surfaces change.

## File Surface Map

Start from the implementation strategy. Expected surfaces include:

- `packages/coaching-schema/src/index.ts`
- `packages/coaching-schema/tests/evidence-spine.test.ts`
- `services/api/src/app/riot.py`
- `services/api/src/app/role_expansion.py`
- `services/api/src/app/review_window_selection.py`
- `services/api/tests/unit/test_l1_derived_metrics_windows.py`
- `services/api/tests/integration/test_l1_derived_metrics_windows.py`
- `services/api/tests/unit/test_l7_role_expansion.py`
- `apps/web/app/current-habit/current-habit-data.ts`
- `apps/web/app/current-habit/page.tsx`
- `apps/web/app/page.tsx`
- `apps/web/tests/e2e/layer0_shell.spec.ts`
