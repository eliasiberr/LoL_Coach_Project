# Compatibility Handoff: UX, Entitlements, Pricing, And Conversion Moments

**Date:** 2026-05-03
**Freshness audit:** 2026-05-08
**Status:** Compatibility alias for the current product handoff.
**Preferred current handoff:** `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/handoffs/handoff-product-wedge.md`
**Canonical output path:** `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/product-wedge-and-roadmap-report.md`

## Use This Safely

This file exists because older Planmaxer iterations used the `handoff-ux-monetization.md` name. Do not use any copied `PLAN.md` text from older versions of this file as source context. The authoritative plan is the live file at `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`.

If you were handed this file, run the same review as `handoff-product-wedge.md`, with extra attention to UX, entitlements, pricing, credits, refund/partial-result behavior, and conversion moments.

Current-state warning: the repo now contains implemented web/API/worker/replay-renderer code and a Batch 12 `CRITICAL_GAPS` audit-fix lane. Do not treat this as a docs-only greenfield review. Read the preferred current handoff and `lol-coach-product-pipeline/audit-report-batch-12.md` before writing or updating any review.

## Fresh-Agent Read Order

1. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - product boundaries, replay protocol, privacy rights, no-deletion policy.
2. `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - authoritative source. Read fully.
3. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/handoffs/handoff-product-wedge.md` - canonical current product/UX/packaging mission.
4. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md` - skim phase order, especially L2, L2.5, L3A/L3B/3.5, L4, and L5.
5. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md` - skim Coach Card readability, UX, billing/credit, and compliance tests.

## Mission

ULTRATHINK and be meticulous. Review whether the first user journey, Coach Card UI, Current Habit page, VOD review flow, upgrade moments, and tier model cohere around the product thesis:

> Play first. Review after. Leave with one habit for next game.

The product should feel like a coach notebook, not a dashboard or paywall maze. Monetization should sell better evidence, continuity, processing capacity, and follow-up. It must not sell basic respect, privacy, deletion/export rights, or uncertainty disclosure.

## Non-Negotiable Product Constraints

- First screen starts inside the working coaching experience, not a marketing landing page.
- The first report surface prioritizes verdict, one habit, reviewed moment, positive behavior, and evidence before charts.
- Upgrade prompts explain missing evidence before asking for payment.
- VOD credits are necessary for expensive review, but failed technical jobs should not consume credits.
- Privacy controls, deletion, export, unlinking, cancellation, and share revocation are available to every tier.
- The normal `.rofl` flow is web upload/selection plus server-side selected-window rendering. Manual video upload is fallback.
- No native/local capture, generic chat, full-game VOD, or broad dashboards before their later layers and gates.

## Deliverables

Write the review to `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/product-wedge-and-roadmap-report.md` and do not modify `PLAN.md` directly.

Produce:

- First-run UX critique and revised flow with the fewest screens/decisions.
- Coach Card information hierarchy and evidence-disclosure critique.
- Current Habit page scope for L2.5 and L4.
- VOD/replay upload, render-status, unsupported-patch, and fallback UX critique.
- Tier/credit packaging critique and refund/partial-result policy suggestions.
- Git-diff style edits to `PLAN.md`, grouped by section.
- At least five questions the plan should answer before implementation.

If this compatibility handoff and `handoff-product-wedge.md` differ, follow `handoff-product-wedge.md`.
