# AI League of Legends Coach - Beads Creation: Role/Rank VOD-Depth Reviewed Moment MVP

## Run State - Completed

This bead-creation prompt has already been run. The resulting role/rank VOD-depth Beads were created, optimized, executed, audited, and closed:

```text
lolc-ofbg.1  shared role/rank/depth coaching contracts
lolc-ofbg.2  Riot L1/L2 role/rank/depth propagation
lolc-ofbg.3  structured role/rank quality gates
lolc-ofbg.4  role/rank taxonomy and depth policy
lolc-ofbg.5  selected-window VOD compatibility
lolc-ofbg.6  role/rank habit memory matching
lolc-ofbg.7  Coach Card and Current Habit UI
lolc-ofbg.8  worker prompt contract, if payloads changed
lolc-ofbg.9  final coherence audit and coverage matrix
```

Do not create a second bead graph for this same feature unless the maintainer explicitly starts a new featuremaxxer run. To audit the completed graph, inspect `br show lolc-ofbg.9 --json` and the uncommitted implementation diff.

## Your Mission

Convert the optimized role/rank VOD-depth reviewed-moment MVP feature doc and implementation strategy into executable Beads. Each bead must be self-contained and implementation-ready.

Feature doc:

```text
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-role-rank-vod-mvp.md
```

Implementation strategy, required first:

```text
/Users/elias/Desktop/LoL_Coach_Project/docs/featuremaxxer/active/implementation-strategy.md
```

If `implementation-strategy.md` does not exist, stop and run `docs/featuremaxxer/active/feature-optimization.md` first.

## Mandatory Pre-Bead Research

Read the optimized feature doc and implementation strategy fully. Then inspect:

- `br list --status=open --json`
- `br ready --json`
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/riot.py`
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/role_expansion.py`
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/review_window_selection.py`
- `/Users/elias/Desktop/LoL_Coach_Project/packages/coaching-schema/src/index.ts`
- `/Users/elias/Desktop/LoL_Coach_Project/packages/coaching-schema/tests/evidence-spine.test.ts`
- existing L1, L2, L3, L4, and L7 tests named in the implementation strategy

## Bead Creation Goals

Create a dependency-correct bead graph for the complete feature. Every bead must include:

- background
- current state
- target behavior
- exact files/types/functions
- tests to update or add
- acceptance criteria
- verification commands
- dependencies

Do not create beads that say "see the feature doc." Embed enough role/rank/VOD context inside each bead for an implementation agent to execute it.

## Required Coverage

The bead graph must cover:

- ranked role eligibility for top, jungle, mid, ADC, support
- rank-band model/context representation
- role/rank source receipt fields
- role taxonomy and habit templates for all five roles
- VOD-required claim maps per role
- replay-world versus player-POV compatibility
- role/rank quality gates
- role/rank Coach Card and habit rendering
- memory matching by role/champion/rank band
- tests for all five roles
- low/mid/high rank-band fixtures
- no live coaching, no native/local capture, no full-game VOD notebooks

## Suggested Bead Topology

Use the implementation strategy to refine this, but expect a shape like:

1. Epic: role/rank foundation contracts.
2. Task: normalize role and rank-band context through L1/L2 source receipts.
3. Task: migrate ADC-only filters/tests to all ranked roles.
4. Epic: role taxonomy and habit templates.
5. Tasks by role: top, jungle, mid, ADC, support taxonomy/evidence/habits.
6. Epic: VOD compatibility and role/rank quality gates.
7. Task: replay-world/player-POV compatibility maps.
8. Task: role/rank publication gate and retry behavior.
9. Epic: web/report/current-habit UX.
10. Epic: full verification and coherence audit.

## Tooling

Use `br` for Beads. Prefer IDs with a `lolc-role-rank-*` or similar prefix if supported by the local Beads workflow. Run `br sync --flush-only` after creating/updating beads. Do not run git commands automatically unless the user asks.

## Follow-Up Pass

After creating beads, perform a coverage matrix:

```text
Spec requirement -> bead ID(s)
Integration surface -> bead ID(s)
Test requirement -> bead ID(s)
Role -> bead ID(s)
Rank-band behavior -> bead ID(s)
VOD evidence rule -> bead ID(s)
```

If any spec item has no bead, create or update beads before closing the pass.
