# AI LoL Coach — Completion Audit

## First Action

Invoke the `/bead-completion-audit` skill.

---

## Your Mission

Deep-read the spec, TDD, and codebase for the AI League of Legends Coach implementation. Find EVERY gap between what the spec requires and what's actually implemented in the code. Create fix beads for gaps. Do NOT execute the fixes — just create and scope.

This audit runs **after a milestone of execution** — typically at the end of a layer or at the end of the first external beta (L4 phase end).

---

## Source Documents

```
/Users/elias/Desktop/LoL_Coach_Project/PLAN.md                                  — SOT #1 — Walk EVERY FR ID. Verify implementation.
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md      — SOT #2 — Verify EVERY test ID exists in code with correct assertions
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md — SOT #3 — Verify phase gate criteria are met
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md — Bootstrap — Verify env matches what bootstrap describes
/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md                                — Project conventions
```

### Codebase (THE IMPLEMENTATION — read deeply)

By this point, the codebase exists. Walk:

```
/Users/elias/Desktop/LoL_Coach_Project/apps/web/                  — Next.js implementation
/Users/elias/Desktop/LoL_Coach_Project/services/api/              — FastAPI implementation
/Users/elias/Desktop/LoL_Coach_Project/services/workers/          — Worker implementation
/Users/elias/Desktop/LoL_Coach_Project/services/replay-renderer/  — Render orchestration (if past L3B)
/Users/elias/Desktop/LoL_Coach_Project/packages/coaching-schema/  — Shared schema
/Users/elias/Desktop/LoL_Coach_Project/packages/shared/           — Shared TS types
/Users/elias/Desktop/LoL_Coach_Project/packages/ui/               — Shared UI
/Users/elias/Desktop/LoL_Coach_Project/infra/docker/              — Docker Compose
/Users/elias/Desktop/LoL_Coach_Project/services/api/alembic/versions/ — Migrations
```

### Key test files
```
/Users/elias/Desktop/LoL_Coach_Project/services/api/tests/        — Python tests
/Users/elias/Desktop/LoL_Coach_Project/apps/web/tests/            — TS tests
/Users/elias/Desktop/LoL_Coach_Project/packages/coaching-schema/tests/  — Schema tests
/Users/elias/Desktop/LoL_Coach_Project/services/replay-renderer/tests/  — Render contract tests
```

---

## Audit Methodology (Driven By `/bead-completion-audit`)

The skill provides the canonical methodology. This handoff supplies feature-specific checks beyond the generic.

### Per-FR Audit

For EVERY FR ID in PLAN.md Appendix A:

1. Find the FR in PLAN.md (by ID)
2. Find the bead(s) that own the FR (by grepping bead descriptions)
3. Open the file(s) the bead claims to have produced
4. Verify the implementation matches the FR
5. Run the bead's test ID(s) — they must pass
6. If gap: create a fix bead `lolc-bug-AC-{FR-ID}` with:
   - Spec source (verbatim FR)
   - Current implementation snippet (with file:line)
   - What's wrong
   - Acceptance criterion (test ID)
   - Disposition: fix-inline OR new-feature-bead

### Per-Test Audit

For EVERY test ID in the TDD:

1. Find the test in the codebase (`grep -r "T-L2-IT-042" tests/`)
2. Verify it EXISTS and is run by CI
3. Run the test in isolation — it must pass
4. Verify the test ASSERTS what the TDD says it asserts (not just `assert True`)
5. If gap: fix bead

### Per-Layer Migration Boundary Audit

§8.1 lines 1383-1392 defines what tables migrate per layer. After Layer N completes:
- Run a SQL introspection query: `SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'`
- Compare against the layer's "production migrations" cell — every table in the cell must exist
- Compare against the layer's "must not migrate yet" cell — none of those tables may exist yet
- If gap: fix bead

### Quality Gate Chain Audit

§9.8 defines the 15-stage validator chain `FR-§9.8-066` through `FR-§9.8-080`. By Layer 2 completion:
- All 15 stages must be implemented as a chain
- The CHAIN ORDER must match the spec
- Each stage must be testable in isolation (per gate-stage IT test)
- Removed/skipped stages must throw at runtime (not silently no-op)

### Cross-Cutting Constraint Audit (FR-CC-001 .. FR-CC-010)

For each cross-cutting constraint, walk the codebase:

**FR-CC-001 (post-game only)**:
- Search for any endpoint/handler that could return coaching content
- For each, verify it checks `source_session.state in (post_game_eligible, processing, published)` BEFORE returning content
- Negative test: hit each endpoint with a session in `created`/`ingesting`/`unfinalized` state — must reject
- If any endpoint lacks the gate, file fix bead

**FR-CC-003 (tenant isolation)**:
- Search for SQL queries that read user-scoped data
- For each, verify `WHERE tenant_id = :tenant_id` is present (or join through tenant-scoped parent)
- Verify the API middleware sets tenant context
- If any query is unscoped, file CRITICAL fix bead

**FR-CC-004 (deletion sync)**:
- Find the source-deletion handler
- Verify it sets `retrieval_disabled_at` SYNCHRONOUSLY before returning
- Verify retrieval functions check `retrieval_disabled_at` before returning data
- Run a SOAK test: insert source, derive 5 levels, delete, query each — all retrieval-disabled
- If any level lacks the check, file CRITICAL fix bead

**FR-CC-005 (manual-preview no durable)**:
- Search for inserts to `mistake_pattern_occurrences`, `coach_chat_threads`, `share_links`, paid history
- For each, verify a check rejects manual_preview subjects
- File fix beads for any unchecked path

