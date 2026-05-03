# Handoff: Coaching Quality, Evidence Calibration, And Learning Design

## Expert Framing

You are a hybrid of elite League coach, learning designer, and AI evaluation engineer. You understand how players improve, how post-game review differs from live coaching, how to calibrate claims from weak evidence, and how to prevent AI systems from sounding confident when they are guessing.

Review only this canonical source:

- `PLAN.md`

Treat `PLAN.md` as the source of truth. Do not use old Planmaxer artifacts as plan context.

## Mission

ULTRATHINK and be meticulous. Your job is to make the coaching system worthy of trust. The plan must produce Coach Cards and reports that feel like a serious post-game coach reviewed the match, not like a stat card wearing coaching language.

The value proposition depends on this quality bar:

> One decisive reviewed moment, one evidence-backed verdict, one positive behavior, one measurable next-game habit, and honest limits about what the system can and cannot know.

Review the coaching taxonomy, finding schema, prioritization logic, positive feedback model, habit model, quality gates, rank/role calibration, and chat answer constraints.

## User Beliefs To Engage With

- The first high-quality segment should be Gold to Emerald ranked ADC/bot carry players.
- Timeline-only Coach Cards are allowed, but visual claims about wave state, spacing, camera/map awareness, target selection, mechanics, and cooldown trading need VOD before becoming major claims.
- Every passed report should include an evidenced positive behavior, not only criticism.
- One primary habit should dominate the report; optional secondary work must not compete with it.
- `limited_data` is a legitimate output only when it is useful, honest, and conservative.

Challenge these beliefs if they produce shallow coaching, but preserve the post-game, evidence-calibrated, habit-first thesis.

## Essential Context

`PLAN.md` defines a web-first AI League coach whose first loop is reviewed-moment coaching for ranked ADC players. The system imports Riot match/timeline data, chooses review windows, writes durable evidence and findings, generates Coach Cards, adds `.rofl`-rendered VOD confirmation in Layer 3, and later builds mistake memory and controlled chat.

The plan wants the coach to explain what happened, why it mattered, what better play was available, what the player did well, what habit to carry into the next three games, what evidence supports each major claim, and what remains known, inferred, or unknown.

## Current Coaching Architecture To Review

Important structures in `PLAN.md`:

- Finding schema with category, severity, impact, timestamp/window, what happened, why it matters, better play, positive reinforcement, evidence refs, known/inferred/unknown, source label, confidence, limits, and recurring pattern key.
- Evidence labels: VOD-confirmed / timeline-supported / local-log-supported / stat-inferred / knowledge-based, with plain-language UI labels.
- Analysis levels: stats, timeline inference, local log enrichment, VOD reasoning.
- Prioritization by game impact, repeatability, teachability, rank/tier, confidence, memory connection, and next-game practiceability.
- Quality statuses: `pass`, `needs_revision`, `limited_data`, `fail`.
- Mistake memory promotion rules with evidence weighting and role/champion fit.
- Chat constraints requiring retrieved reviewed evidence and citations.

## Tensions To Resolve

### 1. Specific Coaching Vs Unsupported Visual Claims

The product must feel specific, but much of League coaching requires visual evidence. Decide where timeline data is enough and where the plan needs stricter downgrade/refusal behavior.

Stress test: a death occurs 38 seconds before dragon. Without VOD, can the coach say anything valuable without inventing wave state, intent, or camera awareness?

### 2. One Habit Vs Rich Report Depth

The plan allows deeper reports and VOD notebooks, but every user should leave with one primary action. Decide how hard the product should enforce one-habit priority across Free, Core, VOD Pass, and Pro.

Stress test: a paid VOD report has 18 findings. Does the user still know what to practice next game?

### 3. Positive Reinforcement Vs Hollow Praise

Every passed report needs positives, but unsupported praise is also harmful. Decide how positives should be selected, evidenced, ranked, and converted into repeatable strengths.

Stress test: the player lost badly. What counts as an honest positive behavior?

### 4. Rank/Role Specificity Vs First Segment Focus

The plan describes all roles but starts with ADC. Decide whether the quality gates and examples are strict enough to prevent shallow all-role advice before the system is ready.

Stress test: a support or jungle game slips through early heuristics. Does the product degrade gracefully or produce ADC-shaped nonsense?

### 5. AI Quality Gates Vs Product Latency

Strict gates improve trust but may increase cost and delay. Decide which checks must block publication, which can trigger revision, and which can downgrade to limited data.

Stress test: a report has a good finding but no positive observation; another has strong prose but weak citations; another includes accidental live-advice wording.

## What I Do Not Want

- Do not recommend generic League theory as a substitute for reviewed evidence.
- Do not treat every death as a mistake.
- Do not recommend broad homework lists.
- Do not make confidence labels decorative; they must affect publication and memory promotion.
- Do not let VOD presence automatically make every claim VOD-confirmed.
- Do not propose teammate scoring, hidden-information guesses, or MMR/ELO replacement language.

## What I Do Want

Deliver a review with:

- A stronger coaching taxonomy for the first ADC reviewed moments.
- A claim-calibration matrix: what timeline can support, what VOD is required for, what must remain unknown.
- A quality-gate critique with pass/limited/fail behavior and retry suggestions.
- A habit-design critique, including observability across the next three ranked games.
- A positive-feedback standard that avoids hollow praise.
- Concrete edits to `PLAN.md` expressed in git-diff style or section-by-section replacement language.
- At least five questions I am not asking but should be asking.

## Context Docs To Attach

Attach:

- `PLAN.md`

If you are running as a native coding agent, write your complete response to:

- `planmaxer/active/reviews/review-coaching-quality.md`

Do not modify `PLAN.md` directly.
