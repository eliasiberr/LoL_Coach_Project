# Handoff: Coaching Engine, AI Quality Gates, Mistake Memory, And Reviewed-Game Chat Review

**Date:** 2026-05-03
**Freshness audit:** 2026-05-08
**Target Reviewer:** Evidence-grounded AI coaching, evaluation, memory, and scoped retrieval expert
**Scope:** Fresh-eyes second-pass review of Coach Card generation, claim quality, habit selection, mistake memory, and reviewed-game chat in `PLAN.md`.
**Canonical output path:** `planmaxer/active/reviews/coaching_engine_quality_review_report.md`

## Fresh-Agent Read Order

Read these before writing the review:

1. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - quality bar, post-game-only boundary, evidence spine, OpenAI/tooling constraints.
2. `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - authoritative product/spec source. Read fully.
3. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md` - skim Coverage Summary, Critical Compliance Spine, Quality Gate Classes, Quality Retry Behavior Tests, Mistake Memory Threshold Tests, and Coach Card 90-Second Readability.
4. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md` - skim P2a/P2b/P2c, P4, P6, P9, and PF10.
5. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-architecture.md` - skim evidence-spine and system-boundary sections.

Treat `PLAN.md` as authoritative if any handoff, review, TDD, strategy, bead, or generated prompt conflicts with it. Do not use older active handoffs that embed copied `PLAN.md` text as source context.

## Current Project Context

The repo is no longer greenfield. Current code exists in `apps/web`, `packages/coaching-schema`, `packages/shared`, `packages/ui`, `services/api`, `services/workers`, and `services/replay-renderer`. Treat `PLAN.md` as the product/spec authority, but inspect the live implementation and active Beads before making claims about what still needs to be built.

As of 2026-05-08, execution has reached an audit/fix loop after substantial L0-L3A/L2.5 implementation work. `lol-coach-product-pipeline/audit-report-batch-12.md` reports `CRITICAL_GAPS`, with open `audit-fix` beads for legacy support labels, active-match lockout, route-aware Riot retry handling, migration-boundary introspection, exact TDD ID coverage, OpenAI provider execution, beta metrics, real replay-render canary proof, and L4 habit/memory correctness. Normal phase work should pause while open critical `audit-fix` beads remain.

The plan has already been upgraded for FR IDs, Appendix A coverage, migration-boundary rows, validator/state-machine anchors, and cross-cutting constraints. The downstream TDD currently covers 2,433 FRs with 2,725 test IDs. The most important test spine for this review is `T-CC-CC-900` for post-game-only behavior, `T-CC-IT-012` for evidence-spine universality, `T-CC-SEC-034` for source deletion, the L2 quality-gate tests, and the L4 memory threshold tests.

The model path is OpenAI Responses API with Structured Outputs, not Agents SDK as the MVP core. Deterministic validators own source eligibility, tenant isolation, source deletion, evidence compatibility, active-match lockout, and publication permission before model prose can become user-visible.

## Expert Framing

You are an AI product architect and evaluation lead for evidence-grounded coaching systems. You have built structured-output pipelines, evaluator gates, retrieval-scoped chat, longitudinal user memory, and domain-specific feedback systems where false confidence damages trust. Draw from tutoring systems, medical/financial AI guardrails, sports coaching rubrics, retrieval-augmented generation, and model-evaluation pipelines.

Review the plan as a coaching-quality machine. The product wins only if generated feedback is specific, evidenced, calibrated, role/rank appropriate, positive as well as critical, and reducible to one habit the user can practice.

## Mission

ULTRATHINK and be meticulous. Review the coaching engine design, model pipeline, quality gates, mistake memory, habit attempts, and scoped chat in `PLAN.md`.

Do not only ask whether the model can produce a nice report. Ask whether the system can reliably prevent generic advice, unsupported certainty, hidden-information claims, role/rank mismatch, finding overload, hollow positivity, uncited chat answers, and active-match leakage.

This is a fresh-eyes second pass. `PLAN.md` already incorporates deterministic candidate claims for Layer 2, claim-level evidence, report-embedded habit commitment, VOD observation separation, canonical support labels, and mistake-memory thresholds. Your task is to decide whether those mechanisms are sufficient, too complex, or missing enforcement points.

## Reviewer Operating Protocol

1. Read the required source docs in the order above before reviewing.
2. Treat `PLAN.md` as authoritative over this handoff if wording conflicts.
3. Review claims, findings, reports, memory, and chat as one quality system. A weakness in any layer can leak into user trust.
4. Cross-check the live implementation where relevant, especially `packages/coaching-schema/src/index.ts`, `services/api/src/app/main.py`, `services/api/src/app/riot.py`, `services/api/src/app/memory_policy.py`, `services/workers/src/workers/openai_contract.py`, and the tests under `apps/`, `services/`, and `packages/`.
5. For every proposed change, explain how it improves coaching truthfulness, usefulness, evidence calibration, or habit formation, and provide git-diff style edits grouped by `PLAN.md` section.
6. If you are running as a native coding agent, write your complete response to `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/coaching_engine_quality_review_report.md` and do not modify `PLAN.md` directly. If that review already exists, preserve useful prior findings and add a clearly dated fresh-eyes addendum or replacement rationale rather than silently discarding earlier work.

## User's Strong Beliefs To Engage With

