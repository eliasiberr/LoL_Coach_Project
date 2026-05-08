# AI LoL Coach Completion Audit - Batch 12

Date: 2026-05-08
Auditor: FuchsiaMaple
Mode: scope-only completion audit; fix beads created, no implementation fixes executed.

## Sources Walked

- `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md`
- `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md`
- Implementation surfaces under `apps/`, `services/`, `packages/`, `infra/docker/`, and `services/api/alembic/versions/`

## Counts

- Total FRs walked: 2,433 FR IDs inventoried from `PLAN.md`; cross-cutting, migration, L3/L4, beta, quality-gate, and documentation surfaces were implementation-verified.
- Total tests walked: 2,725 TDD IDs inventoried from `lol-coach-product-tdd.md`.
- Exact TDD ID literals found in executable code/test surfaces: 275.
- Exact TDD ID literals missing from executable code/test surfaces: 2,450.
- FR gaps: 12.
- Test gaps: 7.
- Cross-cutting constraint violations: 3 critical.
- Migration boundary violations: 1.
- Beta success criteria not measurable: 4.
- Fix beads created: 14.
- Deferred items: 0.

## FR Gaps

1. `FR-CC-008` - Forbidden legacy support labels still exist in source, tests, workers, and migrations.
   - Evidence: `packages/coaching-schema/src/index.ts:72`, `services/api/src/app/riot.py:148`, `services/workers/src/workers/vod_segments.py:44`, `services/api/alembic/versions/0001_l0_foundation.py:29`.
   - Fix bead: `lolc-n1uv`.

2. `FR-CC-001` / `FR-CC-006` - Riot coaching-capable endpoints are not consistently gated by finalized post-game source-session state before generating derived windows, candidate claims, notes, or Coach Cards.
   - Evidence: `services/api/src/app/main.py:133`, `services/api/src/app/main.py:609`, `services/api/src/app/main.py:899`, `services/api/src/app/main.py:959`, `services/api/src/app/main.py:1019`.
   - Fix bead: `lolc-urdq`.

3. `FR-§16-L4-004` / `FR-§16.0-034` - Current Habit UI is static and does not prove persistent next-three-games habit tracking or all canonical attempt classifications.
   - Evidence: `apps/web/app/current-habit/page.tsx:4`, `apps/web/app/current-habit/page.tsx:24`, `apps/web/app/current-habit/page.tsx:132`.
   - Fix bead: `lolc-ah9m`.

4. `FR-§16.0-029..036` - First external beta success criteria are not measurable as a complete live metric set.
   - Evidence: static Current Habit surface plus no audited aggregate beta-readiness metric path for Coach Card completion, habit activation, replay proof, evidence-trust usefulness, second-session behavior, second-review demand, and quality feedback.
   - Fix bead: `lolc-5ngr`.

5. `FR-§16.0-031` - Replay proof remains mock-only; no real current-patch selected-window `.rofl` render canary was found.
   - Evidence: `services/replay-renderer/src/replay_renderer/mock_worker.py:40`, `services/replay-renderer/src/replay_renderer/render_host.py:82`.
   - Fix bead: `lolc-r8uj`.

6. `FR-§8.1-061` - Migration boundary gate can pass synthetically without real SQL introspection.
   - Evidence: `services/api/src/app/migrations/verify_layer_isolation.py:16`, `services/api/src/app/migrations/layer_isolation.py:196`.
   - Fix bead: `lolc-gcj1`.

7. `FR-§9.8-066` and related gate-chain requirements - Quality gate chain tests exist, but runtime integrity does not explicitly fail closed on missing/skipped/duplicated stages, and current docs/code wording drifts between a 13-stage and 15-stage chain.
   - Evidence: `packages/coaching-schema/src/index.ts` gate list and evidence-spine tests cover order/failure injection but not spec-versioned runtime manifest drift.
   - Fix bead: `lolc-25cy`.

8. `FR-§6.1-017` / `FR-§14.4.2-001` / `FR-§14.4.2-004` / `FR-§14.4.2-006` - OpenAI Responses contract exists, but no real OpenAI provider execution path was found.
   - Evidence: `services/workers/src/workers/openai_contract.py:108`, `services/workers/src/workers/openai_contract.py:218`, `services/workers/src/workers/openai_contract.py:437`; repo search found no `OpenAI()`, `AsyncOpenAI`, `client.responses.create`, `openai.responses`, or `AiProvider` implementation under `services/workers/src` or `services/api/src`.
   - Fix bead: `lolc-k718`.

