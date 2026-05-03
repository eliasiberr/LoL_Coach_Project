# AI LoL Coach Bead Plan Audit

Date: 2026-05-03

Skill used: `/bead-plan-audit`

## Verdict

PASS after fixes. The Beads plan now has zero known spec-drift gaps against the three source-of-truth documents:

- `PLAN.md`
- `docs/specs/lol-coach-product-tdd.md`
- `docs/specs/lol-coach-product-strategy.md`

Mechanical coverage after fixes:

| Check | Result |
| --- | ---: |
| Beads | 178 |
| PLAN FR IDs | 2433 |
| PLAN FR IDs missing from beads | 0 |
| TDD test IDs | 2725 |
| TDD test IDs missing from beads | 0 |
| PLAN state-transition IDs | 42 |
| State-transition IDs missing from TDD | 0 |
| State-transition IDs missing from beads | 0 |
| Dependency cycles | 0 |

## Fix Ledger

| Finding | Disposition | Result |
| --- | --- | --- |
| Missing explicit L0-5 cross-layer isolation gate bead requested by the audit prompt. | CREATE | Created bead `lolc-wozg` with title `lolc-task-L0-cross-layer-isolation-test: Layer 0-5 cross-layer migration isolation CI gate`. |
| L8 entry criteria meta-bead had predecessors, which violated the required gate shape. | FIX | Removed predecessors from `lolc-task-L8-000-entry-criteria-check`; `lolc-epic-L8` now depends on the meta-bead gate. |
| L0-5 phase gates did not all depend on the isolation gate. | FIX | Added `lolc-wozg` as dependency of L0, L1, L2, L2.5, L3A, L3B, L3.5, L4, and L5 epics. |

Note: `br create` generated the immutable issue ID `lolc-wozg`; the canonical requested identifier is preserved at the start of the title and in the description. `br dep add` could not address several existing long custom IDs in this database, so dependency fixes were applied directly to `.beads/beads.db` and then exported with `br sync --flush-only --force`.

## Source Alignment

### PLAN FR Coverage

All concrete PLAN functional requirement IDs ending in a three-digit suffix are owned by at least one bead. No silent scope cuts were detected after the L0-5 isolation gate fix.

### TDD Assignment

All concrete TDD IDs ending in a three-digit suffix are referenced by at least one bead. No unassigned test IDs remain.

### Strategy Ordering

The bead graph remains acyclic. Strategy cross-layer ordering is preserved, with the additional migration-isolation gate now blocking every L0-5 epic.

## Feature-Specific Audit

### A. 13-Stage Validator Chain

Status: PASS.

The Layer 2 validator-chain beads own the deterministic-before-LLM-before-publication chain, and downstream beads extend the same chain rather than bypassing it. The order test is assigned through `T-L2-CC-047`, and blocking behavior is covered by the validator-chain TDD set.

| Stage | Coverage Verdict |
| --- | --- |
| source_eligibility | Covered by L2 validator chain and cross-cutting post-game/deletion/user/consent gates. |
| evidence_normalization | Covered by L0 evidence schema plus L2 validator chain. |
| candidate_claim_generation | Covered by L2 timeline candidate generation; extended by L3B VOD candidate work. |
| model_structured_output | Covered by schema/Pydantic structured-output gate beads. |
| claim/evidence_compatibility | Covered by L2 compatibility matrix and L3B replay-world-vs-POV extension. |
| timestamp_alignment | Covered by L3A/L3B VOD alignment gates and selected-window tests. |
| role/rank_fit | Covered by ADC/rank-fit validator tests and role expansion deferral gates. |
| actionability | Covered by Coach Card quality gates. |
| positive_evidence | Covered by positive behavior evidence gates. |
| prioritization | Covered by one-primary-habit and above-fold finding gates. |
| final_prose | Covered by final prose lint/evaluator gates, live-advice blockers, and citation blockers. |
| publication | Covered by fail-closed publication transaction gates. |
| memory_eligibility | Covered by L4 memory eligibility and deletion/low-confidence blockers. |

### B. Five VOD/Replay State Machines

Status: PASS.

The 42 state-transition anchors in PLAN Appendix A are present in TDD and beads. `replay_assets`, `replay_render_jobs`, `vod_assets`, `vod_analysis_jobs`, and `vod_segments` each have transition coverage, terminal/error handling, and source-deleted cleanup coverage.

Key checks:

- `ST-§10.0-RA-*`, `RRJ-*`, `VA-*`, `VAJ-*`, and `VS-*` counts match across PLAN, TDD, and beads.
- Terminal/error state tests are assigned.
- `T-L3A-IT-904` covers deletion from every state and downstream retrieval/worker/evidence/report/chat/memory disabling.