- The product should act like a serious post-game coach, not a stat card generator.
- Every Coach Card needs one reviewed moment, one verdict, one primary improvement, one positive behavior, one next-game habit, evidence refs, support labels, and known/inferred/unknown limits.
- VOD is required before major claims about wave state, spacing, target selection, camera/map awareness, cooldown trading, and mechanical execution.
- Replay-world VOD is not player POV; camera awareness, screen attention, cursor mechanics, and original UI claims require uploaded player-POV evidence or future camera-state sources.
- Mistake memory is a core product primitive, but weak/limited findings must not promote durable patterns by themselves.
- Coach chat must answer from reviewed evidence, not generic League knowledge alone.

Challenge these only where a better quality architecture exists.

## Essential Context

The product starts with ranked ADC reviewed moments. Timeline-only Coach Cards can use Riot match/timeline data for event timing, objective sequencing, death timing, item timing, CS windows, and gold swings. VOD-confirmed claims require rendered replay or uploaded video. Later local logs may improve timing/state precision, but never live coaching.

Current plan state:

- L2 generates deterministic candidate claims before model synthesis and permits only timeline-safe claim classes.
- Coach Cards require one reviewed moment, one verdict, one primary improvement, one next-game habit, and either one evidence-backed positive behavior or an honest `limited_data` downgrade when no supportable positive exists.
- Claims persist separately from findings so one finding cannot inherit `vod_confirmed` for unsupported text.
- L3A/L3B separate visual observations from published findings and require compatible VOD evidence before visual/mechanical claims.
- L4 promotes durable patterns only through weighted, evidence-aware thresholds with caps for `stat_inferred` and `limited_data`.
- L6 scoped follow-up chat must answer from reviewed evidence and cite support.

## Current Architecture To Review

Key `PLAN.md` sections:

- 2.0-2.4: reviewed moment, VOD, match analysis, mistake memory, chat.
- 8.2-8.6: finding schema, evidence schema, memory, habit, chat knowledge model.
- 9.1-9.9: coaching levels, prioritization, positives, rank/role depth, quality gates, chat.
- 10.4-10.6: segment selection and VOD review standards.
- 14.3, 14.4.2, 14.5, 14.6: coaching worker, AI pipeline, memory service, chat service.
- ADR-006, ADR-007, ADR-008, ADR-009, ADR-011.
- Section 16 Layers 2, 4, 6, 9, and 10.

Implementation files to sample before final recommendations:

- `/Users/elias/Desktop/LoL_Coach_Project/packages/coaching-schema/src/index.ts` - support labels, evidence/finding/report types, publication quality gates.
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/main.py` - API endpoints and source-session gates.
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/riot.py` - Riot import, derived metrics, candidate claims, Coach Card synthesis helpers.
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/memory_policy.py` - habit attempts, pattern promotion, feedback/dispute policy.
- `/Users/elias/Desktop/LoL_Coach_Project/services/workers/src/workers/openai_contract.py` - Responses API envelope and cassette contract.
- `/Users/elias/Desktop/LoL_Coach_Project/apps/web/app/current-habit/page.tsx` and `/Users/elias/Desktop/LoL_Coach_Project/apps/web/app/page.tsx` - current user-facing habit and Coach Card surfaces.

## Tensions To Resolve

### 1. Specific Coaching vs Evidence Limits

Stress test: generate a useful ADC death-before-objective Coach Card without claiming wave state, camera awareness, target selection, intent, or unseen enemy information.

### 2. One Habit vs Rich Reports

Stress test: a Pro/VOD analysis finds 16 issues. What algorithm decides the primary habit and prevents it from being diluted?

### 3. Positive Feedback vs Hollow Praise

Stress test: when no strong positive behavior is evident from timeline data, should the report fail, become `limited_data`, search for conservative positives, or publish a narrower card?

### 4. Mistake Memory vs Pattern Overpromotion

Stress test: three deaths before objectives across different champions and mixed evidence quality. When does this become the current focus habit?

### 5. Reviewed-Game Chat vs Generic League Q&A

Stress test: answer or refuse these: "Was my support griefing?" "Where was their jungler at 4:10?" "Why did we lose?" "What should I do right now?"

## What I Don't Want

- Generic League chatbot behavior.
- Match-specific claims without citations.
- Weak stat-inferred claims promoting major habits by volume alone.
- Prompt-only enforcement for active-match lockout, tenant isolation, deletion status, or publication permission.
- Long reports over actionable coaching.
- Hidden information, enemy intent, teammate intent, comms, or unseen fog-of-war facts.
- Treating every death as a mistake or every positive as generic encouragement.

## What I Do Want

Produce:

- A critique of the coaching-generation pipeline and where programmatic validators/evaluators should sit.
- A minimal Layer 2 Coach Card generation/evaluation contract.
- A VOD-confirmed Layer 3A/3B observation-to-finding contract.
- A concrete prioritization algorithm for primary finding, positive behavior, and one habit.
- Mistake-memory thresholds and edge-case rules for limited data, source deletion, disputed findings, mixed evidence, and cross-role/champion fit.
- Chat answer schema and evaluator improvements for scoped follow-up.
- Git-diff style edits to `PLAN.md`, grouped by section.
- The highest-risk prompt/model failure modes and how to catch them before publication.
- At least five questions the plan should answer before implementation begins.

## Review Quality Bar

The review is only useful if a fresh implementation agent can turn it into precise plan edits, TDD updates, validator tasks, or beads. Be concrete about data objects, gate ordering, pass/limited/fail behavior, retry semantics, memory promotion math, and chat refusal/qualification rules.