**FR-CC-007 (evidence spine universal)**:
- Find every coaching_finding insert
- Verify it has at least one coaching_claim
- Verify each claim has at least one primary claim_evidence_ref (unless support_label = limited_data)
- File fix beads for any incomplete structure

**FR-CC-008 (canonical labels only)**:
- `grep -rn "confirmed_from_vod\|supported_by_timeline\|inferred_from_stats" /Users/elias/Desktop/LoL_Coach_Project/{apps,services,packages}/`
- Should return zero results
- If any match, file CRITICAL fix bead — these are forbidden legacy values

**FR-CC-010 (replay-world ≠ POV)**:
- Find the support_label assignment for VOD evidence
- Verify the compatibility matrix (§8.2 lines 2409-2422) is enforced
- A claim about camera-awareness must not be `vod_confirmed` from `replay_world_vod` evidence
- File fix beads for any incorrect mapping

### Beta Success Criteria Audit (After L4)

PLAN.md §16 first external beta has explicit success criteria. After L4 phase completes, verify:
- Coach Card completion path works end-to-end
- Habit activation captured
- Replay proof: `.rofl` upload + render works for current patch
- Evidence trust labels surface correctly
- Second-session behavior tracked
- Habit attempt classification (`succeeded`, `repeated`, `not_observed`, `unclear`, `needs_vod`) is recorded
- Quality feedback (`useful`, `wrong`, `too_generic`, `needs_video`, `not_actionable`) is collected

If any beta success criterion is not measurable in the live system, file a fix bead.

### Documentation Audit

After implementation:
- Does AGENTS.md still reflect reality? (e.g., stack guidance should describe the current implemented stack)
- Does PLAN.md §6 architecture diagram match actual repo layout?
- Is the FR coverage matrix in PLAN.md Appendix A still accurate?
- Do AGENTS.md, PLAN.md, status handoffs, and generated prompts avoid stale greenfield/no-app-code language after `apps/`, `services/`, `packages/`, `infra/docker`, migrations, and test suites exist?
- Are intentional placeholders, mock-only paths, synthetic test helpers, and in-progress beta surfaces named as such instead of being described as live product behavior?
- Explicitly fail documentation reality if primary guidance reintroduces phrases such as "the project has no app code yet", "Recommended stack from PLAN.md", "Proposed Repository Shape", or "Current state: greenfield".
- If drift, file documentation fix beads (lower priority)

---

## Disposition For Each Gap

For every gap found:

1. **FIX INLINE** — small, isolated; assign as a fix bead with `audit-fix` label, P1 priority, current sprint
2. **NEW FEATURE BEAD** — represents a missed feature that wasn't beaded; create as full feature bead with full spec/TDD embedding, P1, current sprint
3. **DEFER** — out of scope OR blocked on infrastructure; record in `audit-deferred.yaml` with reason

Never silently leave a gap. Either fix it or document the defer.

---

## Output

A fix-bead set in beads + an audit report:

```
/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/audit-report-batch-12.md
```

Audit report contents:
- Total FRs walked: N
- Total tests walked: N
- FR gaps: N (list)
- Test gaps: N (list)
- Cross-cutting constraint violations: N (CRITICAL list)
- Migration boundary violations: N (list)
- Beta success criteria not measurable: N (list)
- Fix beads created: N (with IDs)
- Deferred items: N (with reasons)
- VERDICT: COMPLETE | PARTIAL | CRITICAL_GAPS

VERDICT logic:
- COMPLETE = 0 critical violations, 0 cross-cutting violations, 0 first-external-beta success-criterion gaps
- PARTIAL = some non-critical FR gaps, can ship with documented limitations
- CRITICAL_GAPS = any FR-CC violation, any migration boundary violation, any compliance gate missing — DO NOT SHIP

---

## Follow-Up Pass

> After creating all fix beads, send this as a follow-up message in the same session.

Re-read the fix beads you created. ULTRATHINK these:

1. Are they specific enough? Each fix bead must name the file:line OR the missing implementation, NOT "implement X correctly".

2. Does each fix bead reference the right spec section AND TDD test IDs? If a bead just says "fix tenant isolation in /api/coach", that's vague. It should say "Add `WHERE tenant_id = :tenant_id` to query in `services/api/app/routers/coach.py:42` per FR-CC-003 / T-L2-IT-019".

3. Could an agent implement each fix from the bead description ALONE (no extra context)?

4. Is the acceptance criteria CONCRETE — not "fix this" but "add field X of type Y to struct Z, add migration `0042_xxx.sql`, ensure `T-L2-IT-019` passes"?

5. **Are there silent gaps you DIDN'T find?** Pick 5 random FRs and re-walk them now. If you find any new gaps, file fix beads.

6. **Did you check the cross-cutting constraints exhaustively?** A single missed FR-CC violation can mean Riot compliance failure. Re-grep for legacy support-label names. Re-check tenant_id on every SQL query.

7. **Did you check the OpenAI integration?** Cassettes, prompt versioning, structured-output schema validation. The implementation could pass tests but use a stale Responses API schema.

8. **Render canary metrics**: if the audit happens after L3B, verify the canary success metrics are actually instrumented and recorded. Render success rate, queue age, alignment confidence — these must surface in a dashboard or YAML file the team monitors.

9. **The single most catastrophic latent bug candidate**: a finding published with a deleted source. Verify by inserting → finding → deleting source → trying to render the finding's report. Must fail cleanly. If the report renders with stale data, file CRITICAL fix bead.

10. **Final verdict**: state COMPLETE / PARTIAL / CRITICAL_GAPS at the bottom of the audit report. The user uses this to decide whether to proceed to step 13 (execute fix beads) or stop and reassess.
