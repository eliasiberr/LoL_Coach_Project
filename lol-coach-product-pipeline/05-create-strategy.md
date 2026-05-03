# AI LoL Coach — Create Strategy (SOT #3)

## First Action

Invoke the `/spec-to-strategy` skill.

---

## Your Mission

Generate the implementation Strategy document for the AI League of Legends Coach product. The Strategy is **SOT #3** in the 3-source-of-truth pipeline — it defines **PHASE ORDERING and DOMAIN BATCHES**, not content. Content lives in the Spec (SOT #1, `PLAN.md`) and TDD (SOT #2, `lol-coach-product-tdd.md`).

The strategy must convert PLAN.md's existing Layer 0 → Layer 11 ordering into an executable phase plan with:
- Phase ordering (which layers are sequential, which are parallel)
- Domain batches (e.g., "schema batch", "API batch", "UI batch", "render-canary batch")
- Dependency graph between phases
- Gate criteria per phase (which TDD test IDs must pass before the next phase opens)
- Expected bead count per phase

**Strategy provides ordering only — NEVER content.** It does not redefine acceptance criteria, schema, or behavior. It tells beads what to work on in what order.

---

## Source Documents (Read In This Order)

### Primary Inputs
```
/Users/elias/Desktop/LoL_Coach_Project/PLAN.md                                — SOT #1, validated spec — READ FULLY (focus on §16 Build Layers)
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md    — SOT #2, TDD — READ FULLY for test IDs
```

### Context
```
/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml     — Pipeline manifest with build_layers list
/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md                                    — Project conventions
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md    — Bootstrap (env setup expectations)
```

### Quality Bar
PLAN.md §16 itself defines the recommended layer sequence. The strategy refines this into:
- Domain batches within each layer
- Parallelization opportunities (e.g., L3A and L3B can run partially in parallel)
- Explicit gate criteria using TDD test IDs

---

## Key Context From Codebase Research

PLAN.md already gives the strategy a strong starting point:

**§16 Recommended Sequence** (line 5214):
```
Layer 0: Foundation and evidence spine
Layer 1: Focused ranked ADC import
Layer 2: Timeline Coach Card + report-embedded habit + Current Habit handoff
Layer 2.5a: Internal usage/entitlement scaffolding, no visible paywall emphasis
Layer 3A: Selected-window VOD contract and fallback video pipeline
Layer 3B: Narrow current-patch replay-render canary
Layer 3.5: Missing-evidence upgrade copy and locked previews backed by real VOD states
Layer 4: Thin persistent habit attempts for first external beta
Layer 5: Monetized packaging and credits
```

Then L6 (controlled chat) → L7 (role expansion) → L8 (native capture, gated) → L9 (full VOD) → L10 (full chat) → L11 (auto-capture).

**Key gate-like dependencies (from manifest):**
- L0 unblocks L1, L2, L3A, L4
- L1 unblocks L2 (matches/match_participants needed)
- L2 unblocks L4 (findings/claims to promote into memory)
- L2 + L2.5a unblocks L3.5 (visible packaging needs Free Coach Memo + entitlement scaffold)
- L3A + L3B unblocks L3.5 (visible upgrade copy needs render canary success/failure states)
- L4 unblocks L6 (chat retrieves from mistake patterns)
- L4 + L3B unblocks L7 (role expansion needs habit loop + VOD evidence)
- L8 entry criteria gate (9 specific criteria) blocks L8 start
- L9 unblocked when L3A+L3B mature
- L11 unblocked when L8 + L9 mature

**Domain batches that span multiple layers:**
- **Evidence spine** spans L0 (schemas) → L2 (claims/findings) → L3B (vod_confirmed) → L4 (memory promotion)
- **Source lifecycle / deletion cascade** spans L0 (lineage edges) → L1 (Riot snapshots) → L3A (VOD assets) → L4 (memory occurrences)
- **Quality gates** span L2 (timeline-only gates) → L3B (vod_confirmed gates) → L4 (memory-eligibility gate) → L6 (chat retrieval gate)
- **Compliance boundary** spans every layer (FR-CC-001 active-match lockout enforcement)

Strategy must explicitly call out these cross-layer batches so beads in later layers know when their pre-conditions arrive.

