# Pre-Prep: Integrate Coaching Engine, AI Quality, Mistake Memory, And Chat Feedback

## Freshness Guard - 2026-05-08

This pre-prep now runs against an implemented monorepo, not a docs-only plan. Before integrating review feedback, read `lol-coach-product-pipeline/audit-report-batch-12.md` and `docs/plan-hub/status/lol-coach-product.yaml` so you do not overwrite current audit-fix context or reintroduce stale Phase 0a/greenfield assumptions.

Use this after receiving the reviewer response generated from `planmaxer/active/handoffs/handoff-coaching-ai-quality.md`.

Review doc path: `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/coaching_engine_quality_review_report.md`

## Step 1: Pre-Prep Research

Read, in this order:

1. `AGENTS.md`
2. `PLAN.md`
3. `planmaxer/active/handoffs/handoff-coaching-ai-quality.md`
4. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/coaching_engine_quality_review_report.md`

Build a precise mental model of:

- Timeline-only vs VOD-confirmed coaching.
- The Coach Card structure and quality requirements.
- OpenAI Responses API structured-output pipeline and validators.
- Finding prioritization, positive feedback, rank/role calibration, and report caps.
- Mistake pattern promotion, habit attempts, and user feedback.
- Scoped reviewed-game chat, retrieval filters, citations, and refusal/qualification rules.

Section-level edit surface:

- Primary: `PLAN.md` sections 2, 8.2-8.6, 9, 10.4-10.6, 14.3-14.6, ADR-006, ADR-007, ADR-008, ADR-009, ADR-011, section 16 Layers 2/4/6/9/10, section 17 Coaching/Mistake Memory/Controlled Follow-Up MVP, and section 19.
- Shared: sections 1, 3, 4, 5, 7, 8.1, 10, 12, 13, 18, and 20 only where quality or evidence wording must stay consistent.

Do not delete files. Do not create implementation scaffolding. Edit `PLAN.md` in place.

## Step 2: Feedback Integration

Use the reviewer response at:

`/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/coaching_engine_quality_review_report.md`

For each recommendation, classify it as:

- `accept`: improves coaching specificity, evidence calibration, quality gating, memory accuracy, or chat grounding.
- `partial`: useful but too detailed for current layer or needs narrower versioning.
- `reject`: enables generic advice, uncited claims, hidden-information guessing, live coaching, teammate shaming, or weak evidence promotion.
- `defer`: belongs to full VOD/full chat/future AI Mastery, not early reviewed-moment loop.

Integration rules:

- Keep one primary habit dominant.
- Keep positive feedback evidence-backed.
- Require VOD for visual claim classes before major findings.
- Keep chat evidence-scoped and source-deletion-aware.
- Keep model output structured and validated before publication.
- Do not let `limited_data` findings promote durable active patterns by themselves.

Expected edits:

- Define the minimal Layer 2 Coach Card generation and evaluation contract.
- Define the Layer 3 VOD observation-to-finding contract.
- Tighten primary finding and habit prioritization.
- Add explicit model failure modes and validator/evaluator checks.
- Refine mistake-memory thresholds and disputed-finding behavior.
- Strengthen chat schema, citation verification, and refusal/qualification rules.

## Step 3: Fresh-Eyes Optimization

After editing, reread touched sections and check:

- Can a timeline-only Coach Card be useful without making visual claims?
- Is VOD-required evidence enforced in schema, prompts, validators, and quality gates?
- Does every pass report include an evidenced positive and one measurable habit?
- Are report caps maxima, not targets?
- Can weak/stat-inferred findings overpromote memory by volume?
- Does chat retrieve match-specific evidence before longitudinal memory or generic knowledge?
- Are hidden-information, teammate intent, active-match, and alternate-MMR requests handled consistently?

Fix contradictions with small targeted edits.

## Step 4: Sync Pass

Update any affected summaries:

- ADR-006, ADR-007, ADR-008, ADR-009, ADR-011.
- Layers 2, 4, 6, 9, and 10.
- Section 17 implementation checklist.
- Section 18 open questions.
- Section 19 quality bar.
- Section 20 value thesis.

Run targeted `rg -n` searches for "quality", "habit", "positive", "limited_data", "chat", "retrieval", "hidden", "VOD", and "evidence" to catch stale wording.