9. `FR-§16-L3B-017` / `FR-§16-L3B-018` / `FR-§14.7-021` - Render canary metrics are modeled and mocked, but no monitored artifact fed by real render jobs was found.
   - Evidence: `services/replay-renderer/src/replay_renderer/render_host.py:336`, `services/replay-renderer/src/replay_renderer/render_host.py:804`, `services/replay-renderer/src/replay_renderer/mock_worker.py:202`.
   - Fix bead: `lolc-5p4z`.

10. `FR-§14.7-010` / `FR-CC-002` - Riot API rate-limit retry handling is partial rather than route-aware across every Riot call path.
    - Evidence: `services/api/src/app/riot.py:5638`, `services/api/src/app/riot.py:5648`, `services/api/src/app/riot.py:5746`, `services/api/src/app/riot.py:5860`; match-list 429 handling exists, but match detail, timeline, and account lookup do not preserve retry metadata.
    - Fix bead: `lolc-zuno`.

11. `FR-§11.2-025` - CS/min trend by champion and role was not found.
    - Evidence: `services/api/src/app/riot.py:2255`, `services/api/src/app/riot.py:2700`, `services/api/src/app/riot.py:2743`; current implementation derives single-match CS phase metrics, not a champion+role trend.
    - Fix bead: `lolc-rhj3`.

12. `FR-§9.7-015` - Timeline-only memory promotion does not explicitly require lane-state, objective-timing, and resource-allocation clarity.
    - Evidence: `services/api/src/app/memory_policy.py:325`, `services/api/src/app/memory_policy.py:932`, `services/api/tests/unit/test_l4_habit_attempts_memory.py:929`, `services/api/tests/unit/test_l4_habit_attempts_memory.py:1045`.
    - Fix bead: `lolc-puf9`.

## Test Gaps

1. TDD ID coverage is not auditable.
   - TDD IDs inventoried: 2,725.
   - Exact literals present under `apps/`, `services/`, `packages/`: 275.
   - Exact literals missing: 2,450.
   - Existing coverage gate checks bead ownership text, not runnable test-node presence or assertion fidelity.
   - Fix bead: `lolc-mayu`.

2. L4 Current Habit tests assert a subset/static presentation instead of the full canonical attempt-classification contract.
   - The page hardcodes `succeeded,repeated,needs_vod`; `not_observed` and `unclear` are absent from the UI/e2e surface.
   - Fix bead: `lolc-ah9m`.

3. OpenAI integration tests cover envelope/cassette behavior but not a real provider boundary.
   - Missing concrete test coverage for T-L0-IT-009, T-L0-IT-054, T-L3A-IT-032, T-L3A-CT-013, T-L3A-UT-083, T-L3A-CT-014, T-L3A-UX-035, and T-L3A-CT-900.
   - Fix bead: `lolc-k718`.

4. Render canary metric tests cover mock metric endpoints but not a monitored artifact fed by real render jobs.
   - Missing concrete test coverage for T-L3B-IT-021, T-L3B-PERF-015, T-L3B-PERF-017, T-L3A-CT-012, T-L0-CC-026, and T-L3B-IT-038.
   - Fix bead: `lolc-5p4z`.

5. Riot route-aware retry tests do not cover every Riot call family.
   - Missing concrete test coverage for T-L0-CC-025 and full T-L1-IT-900 behavior across match-list, match-detail, match-timeline, and account lookup 429s.
   - Fix bead: `lolc-zuno`.

6. CS/min trend by champion+role lacks an executable exact-ID test.
   - Missing concrete test coverage for T-L1-UT-037.
   - Fix bead: `lolc-rhj3`.

7. Timeline-only memory-promotion clarity lacks an executable exact-ID test.
   - Missing concrete test coverage for T-L4-IT-004.
   - Fix bead: `lolc-puf9`.

## Cross-Cutting Constraint Violations

1. Critical: `FR-CC-008` canonical labels only.
   - Required grep for `confirmed_from_vod|supported_by_timeline|inferred_from_stats` must return zero under `apps/`, `services/`, `packages/`.
   - Actual audit returned matches in schema, API, worker, migration, and tests.
   - Fix bead: `lolc-n1uv`.

