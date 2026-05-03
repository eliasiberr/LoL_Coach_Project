# Handoff: Product Wedge, UX, And Packaging Review

**Date:** 2026-05-03
**Target Reviewer:** Product, UX, learning-loop, and packaging expert
**Scope:** Fresh-eyes second-pass review of the product wedge, first-session flow, habit loop, and monetization timing in `PLAN.md`.

## Expert Framing

You are a product strategist and learning-design reviewer who has built habit-forming coaching products, subscription funnels, and post-session review loops for competitive users. Draw from sports film review, chess review tools, Duolingo-style practice loops, Strava-style progress memory, and serious esports coaching workflows.

This is not a generic SaaS audit. Review the plan as a value-thesis system: can the first product make a ranked ADC player feel "this coach reviewed my game, found the one thing that matters, and gave me one habit I can carry into the next three games" before the product expands into dashboards, broad reports, chat, billing, or native capture?

## Mission

ULTRATHINK and be meticulous. Your job is to pressure-test and improve the product wedge, UX sequencing, free/paid packaging, and habit loop in `PLAN.md`.

Do not just answer the obvious questions. The questions the plan does not know to ask are more important. Look for product loops that are still too wide after the first review cycle, places where the plan over-corrected into too much process, and moments where paid packaging might distort the trust promise.

This is a fresh-eyes second pass. Do not assume this handoff's older summaries are more current than `PLAN.md`; if there is any conflict, treat `PLAN.md` as authoritative and call out the conflict.

## Reviewer Operating Protocol

1. Read `AGENTS.md` first, then read `PLAN.md` cover to cover before reviewing.
2. Build the product mental model from current `PLAN.md`, especially the Layer 0-5 coherence gate and the split Layer 3A/3B/3.5 sequence.
3. Review the plan as if an implementation agent will scaffold directly from your notes. Flag wording that could cause dashboard-first, monetization-first, or chat-first implementation.
4. For every proposed change, explain the product rationale and provide git-diff style edits grouped by `PLAN.md` section.
5. If you are running as a native coding agent, write your complete response to `planmaxer/active/reviews/product-wedge-and-roadmap-report.md` and do not modify `PLAN.md` directly.

## User's Strong Beliefs To Engage With

- The product must not become a generic stat tracker, dashboard, or broad League chatbot.
- The first shippable experience must be one reviewed moment, one evidence-backed Coach Card, one positive behavior, and one next-game habit.
- VOD-backed review is the emotional premium value, but the product must remain serviceable as a web app without requiring a desktop install.
- Paid tiers should sell better proof, precision, continuity, and follow-up, not basic respect or privacy rights.

Challenge these beliefs if they are wrong, but do it by strengthening the product thesis rather than widening the product into a conventional companion app.

## Essential Context

The plan describes a web-first AI League of Legends coaching product for ranked ADC/bot carry players, initially Gold through Emerald. The atomic unit is a reviewed moment: a selected match window that produces a Coach Card with a verdict, evidence, why it mattered, better play, positive behavior, and one next-game habit.

The product intentionally avoids live tactical help. It is post-game coaching only. Optional native/local capture is deferred. `.rofl` replay upload and server-side rendering are part of the early VOD evidence path because users should not have to convert replays or record full games manually.

The major product layers are:

- Layer 0: foundation, evidence schema, source lifecycle, and claim-label primitives.
- Layer 1: focused ranked ADC Riot import.
- Layer 2: timeline-supported Coach Card plus immediate report-embedded habit and Current Habit handoff.
- Layer 2.5a: internal usage/entitlement scaffolding without visible paywall emphasis.
- Layer 3A: selected-window VOD contract and fallback video pipeline.
- Layer 3B: narrow current-patch replay-render canary from `.rofl`.
- Layer 3.5: missing-evidence upgrade copy and visible packaging only after real VOD states exist.
- Layer 4: thin persistent habit attempts for first external beta.
- Layer 5: paid subscriptions, VOD credits, Stripe.
- Layer 6+: scoped chat, role expansion, optional native capture, full VOD, full chat.

## Current Product Architecture

Key plan sections to inspect:

- `PLAN.md` sections 1-2: north star, positioning, core product sections.
- `PLAN.md` sections 5 and 5.1-5.7: packaging and upgrade moments.
- `PLAN.md` sections 12-13: web UX and replay-rendering UX.
- `PLAN.md` section 16: MVP layers.
- `PLAN.md` sections 18-20: open questions, quality bar, value thesis.

