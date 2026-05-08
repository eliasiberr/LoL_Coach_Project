# AI LoL Coach — TDD Fresh-Eyes Audit

## Freshness Guard - 2026-05-08

This is a historical TDD optimization handoff. It may still be useful for auditing the TDD, but its greenfield framing is no longer current. The repo now has implemented monorepo code, tests, Beads, and an active Batch 12 `audit-fix` lane.

## Your Mission

You are performing a comprehensive fresh-eyes audit of the TDD created in step 03. The TDD is **SOT #2** — every layer's beads will mechanically reference test IDs from this document. Drift here corrupts the entire pipeline.

This product is the AI League of Legends Coach (web-first, replay-rendered Coach Cards across 12 build layers). The TDD must let any agent answer: "what tests must pass for layer N to be considered done?" without re-reading PLAN.md.

**You are reading and improving an existing document, not writing tests.**

---

## What To Read (Do This First)

### The Document to Audit (TARGET)
```
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md         — TDD (created in step 03) — READ FULLY
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md   — Bootstrap doc — READ FULLY
```

### Verify Against (SOURCE OF TRUTH)
```
/Users/elias/Desktop/LoL_Coach_Project/PLAN.md                                  — SOT #1, validated spec with FR IDs and Appendix A
/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml — Pipeline manifest
/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md                                — Project conventions
```

### Codebase (historical greenfield framing - verify against live code)

Current spec/TDD metadata to cross-check:

- Total PLAN body FRs: 2,423.
- Cross-cutting FRs: 10.
- Total FRs covered by the current TDD: 2,433.
- Total current TDD test IDs: 2,725.
- Test ID distribution by kind: CC 289, CT 121, E2E 22, IT 314, PERF 87, SEC 208, UT 1,208, UX 476.
- Test ID distribution by layer: CC 220, L0 412, L1 143, L2 564, L2.5 64, L3A 315, L3B 188, L3.5 20, L4 211, L5 223, L6 158, L7 7, L8 80, L9 68, L10 31, L11 21.
- State-machine families to audit: `source_sessions`, `replay_assets`, `replay_render_jobs`, `vod_assets`, `vod_analysis_jobs`, `vod_segments`, future native/local capture session states, credit/review-unit states, mistake-pattern states, and report quality statuses.
- Appendix A layer mapping covers L0, L1, L2, L2.5, L3A, L3B, L3.5, L4, L5, L6, L7, L8, L9, L10, L11. Verify TDD tests and strategy gates preserve these dependency edges.

---

## Think Independently

Don't audit format. Audit the TDD's *ability to drive correct beads*.

### 1. Coverage Matrix Mechanical Check

The TDD should have a coverage matrix near the top mapping FR-IDs to test IDs. Run:

```bash
# Extract FR IDs from PLAN.md Appendix A
grep -oE "FR-[§A-Z0-9.-]+-[0-9]+" /Users/elias/Desktop/LoL_Coach_Project/PLAN.md | sort -u > /tmp/plan_frs.txt

# Extract FR IDs cited in TDD
grep -oE "FR-[§A-Z0-9.-]+-[0-9]+" /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md | sort -u > /tmp/tdd_frs.txt

# Anything in plan but not in TDD?
comm -23 /tmp/plan_frs.txt /tmp/tdd_frs.txt
```

The output of `comm -23` should be EMPTY. If it isn't, those FRs are silent gaps. Open the TDD and add tests for them.

Conversely, check for orphan tests:
```bash
# Test IDs in TDD
grep -oE "T-L[0-9.A-Z]+-[A-Z]+-[0-9]+|T-CC-[A-Z]+-[0-9]+" /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md | sort -u > /tmp/tests.txt
```
For each test ID, verify it has at least one FR reference in its description.

### 2. Cross-Cutting Constraint Coverage

For each FR-CC-NNN (the 10 cross-cutting constraints), count test IDs:

```bash
for cc in FR-CC-001 FR-CC-002 FR-CC-003 FR-CC-004 FR-CC-005 FR-CC-006 FR-CC-007 FR-CC-008 FR-CC-009 FR-CC-010; do
    n=$(grep -c "$cc" /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md)
    echo "$cc: $n references"
done
```