### C. Six Canonical Support Labels

Status: PASS.

The canonical labels are bead-covered:

- `vod_confirmed`
- `timeline_supported`
- `local_log_supported`
- `stat_inferred`
- `knowledge_based`
- `limited_data`

Coverage includes L0 enum and legacy-label linting, L2 support-label enforcement, L3B `vod_confirmed` extension, and L8 `local_log_supported` extension.

### D. Seven Evidence Scopes

Status: PASS.

The canonical scopes are bead-covered:

- `timeline`
- `derived_metric`
- `replay_world_vod`
- `replay_player_fog_vod`
- `uploaded_player_pov_vod`
- `local_log`
- `knowledge`

L0 defines the enum, L1 writes timeline and derived metric evidence, L3B writes replay-world evidence, L9 owns uploaded player POV evidence, and compatibility tests cover which claim types each scope may support.

### E. L8 Entry Criteria

Status: FIXED.

`lolc-task-L8-000-entry-criteria-check` exists and embeds the nine entry criteria from PLAN FR-§16-L8-017 through FR-§16-L8-025, plus the readiness meta-test `T-L8-PERF-900`.

Dependency shape after fix:

- `lolc-task-L8-000-entry-criteria-check` has no predecessors.
- `lolc-epic-L8` depends on `lolc-task-L8-000-entry-criteria-check`.
- No direct L3B/L4 predecessors remain on the L8 meta-gate or L8 epic.

### F. Layer 0-5 Coherence Gate

Status: FIXED.

Created `lolc-wozg`, titled `lolc-task-L0-cross-layer-isolation-test: Layer 0-5 cross-layer migration isolation CI gate`.

The bead requires a CI test that introspects real Postgres after each L0-5 migration head and asserts forbidden future production tables do not exist. It is now a dependency of every L0-5 phase epic, including L3.5.

### G. Cross-Cutting FR-CC Constraints

Status: PASS.

All ten FR-CC IDs have broad bead ownership across at least three layers. Ownership counts from the post-fix bead graph:

| Constraint | Owner Beads | Layer Spread |
| --- | ---: | --- |
| FR-CC-001 | 32 | L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 |
| FR-CC-002 | 28 | L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 |
| FR-CC-003 | 29 | L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 |
| FR-CC-004 | 32 | L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 |
| FR-CC-005 | 32 | L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L9, L10, L11 |
| FR-CC-006 | 33 | L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 |
| FR-CC-007 | 34 | L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 |
| FR-CC-008 | 28 | L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 |
| FR-CC-009 | 35 | L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L9, L10, L11 |
| FR-CC-010 | 31 | L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 |

### H. First External Beta Boundary

Status: PASS for plan readiness; implementation still pending because all work is bead-planned, not built.

Ready in beads:

- Reviewed Moment + Habit Beta boundary through Layer 4.
- Ranked ADC import and timeline-supported Coach Card.
- One reviewed moment, one evidence-backed Coach Card, one positive behavior, one next-game habit.
- Thin persistent habit attempts for the next three games.
- Selected-window VOD contract, replay-render canary, and manual fallback states.
- Privacy, deletion, tenant isolation, post-game-only, and evidence-spine gates.

Partial by design:

- First beta remains contingent on closing L0-4 implementation beads and passing L3A/L3B VOD fallback/canary quality gates.
- Subscription packaging begins in L5, after the first external beta boundary.

Missing:

- No bead coverage gaps remain for first external beta deliverables.

## Verification Commands

Executed:

```bash
br list --json --limit 0 | jq 'length'
br dep cycles --json
br sync --status --json
node <coverage-script>
sqlite3 .beads/beads.db "select issue_id, depends_on_id from dependencies ..."
```

Post-fix verification:

- `br list --json --limit 0` returned `178`.
- `br dep cycles --json` returned `count: 0`.
- `br sync --status --json` returned `dirty_count: 0`.
- L8 dependency check returned only `lolc-epic-L8|lolc-task-L8-000-entry-criteria-check` for L8.
- L0-5 isolation dependency check returned all L0, L1, L2, L2.5, L3A, L3B, L3.5, L4, and L5 epics depending on `lolc-wozg`.

## Residual Risks

- The newly created L0-5 isolation bead uses the Beads-generated ID `lolc-wozg`, not the literal requested issue ID, because this Beads database auto-generates issue IDs. The canonical task identifier is preserved in the title and description.
- This was a document-vs-bead audit only. No application code exists yet, so no runtime tests were applicable.
