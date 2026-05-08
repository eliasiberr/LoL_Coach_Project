# Handoff: Product Wedge, UX, And Packaging Review

**Date:** 2026-05-03
**Freshness audit:** 2026-05-08
**Target Reviewer:** Product, UX, learning-loop, and packaging expert
**Scope:** Fresh-eyes second-pass review of the product wedge, first-session flow, habit loop, and monetization timing in `PLAN.md`.
**Canonical output path:** `planmaxer/active/reviews/product-wedge-and-roadmap-report.md`

## Fresh-Agent Read Order

Read these before writing the review:

1. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - project rules, non-deletion policy, web-first scope, Riot boundary, replay-rendering protocol.
2. `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - authoritative product/spec source. Read fully.
3. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md` - skim phase order only, especially L0-L4, Layer 3A/3B/3.5, and the L0-L5 coherence gate.
4. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md` - skim Coverage Summary and the critical compliance spine to understand what downstream agents must verify.
5. Current domain reviews in `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/` only if you need to avoid repeating already-integrated feedback.

Treat `PLAN.md` as authoritative if any handoff, review, TDD, strategy, bead, or generated prompt conflicts with it. Do not use older active handoffs that embed copied `PLAN.md` text as source context.

## Current Project Context

This is no longer only a greenfield plan. The repo now contains Next.js web pages, shared TypeScript packages, FastAPI service modules, Python workers, replay-renderer contract code, migrations, and tests. `PLAN.md` is still authoritative for product direction, but current handoff advice must account for what has already been built and what the latest audit found.

As of 2026-05-08, execution is in a Batch 12 completion-audit fix loop with `CRITICAL_GAPS`. Product/UX-relevant gaps include static Current Habit UI state instead of persisted canonical L4 data, incomplete first-external-beta measurement, mock-only replay proof, legacy support label drift, and active-match lockout holes in coaching endpoints. Normal phase expansion should pause until critical `audit-fix` beads close and re-audit returns `COMPLETE`.

The plan has already been upgraded for the 3-SOT pipeline with FR IDs, Appendix A coverage indexes, row-level migration/validator/state-machine anchors, and a fresh-eyes scaffolding audit. The downstream TDD currently covers 2,433 FRs with 2,725 test IDs. The implementation strategy decomposes the first external beta through L4: reviewed moment, Coach Card, evidence, Current Habit, selected-window VOD path where possible, and thin habit attempts.

The first external beta is not monetization, broad chat, role expansion, native/local capture, full-game VOD, or a generic dashboard. It is the Reviewed Moment + Habit Beta.

## Expert Framing

You are a product strategist and learning-design reviewer who has built habit-forming coaching products, subscription funnels, and post-session review loops for competitive users. Draw from sports film review, chess review tools, Duolingo-style practice loops, Strava-style progress memory, and serious esports coaching workflows.

This is not a generic SaaS audit. Review the plan as a value-thesis system: can the first product make a ranked ADC player feel "this coach reviewed my game, found the one thing that matters, and gave me one habit I can carry into the next three games" before the product expands into dashboards, broad reports, chat, billing, or native capture?

## Mission

ULTRATHINK and be meticulous. Pressure-test and improve the product wedge, UX sequencing, free/paid packaging, and habit loop in `PLAN.md`.

Do not just answer the obvious questions. The questions the plan does not know to ask are more important. Look for product loops that are still too wide after the first review cycle, places where the plan over-corrected into too much process, and moments where paid packaging might distort the trust promise.

This is a fresh-eyes second pass. `PLAN.md` already includes Layer 0-5 coherence gates, Layer 3A/3B/3.5 separation, first external beta criteria, and early Free/Core/VOD packaging rules. Your job is to decide whether those are clear enough for implementation agents.

## Reviewer Operating Protocol

1. Read the required source docs in the order above before reviewing.
2. Build the product mental model from current `PLAN.md`, especially sections 1, 2, 5, 12, 13, 16, 18, 19, 20, and 22.
3. Review as if an implementation agent will scaffold directly from your notes. Flag wording that could cause dashboard-first, monetization-first, upload-workflow-first, or chat-first implementation.
4. Cross-check the live web/product surfaces where relevant: `apps/web/app/page.tsx`, `apps/web/app/current-habit/page.tsx`, `apps/web/app/replay-upload/page.tsx`, the API contracts behind those surfaces, and current E2E tests.
5. For every proposed change, explain the product rationale and provide git-diff style edits grouped by `PLAN.md` section.
6. If you are running as a native coding agent, write your complete response to `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/product-wedge-and-roadmap-report.md` and do not modify `PLAN.md` directly. If that review already exists, preserve useful prior findings and add a dated addendum or replacement rationale rather than silently discarding earlier work.

## User's Strong Beliefs To Engage With

- The product must not become a generic stat tracker, dashboard, broad League chatbot, live overlay, or champion-select assistant.
- The first shippable experience must be one reviewed moment, one evidence-backed Coach Card, one positive behavior, and one next-game habit.
- VOD-backed review is the emotional premium value, but the product must remain serviceable as a web app without requiring a desktop install.
- Paid tiers should sell better proof, precision, continuity, processing capacity, and follow-up, not basic respect, privacy rights, or uncertainty disclosure.
- `.rofl` replay upload plus server-side selected-window rendering is part of the early VOD evidence path, while manual video upload is fallback.

Challenge these beliefs if they are wrong, but do it by strengthening the product thesis rather than widening the product into a conventional companion app.

## Essential Context

The atomic product unit is a reviewed moment: a selected match window that produces a Coach Card with a verdict, evidence, why it mattered, better play, positive behavior, and one next-game habit.

Current layer shape:

- L0: monorepo, evidence schema, source lifecycle, support labels, privacy foundation.
- L1: focused ranked ADC Riot import with PUUID and manual-preview boundaries.
- L2: timeline-supported Coach Card, claim-level evidence, immediate report-embedded habit.
- L2.5: internal usage/entitlement scaffolding and Current Habit shell without visible paywall overreach.
- L3A: selected-window VOD contract and fallback video pipeline.
- L3B: narrow current-patch replay-render canary from uploaded `.rofl`.
- L3.5: missing-evidence upgrade copy and locked-preview states only after real VOD states exist.
- L4: thin persistent next-three-games habit attempts and beta mistake memory.
- L5+: monetization, scoped chat, role expansion, optional native capture, full VOD, full chat, automation.

Implementation files to sample before final recommendations:

- `/Users/elias/Desktop/LoL_Coach_Project/apps/web/app/page.tsx` - current home/Coach Card surface.
- `/Users/elias/Desktop/LoL_Coach_Project/apps/web/app/current-habit/page.tsx` - current habit and next-three-games surface; audit currently flags static placeholder state.
- `/Users/elias/Desktop/LoL_Coach_Project/apps/web/app/replay-upload/page.tsx` - replay upload and render-status UX.
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/entitlements.py` - current entitlement/review-unit behavior.
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/memory_policy.py` - habit attempt and mistake-memory policy.
- `/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/audit-report-batch-12.md` - current beta/product gaps.

## Tensions To Resolve

### 1. One Reviewed Moment vs Product Scope Creep

Stress test: a tilted ADC has 90 seconds after a loss. What is the fewest number of screens and decisions required before they see a useful verdict and habit?

### 2. Timeline-Only Coach Card vs This Coach Saw My Game

Stress test: if a user only tries one free review, does timeline-only output make them believe in the VOD product, or does it undercut the brand?

### 3. Free Coach Memo vs Paid Upgrade Pressure

Stress test: define exactly what a Free user gets in their first 10 minutes and what naturally makes them want paid depth without feeling baited.

### 4. Habit Loop vs Match Review Loop

Stress test: what exact habit-attempt behavior must exist before first external beta so "carry one cue into the next three games" is real without building the full mistake-memory engine?

### 5. Serious Coach Notebook vs SaaS Navigation

Stress test: if an engineer scaffolds UI from the plan, what copy, hierarchy, route, and empty-state constraints keep them from building a dashboard by accident?

## What I Don't Want

- Live overlay, live tactical coach, champion-select assistant, active-match alerts, or contextual in-game stats.
- Broad OP.GG-style profile pages as the first surface.
- A free tier that is a hollow teaser.
- Packaging that hides privacy, deletion, export, cancellation, share revocation, or a real first habit.
- Desktop install, manual `.rofl` conversion, OBS recording, full-replay recording, trimming, or user-managed codecs as normal flow.
- Target segment expansion before the ADC reviewed-moment loop is excellent.

## What I Do Want

Produce:

- A concise critique of whether L0-L4 are the right first external beta.
- A revised first-session user journey with the fewest screens/decisions that still respects evidence, consent, and manual-preview limits.
- Concrete acceptance criteria for Free Coach Memo, Core Habit Coach, VOD Review Pass, Pro Review Credits, and first external beta.
- A pass/fail first-screen rule that prevents dashboard, report archive, or billing funnel drift.
- Specific edits to `PLAN.md` in git-diff style, grouped by section.
- Non-obvious product mechanisms that strengthen the value thesis without expanding scope.
- A "defer/remove from early UX" list for distracting surfaces.
- At least five questions the plan should answer before implementation begins.

## Review Quality Bar

The review is only useful if a fresh implementation agent can convert it into exact plan edits or beads without asking what you meant. Be concrete about sections, acceptance criteria, and forbidden product drift. If a suggestion requires external facts about Riot, Stripe, or legal policy, mark it as "verify against current official docs" rather than presenting stale memory as truth.