---

## Step-by-Step Workflow

### Step 0: Read Source Documents (MANDATORY)

1. `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` — **READ FULLY**, focus on §16 (build layers), §8.1 (migration boundary table), §3.6 (launch compliance gates), §17 (initial implementation checklist), Appendix A
2. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md` — **READ FULLY** for the test ID schema and which test IDs gate which features
3. `/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml` — **READ FULLY** for layer dependency graph
4. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` — **READ FULLY** for monorepo / pnpm / uv conventions and quality checks

### Step 1: Invoke `/spec-to-strategy`

**Inputs:**
- Spec: `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` (with FR IDs and Appendix A from step 02)
- TDD: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md`
- Output: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md`

**Strategy structure to produce:**
1. **Phase Order Table** — phase ID → layer mapping → predecessor → parallel-with → gate criteria
2. **Domain Batch Catalog** — batch ID → batch name → spans layers → contributing FRs → contributing tests
3. **Cross-Layer Concerns** — evidence spine, source lifecycle, quality gates, compliance boundary
4. **Phase Gate Criteria** — for each phase, list TDD test IDs that must pass before next phase opens
5. **Expected Bead Count Per Phase** — rough estimate (used by /beads-from-sources to validate completeness)
6. **Parallelization Map** — which beads within a phase can run in parallel (e.g., L0 schemas can be batched per table)