Each FR-CC should appear in tests in MULTIPLE layers. Specifically:
- FR-CC-001 (post-game only) — should appear in L0, L1, L2, L3A, L3B, L4, L6 tests
- FR-CC-003 (tenant isolation) — should appear in EVERY layer's IT class
- FR-CC-004 (deletion sync) — should appear in L0 schema test, L2 finding test, L3 VOD test, L4 memory test, L6 chat test
- FR-CC-007 (evidence spine) — should appear in L2, L3B, L4 tests
- FR-CC-010 (replay-world ≠ POV) — should appear in L3B and L9 tests

If any FR-CC has <3 references, coverage is too narrow.

### 3. Test ID Schema Sanity

Verify the test ID convention is consistent:
- Layer prefix: `T-L0-`, `T-L1-`, `T-L2-`, `T-L2.5-`, `T-L3A-`, `T-L3B-`, `T-L3.5-`, `T-L4-`, `T-L5-`, `T-L6-`, `T-L7-`, `T-L8-`, `T-L9-`, `T-L10-`, `T-L11-`, plus `T-CC-` for cross-cutting
- Kind: `UT` (unit), `IT` (integration), `E2E` (end-to-end), `CT` (contract), `CC` (compliance), `UX` (user-experience), `PERF`, `SEC`
- Number: zero-padded ordinal within (layer, kind)

Run `grep -oE "T-[A-Z0-9.-]+-[A-Z]+-[0-9]+" tdd | sort -u | wc -l` — should equal the unique test ID count.

Spot-check 10 random test IDs:
- Are they unique?
- Does each have a clear "what it asserts" sentence?
- Does each name the file/path it expects (e.g., `services/api/tests/integration/test_source_lifecycle.py::test_synchronous_retrieval_disable`)?
- Does each have a FR-ID reference?

### 4. State Machine Transition Coverage

§10.0 of PLAN.md defines five state machines:
- replay_assets (9 states)
- replay_render_jobs (14+ states)
- vod_assets (9 states)
- vod_analysis_jobs (13+ states)
- segments (8 states)

Each state machine has explicit transition arrows. Each transition is testable as a service-layer call. Verify the TDD has a parametrized test class for each state machine that walks every transition.

The render job in particular has these tricky transitions:
- `worker_preflight → rendering` (preflight must verify replay-control readiness)
- `rendering → artifact_uploading` (artifact must pass checksum)
- `* → needs_supported_environment` (alternate state, capability-based routing)
- `* → needs_user_fallback_video` (alternate state, capacity-based)
- `leased → failed_retryable` vs `leased → failed_final` (retry semantics)
- `* → cancel_requested → cancelled` (user cancel path)
- `* → source_deleted` (deletion cascade — every state must handle this)

If the TDD only tests "happy path" (created → rendering → completed), the alternate/error states will silently break in prod. Verify every transition has a test.

### 5. Bootstrap Reproducibility

Open `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md`. Walk through it as if you are an agent that just landed in this repo with NO prior context. Ask:

- Can I get Postgres running? Is the `infra/docker/docker-compose.yml` schema described, or just hand-waved?
- Can I run migrations scoped to Layer N? The bootstrap must describe the alembic command pattern and the layer→migration-revision mapping.
- Can I bring up a mock render worker for L3B tests without a real Windows host? The bootstrap should describe the contract-test approach (likely a Python `pact` test or a fakerendererworker fixture).
- Can I run E2E Playwright tests against the local web app? Is the seed-data CLI described?
- Can I run the OpenAI cassette replay deterministically? Where do cassettes live? How are new cassettes recorded?
- Can I run only L2 tests? The pytest marker layout should be `pytest -m layer-2` or `pytest tests/layer_2/`. State the convention.

If any of these is unclear, the TDD's downstream beads will produce confused agents. Fix the bootstrap.

### 6. Greenfield-Specific TDD Requirements

Because this started greenfield, the TDD must include LAYER 0 tests that verify the SCAFFOLDING itself:

