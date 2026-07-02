# Role/Rank VOD-Depth Reviewed Moment MVP

Source hierarchy:

- Primary product source: `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`
- This feature source: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-role-rank-vod-mvp.md`
- Existing verification source: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md`
- Existing ordering source: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md`

This feature spec narrows the current product decision into an implementation target for featuremaxxer. If this document conflicts with old ADC-first language in generated docs, this document and the updated `PLAN.md` win for this feature domain.

## Mission

Build the MVP coaching depth track that makes the product a serious selected-window VOD-review-style coach for every ranked role and rank band.

The goal is not cosmetic all-role support. The product must eventually feel like an in-depth League coach reviewed the decisive moment for a top, jungle, mid, ADC, or support player and translated it into one useful next-game habit. The same system must avoid flattening all ranks into the same advice: higher ranks need more precise, evidence-backed reasoning, while lower ranks need the highest-leverage fundamental without overload.

## Non-Negotiables

- The product remains post-game only. No live calls, no active-match model calls, no active-session retrieval, no objective pings, no enemy tracking, and no tactical alerts.
- The first product surface remains one reviewed moment, one Coach Card, one positive behavior, and one next-game habit.
- All five roles are first-class: top, jungle, mid, ADC, and support.
- All ranked skill bands are supported through calibration, not separate products.
- VOD depth must be evidence-compatible. Wave state, spacing, cooldown trading, target selection, fight entry, mechanical execution, camera awareness, and screen attention require the correct visual source before becoming major claims.
- Replay-world VOD can confirm visible game-world state and actions, but it cannot prove original camera, cursor, comms, intent, or screen attention.
- Full-game VOD notebooks are not the first experience. This feature builds deep selected-window analysis that can later compose into full-game review.
- Advice must be role/rank-specific enough to avoid obvious mismatch, but it must still produce one clear habit instead of a sprawling lesson.

## Codebase Optimization Findings

The current implementation has useful draft pieces, but this feature is not complete until role/rank depth becomes a structured evidence-spine contract.

- `services/api/src/app/riot.py` already filters ranked subjects across top, jungle, mid, ADC, and support, but rank/tier context is not yet carried through derived candidates, source receipts, evidence items, review windows, candidate claims, or reports.
- `services/api/src/app/role_expansion.py` contains draft role/rank taxonomies, rank bands, readiness checks, and validation helpers, but it is mostly module-local and must be integrated into the L1/L2/L3/L4 spine.
- `packages/coaching-schema/src/index.ts` already has source labels, evidence scopes, VOD compatibility rules, player-POV requirements, and a `role_rank_fit` gate stage, but claims, findings, review windows, reviewed moments, and report envelopes do not yet expose structured role/rank context.
- `services/api/src/app/review_window_selection.py` has the correct selected-window guardrail: one selected review window, no full-game render, no native capture. Role/rank context must extend this contract without weakening those limits.
- `services/api/src/app/memory_policy.py` still centers some pattern language around ADC beta keys. Habit memory must become role/rank-aware without creating five separate memory systems.
- Web sample state and E2E fixtures still lean on ADC/bot-lane examples. The first screen must demonstrate the all-role/rank contract while preserving the one-card wedge.

The implementation should therefore start with shared contracts and propagation, then deepen per-role coaching. Do not solve this by adding isolated role copy, prompt text only, or a second coaching truth store.

## Structured Role/Rank Contract

Role and rank calibration must be explicit data on the coaching object graph, not inferred from prose. The minimum shared contract should include:

- `role`: one of top, jungle, mid, ADC, or support, normalized from Riot participant position where available.
- `rank_band`: one of low, mid, high, or elite bands matching the product calibration table.
- `rank_context_source`: verified Riot ranked tier, user-declared/unverified, unknown, or test fixture.
- `coaching_depth`: a compact depth profile derived from `rank_band` and used by candidate selection, prompting, validation, final prose, and habit memory.
- `role_taxonomy_key` and `habit_pattern_key`: stable keys that connect selected-window classification, evidence needs, Coach Card prose, and later memory matching.

If verified rank is unavailable, the system must not pretend otherwise. Unknown rank should use conservative mid-depth defaults only with a visible evidence/source limit. User-declared rank may calibrate UX in prototype flows, but durable memory and paid account history should prefer verified account/rank context.

## Rank Bands

The implementation should use explicit rank-band calibration. Exact names can be adjusted in code, but the behavior must cover:

| Band | Coaching Shape |
|---|---|
| Iron/Bronze/Silver | One fundamental mistake or repeatable strength, plain language, one observable habit, minimal theory. |
| Gold/Platinum/Emerald | Timing, reset, objective, wave, vision, fight-entry, and role responsibility patterns with moderate specificity. |
| Diamond/Master | Higher precision around tempo, matchup windows, information use, objective sequencing, and execution tradeoffs. |
| Grandmaster/Challenger | Intricate, evidence-backed decision-tree review; small mistakes can matter, but claims must carry stronger support and limits. |

Rank calibration must be part of candidate selection, model context, quality gates, final prose, habit generation, and memory matching. It is not only UI copy.

## Role Coaching Domains

Each role needs enough taxonomy depth for selected-window VOD review, not just one or two canned cases. The MVP floor is at least four durable taxonomy families per role, each with evidence requirements, rank calibration notes, positive-behavior patterns, and next-game habit templates.

### Top

Top analysis must understand:

- wave state, crash/freeze/bounce, and reset timing
- matchup trading windows and cooldown leverage
- side-lane pressure versus objective timing
- Teleport and cross-map responsibility
- flank versus frontline versus peel decisions
- when a death is a useful pressure trade versus a throw

VOD is required before making major claims about wave state, exact spacing, teamfight entry angle, or mechanical execution.

Minimum taxonomy families:

- wave crash, freeze, bounce, reset, and tempo loss
- matchup trade/cooldown window and lane-state punishment
- side-lane pressure versus objective timing
- Teleport, flank, frontline, or peel responsibility in the selected fight window

### Jungle

Jungle analysis must understand:

- first clear, camp sequencing, tempo, and recall timing
- lane states before ganks, covers, dives, counterganks, and invades
- objective setup versus farming tempo
- tracking limits and hidden-information boundaries
- cross-map trade decisions
- whether the jungler created, covered, or ignored the decisive window

The system must never claim hidden enemy pathing as known unless it was visible or otherwise evidenced. Timeline-only jungle claims must be careful and cite limits.

Minimum taxonomy families:

- clear, camp sequencing, tempo, and recall timing
- lane-state-aware gank, cover, dive, countergank, or invade choice
- objective setup, cross-map trade, and farming tempo tradeoff
- vision/information boundary, tracking limit, and hidden-information-safe inference

### Mid

Mid analysis must understand:

- wave priority, crash timing, and roam windows
- skirmish setup around river, objectives, and jungle entrances
- matchup cooldown and trading windows
- recall tempo and side-lane transition
- vision and information responsibility
- when holding mid matters more than roaming

VOD is required for precise spacing, target selection, cooldown trading, and fight execution claims.

Minimum taxonomy families:

- wave priority, crash timing, and roam or hold-mid choice
- river, objective, and jungle-entrance skirmish setup
- matchup cooldown/trade window and punishment timing
- recall tempo, side-lane transition, and information responsibility

### ADC

ADC analysis must understand:

- farm retention and CS drop windows
- reset and item-spike timing
- lane trading and support sync
- teamfight spacing, damage windows, threat mapping, and target access
- front-to-back versus angle-based fights
- positive discipline, patience, and survival value

Replay-world VOD can confirm game-world positioning and fight flow, but uploaded player-POV is required for camera/screen attention claims.

Minimum taxonomy families:

- farm retention, CS drop, reset, and item-spike timing
- lane trade, support sync, and threat respect
- teamfight spacing, damage window, target access, and threat mapping
- front-to-back discipline, angle-based fight choice, survival value, and positive patience

### Support

Support analysis must understand:

- lane pressure and trading responsibility
- roam timing and roam cost
- recall synchronization
- vision setup, denial, and objective preparation
- engage, disengage, peel, and enchanter spacing
- when shadowing, hovering, or grouping is correct

VOD is required for major claims about exact positioning, engage angle, target selection, and spacing. Timeline-only support reviews should emphasize observable outcomes and limited-data caveats.

Minimum taxonomy families:

- lane pressure, trading responsibility, and recall synchronization
- roam timing, hover/shadow choice, and roam cost
- vision setup, denial, objective preparation, and ward timing
- engage, disengage, peel, enchanter spacing, and target-selection responsibility

## Evidence Rules

Each major coaching claim must include:

- role
- rank band
- source label
- confidence
- evidence refs
- known facts
- inferred interpretation
- unknown or missing evidence
- whether VOD or player-POV is required for higher confidence

The `role_rank_fit` gate must compare structured claim metadata against the subject role/rank context. Text checks can remain as an additional safety net, but brittle phrase-only validation is not sufficient for this feature.

The quality gate must block or downgrade:

- role mismatch, such as jungle pathing advice as the ADC's primary habit
- rank mismatch, such as Challenger-level detail overwhelming a Bronze player or shallow generic advice for a Master player
- timeline-only claims about visual-only facts
- replay-world VOD used as player-POV evidence
- hidden-information claims
- advice that is correct in general but not tied to the reviewed moment

## VOD-Depth Boundaries

This feature deepens the selected window; it does not expand the surface into full-game notebooks.

- Review-window selection may rank role-specific moments differently, but it must still emit one selected window for the first Coach Card.
- Replay-rendered VOD can upgrade timeline-supported claims only inside selected windows.
- Replay-world VOD can support game-world facts, action timing, champion positions, visible cooldown usage, fight flow, wave state, objective setup, and visible target selection.
- Uploaded player-POV is required before claiming camera position, cursor attention, screen awareness, missed information on the player's screen, or original UI state.
- Missing VOD should not block useful timeline-supported review, but it must lower confidence and narrow claim language for visual-only domains.

## Product Behavior

The user experience remains:

1. Import or select one ranked game.
2. System selects one high-impact reviewed window.
3. User receives one Coach Card.
4. The card explains the moment, why it mattered, a better alternative, one positive behavior, and one habit.
5. The report shows source limits plainly.
6. VOD/replay upload deepens the same selected window rather than launching a generic full-game review.

The review may include supporting role/rank detail, but the first screen must not become a giant report. The product can have deeper expandable evidence and reasoning sections as long as the primary habit stays dominant.

## Implementation Surface Expectations

Featuremaxxer should study at least:

- `PLAN.md`
- `docs/specs/lol-coach-product-architecture.md`
- `docs/specs/lol-coach-product-tdd.md`
- `docs/specs/lol-coach-product-strategy.md`
- `docs/specs/lol-coach-product-bootstrap.md`
- `packages/coaching-schema/src/index.ts`
- `packages/coaching-schema/tests/evidence-spine.test.ts`
- `services/api/src/app/riot.py`
- `services/api/src/app/role_expansion.py`
- `services/api/src/app/memory_policy.py`
- `services/api/src/app/review_window_selection.py`
- `services/api/tests/unit/test_l1_derived_metrics_windows.py`
- `services/api/tests/integration/test_l1_derived_metrics_windows.py`
- `services/api/tests/unit/test_l2_block_generic_unsupported_claims.py`
- `services/api/tests/integration/test_l2_layer_vertical_gate.py`
- `services/api/tests/unit/test_l4_habit_attempts_memory.py`
- `services/api/tests/unit/test_l4_habit_memory_migration.py`
- `services/api/tests/unit/test_l7_role_expansion.py`
- `apps/web/app/current-habit/page.tsx`
- `apps/web/app/current-habit/current-habit-data.ts`
- `apps/web/app/page.tsx`
- `apps/web/tests/e2e/layer0_shell.spec.ts`
- `apps/web/tests/e2e/layer2_coach_card.spec.ts`

The implementation should avoid creating a parallel coaching truth store. Role/rank taxonomies, VOD observations, habit patterns, and quality gates must flow through the existing evidence/finding/claim/report spine.

## Implementation Guardrails

- Prefer one shared role/rank contract with per-role taxonomy data over five separate engines.
- Keep rank depth deterministic before model calls, so prompts, validation, UI, and tests agree on the same depth band.
- Do not make role/rank depth dependent on current patch meta data unless the data source is versioned and explicitly labeled.
- Preserve the selected-window product shape; deeper analysis belongs in expandable evidence/reasoning areas.
- Generalize ADC beta pattern naming when it becomes misleading, rather than layering new aliases over stale names.
- Update test fixture names and copy where old ADC-first labels now hide all-role behavior.
- Keep replay rendering post-game and server-side. No native capture, active-match polling, or live coaching code is part of this feature.

## Acceptance Criteria

- Ranked role eligibility accepts top, jungle, mid, ADC, and support and rejects unknown/non-ranked subjects.
- Candidate review-window selection carries role and rank context into selection reasons and downstream source receipts.
- Role/rank quality gates block wrong-role, wrong-rank, unsupported VOD, hidden-information, and over/under-depth advice.
- Each role has selected-window taxonomy, evidence requirements, and habit templates deep enough to support serious VOD-style review.
- Rank-band calibration affects generated coaching, not only display text.
- VOD-backed review distinguishes replay-world and player-POV evidence.
- Timeline-only reviews remain honest and useful when VOD is missing.
- Coach Cards still publish one primary reviewed moment, one positive behavior, and one next-game habit.
- Tests cover all five roles and at least low, mid, and high rank bands.
- No native/local capture, live coaching, full-game VOD notebooks, broad dashboards, or standalone full-history chat is introduced by this feature.

## Featuremaxxer Output Goal

The featuremaxxer run should produce:

- an optimization prompt that stress-tests this spec against the real codebase
- a temporary implementation/testing strategy
- bead creation and bead optimization prompts
- execution kickoff and push prompts for implementing the role/rank VOD-depth MVP cleanly
