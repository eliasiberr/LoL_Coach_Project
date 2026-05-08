# AI LoL Coach — Create TDD (SOT #2)

## Freshness Guard - 2026-05-08

This is a historical TDD-creation handoff from the original pipeline. It assumed a greenfield repo because it was meant to create the first TDD/bootstrap documents. Do not use its greenfield codebase assumptions as current state. The current repo has implemented monorepo code, tests, Beads, and an active Batch 12 `audit-fix` lane.

## First Action

Invoke the `/spec-to-tdd` skill.

---

## Your Mission

Generate the Test Design Document (TDD) for the AI League of Legends Coach product from the validated `PLAN.md`. The TDD is **SOT #2** in the 3-source-of-truth pipeline — every coaching feature, every evidence-spine schema, every state machine transition, every quality gate must have at least one test ID that traces back to a Functional Requirement ID.

This product is a web-first AI coach that ingests Riot match data + uploaded `.rofl` replays, runs server-side replay rendering for selected windows, generates evidence-grounded Coach Cards with claim-level support labels, tracks habit attempts across later games, and gates everything through a strict post-game-only Riot compliance boundary.

The TDD spans the whole build plan (L0 through L11, including L2.5, L3A, L3B, and L3.5). The user explicitly chose whole-plan scope. The current generated TDD contains 2,725 test IDs; if you regenerate it, preserve or improve that coverage rather than shrinking it.

---

## Source Documents (Read In This Order)

### Primary Input (CREATE FROM THIS)
```
/Users/elias/Desktop/LoL_Coach_Project/PLAN.md  — Validated master spec (post step 02) — READ FULLY
```
The plan now has FR IDs (`FR-§N.N-NNN`, `FR-ADR-NNN-N`, `FR-§16-LN-NNN`, `FR-CC-NNN`) and Appendix A coverage index. EVERY test ID you create must reference at least one FR ID.

### Source of Truth Context
```
/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml — Pipeline manifest with tech stack, FR-CC list, hard constraints
/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md                                — Project conventions, package manager rules, quality checks
```

### Codebase Context (historical greenfield snapshot - verify live state before reuse)

Current spec metadata from the validated plan and downstream TDD:

- Total PLAN body FRs: 2,423.
- Cross-cutting FRs: 10 (`FR-CC-001` through `FR-CC-010`).
- Total FRs covered by the current TDD: 2,433.
- Total current TDD test IDs: 2,725.
- Build layers to cover: L0, L1, L2, L2.5, L3A, L3B, L3.5, L4, L5, L6, L7, L8, L9, L10, L11.
- Canonical `support_label` values: `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, `limited_data`.
- Canonical `evidence_scope` values: `timeline`, `derived_metric`, `replay_world_vod`, `replay_player_fog_vod`, `uploaded_player_pov_vod`, `local_log`, `knowledge`.
- Account verification levels in the plan: `none`, `manual_preview`, `rso_verified`, `approved_verified`.
- Critical cross-cutting tests must exist across every applicable layer for post-game-only, no client-side secrets, tenant isolation, source deletion, manual-preview restrictions, active-match lockout, evidence spine, support-label normalization, blocking quality gates, and replay-world-vs-player-POV limits.

### Quality Bar (MATCH OR EXCEED)
```
PLAN.md §9.8 (Report Quality Gates, lines 3255-3361) — itself a quality-gate checklist; treat it as the canonical example of how a quality artifact is structured
```

The repo now has a generated TDD at `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md`. Use this handoff to regenerate only if the user explicitly asks; otherwise treat the existing TDD as SOT #2 and improve it through the later audit handoffs.

---

## Key Context From Codebase Research

At original generation time this was a greenfield monorepo with no app code yet. If recreating the TDD from scratch, prescribe both the test framework and directory layout. If updating the current project, inspect live code/tests first. Per `AGENTS.md`:

- **Web** (`apps/web`): Next.js App Router + TypeScript + pnpm — likely Vitest + Playwright + RTL for UI
- **API** (`services/api`): FastAPI + SQLAlchemy 2.x + Alembic + Pydantic — pytest + httpx + pytest-asyncio
- **Workers** (`services/workers`): Python — pytest + fakeredis + factory_boy
- **Replay renderer** (`services/replay-renderer`): Python orchestration; render env may be Windows/macOS — pytest + pact/contract tests for the lease/heartbeat protocol; render-host integration tests gated behind a real environment
- **Shared** (`packages/coaching-schema`): TypeScript + Zod or JSON Schema; emit JSON Schema for Python workers to validate against (per ADR-007)
- **Database**: Supabase Postgres — integration tests must hit a real Postgres (not mocked, per the evidence-spine rule that DB constraints are part of the spec)
- **Object storage**: R2 or Supabase Storage — contract tests using s3fs against MinIO locally
- **AI provider**: OpenAI Responses API directly (not Agents SDK) — pytest fixtures with VCR/cassette tapes for deterministic replay

Historical note: this began greenfield, so the TDD also defined the **bootstrap document** (`lol-coach-product-bootstrap.md`) describing how to set up local Postgres/Redis/MinIO/render-mock environments before the first test runs.

---

## Step-by-Step Workflow

### Step 0: Read Source Documents (MANDATORY)
1. `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` — **READ FULLY** (6210+ lines after step 02). Pay attention to Appendix A.
2. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` — **READ FULLY** for tech stack constraints
3. `/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml` — **READ FULLY** for FR-CC list, key types, key enums
4. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/holistic-pass.md` — **SKIM** for cross-cutting concerns
5. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/` — **REFERENCE ONLY** if a section in PLAN.md is unclear

