# AI LoL Coach — Beads Fresh-Eyes Audit

## Your Mission

Audit the beads created in step 07. Beads are the executable units of the implementation pipeline. Every bead must be **self-contained**, **traceable to spec/TDD**, and **independently verifiable**. Drift here causes agents to ship features that miss spec requirements.

This product spans L0-L11. Expect 120-180 beads. Your job: verify each one is sharp.

---

## What To Read

### The Beads (TARGET — audit EVERY bead, not a sample)
```bash
br list --json                                              # full inventory
br show lolc-task-L0-101 --json                             # individual bead detail
```

### Verify Against
```
/Users/elias/Desktop/LoL_Coach_Project/PLAN.md                                  — SOT #1
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md      — SOT #2
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md — SOT #3
/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml — Pipeline manifest
/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md                                — Project conventions
```

---

## Audit Methodology

### 1. Per-Bead Mechanical Audit

For EVERY bead (run `br list --json | jq -r '.[].id'` and iterate):

```bash
br show $BEAD_ID --json | jq '
  {
    title: .title,
    type: .type,
    priority: .priority,
    has_spec: (.description | contains("## Spec Source")),
    has_tdd: (.description | contains("## TDD Source")),
    has_ac: (.description | contains("## Acceptance Criteria")),
    has_verify: (.description | contains("## How to Verify")),
    has_phase: (.description | contains("## Phase")),
    references_FR: (.description | test("FR-[§A-Z0-9.-]+-[0-9]+")),
    references_T: (.description | test("T-L[0-9.A-Z]+-[A-Z]+-[0-9]+|T-CC-[A-Z]+-[0-9]+"))
  }
'
```

Every bead must have ALL of:
- `has_spec: true`
- `has_tdd: true`
- `has_ac: true`
- `has_verify: true`
- `has_phase: true`
- `references_FR: true`
- `references_T: true`

If any bead misses any of these, fix it.

### 2. FR Coverage Across All Beads

Generate the union of all FR references in beads:
```bash
br list --json | jq -r '.[].description' | grep -oE "FR-[§A-Z0-9.-]+-[0-9]+" | sort -u > /tmp/bead_frs.txt
grep -oE "FR-[§A-Z0-9.-]+-[0-9]+" /Users/elias/Desktop/LoL_Coach_Project/PLAN.md | sort -u > /tmp/plan_frs.txt
comm -23 /tmp/plan_frs.txt /tmp/bead_frs.txt > /tmp/missing_frs.txt
wc -l /tmp/missing_frs.txt
```

Output should be empty (0 lines). If not, those FRs have no bead — silent gaps.

### 3. Test ID Coverage Across All Beads

```bash
br list --json | jq -r '.[].description' | grep -oE "T-L[0-9.A-Z]+-[A-Z]+-[0-9]+|T-CC-[A-Z]+-[0-9]+" | sort -u > /tmp/bead_tests.txt
grep -oE "T-L[0-9.A-Z]+-[A-Z]+-[0-9]+|T-CC-[A-Z]+-[0-9]+" /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md | sort -u > /tmp/tdd_tests.txt
comm -23 /tmp/tdd_tests.txt /tmp/bead_tests.txt > /tmp/missing_tests.txt
wc -l /tmp/missing_tests.txt
```

Should be 0. If not, there are tests without owning beads — find which test, find the right bead (or create a new bead).

### 4. Dependency Graph Sanity

```bash
br list --json | jq '.[] | select(.dependencies | length > 0) | {id, deps: .dependencies}' > /tmp/dep_graph.json
```

Spot check 10 random beads:
- Does the dependency align with the strategy's phase predecessors?
- L2 beads should depend on L0 schemas + L1 read path beads
- L4 beads should depend on L2 finding/claim beads
- L6 beads should depend on L4 mistake-memory beads
- L3.5 beads should depend on L2.5a + L3A + L3B beads

Find any cyclic dependencies:
```bash
# bv may help here
bv --robot-insights | jq '.Cycles'
```

Should report no cycles.

### 5. Phase ↔ Bead Mapping

For each phase in the strategy, count beads:
```bash
# Example: count Phase 2b beads
br list --label phase-2b --json | jq 'length'
```

Verify counts match strategy estimates:
- Phase 0a: 5-8 beads
- Phase 0b: 12-20 beads
- Phase 0c: 4-6 beads
- Phase 1a: 6-10 beads
- Phase 1b: 8-12 beads
- Phase 2a: 5-8 beads
- Phase 2b: 10-15 beads
- Phase 2c: 6-10 beads
- Phase 3A: 15-25 beads
- Phase 3B: 12-20 beads
- Phase 4: 10-15 beads

If a phase is grossly over- or under-decomposed, fix.

### 6. Cross-Cutting Compliance Beads

Each FR-CC-NNN should have multiple beads (one per layer where it applies):

```bash
for cc in FR-CC-001 FR-CC-002 FR-CC-003 FR-CC-004 FR-CC-005 FR-CC-006 FR-CC-007 FR-CC-008 FR-CC-009 FR-CC-010; do
    n=$(br list --json | jq "[.[] | select(.description | contains(\"$cc\"))] | length")
    echo "$cc: $n beads"
done
```

Each FR-CC should have ≥3 beads. If only 1-2, the constraint is under-tested.

### 7. Special Beads Audit

These specific beads MUST exist:

