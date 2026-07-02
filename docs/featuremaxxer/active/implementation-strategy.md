# Role/Rank VOD-Depth Reviewed Moment MVP - Implementation Strategy

Generated from step 1 of featuremaxxer for:

- Feature source: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-role-rank-vod-mvp.md`
- Primary source: `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`
- Codebase: `/Users/elias/Desktop/LoL_Coach_Project`

This document was a temporary implementation/testing strategy for bead creation. It is not a second source of product truth. If it conflicts with `PLAN.md` or the feature spec, the product sources win.

## 0. Post-Execution Outcome

This strategy has already been executed through the featuremaxxer Beads lane.

Closed Beads:

- `lolc-ofbg.1`: shared role/rank/depth coaching contracts
- `lolc-ofbg.2`: Riot L1/L2 role/rank/depth propagation
- `lolc-ofbg.3`: structured role/rank quality gates
- `lolc-ofbg.4`: role/rank taxonomy and depth policy
- `lolc-ofbg.5`: selected-window VOD compatibility
- `lolc-ofbg.6`: role/rank habit memory matching
- `lolc-ofbg.7`: Coach Card and Current Habit UI
- `lolc-ofbg.8`: worker prompt contract, conditional on payload shape
- `lolc-ofbg.9`: final coherence audit and coverage matrix
- `lolc-ofbg`: parent feature

The final audit closure on `lolc-ofbg.9` reports passing TypeScript, Python API, worker, web E2E, and `ubs` verification. Because the implementation remains in the worktree until committed, future agents should inspect current diffs and rerun any required checks before landing the work.

Use the sections below as historical rationale for why the bead graph had its shape. Do not treat them as open work unless the maintainer creates a new follow-up bead.

## 1. Integration Surface Map

| Surface | Current State | Required Change |
|---|---|---|
| `docs/specs/lol-coach-role-rank-vod-mvp.md` | Feature source now defines all-role/rank depth, VOD-source boundaries, structured role/rank contract, and taxonomy floors. | Treat as the feature SOT for bead creation. Keep future code changes aligned to its structured role/rank contract. |
| `PLAN.md` | Most ADC-first language has been updated, but generated docs may still contain older phrasing. | Preserve the cleaned L1/L7 language. Fix any newly found ADC-only or "jungle next" references that conflict with the feature SOT. |
| `packages/coaching-schema/src/index.ts` | Has `ClaimRole`, `EvidenceRefRole`, source labels, evidence scopes, `EvidenceCompatibilityResult`, and `role_rank_fit` gate definitions. `CoachingClaim`, `CoachingFinding`, `ReviewWindow`, `ReviewedMoment`, and `ReportEnvelope` do not yet carry complete structured role/rank/depth context. | Add shared `RoleKey`, `RankBandKey`, `RankContextSource`, `CoachingDepthProfile`, `RoleTaxonomyKey`, and `HabitPatternKey` style contracts. Thread role/rank/depth fields through claims, findings, review windows, reviewed moments, and reports. Extend validation so `role_rank_fit` checks structured metadata before publication. |
| `packages/coaching-schema/tests/evidence-spine.test.ts` | Tests evidence labels, major-claim evidence, VOD compatibility, report envelopes, and `role_rank_fit` gate presence. | Add schema tests proving all five roles are accepted, unknown/verified/unverified rank sources are represented, wrong role/rank metadata fails, and VOD/player-POV requirements still behave correctly. |
| `services/api/src/app/riot.py` | `filter_ranked_role_match_candidate`, `SUPPORTED_RANKED_ROLE_POSITIONS`, and `_ranked_subject_position` support all ranked positions. `DerivedMatchCandidate`, `EvidenceItemRow`, `ReviewWindowRow`, `TimelineCandidateClaim`, `ReviewedMomentRow`, and `PlayerMatchReportRow` do not yet consistently carry rank context. `_contains_role_or_rank_mismatch` is a brittle phrase check. ADC-specific helpers such as `generate_l2_adc_win_condition_note` remain. | Introduce/propagate structured role/rank context through `build_user_match_subject_row`, `normalize_match_detail_subject_rows`, `derive_l1_metrics_and_review_windows`, `select_candidate_review_windows`, `generate_timeline_candidate_claims`, `validate_timeline_candidate_claims`, `_timeline_review_window_for_claim`, `_timeline_reviewed_moment`, and `_timeline_player_match_report`. Replace phrase-only role/rank validation with structured comparison and keep text checks as a secondary safety layer. Generalize ADC win-condition note naming or scope it behind role-specific taxonomy dispatch. |
| `services/api/src/app/role_expansion.py` | Contains `RoleKey`, `RankBandKey`, `RANK_BAND_BY_TIER`, `COACHING_DEPTH_BY_RANK_BAND`, `RoleAnalysisContext`, taxonomies, habit patterns, readiness checks, and `validate_role_specific_claim`. Coverage is uneven and the module is not integrated deeply. | Promote this from isolated Layer 7 draft to shared role/rank depth policy. Either keep the file and rename concepts internally to role/rank depth, or create a clean in-place evolution that avoids compatibility shims. Expand to at least four taxonomy families per role, with evidence requirements, rank notes, positive behaviors, and habit templates. Add minimum-depth self-tests. |
| `services/api/src/app/review_window_selection.py` | `ReviewWindowCandidate` and `select_review_window_for_vod_processing` enforce one selected window, source scoping, no full-game rendering, and no native capture. | Add role/rank/depth metadata to `ReviewWindowCandidate` and the selected-window contract. Keep existing hard blocks for full-game and native/local capture. |
| `services/api/src/app/memory_policy.py` | L4 habit/memory policy works, but names and helpers such as `AdcBetaPatternKey`, `ADC_BETA_PATTERN_KEYS`, `initial_adc_beta_patterns`, and `normalize_adc_beta_pattern_key` are ADC-centered. `MemoryEligibleFindingOccurrence` already has role/champion-family hints. | Replace ADC beta pattern naming with role/rank pattern definitions. Add role and rank-band matching to promotion and current-focus selection. Preserve next-three-game attempt behavior and privacy/source deletion controls. |
| `services/api/src/app/main.py` | API payloads should currently serve the existing one-card shell and current habit flow. | If endpoint response contracts expose reports, source receipts, current habit, or sample state, add role/rank/depth fields so web and tests can assert them. Do not expose secrets or server-only Riot config. |
| `services/workers/tests/unit/test_openai_contract.py` and worker prompt/cassette fixtures if present | Prompt contract may assume ADC/bot-lane context or omit structured role/rank/depth inputs. | Update prompt input tests only if implementation changes model payload shape. Require role, rank band, depth profile, VOD source compatibility, and known/inferred/unknown limits in model context. |
| `apps/web/app/page.tsx` | First page already says all roles in some copy, but sample Coach Card still uses bot-lane support reset habit. | Add role/rank/depth metadata to the sample report and UI data attributes. Keep the first viewport focused on one Coach Card and one habit. Use expandable detail for role/rank depth, not a dashboard. |
| `apps/web/app/current-habit/current-habit-data.ts` | Current sample habit still uses `patternKey: "adc_bad_reset_before_fight"` and support-reset text. | Generalize sample habit state to role/rank pattern keys, with explicit role/rank/depth fields and all-role-safe copy. |
| `apps/web/app/current-habit/page.tsx` | Displays habit metadata and next-three-game attempts. | Add accessible/data-level role/rank/depth fields where helpful, preserving the compact habit shell. |
| `apps/web/tests/e2e/layer0_shell.spec.ts` | Already checks "Ranked role candidate" shell language. | Add or update assertions for role/rank metadata once UI data attributes exist. |
| `apps/web/tests/e2e/layer2_coach_card.spec.ts` | Validates one Coach Card, habit, positive behavior, limits, and current-habit navigation. Some expected text is ADC/bot-lane shaped. | Update expectations to all-role/rank sample data. Add one E2E that proves role/rank depth appears below the primary habit and does not displace the first-card wedge. |
| `apps/web/tests/e2e/layer25_current_habit.spec.ts` and `apps/web/tests/e2e/layer4_current_habit.spec.ts` | Validate Current Habit shell, attempts, and cross-role aggregation hooks. | Add assertions for generalized role/rank pattern keys and next-three-game attempt continuity. |
| `services/api/tests/unit/test_l1_derived_metrics_windows.py` | Covers derived metrics, review windows, and role filter behavior. | Expand fixtures to top, jungle, mid, ADC, support. Assert structured role/rank context reaches derived candidates/review windows. |
| `services/api/tests/integration/test_l1_derived_metrics_windows.py` | Integration coverage has started moving from non-ADC toward role candidates. | Rename stale ADC-specific fixture labels where they now mean all-role. Add at least low/mid/high rank-band propagation tests. |
| `services/api/tests/unit/test_l2_block_generic_unsupported_claims.py` | Checks claim-quality blocks including role/rank mismatch. | Update to assert structured role/rank mismatch failures, not phrase-only checks. |
| `services/api/tests/integration/test_l2_layer_vertical_gate.py` | Already expects `candidate_claim_role_rank_mismatch` and retry actions. | Update fixtures so mismatch is produced by structured claim metadata and regeneration carries role/rank context. |
| `services/api/tests/unit/test_l4_habit_attempts_memory.py` and `services/api/tests/unit/test_l4_habit_memory_migration.py` | Tests ADC beta pattern constants and L4 memory controls. | Rename/generalize expected pattern keys. Add role/rank-aware matching and ensure deletion/export/privacy behavior still passes. |
| `services/api/tests/unit/test_l7_role_expansion.py` | Tests readiness, role taxonomy, rank bands, high-rank depth, evidence rules, and validation. | Update naming from "role expansion" to role/rank depth where appropriate. Add minimum-four-taxonomy-family coverage per role and unknown-rank behavior. |

## 2. Sequencing Analysis

1. Contract foundation first.
   - Update shared TypeScript schema types and tests in `packages/coaching-schema`.
   - Define canonical role keys, rank bands, rank context sources, depth profiles, taxonomy keys, and habit pattern keys.
   - Add validation that `role_rank_fit` compares structured metadata.
   - This is the least negotiable first bead because every downstream surface should consume the same contract.

2. API propagation second.
   - Extend `services/api/src/app/riot.py` rows and helper functions so normalized subject rows, derived metrics, evidence items, review windows, timeline candidate claims, findings, reviewed moments, and reports carry role/rank/depth context.
   - Keep ranked-role eligibility in `filter_ranked_role_match_candidate`, but make rank handling explicit instead of hidden or prose-only.
   - Replace `_contains_role_or_rank_mismatch` as the main gate with structured validation inside `validate_timeline_candidate_claims`.

3. Role taxonomy and habit depth third.
   - Harden `services/api/src/app/role_expansion.py` into the role/rank depth policy layer.
   - Expand every role to the taxonomy floor from the feature spec.
   - Ensure rank depth changes prompt/context/detail level, not only display copy.
   - Keep role-specific modules data-driven where possible so top/jungle/mid/ADC/support do not become five unrelated engines.

4. VOD compatibility and selected-window integration fourth.
   - Thread role/rank/depth into `services/api/src/app/review_window_selection.py`.
   - Confirm replay-world VOD versus player-POV distinctions still pass through `validate_vod_claim_evidence_compatibility`.
   - Do not widen this into full-game VOD review or native capture.

5. Memory and web fifth.
   - Generalize L4 memory pattern definitions in `services/api/src/app/memory_policy.py`.
   - Update web sample report/current habit state and E2E expectations.
   - The first screen remains one Coach Card plus one habit; deeper role/rank reasoning belongs below the core outcome.

6. Coherence and verification sixth.
   - Run focused Python and TypeScript test suites touched by the beads.
   - Run web E2E for the one-card/current-habit path.
   - Run `ubs` on changed files before commit.

P3B replay render canary work can stay parallel as long as this feature only consumes selected-window/VOD source contracts. Do not make role/rank depth depend on render-worker completion except for claims that explicitly require VOD confirmation.

## 3. Dependency Spine

The core dependency chain is:

```text
shared role/rank schema
  -> API role/rank normalization and candidate propagation
  -> structured role_rank_fit validation
  -> role taxonomy and habit pattern depth
  -> selected-window VOD compatibility
  -> memory matching and current habit continuity
  -> web one-card UI and E2E verification