2. Critical: `FR-CC-001` / `FR-CC-006` post-game-only coaching boundary.
   - Active-session lockout helper exists, but several Riot/L2 coaching endpoints do not require `source_session_state` in `DerivedReviewWindowsRequest` and do not call `assert_post_game_source_session`.
   - Fix bead: `lolc-urdq`.

3. Critical: `FR-CC-002` Riot policy/compliance implementation boundary.
   - Route-aware Riot API retry handling is present for match-list import but not all Riot call paths.
   - Fix bead: `lolc-zuno`.

## Migration Boundary Violations

1. `FR-§8.1-061` real introspection gap.
   - The boundary verifier defaults observed schema to expected schema, so it can pass without running the required `information_schema.tables` query.
   - Fix bead: `lolc-gcj1`.

## Beta Success Criteria Not Measurable

1. Full beta metric set `FR-§16.0-029..036` is not measurable end-to-end.
   - Fix bead: `lolc-5ngr`.

2. Replay proof `FR-§16.0-031` is mock-only; no real selected-window render canary was found.
   - Fix bead: `lolc-r8uj`.

3. Habit activation/attempt classification `FR-§16-L4-004` is not wired to live persisted state in the web product surface.
   - Fix bead: `lolc-ah9m`.

4. L3B render canary readiness is not measurable from real monitored metrics.
   - Fix bead: `lolc-5p4z`.

## Documentation Drift

1. AGENTS/project guidance still describes the repo as greenfield with no app code and labels the stack as recommended rather than current.
   - Fix bead: `lolc-oqvw`.

## Fix Beads Created

- `lolc-n1uv` - `lolc-bug-AC-FR-CC-008: Remove legacy support-label values from code/tests/migrations` - P1 bug.
- `lolc-urdq` - `lolc-bug-AC-FR-CC-001: Gate Riot coaching endpoints on finalized source sessions` - P1 bug.
- `lolc-mayu` - `lolc-bug-AC-TDD-COVERAGE: Make every TDD test ID executable and exact-searchable` - P1 bug.
- `lolc-ah9m` - `lolc-bug-AC-FR-16-L4-004: Wire Current Habit attempts to live canonical L4 data` - P1 bug.
- `lolc-5ngr` - `lolc-bug-AC-FR-16.0-029-036: Instrument first external beta success metrics` - P1 bug.
- `lolc-r8uj` - `lolc-bug-AC-FR-16.0-031: Prove selected-window .rofl rendering with a real current-patch canary` - P1 bug.
- `lolc-gcj1` - `lolc-bug-AC-FR-8.1-061: Make migration boundary gate use real database introspection` - P1 bug.
- `lolc-25cy` - `lolc-bug-AC-FR-9.8-066: Harden publication quality gate chain integrity` - P1 bug.
- `lolc-oqvw` - `lolc-bug-AC-DOC-REALITY: Update project docs from greenfield plan to implemented monorepo state` - P2 docs.
- `lolc-k718` - `lolc-bug-AC-FR-14.4.2-001: Add real OpenAI Responses provider path behind cassette contract` - P1 bug.
- `lolc-5p4z` - `lolc-bug-AC-FR-16-L3B-017: Surface real render canary metrics in monitored artifact` - P1 bug.
- `lolc-zuno` - `lolc-bug-AC-FR-14.7-010: Make Riot rate-limit retry handling route-aware across all Riot calls` - P1 bug.
- `lolc-rhj3` - `lolc-bug-AC-FR-11.2-025: Add CS/min trend by champion and role` - P1 bug.
- `lolc-puf9` - `lolc-bug-AC-FR-9.7-015: Require evidence clarity fields before timeline-only memory promotion` - P1 bug.

## Deferred Items

None. Every confirmed gap was converted into a fix bead.

## Verification Notes

- No implementation fixes were executed by design.
- No full test suite was run; the audit ran inventory and targeted source verification commands only.
- Existing local dirty files before report creation included `storage.sqlite3` and `storage.sqlite3-wal`; they were not touched intentionally.

## Follow-Up Pass Addendum

The second pass re-read all 9 first-pass fix beads for specificity. The beads were updated so each one names concrete file:line anchors or the exact missing implementation surface, cites the relevant FR/TDD IDs, and has executable acceptance criteria rather than generic "fix correctly" wording.

