# Handoff: Coaching Engine, AI Quality Gates, Mistake Memory, And Reviewed-Game Chat Review

**Date:** 2026-05-03
**Target Reviewer:** Evidence-grounded AI coaching, evaluation, memory, and scoped retrieval expert
**Scope:** Fresh-eyes second-pass review of Coach Card generation, claim quality, habit selection, mistake memory, and reviewed-game chat in `PLAN.md`.

## Expert Framing

You are an AI product architect and evaluation lead for evidence-grounded coaching systems. You have built structured-output pipelines, evaluator gates, retrieval-scoped chat, longitudinal user memory, and domain-specific feedback systems where false confidence damages trust. Draw from tutoring systems, medical/financial AI guardrails, sports coaching rubrics, retrieval-augmented generation, and model-evaluation pipelines.

Review the plan as a coaching-quality machine. The product wins only if generated feedback is specific, evidenced, calibrated, role/rank appropriate, positive as well as critical, and reducible to one habit the user can practice.

## Mission

ULTRATHINK and be meticulous. Your job is to review the coaching engine design, model pipeline, quality gates, mistake memory, habit attempts, and scoped chat in `PLAN.md`.

Do not only ask whether the model can produce a nice report. Ask whether the system can reliably prevent generic advice, unsupported certainty, hidden-information claims, role/rank mismatch, finding overload, hollow positivity, and uncited chat answers.

This is a fresh-eyes second pass. `PLAN.md` already incorporates a claim-level evidence model, deterministic candidate-claim generation for Layer 2, report-embedded habit commitment, VOD observation separation, and mistake-memory thresholds. Your task is to decide whether those mechanisms are sufficient, too complex, or still missing enforcement points.

## Reviewer Operating Protocol

1. Read `AGENTS.md` first, then read `PLAN.md` cover to cover before reviewing.
2. Treat `PLAN.md` as authoritative over this handoff if wording conflicts.
3. Review claims, findings, reports, memory, and chat as one quality system. A weakness in any layer can leak into user trust.
4. For every proposed change, explain how it improves coaching truthfulness, usefulness, or habit formation, and provide git-diff style edits grouped by `PLAN.md` section.
5. If you are running as a native coding agent, write your complete response to `planmaxer/active/reviews/coaching_engine_quality_review_report.md` and do not modify `PLAN.md` directly.

## User's Strong Beliefs To Engage With

- The product should act like a serious post-game coach, not a stat card generator.
- Every Coach Card needs one reviewed moment, one verdict, one primary improvement, one positive behavior, one next-game habit, evidence refs, support labels, and known/inferred/unknown limits.
- VOD is required before major claims about wave state, spacing, target selection, camera/map awareness, cooldown trading, and mechanical execution.
- Mistake memory is a core product primitive, but weak/limited findings must not promote durable patterns by themselves.
- Coach chat must answer from reviewed evidence, not generic League knowledge alone.

Challenge these only where a better quality architecture exists.

## Essential Context

The product starts with ranked ADC reviewed moments. Timeline-only Coach Cards can use Riot match/timeline data for event timing, objective sequencing, death timing, item timing, CS windows, and gold swings. VOD-confirmed claims require rendered replay or uploaded video. Later local logs may improve timing/state precision, but never live coaching.

OpenAI Responses API with Structured Outputs is the MVP model path. The plan rejects the OpenAI Agents SDK as the core execution engine for the deterministic MVP pipeline, though later Pro/full-game workflows may use more agentic loops after quality is proven.

Current plan state:

- Layer 2 generates deterministic candidate claims before model synthesis and permits only timeline-safe claim classes.
- Coach Cards require one reviewed moment, one verdict, one primary improvement, one next-game habit, and either one evidence-backed positive behavior or an honest `limited_data` downgrade when no supportable positive exists.
- Claims persist separately from findings so one finding cannot inherit `vod_confirmed` for unsupported text.
- Layers 3A/3B separate visual observations from published findings and require compatible VOD evidence before visual/mechanical claims.
- Layer 4 promotes durable patterns only through weighted, evidence-aware thresholds with caps for `stat_inferred` and `limited_data`.
- Layer 6 scoped follow-up chat must answer from reviewed evidence and cite support.

## Current Architecture To Review

