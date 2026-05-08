# Pre-Prep: Integrate Evidence Spine, Data Model, Privacy, And Riot Compliance Feedback

## Freshness Guard - 2026-05-08

This pre-prep now runs against an implemented monorepo, not a docs-only plan. Before integrating review feedback, read `lol-coach-product-pipeline/audit-report-batch-12.md` and `docs/plan-hub/status/lol-coach-product.yaml` so you do not overwrite current audit-fix context or reintroduce stale Phase 0a/greenfield assumptions.

Use this after receiving the reviewer response generated from `planmaxer/active/handoffs/handoff-evidence-compliance.md`.

Review doc path: `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/evidence_spine_compliance_review_report.md`

## Step 1: Pre-Prep Research

Read, in this order:

1. `AGENTS.md`
2. `PLAN.md`
3. `planmaxer/active/handoffs/handoff-evidence-compliance.md`
4. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/evidence_spine_compliance_review_report.md`

Build a precise mental model of:

- Riot post-game-only boundary and future active-match state machine.
- Manual Riot ID preview vs verified account linking.
- Raw source snapshots, normalized facts, derived metrics, evidence items, coaching findings, reports, memory, and chat chunks.
- Source labels, confidence, known/inferred/unknown, and claim-level evidence.
- Retention, deletion propagation, retrieval disabling, share links, and privacy controls.

Section-level edit surface:

- Primary: `PLAN.md` sections 3, 4, 7.1, 8, 8.2-8.6, 9.8, 9.9, 12.8, 14, 15, 16, and 17.
- Shared: sections 1, 2, 5, 10, 13, 18, 19, and 20 only where compliance/evidence terminology must stay consistent.

Do not delete files. Do not create alternate schema files unless explicitly asked. Edit `PLAN.md` in place.

## Step 2: Feedback Integration

Use the reviewer response at:

`/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/evidence_spine_compliance_review_report.md`

For each recommendation, classify it as:

- `accept`: improves enforceability, privacy, auditability, or compliance.
- `partial`: right direction but too broad for the layer or needs simpler wording.
- `reject`: weakens evidence discipline, live-boundary enforcement, tenant isolation, deletion propagation, or Riot compliance.
- `defer`: valid for later layers but not for Layer 0-4.

Integration rules:

- Treat `PLAN.md` as source of truth unless the user explicitly says a newer spec supersedes it.
- Preserve durable `coaching_findings`, user-facing `evidence_items`, and `finding_evidence_refs`.
- Keep PUUID canonical and Riot ID display as `gameName#tagLine`.
- Keep Riot API keys server-side only.
- Keep manual lookup as unverified prototype preview.
- Keep chat retrieval scoped by `user_id`, explicit allowed match/source sets, source status, quality status, deletion status, and tier.
- Standardize source-label naming if the reviewer recommends it. If labels change, update every affected section and examples.

Expected edits:

- Clarify Layer 0-4 table boundaries.
- Resolve source-label naming inconsistencies.
- Add claim-level evidence structure if a single finding can contain mixed evidence strengths.
- Strengthen deletion propagation for report JSON, model artifacts, chunks/embeddings, VOD clips, share links, and memory occurrences.
- Make manual Riot ID preview restrictions enforceable in product/data terms.
- Add minimal source-state fields needed before later native/local capture.

## Step 3: Fresh-Eyes Optimization

After editing, reread touched sections and check:

- Can every major claim be traced to evidence refs?
- Are source labels consistent in schema examples, UI labels, ADRs, and quality gates?
- Is source deletion behavior specific enough to implement?
- Can manual lookup accidentally create durable ownership-dependent features?
- Are active/unfinalized sessions excluded from report generation, chat retrieval, and model context?
- Are privacy rights available regardless of paid tier?
- Are raw inputs, derived metrics, evidence, findings, reports, memory, and chat chunks still distinct?

Fix contradictions with small targeted edits.

## Step 4: Sync Pass

Update any affected summaries:

- ADR-001, ADR-007, ADR-010, ADR-012.
- Section 16 layer deliverables.
- Section 17 implementation checklist.
- Section 18 open questions.
- Section 19 quality bar.

Run targeted `rg -n` searches for old label names, "manual Riot ID", "deletion", "retrieval", "source_label", and "active match" to catch stale wording.
