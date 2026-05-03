# AI LoL Coach — Validate Existing Spec for 3-SOT Pipeline

> **Pattern B — Validate Spec (no skill invocation).** PLAN.md is already a fully-formed master plan with sections, ADRs, and 12 build layers. This step does NOT rewrite content; it adds the **structural scaffolding** the downstream TDD/strategy/beads need to verify coverage mechanically.

---

## Your Mission

The AI League of Legends Coach plan at `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` is the canonical spec for the entire product (Layers 0-11). Before downstream tooling (`/spec-to-tdd`, `/spec-to-strategy`, `/beads-from-sources`) can map test IDs and beads to requirements, every requirement needs a **stable, unique, greppable ID** and explicit acceptance criteria.

Your job: pass through the entire 6210-line plan and add the structural scaffolding needed for a 3-SOT pipeline. **DO NOT REWRITE CONTENT.** The plan went through `/planmaxer` and is the authoritative product/architecture/compliance source.

**This is structural editing, not content editing. The product/architecture decisions are settled.**

---

## Source Documents (Read In This Order)

```
/Users/elias/Desktop/LoL_Coach_Project/PLAN.md                                                  — TARGET — READ FULLY (6210 lines)
/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md                                                — Project conventions — READ FULLY (899 lines)
/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/holistic-pass.md                        — Recent cross-plan coherence pass — SKIM
/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/product-wedge-and-roadmap-report.md       — Product wedge feedback already integrated — REFERENCE
/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/evidence_spine_compliance_review_report.md — Evidence/compliance feedback — REFERENCE
/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/coaching_engine_quality_review_report.md  — Coaching engine feedback — REFERENCE
/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/replay_rendering_ops_review_report.md     — Replay/VOD ops feedback — REFERENCE
```

**You are NOT incorporating new feedback. The reviews are already integrated. They exist as context to understand WHY the plan looks the way it does.**

---

## Key Context From The Plan

The plan is structured as a **master multi-layer spec** with these structural elements you must preserve and ID:

- **22 sections** (numbered §1 through §22) covering product strategy, compliance, data sources, subscription, architecture, data model, coaching engine, VOD pipeline, services, ADRs, and build layers
- **13 ADRs** (`ADR-001` through `ADR-013`) — already have stable IDs, leave alone
- **12 build layers** (`Layer 0`, `Layer 1`, `Layer 2`, `Layer 2.5`, `Layer 3A`, `Layer 3B`, `Layer 3.5`, `Layer 4`, `Layer 5`, `Layer 6`, `Layer 7`, `Layer 8`, `Layer 9`, `Layer 10`, `Layer 11`) — already have stable IDs, leave alone
- **Canonical enums** (`support_label`, `evidence_scope`, `verification_level`, `source_kind`, `lifecycle_status`, etc.) — already canonical, do not rename
- **State machines** (replay_assets, replay_render_jobs, vod_assets, vod_analysis_jobs, vod_segments, source_sessions, source_objects)
- **Schema definitions** for 30+ tables (lines 1408-2273) — leave as-is
- **Quality gate matrix** (§9.8 lines 3255-3361) — leave as-is

What's missing structurally:
- **Functional requirement IDs** like `FR-§N-NNN` — ACs are written as paragraphs and bullet lists but lack stable greppable identifiers
- **Acceptance criteria are sometimes buried in narrative prose** — extract into bullet lists where applicable
- **No master coverage index** at the end — TDD will need this to map test IDs to requirements

---

## Step-by-Step Workflow

