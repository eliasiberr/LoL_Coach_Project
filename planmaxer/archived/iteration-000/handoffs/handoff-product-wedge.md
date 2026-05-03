# Handoff: Product Wedge And Roadmap

## Expert Framing

You are a senior consumer SaaS product strategist with deep experience in crowded gaming, creator, fitness, or prosumer coaching markets. You understand wedge discipline, habit loops, conversion moments, and the difference between a product that users admire once and a product they come back to after every ranked session.

Review only this canonical source:

- `PLAN.md`

Treat `PLAN.md` as the source of truth. Do not rely on old Planmaxer artifacts, old reviews, market notes, or stale layer names.

## Mission

ULTRATHINK and be meticulous. Your job is to sharpen the first shippable product until it proves the value thesis as quickly as possible without collapsing into a generic League stats app.

The current value thesis is:

> Not more stats. A coach that reviewed your game.

The plan bets that the winning loop is not broad analytics. It is one reviewed moment, one evidence-backed Coach Card, one positive behavior, one next-game habit, and eventual memory of whether that habit improves. Improve the product architecture, sequencing, and packaging so this thesis becomes harder to misunderstand and easier to ship.

## User Beliefs To Engage With

- Web-first is correct: onboarding, reports, billing, replay upload, habit memory, and chat should live in the web app.
- Server-side `.rofl` replay rendering is not a late luxury. It is the early premium evidence path because users should not manually convert, record, trim, or codec-manage replays.
- Native/local capture is deferred until replay-rendered web review proves repeated value.
- The first experience must feel like a focused coach, not a dashboard, report library, overlay, or companion utility.
- Mistake memory and the next-three-games habit loop are core product primitives, not analytics decorations.

Challenge these beliefs where they are weak, but do not flatten the product into rune import, scouting, live calls, broad dashboards, or generic chat.

## Essential Context

`PLAN.md` describes a greenfield, web-first AI League of Legends coaching product. The initial segment is Gold to Emerald ranked solo queue ADC/bot carry players. The first external beta should validate a reviewed-game coaching loop:

1. Import one ranked match.
2. Select one decisive review window.
3. Generate a timeline-supported Coach Card.
4. Add `.rofl` replay rendering for the reviewed moment when visual evidence is needed.
5. Give one positive behavior and one next-game habit.
6. Track whether that habit repeats or improves across later matches.

The plan intentionally delays broad role coverage, full dashboards, open-ended chat, optional native capture, full-game VOD, and auto-capture until the reviewed-moment loop works.

Current layers:

- Layer 0: foundation, web/API shells, local Postgres/Redis, shared schemas, evidence spine.
- Layer 1: focused Riot match import for ranked ADC games.
- Layer 2: timeline-supported Coach Card.
- Layer 2.5: entitlements, Free Coach Memo, Current Habit shell, upgrade placeholders.
- Layer 3: replay-rendered reviewed-moment VOD from `.rofl`, with manual video fallback.
- Layer 4: mistake memory and next-three-games habit attempts.
- Layer 5: subscription packaging, VOD credits, Stripe.
- Layer 6+: controlled follow-up chat, role expansion, optional native capture, full VOD, full chat, automation.

## Current Product Architecture

The product has four core primitives:

- `reviewed moment`: selected match window that anchors the coaching output.
- `Coach Card`: verdict, what happened, why it mattered, better play, positive behavior, habit, evidence, confidence, and limits.
- `evidence spine`: raw snapshots to normalized facts to derived metrics to evidence items to coaching findings to reports/memory/chat.
- `habit memory`: recurring mistakes and strengths become the current focus habit and next-three-games attempts.

The subscription ladder separates proof, continuity, and processing cost:

- Free Coach Memo: useful limited Coach Card.
- Core Coach: timeline coaching, memory, habit continuity.
- VOD Review Pass: one serious VOD-backed reviewed moment.
- Pro Review Credits: recurring VOD-backed review and timestamp-aware follow-up.
- Future AI Mastery: later training-program depth.

## Tensions To Resolve

### 1. Reviewed Moment Wedge Vs Architecture Ambition

The plan is richly specified. That richness may help implementation, but it can also cause the first product to feel broad before it feels magical. Decide which parts must exist before the first external beta and which should be aggressively deferred.

Stress test: after one session, can the user say exactly what to practice next game?

### 2. Timeline Coach Card Vs "This Coach Saw My Game"

Layer 2 can ship a timeline-supported Coach Card before VOD. Layer 3 adds `.rofl` rendering. Decide how the product should avoid disappointing users during the timeline-only phase while still using timeline-only reports to learn.

Stress test: does the Free/Core experience feel honest and useful without pretending to see wave state, spacing, camera, or mechanics?

### 3. Server-Side Replay Rendering Vs MVP Speed

The plan treats server-side `.rofl` rendering as early premium evidence. This is product-differentiating but operationally risky. Decide what minimal render beta proves the promise without dragging the whole MVP into infrastructure mud.

Stress test: unsupported patches, render capacity failures, and low alignment confidence happen often enough to matter. Does the product still preserve trust?

### 4. Habit Loop Vs Report Bloat

The plan includes many metrics, shelves, modules, and future report depths. Decide what the user must see first, what can live in supporting drawers, and what should not exist until the habit loop is sticky.

Stress test: a tilted ADC has 90 seconds after a loss. What do they read, remember, and do?

### 5. Paid Packaging Vs Trust

The plan needs monetization without making the free product hollow or the VOD product feel nickel-and-dimed. Decide whether the tier ladder maps cleanly to user jobs and processing cost.

Stress test: one user wants a single painful-game review; another wants weekly ranked improvement. Do both understand what to buy?

## What I Do Not Want

- Do not recommend live tactical advice, live overlays, enemy tracking, objective calls, or active-match chat.
- Do not make desktop/native capture part of the first serviceable `.rofl` review path.
- Do not turn the product into OP.GG with prose, a generic companion app, or a broad League chatbot.
- Do not recommend users manually convert `.rofl` files, record whole replays, or manage codecs as the normal workflow.
- Do not solve every future role, tier, and dashboard before the reviewed-moment loop works.

## What I Do Want

Deliver a review with:

- A sharper first beta definition and first-user segment recommendation.
- Keep/defer/kill calls for product surfaces in Layers 0-5.
- A critique of whether Layer 2.5 and Layer 3 are ordered correctly.
- A packaging critique tied to evidence depth, habit continuity, and VOD processing cost.
- Concrete edits to `PLAN.md` expressed in git-diff style or section-by-section replacement language.
- At least five questions I am not asking but should be asking.

## Context Docs To Attach

Attach:

- `PLAN.md`

If you are running as a native coding agent, write your complete response to:

- `planmaxer/active/reviews/review-product-wedge.md`

Do not modify `PLAN.md` directly.