The first external beta is currently defined as a Reviewed Moment + Habit Beta: focused Riot import, one honest Coach Card, immediate habit commitment, selected-window VOD proof where possible, fallback video when render is unavailable, and thin habit-attempt persistence. Monetized beta begins at Layer 5.

## Tensions To Resolve

### 1. "One Reviewed Moment" vs Product Scope Creep

Current resolution: the plan now has a Layer 0-5 coherence gate and says early surfaces must support reviewed moments, evidence, Current Habit, selected-window VOD proof, thin habit attempts, privacy/account ownership, or scoped billing.

Why it might be wrong: even with the gate, implementation could still feel like account setup, match import, VOD status, entitlement plumbing, and report archive before it feels like "my coach found the moment."

Stress test: a tilted ADC has 90 seconds after a loss. What is the fewest number of screens and decisions required before they see a useful verdict and habit?

### 2. Timeline-Only Coach Card vs "This Coach Saw My Game"

Current resolution: Layer 2 proves an honest timeline-supported Coach Card and immediate habit; Layers 3A/3B add selected-window VOD contract, fallback upload, and a narrow replay-render canary.

Why it might be wrong: the product's strongest promise is visual review. A timeline-only first impression may look like the same stat-card AI competitors already ship.

Stress test: if a user only tries one free review, does timeline-only output make them believe in the VOD product, or does it undercut the brand?

### 3. Free Coach Memo vs Paid Upgrade Pressure

Current resolution: Free should be real, useful, and include one habit. Internal usage scaffolding can exist before VOD proof, but visible upgrade pressure waits until Layer 3.5/5.

Why it might be wrong: if Free is too thin, trust collapses; if it is too complete, upgrade urgency weakens. The plan has principles but not crisp product acceptance criteria.

Stress test: define exactly what a Free user gets in their first 10 minutes and what naturally makes them want paid depth without feeling baited.

### 4. Habit Loop vs Match Review Loop

Current resolution: every Coach Card produces an immediate report-embedded habit in Layer 2; Layer 4 persists next-three-games attempts and only later promotes stronger patterns.

Why it might be wrong: a habit that appears after a single reviewed match may not feel earned, while waiting until Layer 4 may delay the core coaching loop too long.

Stress test: what exact habit-attempt behavior must exist before first external beta so "carry one cue into the next three games" is real without building the full mistake-memory engine?

### 5. Serious Coach Notebook vs SaaS Navigation

Current resolution: the UX should feel like a coach notebook, not a dashboard.

Why it might be wrong: the plan names the desired feeling but still lists many familiar SaaS pages and shelves that could dominate implementation.

Stress test: if an engineer scaffolds the UI directly from this plan, what product copy, hierarchy, and navigation constraints keep them from building a dashboard by accident?

## What I Don't Want

- Do not propose a live overlay, live tactical coach, champion-select assistant as the core wedge, or active-match alerts.
- Do not recommend broad OP.GG-style profile pages as the first surface.
- Do not solve packaging by hiding basic privacy, deletion, export, or a real first habit behind payment.
- Do not suggest requiring desktop install, manual `.rofl` conversion, OBS recording, or user-managed codecs for the normal early VOD flow.
- Do not widen the target segment before the ADC reviewed-moment loop is excellent.

## What I Do Want

Please produce:

- A concise critique of the current wedge and whether Layers 0-4 are the right first external beta.
- A revised first-session user journey with the fewest screens/decisions that still respects evidence and consent.
- Concrete acceptance criteria for Free Coach Memo, Core Coach, VOD Review Pass, and first external beta.
- A pass/fail first-screen rule that prevents the first implementation from becoming a dashboard, report archive, or billing funnel.
- Specific edits to `PLAN.md` in git-diff style, grouped by section.
- Any non-obvious product mechanisms that would strengthen the value thesis without expanding scope.
- A list of "remove from early UX or defer" recommendations if anything currently distracts from the reviewed moment.

## Context Docs To Attach

- `AGENTS.md`: project rules and non-negotiable product boundaries.
- `PLAN.md`: full plan; pay special attention to sections 1, 2, 5, 12, 13, 16, 18, 19, and 20.