```

Parallelizable after the shared schema bead:

- API propagation in `riot.py`
- Role taxonomy expansion in `role_expansion.py`
- Memory pattern naming and role/rank matching in `memory_policy.py`
- Web sample/data attribute updates, once field names are stable

Non-parallel or gated:

- `validate_timeline_candidate_claims` should wait for schema metadata names.
- E2E expectation updates should wait for web data-state naming.
- Worker prompt/cassette changes should wait until API model payload shape is final.
- Beads that touch `packages/coaching-schema/src/index.ts` should land before app/web or Python code imports new role/rank names.

## 4. Testing Strategy

Schema tests:

- Update `packages/coaching-schema/tests/evidence-spine.test.ts`.
- Add acceptance for all roles: top, jungle, mid, ADC, support.
- Add rank-band/source cases: verified low, verified mid, verified high, verified elite, user-declared/unverified, unknown.
- Add structured `role_rank_fit` failures for wrong role, wrong rank band, missing depth profile, and mismatched habit pattern role.
- Preserve existing VOD compatibility tests for replay-world versus player-POV evidence.

API unit tests:

- Update `services/api/tests/unit/test_l1_derived_metrics_windows.py` to assert role/rank context on `DerivedMatchCandidate`, `EvidenceItemRow`, and `ReviewWindowRow`.
- Update `services/api/tests/unit/test_l2_block_generic_unsupported_claims.py` so role/rank mismatch uses structured fields, not only forbidden phrases.
- Update `services/api/tests/unit/test_l7_role_expansion.py` for taxonomy floor, all-role habit patterns, rank-depth profiles, unknown-rank fallback, evidence-source requirements, and high-rank precision requirements.
- Update `services/api/tests/unit/test_l4_habit_attempts_memory.py` and `services/api/tests/unit/test_l4_habit_memory_migration.py` for generalized role/rank pattern keys, role/rank matching, and privacy/deletion invariants.

API integration tests:

- Update `services/api/tests/integration/test_l1_derived_metrics_windows.py` with fixtures covering all five Riot positions: `TOP`, `JUNGLE`, `MIDDLE`, `BOTTOM`, `UTILITY`.
- Update `services/api/tests/integration/test_l2_layer_vertical_gate.py` so role/rank mismatch triggers `candidate_claim_role_rank_mismatch` and `regenerate_affected_module_with_role_rank_context` from structured metadata.
- Add low/mid/high rank-band coverage. Elite coverage can be unit-level if integration fixture cost is too high, but at least one high-rank integration path should exist before feature completion.

Web E2E tests:

- Update `apps/web/tests/e2e/layer0_shell.spec.ts` for ranked-role candidate and role/rank data state.
- Update `apps/web/tests/e2e/layer2_coach_card.spec.ts` so the one-card path validates role/rank-calibrated sample data while keeping the habit above secondary shelves.
- Update `apps/web/tests/e2e/layer25_current_habit.spec.ts` and `apps/web/tests/e2e/layer4_current_habit.spec.ts` for role/rank pattern keys and next-three-game continuity.
- Add an E2E assertion that role/rank detail appears below the primary habit, not as a first-screen dashboard.

Verification commands after implementation beads:

```bash
pnpm lint
pnpm typecheck
pnpm test
pnpm build
pytest services/api/tests/unit/test_l1_derived_metrics_windows.py
pytest services/api/tests/unit/test_l2_block_generic_unsupported_claims.py
pytest services/api/tests/unit/test_l7_role_expansion.py
pytest services/api/tests/unit/test_l4_habit_attempts_memory.py
pytest services/api/tests/unit/test_l4_habit_memory_migration.py
pytest services/api/tests/integration/test_l1_derived_metrics_windows.py
pytest services/api/tests/integration/test_l2_layer_vertical_gate.py
ubs <changed-files>
```

Use package-scoped commands if the repo scripts require it. Do not run bare `bv`; use only robot flags if triage is needed.

## 5. Risk Assessment

Scope explosion risk:

- The user wants in-depth VOD-review-style game analysis, but the MVP still needs one reviewed moment and one habit.
- Mitigation: implement depth as structured taxonomy, evidence, gates, and expandable reasoning behind the card. Do not build full-game notebooks, broad dashboards, or generic chat in this feature.

Contract fragmentation risk:

- Current role/rank logic exists in Python draft code, TypeScript schema gates, web sample state, and tests with different levels of completeness.
- Mitigation: start with shared schema names and then propagate. Avoid creating a separate role/rank truth store or prompt-only taxonomy.

Rank-source uncertainty risk:

- Riot match/timeline data alone may not always provide reliable current rank context.
- Mitigation: require `rank_context_source`. Unknown rank uses conservative defaults and visible limits. User-declared rank is labeled unverified and should not power durable paid history by itself.

Evidence overclaim risk:

- Role-specific analysis can tempt unsupported wave, spacing, pathing, camera, and mechanics claims.
- Mitigation: preserve VOD/player-POV source compatibility and require known/inferred/unknown limits for major claims.

Stale ADC naming risk:

- Existing functions and tests still include `AdcBetaPatternKey`, ADC win-condition helpers, and bot-lane sample copy.
- Mitigation: rename or replace misleading names directly. The project does not need compatibility shims during early development.

Prompt/cassette drift risk:

- If model input payloads add role/rank/depth fields, worker contract tests and cassettes may fail.
- Mitigation: update prompt contract tests in the same bead as payload shape changes. Keep deterministic validators ahead of model prose.

Beads/workstream conflict risk:

- There may already be active Beads around P3B render readiness or earlier layers.
- Mitigation: bead creation should produce dependency-aware work that starts with shared contracts and does not hijack active render work unless explicitly selected by `br ready` or user direction.

Compliance risk:

- More role/rank intelligence must not become live coaching, hidden-information tracking, or active-match advice.
- Mitigation: every implementation bead should preserve post-game-only gates and the selected-window replay/VOD boundary.