### Step 0: Read Everything First (MANDATORY)
Read PLAN.md fully (it's large — 6210 lines, you may need to read in chunks). Read AGENTS.md fully. Skim the planmaxer artifacts. **Do not start editing until you've read the whole plan.**

### Step 1: Add Functional Requirement IDs

Use the schema **`FR-§{section}.{subsection}-{N}`** where:
- `§{section}.{subsection}` matches the existing section numbering (e.g., `§1.0`, `§8.2.1`, `§16-L0`, `§9.8`)
- `{N}` is a zero-padded ordinal within that section (`001`, `002`, …)

Examples of how to ID:
- `FR-§1.0-001` — First requirement in §1.0 Platform Strategy ("MVP must be web-first")
- `FR-§3.5-014` — 14th requirement in §3.5 Enforceable Post-Game Boundary
- `FR-§8.2-007` — 7th requirement in §8.2 Report Finding Schema
- `FR-§16-L0-001` — First Layer 0 deliverable (monorepo scaffold)
- `FR-§16-L3B-012` — 12th Layer 3B deliverable

ID strategy:
- Each bullet under "Deliverables", "Rules", "Constraints", "Required checks" etc. that is independently testable becomes one FR
- Multi-part bullets (e.g., a list of "Allowed source labels") count as ONE FR if they're a single enum/contract
- Architecture pictures, narrative paragraphs, and rationale text are NOT FRs — they're context
- ADR statements (the "Decision" section of each ADR) are FRs: ID them as `FR-ADR-{NNN}-{N}`
- Layer-level "Goal" statements are NOT FRs — the deliverable bullets under each layer are
- Where a paragraph contains multiple distinct testable assertions, split into multiple FRs

**Add the ID at the start of the line in bold square brackets**, e.g.:
```
- **[FR-§16-L0-007]** EvidenceItem, ClaimEvidenceRef, CoachingClaim, CoachingFinding, ReportEnvelope, and QualityCheck schemas in `packages/coaching-schema`.
```

**Do not change the wording of the existing bullet.** Only prepend the ID.

### Step 2: Extract Buried Acceptance Criteria

Some sections (especially §3, §9, §10, §15) bury acceptance criteria inside paragraphs. Where the prose says something like "the system must X, otherwise Y", convert into:

```
- **[FR-§N.N-NNN]** {extracted assertion} — AC: {testable criterion}
```

If the existing bullet structure is already clean, do NOT restructure it. Only intervene where ACs are not greppable.

**Bias toward minimal intervention.** If you find yourself rewriting paragraphs, stop — that's not your job here.

### Step 3: Add A Master Coverage Index Section

At the end of PLAN.md (after §22 if it exists, or wherever the last section is), add:

```markdown
---

## Appendix A: Functional Requirement Index

This index is auto-derived during pipemaxxer Batch 1. It exists so the TDD,
strategy, and beads can mechanically verify 100% coverage. Every test ID in the
TDD must reference at least one FR-ID listed here. Every bead must reference at
least one FR-ID.

Total FR count: {N}
Total ADR count: 13
Total layer count: 15 (L0, L1, L2, L2.5, L3A, L3B, L3.5, L4, L5, L6, L7, L8, L9, L10, L11)

### By Section

| Section | FR Range | Count | Notes |
|---|---|---|---|
| §1 Product North Star | FR-§1.0-001 .. FR-§1.4-NNN | {N} | Strategy/positioning |
| §2 Core Product Sections | FR-§2.0-001 .. FR-§2.4-NNN | {N} | Reviewed-moment primitive |
| §3 Riot Compliance Guardrails | FR-§3.1-001 .. FR-§3.6-NNN | {N} | Post-game boundary, launch gates |
| §4 Data Sources | FR-§4.1-001 .. FR-§4.6-NNN | {N} | Riot APIs, RSO, Replay API, retention |
| §5 Subscription Tiers | FR-§5.1-001 .. FR-§5.7-NNN | {N} | Free/Core/VOD/Pro/Mastery |
| §8 Data Model | FR-§8.1-001 .. FR-§8.6-NNN | {N} | Schemas, versioning, mistake memory |
| §9 Coaching Engine | FR-§9.1-001 .. FR-§9.9-NNN | {N} | Quality gates, prioritization, chat |
| §10 VOD Review Pipeline | FR-§10.0-001 .. FR-§10.6-NNN | {N} | State machines, segments, depth |
| §14 Backend Services | FR-§14.1-001 .. FR-§14.7-NNN | {N} | API, workers, render, chat, ops |
| §15 ADRs | FR-ADR-001-001 .. FR-ADR-013-NNN | {N} | 13 architectural decisions |
| §16 Build Layers | FR-§16-L0-001 .. FR-§16-L11-NNN | {N} | 15 layer deliverable lists |

### By Build Layer (cross-reference for strategy)

| Layer | Goal | FR-IDs | Depends on |
|---|---|---|---|
| L0 | Foundation + evidence schema | FR-§16-L0-* | — |
| L1 | Riot match import (ranked ADC) | FR-§16-L1-* | L0 |
| L2 | Timeline Coach Card | FR-§16-L2-* | L0, L1 |
| L2.5 | Internal entitlements + habit shell | FR-§16-L2.5-* | L0, L2 |
| L3A | Selected-window VOD contract | FR-§16-L3A-* | L0, L2 |
| L3B | Replay render canary | FR-§16-L3B-* | L3A |
| L3.5 | Evidence-gap upgrade copy | FR-§16-L3.5-* | L2.5, L3A, L3B |
| L4 | Mistake memory + habit attempts | FR-§16-L4-* | L2 |
| L5 | Subscription packaging | FR-§16-L5-* | L2.5, L3.5 |
| L6 | Controlled reviewed-moment chat | FR-§16-L6-* | L4 |
| L7 | Role expansion (jungle next) | FR-§16-L7-* | L4, L6 |
| L8 | Optional native capture | FR-§16-L8-* | L3B (entry criteria gated) |
| L9 | Full VOD upload review | FR-§16-L9-* | L3A, L3B |
| L10 | Full Ask-the-Coach chat | FR-§16-L10-* | L6 |
| L11 | Auto-capture + full replay automation | FR-§16-L11-* | L8, L9 |

### Hard Constraints (cross-cutting)

These FRs apply across ALL layers and must be tested at every layer boundary:

| Constraint FR | Description | Sections |
|---|---|---|
| FR-CC-001 | Riot post-game-only — no live coaching ever | §1, §3, §9.9, §10, §14 |
| FR-CC-002 | No Riot keys client-side | §3, §4, §14.1 |
| FR-CC-003 | Tenant isolation enforced at DB/service layer | §6, §7, §8, §9, §14 |
| FR-CC-004 | Source-deletion-aware retrieval (synchronous disable) | §3, §4.6, §7, §8, §9, §10, §14 |
| FR-CC-005 | Manual-preview subjects never get durable features | §4.2, §8.1, §9.7 |
| FR-CC-006 | Active-match lockout at service layer (not prompt) | §3.5, §9, §14 |
| FR-CC-007 | Evidence spine: every major claim has finding+claim+evidence | §7, §8.2, §9.8 |
| FR-CC-008 | Canonical support labels only (no legacy names) | §8.2, §9.8 |
| FR-CC-009 | Quality gates block publication, not soft-warn | §8.3, §9.8 |
| FR-CC-010 | replay-rendered VOD ≠ player-POV (claim compatibility matrix) | §8.2, §9.8, §10 |
```

The {N} placeholders are filled in after IDs are added.

### Step 4: Verify And Self-Audit

After IDs are added and the appendix is filled in:

1. Run `grep -c "FR-§" PLAN.md` and `grep -c "FR-CC-" PLAN.md` — confirm count matches the appendix
2. Spot-check 10 random FR-IDs are unique (`grep "FR-§9.8-007" PLAN.md` should match exactly once)
3. Open §16 (build layers) and confirm every "Deliverables" bullet has an FR ID
4. Open §15 (ADRs) and confirm every ADR's "Decision" section has at least one FR-ADR-NNN-N ID
5. Open §3.6 (Launch Compliance Gates) — these are non-negotiable launch gates and MUST all be FR'd
6. Open §9.8 (Report Quality Gates) — every "Required check for `pass`" bullet is an FR

### Step 5: Bump The Plan Version

Add a top-of-file note (right after the ">" metadata at line 4):
```markdown
> Pipemaxxer pass: 2026-05-03 — added FR IDs and Appendix A coverage index for 3-SOT pipeline.
```

---

## Drift Checklist (verify nothing was lost)

- [ ] No bullet was deleted, only prepended with `[FR-...]`
- [ ] No paragraph rewording — content is byte-equivalent except for IDs
- [ ] All 13 ADRs have FR-ADR-NNN-N IDs on their Decision statements
- [ ] All 15 build layers have FR-§16-L{N}-NNN IDs on every deliverable
- [ ] All 6 canonical `support_label` values still appear in §8.2 unchanged
- [ ] All 7 `evidence_scope` values still appear unchanged
- [ ] Appendix A counts add up (per-section + cross-cutting = total)
- [ ] No accidental edits to schema definitions in §8.1 (lines 1408-2273)
- [ ] No accidental edits to state machine diagrams in §10.0
- [ ] Compatibility matrix in §8.2 (lines 2409-2422) is byte-equivalent except IDs
- [ ] Layer 0-5 coherence gate language is byte-equivalent

---

## Follow-Up Pass (Sub-Optimization)

> After IDs are added and the appendix is in place, re-read PLAN.md with fresh eyes — but for STRUCTURAL completeness, not content.

ULTRATHINK these questions:

1. **§3.6 Launch Compliance Gates**: These are the legal/compliance non-negotiables. Open lines 555-572. Did EVERY launch gate get an FR ID? If a gate is missing, the strategy can't enforce it. Spot-check: "Verify Riot policy position for server-side commercial replay-client automation before production" — does this have an ID?

2. **§8.1 Layer Migration Boundary table** (lines 1383-1392): This table defines what tables migrate per layer. The TDD will need to test "Layer 1 must NOT migrate `practice_habits`" — that's testable. Did the cells of this table get FR'd, or just the surrounding prose? If only the prose, the layer-by-layer migration tests have no IDs to bind to.

3. **§9.8 Validator and Evaluator Checklist** (lines 3343-3361): A 13-row table mapping stages to gates. Each row is a separate quality gate. Did each row get an FR ID, or did you ID only the "Required checks for pass" list above it?

4. **§10.0 State machines** (lines 3437-3489): Five distinct state machines. Each STATE TRANSITION is potentially testable. The render job has 14 states. Should the validator-test mapping reference state transitions by name (e.g., `render_planning -> waiting_for_supported_environment`) instead of just FRs? If so, document this in Appendix A so the TDD knows.

5. **§14.4.1 Replay Render Worker** (lines 4503-4673 — 170 lines, the longest single subsection): This is the most operationally complex subsection. Open it. Did it get adequate FR coverage? An incomplete pass here means Layer 3B beads will lack mechanical coverage.

6. **§16 Layer 3B Render beta constraints** (lines 5424-5440): These are CRITICAL — they constrain the canary. "One platform/region first", "Current patch only", "Hard concurrency cap", etc. Each is a separate testable constraint. Did each get an FR?

7. **Cross-cutting FR-CC-001 through FR-CC-010**: These are global constraints. Are they actually mentioned (by FR-CC-N reference) in the relevant per-layer sections? If FR-CC-006 (active-match lockout) is defined globally but not referenced in §16-L1, the strategy may forget to test it at L1.

8. **Manual Riot ID prototype limits** (§4.2, §8.1, §9.7 — three separate places): The plan repeats this constraint in three places. Did all three places get cross-referenced via FR or FR-CC? Risk: the TDD writes three separate test classes, missing the unification.

9. **The forbidden legacy support labels** (§8.2 line 2375): "Legacy source-label names from review drafts must not be persisted or exposed." This is a one-shot constraint — easy to miss. Does it have an FR? If not, the lint rule that prevents `confirmed_from_vod` from re-entering the codebase has no spec hook.

10. **Sample 5 random FR-IDs from your appendix and grep them in PLAN.md.** Do they each appear EXACTLY ONCE? If any appears 0 times, it's broken. If any appears 2+ times, it's duplicated.

If any of these surface gaps, fix them in a second targeted pass. Then verify Drift Checklist again.

---

## Output

The same `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` file, structurally annotated. No new file. No deletion of any content. Bump the metadata header per Step 5.

Expected diff: ~6210 line file gains ~3000-5000 inline `[FR-...]` prefixes and one new ~80-line Appendix A. No other changes.

---

## Key Reminders

- **PLAN.md IS the spec.** You're not creating a new spec doc — you're annotating the existing one in-place.
- **Content is settled.** Don't second-guess product/architecture decisions. Don't "improve" wording. The reviews already happened.
- **Manual edits only.** Per `AGENTS.md`, NO script-based regex transformations on PLAN.md. Use Edit tool on each section. For high-volume sections (e.g., §16 layer deliverables), use parallel subagents per layer.
- **Tenant isolation, source deletion, manual-preview gates, and post-game-only are non-negotiable.** If your edits accidentally weaken any of these in the appendix, fix immediately.
- **The ADR IDs (`ADR-001` through `ADR-013`) and Layer IDs (`L0` through `L11`) already exist.** Don't re-number them. Just reference them in your FR-ID schema.
- **AGENTS.md Rule 0**: "If I tell you to do something, even if it goes against what follows below, YOU MUST LISTEN." If the user gives you a different instruction during execution, follow it.
- **AGENTS.md Rule 1**: NO file deletion without explicit permission. Even if a section seems redundant, don't remove it.