- `lolc-task-L8-000-entry-criteria-check` — runs the 9 L8 entry criteria tests
- `lolc-task-L3B-000-procure-render-host` — infrastructure for render worker host
- `lolc-task-L0-cross-001-canonical-support-label-enum` — defines + lints the 6 canonical values
- `lolc-task-L0-cross-002-tenant-isolation-middleware` — global tenant_id enforcement
- `lolc-task-L0-cross-003-source-lifecycle-middleware` — source-deletion-aware retrieval
- `lolc-task-L0-cross-004-active-match-lockout` — service-layer FR-CC-006 enforcement
- `lolc-task-L2-validator-chain-001` — establishes the 13-stage validator chain
- A schema-version-bump bead in L2 (when finding/claim/evidence schemas change)
- A schema-version-bump bead in L3B (when evidence_items gain VOD fields)
- A schema-version-bump bead in L4 (when habit/memory schemas land)

If any are missing, add them.

### 8. Bead Self-Containedness Test

Pick 3 random beads. For each:
- Read ONLY the bead description (don't open PLAN.md, don't open the TDD)
- Can you answer: "what files do I touch? what test runs to verify? what's the exact assertion?"
- If yes, the bead is self-contained.
- If you have to open PLAN.md or the TDD to figure it out, the bead has insufficient verbatim embedding. Fix.

### 9. Verbatim Embedding Check

Sample 5 beads. For each, find the FR-ID in the bead's `## Spec Source` block. Then grep PLAN.md for the same FR-ID. Compare:
- Bead's quoted text
- PLAN.md's actual text

They must be byte-equivalent (modulo formatting). If a bead paraphrases the spec, it'll drift over time.

### 10. Acceptance Criteria Mechanical Test

For each bead, the AC checklist should map 1:1 with TDD test IDs. Spot-check 5 beads:
- Open the bead's `## Acceptance Criteria` checklist
- Each `- [ ]` item should reference a specific test ID
- Each test ID should exist in the TDD

If a bead has fluffy ACs like "implementation looks good" or "tests pass", the AC is too soft.

---

## Drift Checklist

- [ ] Every bead has `Spec Source`, `TDD Source`, `Acceptance Criteria`, `How to Verify`, `Phase` sections
- [ ] Every bead references ≥1 FR ID and ≥1 test ID
- [ ] Every bead has at least one acceptance-criterion checkbox tied to a real test ID
- [ ] FR coverage is 100% (no FRs in PLAN.md without owning beads)
- [ ] Test coverage is 100% (no TDD test IDs without owning beads)
- [ ] No cyclic bead dependencies
- [ ] Phase bead counts are within strategy estimates
- [ ] Each FR-CC-NNN has ≥3 beads across multiple layers
- [ ] L8 entry-criteria meta-bead exists
- [ ] Render-host pre-bead exists
- [ ] Cross-layer middleware beads exist (tenant, lifecycle, active-match, support-label)
- [ ] Schema-version-bump beads exist for L2, L3B, L4
- [ ] No bead description contains "TODO" / "TBD" / "placeholder"
- [ ] Verbatim embedding holds (bead Spec Source quotes match PLAN.md byte-for-byte)
- [ ] Bead dependencies match strategy phase predecessors
- [ ] No bead title is duplicated
- [ ] No bead ID is duplicated
- [ ] Beads use canonical support_label values only (no `confirmed_from_vod` etc.)

---

## Follow-Up Pass

> After making your fixes, send this as a follow-up message.

ULTRATHINK these:

1. **Did your fixes break the dependency DAG?** Adding a dependency could create a cycle. Re-run `bv --robot-insights | jq '.Cycles'`.

2. **Bead title stability**: bead titles will appear in commit messages and Mail thread subjects. If you renamed a bead, every prior reference is stale. The audit should not RENAME beads — it should fix descriptions, ACs, and dependencies. If you renamed any, audit the impact.

3. **Re-run FR coverage check**. After your fixes, the diff should be zero. If it's not, you missed FRs.

4. **L4 mistake-memory promotion threshold beads**: L4 has parametric promotion logic (1.40 watchlist, 2.20 active, occurrence weight table from §8.4). There should be at least 3 beads:
   - One that lands the promotion threshold logic
   - One that lands the occurrence-weight table
   - One that lands the parametric test that walks 10+ synthetic histories
   
   Verify these exist.

5. **L3B render canary success metrics**: L3B's success criteria (render success rate, queue age, alignment confidence distribution) need beads:
   - One bead per metric to instrument
   - One bead for the patch-rollover test
   
   These are gates for L3.5 and L9. If missing, the project will be unable to know when L3B has matured.

6. **Mistake-memory user-feedback recalculation**: Per §8.4, user feedback recalculates promotion scores. There should be a bead `lolc-feat-L4-feedback-recalc` that handles `useful` / `wrong` / `too_generic` feedback affecting future promotions. Verify.

7. **Source deletion as a transactional operation**: deletion must synchronously disable retrieval at every level. There should be a bead testing the SOAK case: insert source → 5 levels of derivation → delete source → query each level → all retrieval_disabled. Verify exists.

8. **Renamed L2.5 → L2.5a/b boundary**: PLAN.md split L2.5 into pre-render (a) and post-render (b). Bead labels and beads should reflect this split. If you have only `layer-2.5` label without the a/b split, fix.

9. **Manual-preview lifecycle**: a bead should land the gate that prevents manual_preview links from being upgraded silently. Verify.

10. **Final mechanical run**: 
    ```bash
    br ready --json | jq 'length'   # ready beads
    br list --status open --json | jq 'length'   # open beads
    ```
    The "ready" count is what an agent picks up first. If the ready count is 0, the dependency graph is wrong (everything is blocked). If it's 50+, dependency wiring is too sparse. Aim for 5-15 ready beads at the start of execution.
