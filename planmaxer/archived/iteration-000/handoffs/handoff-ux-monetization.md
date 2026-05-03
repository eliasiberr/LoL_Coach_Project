# Handoff: UX, Entitlements, Pricing, And Conversion Moments

## Expert Framing

You are a senior product designer and monetization strategist for subscription SaaS with expensive compute-backed premium features. You understand onboarding, trust-building UI, entitlement design, usage credits, refund/partial-result policy, and how to sell depth without making the product feel cynical.

Review only this canonical source:

- `PLAN.md`

Treat `PLAN.md` as the source of truth. Do not use old Planmaxer artifacts as plan context.

## Mission

ULTRATHINK and be meticulous. Your job is to make the first user journey, Coach Card UI, Current Habit page, VOD review flow, upgrade moments, and tier model cohere around the product thesis:

> Play first. Review after. Leave with one habit for next game.

The product should feel like a coach notebook, not a dashboard or paywall maze. Monetization should sell better evidence, continuity, and processing capacity, not basic respect or uncertainty disclosure.

## User Beliefs To Engage With

- First screen should start inside the working coaching experience, not a marketing landing page.
- The first report surface should prioritize verdict, habit, reviewed moment, positive behavior, and evidence before charts.
- Upgrade prompts should explain missing evidence before asking for payment.
- VOD credits are necessary for expensive review, but failed technical jobs should not consume credits.
- Privacy controls, deletion, export, unlinking, cancellation, and share revocation are available to every tier.

Challenge weak UX or monetization assumptions, but preserve the core coaching-first experience.

## Essential Context

The plan defines these user-facing surfaces:

- First-run: Start your first review, verified Riot link or manual lookup preview, sample Coach Card if needed.
- Coach Card / report page: data receipt, verdict, habit, reviewed moment, evidence label, what happened, why it mattered, better play, positive behavior, evidence drawer.
- Current Habit page: active habit, why it was chosen, last reviewed moment, review queue, later habit attempts and pattern memory.
- VOD Review page: `.rofl` upload or fallback video, scope selection, provisional units/credits, consent, render/analyze status, clip-linked findings, retention and sharing controls.
- Coach Chat: scoped entry from reviewed evidence, with citations and source-scope banner.
- Billing and credits: Free Coach Memo, Core Coach, VOD Review Pass, Pro Review Credits, Future AI Mastery.

## Tensions To Resolve

### 1. Coach Notebook UX Vs Operational Complexity

The product has many states: import, analysis, replay rendering, VOD upload, quality gates, limited data, entitlements, credits, memory, chat. Decide how the UI can stay calm and coach-like while exposing enough operational truth.

Stress test: a `.rofl` render fails due to unsupported patch. Does the user understand the fallback without feeling blamed?

### 2. Free Value Vs Upgrade Pressure

Free must be genuinely useful, but not replace paid continuity or VOD depth. Decide whether the Free Coach Memo, locked previews, and upgrade copy create the right balance.

Stress test: a free user gets one Coach Card. Are they helped even if they never pay?

### 3. Credit Model Vs Emotional Moment

The most valuable moment may be a painful loss where the user wants one serious review now. Decide whether VOD Review Pass and Pro Review Credits make that job easy to buy and understand.

Stress test: a render job partially succeeds or quality gates fail. What does the user see, and what happens to credits?

### 4. Current Habit Vs Progress Dashboard

The plan intentionally makes Current Habit the early dashboard. Decide which progress elements should appear before Layer 4 and which should wait until habit attempts are real.

Stress test: charts exist before memory is meaningful and distract from the next-game cue.

### 5. Evidence Disclosure Vs UI Weight

Evidence labels, confidence, known/inferred/unknown limits, privacy notices, Riot disclaimers, and missing-data notes are necessary. Decide how to show them without making the report unreadable.

Stress test: the Coach Card must pass the 90-second tilted-player test while still being honest about limits.

## What I Do Not Want

- Do not design a generic analytics dashboard as the first screen.
- Do not hide uncertainty behind upgrade prompts.
- Do not sell unlimited VOD unless the cost and quality model truly supports it.
- Do not make users manually convert `.rofl` files, launch OBS, trim clips, or manage codecs.
- Do not gate privacy rights or deletion behind paid plans.
- Do not make broad chat the main product before scoped reviewed-moment follow-up works.

## What I Do Want

Deliver a review with:

- A first-run UX critique and improved flow if needed.
- A Coach Card information hierarchy and evidence-disclosure critique.
- A Current Habit page scope recommendation for Layers 2.5 and 4.
- A VOD/replay upload and render-status UX critique, including failure states.
- A tier/credit packaging critique and refund/partial-result policy suggestions.
- Concrete edits to `PLAN.md` expressed in git-diff style or section-by-section replacement language.
- At least five questions I am not asking but should be asking.

## Context Docs To Attach

Attach:

- `PLAN.md`

If you are running as a native coding agent, write your complete response to:

- `planmaxer/active/reviews/review-ux-monetization.md`

Do not modify `PLAN.md` directly.