### Step 1: Invoke `/spec-to-tdd`

**Inputs:**
- Source spec: `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`
- Output TDD: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md`
- Output bootstrap: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md`
- Output architecture: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-architecture.md` (if not already produced by spec validation)

**Key arguments/context to provide the skill:**
- Test ID schema: `T-{layer}-{kind}-{NNN}` where `kind ∈ {UT,IT,E2E,CT,CC,UX,PERF,SEC}` (UT=unit, IT=integration, E2E=end-to-end, CT=contract, CC=compliance, UX=user-experience, PERF=performance, SEC=security/privacy). Example: `T-L2-UT-042`, `T-L3B-IT-007`, `T-CC-CC-013` (cross-cutting compliance test 13).
- Coverage matrix: Every FR ID must map to ≥1 test ID. Every test ID must trace to ≥1 FR ID. Cross-cutting FR-CC-NNN must have tests at every layer where they apply.
- Tech stack per service (from manifest.yaml)
- Hard constraints: tenant isolation, source-deletion synchronicity, post-game-only, manual-preview gates, evidence-spine universal — these must each have a dedicated CC test class

### Step 2: Feature-Specific Guidance

While `/spec-to-tdd` runs, ensure the TDD addresses these LoL-Coach-specific concerns:

**Riot post-game compliance (FR-CC-001, FR-CC-006)**:
- A *single* CC test class per service that exhaustively probes "what happens when source_session.state is `created | ingesting | unfinalized` and a coaching/chat/report endpoint is hit" — must reject at the service layer, not via prompt
- Active-match lockout test must hit BOTH the API and worker scheduling paths (a worker must NOT pick up a job for an unfinalized session)
- The chat retrieval gate must be an integration test against a real Postgres with a fixture session in active state

**Evidence spine universality (FR-CC-007)**:
- Every `coaching_finding` insertion must roundtrip through `coaching_claims` + `evidence_items` + `claim_evidence_refs`
- A property-based test asserts that "no published finding can have zero claims" and "no claim can have zero primary evidence ref unless support_label = `limited_data`"
- Reports referencing a deleted source's finding/claim/evidence must fail render at the service layer

**Source deletion (FR-CC-004)**:
- A SOAK test: insert source, derive 5 layers of dependents (snapshot → derived metric → evidence → claim → finding → report → chat chunk → memory occurrence), delete the source, immediately query each derived layer's retrieval_allowed flag — all must flip synchronously to `false`
- Hard deletion can be async; retrieval_disabled must be sync

**Replay rendering canary (Layer 3B, §10, §14.4.1)**:
- The render worker lease/heartbeat protocol needs contract tests using a mock render worker
- Render output integrity test: rendered WebM/MP4 must have alignment confidence ≥ threshold before becoming `vod_confirmed` evidence
- Render failure enum coverage: every value in the failure enum (unsupported_patch, capacity_unavailable, replay_api_unavailable, render_failure, user_cancel, policy_blocks, low_alignment) must have at least one test that triggers it
- Patch rollover test (E2E, gated behind real render environment): bump render env to next patch, verify behavior changes from `succeeds` to `unsupported_patch` and review-unit is restored

**Mistake memory thresholds (§8.4, §9.7, ADR-008)**:
- Promotion thresholds (`watchlist`: 1.40, `active`: 2.20, `current_focus`: highest cluster priority) need parametric tests that walk synthetic occurrence histories
- Per-evidence-source occurrence weight table (§8.4) is testable: feed N=10 same-pattern findings with different support_labels, assert promotion outcomes match the table

**Quality gate matrix (§9.8 lines 3343-3361)**:
- 13 distinct gate stages, each with `Blocks or downgrades` semantics — that's 13 distinct test classes
- Validator placement order matters: `source_eligibility → evidence_normalization → candidate_claim_generation → model_structured_output → claim/evidence_compatibility → timestamp_alignment → role/rank_fit → actionability → positive_evidence → prioritization → final_prose → publication → memory_eligibility → chat_retrieval → chat_answer`. Test the ORDER, not just each gate independently.

**Layer migration boundary (§8.1 lines 1383-1392)**:
- Each layer has explicit "production migrations", "shared schema stubs only", "must not migrate yet" cells. Each cell is testable. Total ~50 cells across 6 rows × 3 columns. Build a parametric matrix.
- A Layer 1 audit test must SQL-introspect Postgres and assert `practice_habits` does NOT exist (must not migrate yet)
- A Layer 4 audit must verify `practice_habits` DID get created and has the required columns

**The 90-second readability path (§9.8)**:
- E2E Playwright tests at viewport widths {320, 768, 1280, 1920}. Verdict, primary habit, positive must each be in the first viewport without scrolling on each width.
- A11y check: keyboard-tab order surfaces verdict → habit → positive before any chart or filter

### Step 3: Verify Output

After `/spec-to-tdd` completes:
- [ ] TDD file exists at `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md`
- [ ] Bootstrap file exists at `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md`
- [ ] Coverage matrix at the start of the TDD lists every FR ID from PLAN.md Appendix A and maps each to ≥1 test ID
- [ ] No FR ID is missing (run a diff: `appendix_A_FRs - tdd_covered_FRs` should be empty)
- [ ] No test ID lacks an FR trace (`tdd_test_ids - mapped_FRs` should be empty for FR-bound tests; cross-cutting suite has its own FR-CC bindings)
- [ ] Every layer L0-L11 has at least one E2E test ID
- [ ] Every state machine in §10.0 has at least one IT test that exercises every state transition
- [ ] Every cross-cutting FR-CC-NNN has tests in ≥3 layers
- [ ] Bootstrap document explains: how to bring up local Postgres + Redis + MinIO + a mock render worker, how to seed minimal fixtures, how to run each tier (UT/IT/E2E) independently, how to scope tests per layer (`pytest -m layer-2`)
- [ ] CI tier mapping: which tests run on every PR, which run nightly, which run pre-release

### Step 4: Follow-Up Pass (Sub-Optimization)

> Send this as a follow-up message in the same session after the main TDD is generated.

ULTRATHINK these — fail-mode questions specific to this product:

1. **Did the TDD test the difference between `replay_world_vod` and `uploaded_player_pov_vod`?** Per FR-CC-010 and §8.2 compatibility matrix, replay-world VOD CANNOT support `vod_confirmed` for camera-awareness/cursor/screen-attention claims. There must be a test class that specifically:
   - Inserts a finding with a camera-awareness claim
   - Attaches a `replay_world_vod` evidence item
   - Asserts `support_label` is downgraded from `vod_confirmed` to `timeline_supported` or `limited_data`
   - Repeats with `uploaded_player_pov_vod` evidence and asserts `vod_confirmed` is upheld

   If the TDD has only one "VOD test class" without splitting these scopes, that's a critical gap. Open the TDD and verify.

2. **Did the TDD test that manual-preview subjects are blocked from durable features at the DB constraint level, not just service level?** Per `AGENTS.md` and ADR-008, `user_match_subjects.memory_allowed = false` for manual_preview must be enforceable. There should be:
   - An IT test that inserts a `mistake_pattern_occurrence` for a manual_preview subject and expects a constraint violation OR a service-layer reject
   - The same test repeated for `coach_chat_threads`, `share_links`, paid history

   If the TDD only tests `memory_allowed = false` returns from a service helper but doesn't test the DB constraint or service gate, that's weak coverage.

3. **Did the TDD test the source lifecycle deletion cascade?** Per §7.1 and §8.1:
   - Source object → derived metric → evidence_item → claim → finding → report (denormalized) → chat chunk → memory occurrence
   - Deleting at the source level must synchronously flip `retrieval_allowed = false` at every level
   - There must be an IT test that walks 5+ levels of derivation and verifies every level

   This is the single most important integration test for compliance. If the TDD has it as one IT, that's fine. If it's missing or stubbed, the spec drift will surface in production deletion bugs.

4. **Did the TDD address the `completed_partial` vs `limited_data` distinction (§10.0)?** They are *different* concepts: `completed_partial` = some windows didn't complete; `limited_data` = the completed evidence is too weak. A job can be both. The TDD should have:
   - IT tests for `completed_partial AND NOT limited_data` (some windows failed but the finished ones are strong)
   - IT tests for `NOT completed_partial AND limited_data` (all windows finished but evidence is too weak)
   - IT tests for the BOTH combination

   If conflated, the user-facing copy decisions in §10.5 will be untestable.

5. **Did the TDD test that the strategy's Layer 0-5 coherence gate is enforceable in code?** §16 line 5207 says "Layer 0-5 may define schema stubs but must not implement native/local capture, full-game VOD, full-history chat...". This is testable: at the end of L5, run a database introspection test that asserts certain tables (`local_log_sessions`, `coach_knowledge_chunks` for full chat, etc.) do NOT exist as production migrations. If the TDD doesn't have this layer-gate test, every PR could silently leak future-layer code into the L0-5 codebase.

6. **Did the TDD distinguish FREE vs CORE vs PRO/VOD report tier coverage?** Per §9.2 (default report cap):
   - Free: 1 primary + 1 positive
   - Core: 3-6 findings
   - Pro/VOD selected-moment: 1 primary clip-linked + supporting
   - Pro/VOD full-game: 10-25 findings

   These caps are testable. Each tier needs its own test that asserts the cap is enforced (and quality gates can FAIL a Pro report that has 25 findings with weak evidence).

7. **Did the TDD include a contract test for the OpenAI Responses API integration?** Per ADR-013, MVP uses Responses API directly with Structured Outputs. This means:
   - Pydantic schemas must be wire-compatible with the Responses API's Structured Outputs format
   - Prompt versions must be tracked (`prompt_version`, `model_version`, `generator_version`)
   - A regenerated report with the same input_digest but newer generator_version must create a NEW report row, not mutate the old

   The TDD should have a contract test using OpenAI's API mock that verifies the structured-output contract holds. Without this, breaking changes to the Responses API will silently corrupt published reports.

8. **Bootstrap document audit**: Open the bootstrap doc. Can a fresh agent run the test suite from a clean checkout? Specifically:
   - Postgres locally via Docker Compose (per AGENTS.md, Docker compose lives in `infra/docker/`)
   - Migrations applied per layer scope (this is non-trivial — bootstrap must explain how to scope migrations to a target layer)
   - Mock render worker for L3B tests (this is the highest-friction setup; bootstrap MUST describe this)
   - Seed fixtures for ranked ADC matches (synthetic Riot match payloads — the bootstrap should reference where these live, e.g. `services/api/tests/fixtures/ranked_adc/`)
   - OpenAI cassette tapes for deterministic LLM replay

   If bootstrap is hand-wavy on any of these, fix.

9. **Test ID stability**: Are test IDs stable across edits? If you renumber `T-L2-UT-042` to `T-L2-UT-040` later, the bead-to-test mapping breaks. The TDD must explicitly state: "test IDs are append-only; deprecated tests get marked deprecated, not renumbered". If this rule is missing, add it.

10. **Layer 8 entry criteria gate (§16-L8 lines 5617-5628)**: Layer 8 (native capture) has 9 explicit entry criteria. These are ALL testable as a "L8 readiness gate" — until all 9 pass, L8 work cannot start. The TDD should describe this as a meta-test (a CI job that runs the 9 entry criteria checks against the live system). If missing, the strategy will not know when L8 is unblocked.