Additional silent-gap checks found 2 new scoped gaps:

1. OpenAI Responses integration.
   - Official OpenAI docs checked on 2026-05-08 confirm the current Responses structured-output shape uses `text.format` with `type=json_schema`, `name`, `schema`, and `strict`.
   - The repository has a strong envelope/cassette contract, but no actual OpenAI provider call path or internal provider implementation.
   - New fix bead: `lolc-k718`.

2. Render canary metrics.
   - The renderer has metric models and mock endpoints, but no dashboard/YAML/JSON monitored artifact fed by real render canary jobs.
   - Mock samples are not sufficient for L3B/beta readiness.
   - New fix bead: `lolc-5p4z`.

Cross-cutting re-checks:

- Legacy label grep still fails for `confirmed_from_vod|supported_by_timeline|inferred_from_stats`; this remains covered by critical bead `lolc-n1uv`.
- Tenant query review found no raw SQL application query surface missing `tenant_id`; current retrieval helpers apply tenant/source filters in `services/api/src/app/tenant.py`, `services/api/src/app/chat_contract.py`, and `services/api/src/app/full_history_chat.py`. No new tenant-isolation bead was filed.
- Deleted-source render safety was re-tested with `uv run --directory services/api pytest tests/unit/test_source_lifecycle.py tests/integration/test_source_deletion_soak.py -q`; result: 8 passed. No new critical deletion bead was filed.

Random FR re-walk sample:

- `FR-§16-L10-016`: implemented in full-history chat retrieval and unit tests, but exact TDD literal coverage remains part of `lolc-mayu`.
- `FR-§2.3-017`: positive reinforcement appears in memory policy surfaces, but exact TDD literal coverage remains part of `lolc-mayu`.
- `FR-§16-L0-005`: schema/migration presence exists; real DB introspection remains covered by `lolc-gcj1`.
- `FR-§9.3-011`: jungle pathing surfaces exist in role expansion, but exact TDD literal coverage remains part of `lolc-mayu`.
- `FR-ADR-013-001`: FastAPI service choice is implemented; no new bead.

## Follow-Up Pass Re-Run

The repeated follow-up pass re-read all 11 batch-12 fix beads after the first hardening round. Three beads were tightened again:

- `lolc-5ngr` now names concrete beta-metric anchors in `services/api/src/app/memory_policy.py`, `services/api/src/app/riot.py`, `services/api/src/app/migrations/layer_isolation.py`, `apps/web/app/current-habit/page.tsx`, `apps/web/app/page.tsx`, and `services/replay-renderer/src/replay_renderer/render_host.py`.
- `lolc-25cy` now names the exact quality-gate registry, stage list, chain runner, probe/check builder, and test ranges in `packages/coaching-schema/src/index.ts` and `packages/coaching-schema/tests/evidence-spine.test.ts`.
- `lolc-oqvw` now explicitly records that it is a documentation-only audit bead with no product TDD row, and names the stale lines in `AGENTS.md` and `PLAN.md`.

Second cross-cutting re-checks:

- Legacy support-label grep still returns forbidden values under `packages/`, `services/api`, and `services/workers`; still covered by `lolc-n1uv`.
- Application SQL/raw execution grep found no new unscoped SQL query surface; tenant-scoped retrieval remains represented by helper filters rather than raw SQL.
- OpenAI re-check against official docs still shows the contract uses the current Responses `text.format` / `json_schema` shape, but the repo still lacks `OpenAI()`, `AsyncOpenAI`, `client.responses.create`, `openai.responses`, or `AiProvider`; still covered by `lolc-k718`.
- Deleted-source report safety was re-run with `uv run --directory services/api pytest tests/unit/test_source_lifecycle.py tests/integration/test_source_deletion_soak.py -q`; result: 8 passed.

Second random FR sample:

