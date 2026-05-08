# Pre-Prep: Integrate Product Wedge, UX, And Packaging Feedback

## Freshness Guard - 2026-05-08

This pre-prep now runs against an implemented monorepo, not a docs-only plan. Before integrating review feedback, read `lol-coach-product-pipeline/audit-report-batch-12.md` and `docs/plan-hub/status/lol-coach-product.yaml` so you do not overwrite current audit-fix context or reintroduce stale Phase 0a/greenfield assumptions.

Use this after receiving the reviewer response generated from `planmaxer/active/handoffs/handoff-product-wedge.md`.

Review doc path: `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/product-wedge-and-roadmap-report.md`

## Step 1: Pre-Prep Research

Read, in this order:

1. `AGENTS.md`
2. `PLAN.md`
3. `planmaxer/active/handoffs/handoff-product-wedge.md`
4. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/product-wedge-and-roadmap-report.md`

Build a precise mental model of:

- The reviewed-moment north star.
- The first-session journey.
- Free Coach Memo, Core Coach, VOD Review Pass, Pro Review Credits.
- The difference between internal prototype, first external beta, monetized beta, chat beta, and native/local capture beta.
- The UX rule that the first screen must feel like a coach notebook, not a stats dashboard.

Section-level edit surface:

- Primary: `PLAN.md` sections 1, 2, 5, 12, 13, 16, 18, 19, 20, and 22.
- Shared: sections 3, 4, 8, 9, 10, 14, and 15 only where product changes require terminology or boundary sync.

Do not delete files. Do not create competing plan variants. Edit `PLAN.md` in place.

## Step 2: Feedback Integration

Use the reviewer response at:

`/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/product-wedge-and-roadmap-report.md`

For each reviewer recommendation, classify it as:

- `accept`: clearly improves the plan without violating project boundaries.
- `partial`: useful but needs narrower scope, layer gating, or wording changes.
- `reject`: conflicts with the north star, Riot boundary, replay protocol, privacy requirements, or layer strategy.
- `defer`: good idea, but belongs after the reviewed-moment loop proves value.

Integration rules:

- Preserve the web-first reviewed-moment wedge unless the reviewer gives a stronger wedge that still satisfies the product thesis.
- Keep optional native/local capture deferred.
- Keep normal `.rofl` UX as web upload plus server-side rendering; manual video upload remains fallback.
- Do not turn Free into a hollow teaser.
- Do not let packaging hide privacy, deletion, export, or a real first habit.
- Convert reviewer suggestions into as-if-always plan language, not changelog language.

Expected edits:

- Tighten the first-session journey if the reviewer finds too many screens or decisions.
- Add acceptance criteria for first external beta and each early package if missing.
- Clarify what belongs in Layer 2 vs Layer 2.5 vs Layer 3 vs Layer 4.
- Remove or defer early UX that distracts from one reviewed moment and one habit.
- Strengthen upgrade copy so missing evidence is explained before payment prompts.

## Step 3: Fresh-Eyes Optimization

After editing, reread the touched sections and check:

- Does the first user experience still show one reviewed moment before broad reports?
- Does the free experience produce a real habit?
- Does every upgrade prompt connect to better evidence, continuity, or follow-up?
- Are dashboard-like sections clearly secondary to the Coach Card and habit?
- Is Layer 3 still replay-rendered selected-window VOD, not full-game VOD or native capture?
- Are monetization surfaces aligned with Riot/free-tier/privacy requirements?

Fix contradictions with small targeted edits.

## Step 4: Sync Pass

Update any affected summary sections:

- Section 16 layer summaries.
- Section 17 implementation checklist.
- Section 18 settled decisions/open questions.
- Section 20 value thesis.
- Section 22 immediate next step.

If terminology changes, sync it everywhere in the touched sections. Run `rg -n` for the changed terms to catch stale wording.
