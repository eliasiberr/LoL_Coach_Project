# AI LoL Coach — Spec Validation Fresh-Eyes Audit

> **Pattern B — Optimize Spec.** PLAN.md was structurally annotated in step 01. This audit catches drift, gaps, and structural issues that step 01 missed.

## Your Mission

You are performing a comprehensive fresh-eyes audit of `PLAN.md` after step 01 added FR IDs and Appendix A. The product/architecture decisions are settled — your job is to verify the **structural scaffolding** is complete, consistent, and trustworthy enough for the TDD/strategy/beads steps to mechanically depend on it.

This is the master plan for an AI League of Legends Coach: a web-first product that takes a `.rofl` replay → renders selected windows server-side → produces evidence-grounded Coach Cards → tracks habit attempts across later games. 12 build layers, 13 ADRs, 22 sections, ~6210 lines.

**You are reading, analyzing, and improving an existing document — not writing code, not changing product decisions.**

---

## What To Read (Do This First)

### The Document to Audit (TARGET)
```
/Users/elias/Desktop/LoL_Coach_Project/PLAN.md  — Master spec, post-step-01 (READ FULLY)
```

### Verify Against
```
/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md                                          — Project conventions
/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/holistic-pass.md                  — Recent coherence pass
/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/                          — All 4 review reports
/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml           — Pipeline manifest with FR-CC list
/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/01-validate-spec.md     — What step 01 was supposed to do
```

### Quality Bar
PLAN.md *itself* is the quality bar. The plan has been through `/planmaxer` once and is internally consistent. Step 01 added IDs but did not change content. Your audit verifies the IDs add up.

---

## Think Independently

Don't just check that step 01 ran. Ask whether step 01 produced something the TDD/strategy can actually consume.

### 1. FR ID Mechanical Coverage

Run these greps and verify counts:
```bash
grep -c "^- \*\*\[FR-" /Users/elias/Desktop/LoL_Coach_Project/PLAN.md       # IDs at line start
grep -oE "FR-§[0-9.A-Z-]+-[0-9]+" /Users/elias/Desktop/LoL_Coach_Project/PLAN.md | sort -u | wc -l  # unique FR-§
grep -oE "FR-ADR-[0-9]+-[0-9]+" /Users/elias/Desktop/LoL_Coach_Project/PLAN.md | sort -u | wc -l    # unique FR-ADR
grep -oE "FR-§16-L[0-9.A-Z]+-[0-9]+" /Users/elias/Desktop/LoL_Coach_Project/PLAN.md | sort -u | wc -l  # unique FR per layer
```

Cross-check against Appendix A:
- Per-section counts in Appendix A's table must match grep counts
- Layer counts must match the per-layer table
- Total at the top of Appendix A must equal sum of per-section counts

If any cell of Appendix A is wrong, fix it.

### 2. Hidden Constraints In Prose

Step 01 mostly IDed bullet points. Constraints buried in narrative paragraphs may have been missed. Walk these high-density-prose sections specifically:

- **§1.0 Platform Strategy** (lines 56-108) — has narrative "What the web app can support" / "What the browser should not do directly" / "What the backend/cloud replay renderer must support" lists that are testable but might not have FRs
- **§3.5 Enforceable Post-Game Boundary** (lines 495-554) — defines what the system MUST and MUST NOT do during active matches. Each "must not" is a separate test.
- **§4.6 Data Minimization, Retention, And Derived Data** (lines 716-766) — privacy/deletion rules in prose form
- **§9.1 Analysis Levels** (lines 2918-3008) — Level 1/2/3/4 capabilities buried in long bullet lists
- **§10.6 Full VOD Review Depth Standard** (lines 3748-3818) — depth contract embedded in long prose

For each, verify every distinct testable assertion has an FR. If any are missing, ADD them in a second pass.

### 3. ADR ↔ Section Cross-References

