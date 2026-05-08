# Compatibility Handoff: Coaching Quality, Evidence Calibration, And Learning Design

**Date:** 2026-05-03
**Freshness audit:** 2026-05-08
**Status:** Compatibility alias for the current coaching AI quality handoff.
**Preferred current handoff:** `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/handoffs/handoff-coaching-ai-quality.md`
**Canonical output path:** `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/coaching_engine_quality_review_report.md`

## Use This Safely

This file exists because older Planmaxer iterations used the `handoff-coaching-quality.md` name. Do not use any copied `PLAN.md` text from older versions of this file as source context. The authoritative plan is the live file at `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`.

If you were handed this file, run the same review as `handoff-coaching-ai-quality.md`, with extra attention to League coaching quality, evidence calibration, habit design, positive feedback, and learning loop integrity.

Current-state warning: the repo now contains implemented web/API/worker/replay-renderer code and a Batch 12 `CRITICAL_GAPS` audit-fix lane. Do not treat this as a docs-only greenfield review. Read the preferred current handoff and `lol-coach-product-pipeline/audit-report-batch-12.md` before writing or updating any review.

## Fresh-Agent Read Order

1. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - coaching quality bar, evidence spine, Riot post-game boundary.
2. `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - authoritative source. Read fully.
3. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/handoffs/handoff-coaching-ai-quality.md` - canonical current coaching quality mission.
4. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md` - skim quality gates, Coach Card readability, and mistake-memory threshold tests.
5. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md` - skim P2, P4, P6, P9, and PF10.

## Mission

ULTRATHINK and be meticulous. Make the coaching system worthy of trust. The plan must produce Coach Cards and reports that feel like a serious post-game coach reviewed the match, not like a stat card wearing coaching language.

The value proposition depends on this quality bar:

> One decisive reviewed moment, one evidence-backed verdict, one positive behavior, one measurable next-game habit, and honest limits about what the system can and cannot know.

Review the coaching taxonomy, finding schema, prioritization logic, positive feedback model, habit model, quality gates, rank/role calibration, mistake memory, and chat answer constraints.

## Non-Negotiable Product Constraints

- First high-quality segment is Gold through Emerald ranked ADC/bot carry players.
- Timeline-only Coach Cards are allowed only for timeline-safe claims.
- Visual claims about wave state, spacing, camera/map awareness, target selection, mechanics, and cooldown trading require compatible VOD before becoming major claims.
- Every passed report includes an evidenced positive behavior or a conservative evidence-backed limited-data alternative.
- One primary habit dominates the report. Optional secondary work must not compete with it.
- `limited_data` is legitimate only when useful, honest, conservative, and unable to promote durable patterns by itself.
- Coach chat answers from reviewed evidence with citations, not generic League knowledge alone.

## Deliverables

Write the review to `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/coaching_engine_quality_review_report.md` and do not modify `PLAN.md` directly.

Produce:

- Stronger coaching taxonomy for first ADC reviewed moments.
- Claim-calibration matrix: timeline-safe, VOD-required, player-POV-required, knowledge-only, unknown/refuse.
- Quality-gate critique with pass/limited/fail behavior and retry suggestions.
- Habit-design critique, including observability across the next three ranked games.
- Positive-feedback standard that avoids hollow praise.
- Git-diff style edits to `PLAN.md`, grouped by section.
- At least five questions the plan should answer before implementation.

If this compatibility handoff and `handoff-coaching-ai-quality.md` differ, follow `handoff-coaching-ai-quality.md`.