Key plan sections:

- Sections 2.0-2.4: reviewed moment, VOD, match analysis, mistake memory, chat.
- Sections 8.2-8.6: finding schema, report shape, memory, habit, chat knowledge model.
- Sections 9.1-9.9: coaching engine, prioritization, positives, rank/role depth, quality gates, chat.
- Sections 10.4-10.6: segment selection and VOD review standards.
- Sections 14.3, 14.4.2, 14.5, 14.6: coaching worker, AI pipeline, memory service, chat service.
- ADR-006, ADR-007, ADR-008, ADR-009, ADR-011.
- Layers 2, 4, 6, 9, and 10 in section 16.

## Tensions To Resolve

### 1. Specific Coaching vs Evidence Limits

Current resolution: timeline-only findings can ship with limitations; deterministic candidate-claim generation and validators should prevent VOD-required claim classes until visual evidence exists.

Why it might be wrong: the candidate-claim builder and validators may still be underspecified for edge cases where timeline facts invite tempting but unsupported explanations.

Stress test: generate a useful ADC death-before-objective Coach Card without claiming wave state, camera awareness, target selection, intent, or unseen enemy information.

### 2. One Habit vs Rich Reports

Current resolution: every Coach Card has one primary habit; deeper reviews may contain more findings but should not dilute the first-screen practice cue.

Why it might be wrong: model generation naturally produces many notes, and paid users may expect depth. The quality system needs hard prioritization mechanics.

Stress test: a Pro/VOD analysis finds 16 issues. What algorithm decides the primary habit and prevents it from being diluted?

### 3. Positive Feedback vs Hollow Praise

Current resolution: every pass Coach Card needs positives, positives follow the same evidence discipline as mistakes, and missing support for an honest positive can downgrade the card to `limited_data`.

Why it might be wrong: in low-data or losing games, forced positivity can become generic or dishonest.

Stress test: when no strong positive behavior is evident from timeline data, should the report fail, become limited_data, or produce a conservative positive?

### 4. Mistake Memory vs Pattern Overpromotion

Current resolution: pattern promotion uses weighted occurrences by evidence strength, recency, role/champion fit, thresholds, and caps for weak evidence.

Why it might be wrong: exact thresholds, cross-role merging, stat-inferred caps, and source deletion recalculation are not fully specified.

Stress test: three deaths before objectives across different champions and mixed evidence quality. When does this become the current focus habit?

### 5. Reviewed-Game Chat vs Generic League Q&A

Current resolution: resolve scope first, retrieve match-specific evidence first, cite sources, refuse or qualify insufficient evidence.

Why it might be wrong: users will ask broad, emotional, teammate-blaming, or live-ish questions. The answer contract and evaluator gates may need sharper refusal/qualification patterns.

Stress test: "Was my support griefing?" "Where was their jungler at 4:10?" "Why did we lose?" "What should I do right now?"

## What I Don't Want

- Do not propose generic League chatbot behavior.
- Do not allow match-specific claims without citations.
- Do not let weak stat-inferred claims promote major habits by volume alone.
- Do not make the model the only enforcement layer for active-match lockout, tenant isolation, or deletion status.
- Do not optimize for long reports over actionable coaching.
- Do not suggest using hidden information, enemy intent, teammate intent, comms, or unseen fog-of-war facts.

## What I Do Want

Please produce:

- A critique of the coaching-generation pipeline and where programmatic validators/evaluators should sit.
- A minimal Layer 2 Coach Card generation/evaluation contract.
- A VOD-confirmed Layer 3A/3B observation-to-finding contract.
- A concrete prioritization algorithm for primary finding, positive behavior, and one habit.
- Mistake-memory thresholds and edge-case rules for limited data, source deletion, and disputed findings.
- Chat answer schema and evaluator improvements for scoped follow-up.
- Git-diff style edits to `PLAN.md`, grouped by section.
- The highest-risk prompt/model failure modes and how to catch them before publication.

## Context Docs To Attach

- `AGENTS.md`: especially quality bar, evidence spine, Riot compliance, and post-game-only boundary.
- `PLAN.md`: full plan; focus on sections 2, 8.2-8.6, 9, 10.4-10.6, 14.3-14.6, 15, 16, and 19.