**Strategy is NOT:**
- A re-statement of acceptance criteria (that's the spec)
- A test plan (that's the TDD)
- A design doc (that's architecture)
- A schedule with dates (defer to project management)

### Step 2: Feature-Specific Guidance

Phase decomposition for THIS plan:

**Phase 0a: Monorepo scaffold** (within L0)
- pnpm + uv workspace setup
- Empty Next.js app, FastAPI app, worker app, replay-renderer scaffold (deferred to L3 build)
- packages/coaching-schema with empty index
- infra/docker/docker-compose.yml with Postgres + Redis + MinIO
- Gate: `pnpm install`, `uv sync`, `docker-compose up`, `pytest tests/scaffold/` pass

**Phase 0b: Evidence spine schemas** (within L0)
- Migrations: users, tenants, consent_records, source_sessions, source_objects, source_lineage_edges, storage_objects, analysis_jobs, model_attempt_artifacts
- packages/coaching-schema: EvidenceItem, ClaimEvidenceRef, CoachingClaim, CoachingFinding, ReportEnvelope, QualityCheck (TS types + JSON Schema)
- Support label enum + canonical 6 values
- First Coach Card quality gate skeleton
- Gate: All L0 IT tests for schemas + lifecycle pass

**Phase 0c: Privacy and Riot disclaimer surfaces** (within L0)
- Basic auth placeholder
- Privacy/delete control endpoints (shells, not full implementation)
- Export request shell
- Riot disclaimer in product surfaces
- Gate: All L0 compliance test scaffolds pass

**Phase 1a: Riot read path + raw snapshots** (within L1)
- Riot account profile lookup (RSO + manual_preview)
- Match list import + raw snapshot storage
- Match detail / timeline storage
- Gate: L1 IT tests for raw snapshots + match normalization

**Phase 1b: Derived metrics + review windows** (within L1)
- Narrow derived metrics (CS phase, death-before-objective, gold-spend windows, item completions)
- Evidence items for deaths/objectives/items/CS
- Candidate review-window selector (deaths, objective setup, resets, farm-drop, major swings)
- Ranked ADC filter
- Gate: L1 derived-metric IT tests + review-window heuristic UTs

**Phase 2a: Timeline candidate claim generation** (within L2)
- Deterministic candidate claims (death timing, objective timing, CS phase, gold spend)
- Reject candidates requiring visual/hidden info (compatibility matrix from §8.2)
- Source receipt assembly
- Gate: L2 candidate-claim UTs

**Phase 2b: Timeline Coach Card synthesis** (within L2)
- OpenAI Responses API integration (Structured Outputs) with prompt versioning
- Validator chain (JSON Schema → claim/evidence compatibility → role/rank fit → actionability → positive evidence → prioritization → final prose → publication)
- Persist to coaching_findings, coaching_claims, claim_evidence_refs, finding_evidence_refs
- Quality status: pass / needs_revision / limited_data / fail
- Gate: L2 IT tests for end-to-end Coach Card pass / limited_data / fail paths

**Phase 2c: Coach Card UI + habit handoff** (within L2)
- Coach Card page UI (verdict, primary habit, reviewed moment, evidence drawer)
- 90-second readability path validation
- Habit commitment CTA → Current Habit shell (report-embedded only at L2; persistent at L4)
- Gate: L2 E2E + UX tests pass

**Phase 2.5a: Entitlement scaffolding** (within L2.5a)
- subscription_entitlements, usage_events, report_entitlement_snapshots tables
- Internal feature flags for Free / Core / VOD depth
- Free Coach Memo / Core Habit Coach formats
- Missing-evidence copy primitives
- Gate: L2.5 entitlement IT tests

**Phase 3A: VOD/replay contract** (within L3A — partly parallelizable with L3B)
- Replay/VOD asset, render-job, analysis-job, segment models
- `.rofl` upload + fallback video upload UI
- Signed upload flow with private object storage
- Render status APIs and host-portable lease contract
- VOD segment model + evidence_items extension for video evidence
- Deletion synchronously revokes signed URLs / share links / VOD-derived evidence
- Gate: L3A contract tests + IT tests for state machines (replay_assets, vod_assets, segments)

**Phase 3B: Replay render canary** (within L3B — partly parallelizable with L3A)
- Server-side render orchestration
- Render worker pool / environment plan (one platform/region first)
- Capability registration + lease + heartbeat
- Render failure enum + user-visible message mapping
- Server-side `.rofl` launch + selected-window render control
- WebM/MP4 upload + alignment confidence
- Patch rollover test
- Gate: L3B IT/E2E tests; render canary success-rate metrics (gates downstream L3.5)

**Phase 3.5: Visible packaging** (within L3.5 — gated on L2.5a + L3A + L3B)
- Missing-evidence CTAs backed by real states
- Locked-preview components (after Free Coach Memo + render canary mature)
- Provisional review-unit copy mapping to future paid VOD credits
- Upgrade language ("proof, precision, continuity, controlled follow-up")
- Gate: L3.5 UX tests + unlocked/locked state behavior

**Phase 4: Mistake memory + habit attempts** (within L4)
- mistake_patterns, mistake_pattern_occurrences, practice_habits, habit_attempts, user_feedback_on_findings tables
- Promotion thresholds (1.40 watchlist, 2.20 active, current_focus selection)
- Pattern normalization for 5 ADC beta patterns
- Habit attempt across next 3 ranked games
- Manual-preview gate (subjects must NOT be memory-eligible)
- Gate: L4 parametric promotion tests + L4 IT tests for habit attempts

**Phase 5: Monetization** (within L5 — gated on L2.5a + L3.5 maturity)
- review_credits, vod_credit_ledger, billing_records, Stripe integration
- Credit refund/restoration for failed jobs
- Billing UI with disclosures
- Gate: L5 billing IT tests + Stripe contract tests

**Phase 6: Controlled chat** (within L6 — gated on L4)
- Minimal chat tables + scope resolver
- Match-specific reviewed-evidence retrieval first, then scoped memory
- Citation verifier before assistant messages stored
- Active-match lockout
- Gate: L6 chat retrieval IT tests

**Phase 7-11: Defer to subsequent pipeline runs**
- L7 role expansion (jungle), L8 native capture (entry-criteria gated), L9 full VOD review, L10 full chat, L11 auto-capture
- Strategy should describe these as "future phases" with their entry criteria but NOT enumerate beads — too speculative until L0-6 complete

### Step 3: Verify Output

After `/spec-to-strategy` completes:
- [ ] Strategy file exists at `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md`
- [ ] Phase order table covers L0 through at least L6 in detail
- [ ] L7-L11 are described with entry criteria but not enumerated phase-by-phase
- [ ] Each phase has explicit gate criteria referencing TDD test IDs
- [ ] Cross-layer concerns (evidence spine, lifecycle, quality gates, compliance) are documented as standing concerns
- [ ] Parallelization opportunities are called out (L3A ‖ L3B; L0a ‖ L0c after Phase 0b lands)
- [ ] Expected bead count per phase is estimated (used by step 07 to size beads)
- [ ] Strategy is < 1000 lines (it's a routing table, not a re-spec)

### Step 4: Follow-Up Pass (Sub-Optimization)

> Send this as a follow-up message in the same session.

ULTRATHINK these strategy-specific questions:

1. **Did the strategy preserve PLAN.md's "Layer 0-5 coherence gate" (line 5207)?** This rule says L0-5 work must NOT implement L6+ functionality (no full chat, no native capture, no full VOD). The strategy must include a CHECKPOINT at the end of every L0-5 phase that runs the layer-isolation test (T-CC-CC-* tests verifying forbidden tables don't exist). Without this checkpoint, a single L4 bead could accidentally touch chat code and silently leak L6 surface area into L4.

2. **Did the strategy treat L3A and L3B as truly parallelizable?** They have different external dependencies — L3A is contract/storage/state machines (no external render env needed); L3B needs an actual render-capable host. If the strategy makes L3B sequentially follow L3A, it serializes them unnecessarily. They CAN be in flight at the same time as long as L3.5 waits for both. Verify the parallel-with column says "L3A ‖ L3B".

3. **Manual-preview ↔ RSO upgrade path**: PLAN.md says manual_preview is OK for prototype but RSO required for production saved features. There's a phase-level question: when does the system FLIP from manual_preview-acceptable to RSO-required? Is it a Layer milestone or a Section-3.6 launch gate? The strategy must call out this transition explicitly. If left ambiguous, beads in L4 will be unsure whether to allow manual_preview test fixtures for memory tests.

4. **OpenAI Responses API dependency**: All coaching synthesis depends on OpenAI Responses API. This is a SINGLE external dependency that gates L2, L3B (vod_confirmed synthesis), L4 (memory-citing prose), L6 (chat answers), L9, L10. The strategy should call out "OpenAI integration is a horizontal dependency — first prompt-versioning + cassette infrastructure happens in L2 and is reused throughout. Updates to OpenAI structured outputs require regression of all dependent layers."

5. **Render worker host class is non-portable**: per ADR-005.5 / ADR-013, the renderer runs on a specialized host. Most CI environments cannot host a real render worker. The strategy must allocate an "infra phase" within L3B that procures the render host and validates it BEFORE the L3B coding work starts. If strategy treats "render worker host" as just another ticket, beads will block waiting for infra. Hoist it into a pre-phase.

6. **The 9 L8 entry criteria**: PLAN.md says L8 (native capture) starts only after specific criteria are met. The strategy should describe the L8 ENTRY GATE as a meta-phase: "L8.0: Verify all 9 L8 entry criteria pass against the live L0-7 system. If any fails, L8 work cannot start." Without this, future agents may speculatively start L8 work and leak forbidden surface area.

7. **Checkpointing the first external beta scope**: PLAN.md defines the first external beta as L0-4 (with optional L5 monetization later). The strategy should have an EXPLICIT phase boundary marker: `=== FIRST EXTERNAL BETA SCOPE ENDS HERE ===` between L4 and L5. This makes clear what ships to users vs what's later. Without this marker, the project could overshoot the beta and ship L6+ features prematurely.

8. **Schema versioning across layers**: §8.2.1 lists schema versions (`report_schema_version`, `finding_schema_version`, etc.). Each layer that changes a schema must bump the version. The strategy should call out: "Layer N must bump {schema_version} for {schemas} when it changes them." If left implicit, beads may forget to bump versions and break consumers.

9. **Quality gate validator placement order (§9.8)**: The order matters: deterministic gates BEFORE LLM evaluator gates BEFORE publication. The strategy should treat the validator chain as a CROSS-LAYER concern that L2 builds, L3B extends (vod_confirmed gates), L4 extends (memory-eligibility), L6 extends (chat retrieval/answer). The strategy must document this evolution so each layer's beads know they're modifying a shared validator chain.

10. **Sub-optimization mechanical check**: count phases. If you have <12 phases for L0-L6 work, you've under-decomposed (L0 alone has 3 sub-phases). If you have >25, you've over-decomposed (will create too many beads). Aim for 12-18 phases through L6.