Each ADR is supposed to be reflected in normative sections. Spot-check:

- **ADR-001 (Post-Game Coaching Only)**: Should appear as a constraint in §3.5 (boundary) AND §9.9 (chat refusal) AND §14 (service layer lockout). Does each of those sections cite or restate ADR-001? If not, the cross-cutting test FR-CC-001 has weak coverage.
- **ADR-005.5 (ROFL replay rendering is first-class)**: Should drive §10 (VOD pipeline), §14.4.1 (replay render worker), and §16-L3B (render canary). Are all three sections internally consistent with ADR-005.5?
- **ADR-007 (Claim support labels required)**: Should drive §8.2 (finding schema), §9.8 (quality gates), and the canonical enum list. Are the 6 canonical values exactly the same in §8.2 and §9.8? Any drift?
- **ADR-008 (Mistake Memory is core)**: Should drive §8.4 (mistake memory model), §9.7 (mistake memory engine), and §16-L4. Three places. Verify the promotion thresholds (e.g., `2.20` weighted score for active pattern) match across all three.
- **ADR-013 (Python, Supabase, Railway, OpenAI Responses API)**: Should drive §6 (architecture), §14 (services), §16-L0 deliverables. Verify nothing in §16-L0 contradicts ADR-013 (e.g., L0 doesn't accidentally name Bun/Node for the API).

Identify any contradictions. The plan went through holistic-pass once but may have residual drift.

### 4. Cross-Cutting Constraints (FR-CC-001 .. FR-CC-010)

The pipeline manifest defines 10 cross-cutting constraints. For EACH:

| FR-CC | Where it should be tested in the plan |
|---|---|
| FR-CC-001 — post-game only | §3.5, §9.9, §14.x active-match lockout, §16-L0 source_session state machine |
| FR-CC-002 — no Riot keys client-side | §3.6 launch gate, §4.1 Riot Web APIs, §6 architecture, §14.1 API service |
| FR-CC-003 — tenant isolation | §6 architecture, §8.1 (tenant_id on every private table), §9.8 quality gates, §14 services |
| FR-CC-004 — synchronous deletion-aware retrieval | §3, §4.6, §7.1 evidence spine, §8.1 source lifecycle, §9.8 chat retrieval, §10 VOD deletion |
| FR-CC-005 — manual-preview no durable features | §4.2 RSO, §8.1 user_riot_account_links / user_match_subjects flags, §9.7 promotion gates |
| FR-CC-006 — active-match lockout at service layer | §3.5, §9.9, §14 |
| FR-CC-007 — evidence spine universal | §7.1, §8.2, §9.8, §10 (VOD writes to same model) |
| FR-CC-008 — canonical support labels only | §8.2, §9.8, plus an explicit "no legacy names" rule |
| FR-CC-009 — quality gates block publication | §8.3, §9.8, §14.3 |
| FR-CC-010 — replay-rendered VOD ≠ player-POV | §8.2 compatibility matrix, §9.8 quality gates, §10 |

For each constraint, grep for the constraint text or the FR-CC ID. If a section is supposed to enforce the constraint but doesn't reference it, the gap will silently leak into the TDD/beads. Note any gap; add cross-reference text where needed.

### 5. Layer Independence vs Layer Coupling

The strategy step depends on knowing which layers have hard dependencies on which others. Verify the dependency graph in Appendix A's "By Build Layer" table:

- **L0 → L1, L2, L3A, L4** all depend on L0 schemas
- **L1 → L2** L2 needs match_participants and review_windows from L1
- **L2 → L4** L4's mistake_pattern_occurrences cite findings/claims from L2
- **L3A and L3B can be parallelized** but L3.5 needs both
- **L4 → L6** chat retrieves from mistake patterns + findings
- **L5 → depends on L2.5+L3.5** (entitlements + visible packaging)
- **L7 (role expansion) is gated on L4** stability, not just L2
- **L8 (native capture) entry criteria are gated on L3B+L4 outcomes** — the entry criteria are themselves FR'd in §16-L8

Open the layer table in Appendix A. Are the dependencies ACCURATE? If you see "L4 depends on L2" but the actual L4 deliverables also need L1's `user_match_subjects`, the dependency is incomplete. Update.

### 6. State Machine Coverage

Open §10.0 VOD State Model (lines 3431-3516). Five state machines: replay_assets, replay_render_jobs, vod_assets, vod_analysis_jobs, segments. Count states and transitions:

- replay_assets: 9 states
- replay_render_jobs: 14+ states
- vod_assets: 9 states
- vod_analysis_jobs: 13+ states
- segments: 8 states

Each state machine has terminal/error states. Each transition is potentially testable. Did step 01 ID the transitions, or only the state names? The TDD needs FRs to bind to. If transitions weren't FR'd, add a note in Appendix A explaining how the TDD should reference them (e.g., "transitions are tested via state-name pairs from §10.0; no FR-IDs needed if Appendix A cross-references the state machine").

### 7. Schema Migration Boundary Table (§8.1 lines 1383-1392)

This table is the single most important coverage artifact for layer-by-layer testing. It tells you exactly which tables migrate at which layer and which tables MUST NOT migrate yet. Every cell is a testable constraint:

- "Layer 0 production migrations: users, tenant primitives, …" — that's a testable constraint per migration
- "Layer 1 must not migrate: durable memory, private history chat" — that's a testable constraint (a Layer 1 audit must verify these tables are absent)

Did step 01 give this table proper coverage? If it only IDed the surrounding prose, the per-cell constraints are uncoverable. Add `[FR-§8.1-NNN]` annotations to each cell, or add a sub-table in Appendix A that explicitly lists `(layer, table, migrate_status, FR-id)` rows.

### 8. The 6 Canonical Support Labels And 7 Evidence Scopes

These enums are the project's most-cited values. They appear in §8.2, §8.3, §9.7, §9.8, §10. Drift between sections is catastrophic. Run:

```bash
grep -nE "vod_confirmed|timeline_supported|local_log_supported|stat_inferred|knowledge_based|limited_data" /Users/elias/Desktop/LoL_Coach_Project/PLAN.md
grep -nE "evidence_scope.*(timeline|derived_metric|replay_world_vod|replay_player_fog_vod|uploaded_player_pov_vod|local_log|knowledge)" /Users/elias/Desktop/LoL_Coach_Project/PLAN.md
```

Verify:
- All 6 support labels appear consistently — no `confirmed_from_vod`, `supported_by_timeline`, `inferred_from_stats` legacy variants
- All 7 evidence scopes appear consistently
- The compatibility matrix in §8.2 (lines 2409-2422) uses ONLY the canonical names

If any legacy name appears, that's a bug and an FR — fix and add `FR-§8.2-NNN: Legacy support-label names must not be persisted or exposed.`

### 9. The "Riot post-game-only" Rule Surfaces (FR-CC-001)

This is the single most important compliance constraint. It must be enforced at:
- Product UX (§1, §3, §12)
- API service (§14.1)
- Worker pipelines (§14.3, §14.4)
- Chat (§9.9, §14.6)
- Coach Card / report quality gate (§9.8)
- Source session state machine (§7.1, §8.1)
- Chat retrieval (§9.8 chat retrieval row, §14.6)
- Native capture (§16-L8 active-match UI restriction)

For each surface, verify the constraint is restated AND has an FR. The cumulative test budget for this constraint should be ~10 FRs distributed across these sections. If only 2-3 sections mention it, coverage is weak.

### 10. The 90-Second Readability Path (§9.8)

The plan says reports should pass a "90-second readability path". This is an actual user-facing test. The FRs there should describe the test as:
- Coach verdict visible near top (FR)
- One primary habit visible near top (FR)
- At least one positive visible without opening shelf (FR)
- Dense charts not required to understand main recommendation (FR)

Did each get its own FR? If consolidated into one FR, the TDD will write one giant test instead of four targeted UI tests. Split if needed.

---

## Drift Checklist

- [ ] Every spec section has at least one FR ID
- [ ] No FR ID is duplicated (each appears exactly once across PLAN.md)
- [ ] Appendix A counts match grep counts within ±0
- [ ] All 13 ADRs have FR-ADR-NNN-N IDs
- [ ] All 15 build layers have FR-§16-L{N}-NNN IDs
- [ ] All 6 canonical support labels appear unchanged in §8.2 and §9.8
- [ ] All 7 evidence scopes appear unchanged
- [ ] FR-CC-001 through FR-CC-010 are referenced (not just defined) in the relevant sections
- [ ] §8.1 layer migration boundary table has per-cell FR coverage or explicit Appendix A cross-ref
- [ ] §10.0 state machines have transition coverage (FRs or Appendix A cross-ref)
- [ ] §9.8 validator/evaluator checklist has per-row FRs
- [ ] §3.6 launch compliance gates ALL have FRs (these are non-negotiable)
- [ ] No legacy support-label names (`confirmed_from_vod`, `supported_by_timeline`, `inferred_from_stats`) exist anywhere
- [ ] No content was removed or reworded — only ID prefixes added
- [ ] Bump metadata header reflects the audit pass

---

## Follow-Up Pass (Run After Fixes)

> After making your audit fixes, send this as a follow-up message in the same session.

Re-read your fixes. Then ULTRATHINK these:

1. **Did your fixes introduce any duplicate FR IDs?** Re-run `grep -oE "FR-[§A-Z0-9.-]+-[0-9]+" /Users/elias/Desktop/LoL_Coach_Project/PLAN.md | sort | uniq -d`. Output should be empty.

2. **Re-open §16-L4 (Mistake Memory)**. Step 01 should have IDed every deliverable. Cross-reference with §8.4 (Mistake Memory Model) — every promotion threshold (1.40, 2.20, etc.) should be testable. Are those numbers FR'd anywhere? If not, the TDD can't bind a unit test to "active_pattern threshold = 2.20".

3. **Re-open §9.8 quality gates**. The "Required checks for `pass`" section has ~30 bullets. Did each one get an FR? Spot-check: `Does not label a claim vod_confirmed unless the VOD actually supports it.` — find this line, confirm it has an FR like `FR-§9.8-NNN`. The downstream beads need this hook to write the per-claim validator.

4. **Re-read the planmaxer review reports**. The four reviews (product wedge, evidence spine, coaching engine, replay rendering) gave specific feedback. Does the plan REFLECT each piece of feedback? Did your audit catch any feedback that's referenced in the holistic-pass but not actually applied to the plan? If yes, that's a real drift gap — flag it as a follow-up issue, do NOT fix in-place (this audit is structural-only).

5. **Open Appendix A's "Hard Constraints" sub-table**. Confirm each FR-CC-001 through FR-CC-010 is referenced AT LEAST 3 times in the plan body. If FR-CC-NNN is defined in the appendix but never cited from a section bullet, the constraint is effectively orphaned and the TDD won't know to test it cross-section.

6. **Manual Riot ID prototype scope (§4.2 + §8.1 + §9.7)**: This restriction has ~7 distinct rules. Open all three sections and count how many distinct FRs cover the manual-preview restriction. Should be ≥5 across the three sections. If concentrated in one section, the cross-section coverage is weak.

7. **Final mechanical check**: Pick 5 RANDOM FR-IDs from your Appendix A table. For each, grep PLAN.md and confirm:
   - The ID appears EXACTLY once
   - The bullet/sentence it precedes is testable (you can imagine what the test asserts)
   - The bullet is in the section the ID claims (e.g., `FR-§9.8-007` is actually in §9.8)