- `FR-§10.4-032` / `T-L3A-UT-037`: high-priority window ordering is implemented in `services/api/src/app/review_window_selection.py`, but exact TDD literal coverage remains part of `lolc-mayu`.
- `FR-§14.3-007` / `T-L2-UT-323`: category finding primitives exist through coaching schema and L4 memory pattern categories, but exact TDD literal coverage remains part of `lolc-mayu`.
- `FR-§3.2-006` / `T-CC-UX-003`: alternate MMR/ELO language is blocked in `services/api/src/app/riot.py`; no new bead.
- `FR-§14.7-006` / `T-L0-IT-041`: render dispatcher/orchestrator lease, heartbeat, and status-event ingestion surfaces exist in `services/api/src/app/render_status.py`, `services/api/src/app/main.py`, and `services/replay-renderer/src/replay_renderer/render_host.py`; exact TDD literal coverage remains part of `lolc-mayu`.
- `FR-§12.2-026` / `T-L2.5-UT-010`: one top finding with evidence affordance/support label is represented in Coach Card/schema surfaces, but exact TDD literal coverage remains part of `lolc-mayu`.

## Follow-Up Pass Re-Run 2

The third follow-up pass re-read all batch-12 beads and verified that the 11 prior beads had concrete anchors, TDD references or a documented docs-only exception, and actionable acceptance criteria. This pass found 3 additional silent gaps and created 3 new fix beads:

- `lolc-zuno`: `FR-§14.7-010` / `FR-CC-002` route-aware Riot retry handling is implemented for match-list import but not match-detail, match-timeline, or account lookup 429s.
- `lolc-rhj3`: `FR-§11.2-025` CS/min trend by champion and role is not implemented beyond single-match CS phase metrics.
- `lolc-puf9`: `FR-§9.7-015` memory promotion lacks explicit lane-state, objective-timing, and resource-allocation clarity requirements for timeline-only promotion.

Third cross-cutting re-checks:

- Legacy support-label grep still returns forbidden values; still covered by `lolc-n1uv`.
- Tenant/raw SQL scan found no new unscoped application SQL query.
- OpenAI official-doc re-check still confirms Responses structured outputs use `text.format` / `json_schema`; the repo still lacks a real provider call path, covered by `lolc-k718`.
- Render metrics still surface through metric models and mock endpoints but no monitored real-canary artifact was found, covered by `lolc-5p4z`.
- Deleted-source report safety was re-run with `uv run --directory services/api pytest tests/unit/test_source_lifecycle.py tests/integration/test_source_deletion_soak.py -q`; result: 8 passed.

Third random FR sample:

- `FR-§14.7-010` / `T-L0-CC-025`: new gap, fix bead `lolc-zuno`.
- `FR-§4.5-003` / `T-L3A-UT-002`: fallback clip/video surfaces exist; exact TDD literal coverage remains part of `lolc-mayu`.
- `FR-§11.2-025` / `T-L1-UT-037`: new gap, fix bead `lolc-rhj3`.
- `FR-§9.7-015` / `T-L4-IT-004`: new gap, fix bead `lolc-puf9`.
- `FR-§9.2-002` / `T-L2-UT-190`: repeatability appears represented by deterministic IDs/generators and repeatable cue fields; exact TDD literal coverage remains part of `lolc-mayu`.

## Follow-Up Re-Audit - 2026-05-08

Fix bead status:

- Open `audit-fix` beads: 0.
- All Batch 12 `audit-fix` beads are closed.
- Legacy support-label grep across `apps`, `services`, and `packages` is clean for `confirmed_from_vod`, `supported_by_timeline`, and `inferred_from_stats`.

Verification gates:

- API: `ruff check .`, `ruff format --check .`, `pyright`, and `pytest` passed with 3198 tests.
- Workers: `ruff check .`, `ruff format --check .`, `pyright`, and `pytest` passed with 45 tests.
- Replay renderer: `ruff check .`, `ruff format --check .`, `pyright`, and `pytest` passed with 28 tests.
- TypeScript/web/packages: `pnpm build`, `pnpm lint`, `pnpm typecheck`, and `pnpm test` passed after running build before typecheck so Next generated `.next/types` first.
- Scoped UBS scans for the final replay-renderer changes passed with zero critical findings and zero warnings.

Residual operational notes:

- The first concurrent TypeScript gate run failed because `next build` and typecheck raced on generated `.next/types`; the sequential rerun passed.
- `git pull --rebase` and `git push` remain local repository setup blockers because no remote is configured and SQLite storage artifacts are dirty/untracked. This is not a product-spec gap.

## Final Verdict

`COMPLETE`

Reason: all Batch 12 audit-fix beads are closed, the follow-up compliance checks are clean, and the stack quality gates passed. Normal phase work may resume from the earliest unclosed strategy phase.

FINAL VERDICT: COMPLETE