- Test that `pnpm install` succeeds at repo root
- Test that `uv sync` succeeds in `services/api/`, `services/workers/`, and `services/replay-renderer/`
- Test that Alembic migrations apply cleanly from empty to L0 head
- Test that the empty Next.js shell renders a placeholder page
- Test that the empty FastAPI app responds to `/health`
- Test that pgvector is enabled (or note it's deferred to Layer 6)
- Test that `packages/coaching-schema` exports the canonical TypeScript types AND emits JSON Schema for Python validation

If the TDD jumps straight to L0 evidence-spine tests without verifying the scaffold, the L0 beads will fail mysteriously. Greenfield needs scaffold tests.

### 7. Quality Gate Order Test

Per §9.8 lines 3343-3361, validators run in a SPECIFIC ORDER:

1. source_eligibility (deterministic gate)
2. evidence_normalization
3. candidate_claim_generation (programmatic heuristics)
4. model_structured_output (JSON Schema/Pydantic)
5. claim/evidence_compatibility (deterministic matrix)
6. timestamp_alignment
7. role/rank_fit (programmatic + evaluator)
8. actionability
9. positive_evidence
10. prioritization
11. final_prose (LLM evaluator + lint)
12. publication (DB transaction)
13. memory_eligibility (post-publish)
14. chat_retrieval (per-query)
15. chat_answer (per-response)

The order matters: if `claim/evidence_compatibility` ran AFTER `final_prose`, the LLM could generate text using a claim that should have been blocked. The TDD must have an IT test that verifies this order — likely by injecting a per-stage hook that records the call order, then asserting against the expected sequence.

### 8. Riot Compliance Boundary Test (Critical)

Per §3.5, the system has a hard boundary: NO live coaching. Verify the TDD has:

- An exhaustive negative-test class: every endpoint that COULD return coaching content is hit while a session is in `created | ingesting | unfinalized` state
- Each must return HTTP 4xx with a `not_yet_post_game` error code
- Worker scheduler must NOT pick up a job for an unfinalized session
- Chat retrieval must EXCLUDE rows where `source_session.state` not in `(post_game_eligible, processing, published)`

If the TDD has only one or two compliance tests, that's insufficient. This is the legal exposure surface — coverage must be exhaustive.

### 9. The 9 Layer 8 Entry Criteria Test

§16-L8 lines 5617-5628 lists 9 entry criteria for Layer 8 (native capture). The TDD should have:

- A meta-test that runs each entry criterion as a separate check
- Output: a YAML file showing pass/fail for each criterion
- Used to gate L8 work — agents working on L8 beads must run this test first

Without this gate, the strategy could allow L8 work to start prematurely and the launch compliance gates fail.

### 10. Performance Targets (§16 First External Beta)

PLAN.md lists performance targets:
- First Coach Card generation: "Fast enough for an interactive beta. Async job is acceptable."
- Web report page: <2s from warm backend/cache
- Riot import: respect Riot rate limits
- VOD processing: async, cost-bounded, resumable
- Chat answers: cited and scoped before clever

Each is testable with a PERF-class test:
- `T-L2-PERF-001`: Coach Card generation P50/P95 latency
- `T-L2-UX-001`: Report page LCP < 2s on warm backend
- `T-L1-IT-NNN`: Riot rate limit handling — back-off on 429, retry with idempotency key
- `T-L3A-PERF-NNN`: VOD job recoverable mid-render (kill worker, restart, segment-level resume)

If the TDD lacks PERF/UX-class tests, the beta success criteria are unverifiable.

---

## Drift Checklist

- [ ] Every FR ID in PLAN.md Appendix A maps to ≥1 test ID
- [ ] Every test ID traces to ≥1 FR ID (or FR-CC for cross-cutting)
- [ ] Coverage matrix is at the TOP of the TDD (not buried mid-document)
- [ ] Test ID schema is documented and consistent
- [ ] All 5 state machines have exhaustive transition coverage
- [ ] All 10 FR-CC-NNN have ≥3 test references each
- [ ] Quality gate order test exists
- [ ] Manual-preview gate test class exists with DB constraint + service gate coverage
- [ ] Source-deletion cascade IT test exists, walks 5+ derivation levels
- [ ] Replay-world VOD vs uploaded-player-POV VOD distinction is tested
- [ ] Layer 0-5 coherence gate enforcement test exists (verify L8-L11 tables don't exist before their layer)
- [ ] L8 entry criteria meta-test exists
- [ ] PERF/UX class tests exist for the Coach Card 90-second readability path
- [ ] Bootstrap document is reproducible from a clean checkout
- [ ] Bootstrap describes mock render worker for L3B contract tests
- [ ] OpenAI cassette tape replay strategy is described
- [ ] CI tier mapping (per-PR vs nightly vs pre-release) is documented
- [ ] No greenfield scaffold tests are missing from L0
- [ ] The "no test ID renumbering" stability rule is documented

---

## Follow-Up Pass (Run After Fixes)

> After making your fixes, send this as a follow-up message in the same session.

ULTRATHINK these — TDD-specific risks:

1. **Did your fixes introduce circular FR↔test dependencies?** A test that asserts "FR-A holds" but uses fixtures that themselves test FR-A creates a tautology. Re-walk every test you added/edited.

2. **Are the integration tests actually integration tests?** Per `AGENTS.md`-style discipline, IT tests must hit a real Postgres, real Redis, real MinIO. If the TDD has tests labeled `IT` that mock Postgres, that's a smell — they're really UTs. Re-classify or fix the test plan.

3. **Did you add tests that depend on libraries not yet chosen?** The worker queue is "Celery, Dramatiq, or RQ; choose one during scaffold". The TDD should NOT prescribe Celery-specific test fixtures until the scaffold makes the choice. If your fixes assume a specific queue lib, parameterize or generalize.

4. **OpenAI Responses API coverage**: Did the TDD specify how to handle the structured-output cassette evolution? If OpenAI changes the Responses API schema, all cassettes break. The TDD should describe a cassette-version-bump protocol — an explicit `pytest` flag like `--rewrite-cassettes` and how that flows through CI.

5. **Per-layer test isolation**: Open the bootstrap. Can you run L2 tests WITHOUT L1 tables existing? L2 needs L1 schemas (`matches`, `match_participants`, etc.). The bootstrap must describe how to bring up "L0 + L1 + L2 schemas" but NOT L3+. If isolation isn't possible, the per-layer beads will need shared fixtures.

6. **The single most important test in this entire TDD**: identify it. Spec drift candidates: source-deletion cascade IT, evidence-spine universality property test, post-game lockout exhaustive negative test. Pick one. Verify it is HIGHLY visible in the TDD (top section, marked CRITICAL, has its own dedicated subsection). If a reader could miss it, fix the doc structure.

7. **Greenfield-specific risk**: Beads will be implemented sequentially across many sessions. Each session's agent will read the TDD fresh. Is the TDD self-contained enough that a fresh agent can pick up at L4 without re-reading PLAN.md? If the TDD says "see PLAN.md §8.4 for thresholds" instead of EMBEDDING the thresholds, agents will skip the cross-read. Verbatim embed all decision-relevant content per `/beads-from-sources` discipline.

8. **Mistake memory thresholds parametric test (FR-§8.4-NNN, FR-§9.7-NNN)**: PLAN.md gives exact numbers (1.40 watchlist, 2.20 active, occurrence weight table). A parametric test should walk:
   - 10 synthetic occurrence histories
   - Each with mixed support_label distributions
   - Assert promotion outcomes per the weight table

   If the TDD has ONE test like "test_pattern_promotion" instead of a parametric matrix, it'll mask edge cases. Force a parametric matrix.

9. **Quality gate retry behavior (§9.8 retry section)**: Each retry path is testable:
   - Missing evidence refs → retry attachment → if still missing → downgrade
   - Missing positive observation → search same-match positives → if none → mark limited_data
   - Live-advice violation → fail; require prompt/schema correction

   These are state-machine-like flows. Each must have an IT test.

10. **Final readability check**: Hand the TDD to a fresh agent and ask "give me 3 tests you would write for FR-§9.8-007". Can they answer in 60 seconds without reading PLAN.md? If not, the TDD's per-FR description is too thin.
