# AI LoL Coach — Strategy Fresh-Eyes Audit

## Your Mission

Audit the Strategy document created in step 05. The Strategy is **SOT #3** — beads will mechanically derive their phase ordering and dependencies from this document. Drift here causes beads to start in the wrong order, miss dependencies, or stall indefinitely.

This product spans 12 build layers (L0 → L11). The strategy must be a tight routing table, not a re-statement of the spec. Your job: verify that.

---

## What To Read (Do This First)

### The Document to Audit (TARGET)
```
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md  — Strategy (created in step 05) — READ FULLY
```

### Verify Against
```
/Users/elias/Desktop/LoL_Coach_Project/PLAN.md                                     — SOT #1 (focus on §16, §17, §3.6)
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md         — SOT #2 (verify gate criteria reference real test IDs)
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md   — Bootstrap doc
/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml    — Pipeline manifest
/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md                                   — Project conventions
```

---

## Think Independently

### 1. Strategy Is Routing-Table Discipline (No Content Drift)

Read the strategy. Count words/lines. If it exceeds 800-1000 lines, it has likely drifted into re-specifying content. Beads should read PLAN.md for content, TDD for tests, and Strategy ONLY for phase order.

Run a "content drift" check:
- Search the strategy for words like "MUST", "SHOULD", "must not". These suggest acceptance-criteria drift.
- Search for canonical enum values being re-listed (`vod_confirmed`, `timeline_supported`, etc.). The strategy can REFERENCE them but should not RE-DEFINE them.
- Search for schema field names. Strategy should not enumerate schema fields — that's PLAN.md §8.

If you find 5+ AC restatements, the strategy is over-specified. Strip back to phase ordering only.

### 2. Phase ↔ Layer Mapping Completeness

Verify the phase table covers:
- All sub-phases within L0 (scaffold, evidence-spine, privacy)
- All sub-phases within L1, L2, L2.5a, L3A, L3B, L3.5, L4
- L5, L6 at appropriate detail
- L7-L11 referenced as future phases with entry criteria

If a layer is missing a sub-phase that PLAN.md decomposes, the beads for that sub-phase will lack a phase home.

### 3. Gate Criteria Reference Real Test IDs

Each phase has gate criteria like "Phase 2b gates on `T-L2-IT-021, T-L2-IT-022, T-L2-E2E-005`". For each phase:
- Open the TDD
- Verify each cited test ID actually exists
- Verify the cited tests actually test the phase's deliverables

If a gate cites `T-L2-IT-090` but the TDD only has up to `T-L2-IT-085`, the gate is broken. If a gate cites a test that tests an unrelated feature, the gate doesn't actually gate.

### 4. Dependency Graph Is Correct

The dependency graph from manifest.yaml + PLAN.md §16:
- L0 → L1, L2, L3A, L4
- L1 → L2 (matches/match_participants needed for review_windows)
- L2 → L4 (findings/claims must exist for memory promotion)
- L2.5a + L3A + L3B → L3.5 (visible packaging needs both entitlement scaffolding AND render canary success/failure states)
- L4 → L6 (chat retrieves from mistake patterns)
- L4 → L7 (role expansion needs habit loop + memory)
- L3B success metrics → L9 (full VOD review is gated on canary maturity)
- L8 entry criteria (9 specific) → L8
- L8 + L9 → L11

Verify the strategy's phase predecessors match. Spot-check 5 phases — open each one, confirm the predecessor list aligns with PLAN.md.

### 5. Parallelization Opportunities

L3A and L3B are partly parallelizable. L0a (scaffold) and L0c (privacy surfaces) can run in parallel after L0b (schemas) lands. L1a (Riot read path) and L1b (derived metrics) can be partly parallel.

Did the strategy capture these? Run a grep for "‖" or "parallel-with" in the strategy. If only sequential ordering is described, the project will be slower than necessary.

### 6. Cross-Layer Concerns Tracking

These cross-layer concerns must be standing items the strategy tracks across phases:
- **Evidence spine** (L0 schemas → L2 claims/findings → L3B vod_confirmed → L4 memory)
- **Source lifecycle / deletion cascade** (L0 lineage → L1 snapshots → L3A VOD → L4 memory)
- **Quality gate chain** (L2 timeline gates → L3B vod gates → L4 memory eligibility → L6 chat retrieval)
- **Compliance boundary** (FR-CC-001 active-match lockout — every layer)
- **OpenAI integration** (L2 prompt versioning + cassette infra → L3B → L4 → L6)
- **Schema versioning** (every layer that changes a schema must bump the version)

For each, verify the strategy has a "Cross-Layer Concerns" section and lists which phase contributes to which concern. If concerns are mentioned only inside per-layer descriptions, agents will miss the standing-concern aspect.

### 7. First External Beta Boundary Marker

The first external beta is L0-L4 (per PLAN.md line 5165-5202). The strategy should have an explicit textual marker:
```
=== FIRST EXTERNAL BETA SCOPE ENDS HERE — L4 PHASE END ===
=== MONETIZED BETA SCOPE BEGINS — L5 ===
```

This is critical because beads will be processed sequentially and agents need to know where the beta cuts. Without the marker, the team could overshoot.

### 8. The 9 L8 Entry Criteria As A Meta-Phase

PLAN.md §16-L8 lists 9 entry criteria for native capture. The strategy should treat these as an L8.0 meta-phase: "Verify all 9 entry criteria PASS against live L0-7 system. If any fails, L8 work blocked."

If the strategy moves directly into L8 deliverables without the entry-criteria check, the project could start native capture work while compliance gates fail.

### 9. Render Worker Host Pre-Phase

L3B requires a render-capable host (Windows or specialized infrastructure). This is non-trivial infra. The strategy should have a pre-phase L3B.0: "Procure and validate render worker host environment". If treated as just another ticket inside L3B, the rest of L3B will stall waiting for infra.

### 10. Bead Count Estimates Are Reasonable

Each phase should have an expected bead count. Sanity-check:
- Phase 0a (scaffold): 5-8 beads
- Phase 0b (evidence spine): 12-20 beads (one per migration table + one per shared schema)
- Phase 1a (Riot read path): 6-10 beads
- Phase 1b (derived metrics): 8-12 beads
- Phase 2a (candidate claims): 5-8 beads
- Phase 2b (synthesis + validators): 10-15 beads
- Phase 2c (Coach Card UI): 6-10 beads
- Phase 3A (VOD contract): 15-25 beads
- Phase 3B (render canary): 12-20 beads
- Phase 4 (memory + habits): 10-15 beads

Total L0-L4: roughly 110-180 beads. If the strategy estimates 30 or 500, the granularity is off. Push back.

### 11. Phase Naming Stability

Phase names will appear in bead titles, kickoff prompts, push prompts, status YAML. If phases get renamed later, every downstream artifact breaks. The strategy must explicitly state: "Phase names are stable identifiers; only renumber if a phase is genuinely renamed for product reasons."

### 12. Cross-Reference With PLAN.md §17 Implementation Checklist

PLAN.md §17 has a "Initial Implementation Checklist" with planning, scaffold, UX, etc. items. Some are already done (`[x]`), most aren't. The strategy should reflect the OUTSTANDING checklist items (the `[ ]` ones) within the appropriate phases. If §17 items are left orphaned (no phase claims them), they'll never get beads.

---

## Drift Checklist

- [ ] Strategy is < 1000 lines
- [ ] Strategy contains NO acceptance-criteria restatements (no "MUST" / "SHOULD" pronouncements)
- [ ] Strategy contains NO schema field enumerations
- [ ] Every phase has predecessor list, parallel-with list, gate criteria, expected bead count
- [ ] Every gate criterion references a real, existing TDD test ID
- [ ] Every layer L0-L6 has explicit sub-phases
- [ ] L7-L11 are described as future phases with entry criteria, not enumerated bead-by-bead
- [ ] Cross-layer concerns section exists and tracks 5-6 standing concerns
- [ ] First External Beta scope boundary is explicitly marked
- [ ] L8 entry criteria meta-phase is included
- [ ] Render worker host pre-phase is included
- [ ] Schema-version-bump expectation is documented per layer
- [ ] OpenAI integration is treated as a horizontal dependency, not per-layer reinvention
- [ ] Bead count estimates are reasonable (110-180 for L0-L4)
- [ ] Parallelization opportunities are called out (L0a ‖ L0c, L3A ‖ L3B, L1a ‖ L1b)
- [ ] PLAN.md §17 unfinished checklist items are mapped to phases
- [ ] No phase has 0 gate criteria (every phase must be testable as "done")

---

## Follow-Up Pass

> After making your fixes, send this as a follow-up message.

ULTRATHINK these:

1. **Did your fixes leak content into the strategy?** Re-read your edits. If you added "must" sentences or restated schema details, strip them. The strategy is RUNTIME content for beads — it should be tight.

2. **Re-walk the phase dependency graph as a graph, not a table**. Draw it mentally. Are there any cycles? (There shouldn't be — phases form a DAG.) Are there any orphan phases (no predecessor and not at the start)?

3. **Re-count gate criteria per phase**. Some phases will have many (Phase 2b might cite 15 test IDs); some will have few (Phase 0a might cite 3). If any phase has 0 gate criteria, the bead pipeline can't tell when it's done — fix.

4. **Re-check the L4 ↔ L6 boundary**. L6 is "controlled reviewed-moment chat". It depends on L4 because chat must retrieve from mistake patterns. But L4 has its OWN tests gating it. Does the strategy clearly say "L6 begins after L4 phase completion AND L4 patterns have at least N occurrences in fixture data"? Without that, L6 IT tests will hit empty memory tables.

5. **The single most important phase boundary in this entire strategy**: identify it. It's likely the L4 → L5 boundary (first external beta boundary) OR the L3B → L3.5 boundary (visible packaging gates on render canary success). Verify that boundary is highly visible and has tight gate criteria. If not, the user could fail to recognize when the beta ships.

6. **Did the strategy account for the planmaxer review feedback?** The reviews said "split L2.5", "make L4 thinner for external beta", "treat L3B as narrow render proof". Are these reflected in the phase decomposition? If the strategy treats L4 as the full mistake-memory engine instead of the thin habit-attempts variant, that's drift from the reviewer feedback that's already integrated into PLAN.md.

7. **Resource sequencing**: agents working on phases can be different agents (per AgentMail coordination). The strategy should hint at "this phase is large enough to split across 2-3 agents" vs "this phase is small enough for one agent". If everything is sized as "one agent", the project won't parallelize across agents.

8. **OpenAI cost-cap implications**: L2 begins OpenAI usage. Each new layer adds usage. The strategy should note: "L2 establishes OpenAI billing budget tracking; subsequent layers must respect the budget envelope". Without this, the project could blow past the OpenAI budget partway through L4.

9. **L3B render host cost**: render hosts are expensive. The strategy should call this out: "L3B canary runs on a low-concurrency host; full L3B operational scale waits until canary success metrics gate L3.5". If treated as a standard cost line, the team may over-provision.

10. **Final mechanical check**: hand the strategy to a fresh agent and ask "what phase should I work on next?" The agent should be able to answer in <30 seconds by checking phase dependencies and the live status. If they have to re-read PLAN.md to figure it out, the strategy is too thin or too verbose.
