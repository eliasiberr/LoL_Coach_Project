# Compatibility Handoff: Riot Compliance, Privacy, Consent, And Trust Boundaries

**Date:** 2026-05-03
**Freshness audit:** 2026-05-08
**Status:** Compatibility alias for the current evidence/compliance handoff.
**Preferred current handoff:** `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/handoffs/handoff-evidence-compliance.md`
**Canonical output path:** `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/evidence_spine_compliance_review_report.md`

## Use This Safely

This file exists because older Planmaxer iterations used the `handoff-compliance-privacy.md` name. Do not use any copied `PLAN.md` text from older versions of this file as source context. The authoritative plan is the live file at `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`.

If you were handed this file, run the same review as `handoff-evidence-compliance.md`, with extra attention to Riot policy boundaries, consent, privacy rights, deletion, account ownership, share links, billing rights, and future native/local capture quarantine.

Current-state warning: the repo now contains implemented web/API/worker/replay-renderer code and a Batch 12 `CRITICAL_GAPS` audit-fix lane. Do not treat this as a docs-only greenfield review. Read the preferred current handoff and `lol-coach-product-pipeline/audit-report-batch-12.md` before writing or updating any review.

## Fresh-Agent Read Order

1. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - Riot boundary, post-game state machine, no secrets client-side, privacy and deletion rules.
2. `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - authoritative source. Read fully.
3. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/handoffs/handoff-evidence-compliance.md` - canonical current evidence/compliance mission.
4. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md` - skim cross-cutting compliance tests, source-deletion tests, and migration-boundary tests.
5. Current official Riot documentation and legal/privacy guidance when making policy-sensitive claims. Do not rely on memory for launch requirements.

## Mission

ULTRATHINK and be meticulous. Harden the plan against trust, privacy, deletion, billing, account-linking, and live-assistance drift. The product must be unmistakably post-game coaching, not a live decision assistant, hidden-information tool, alternate rating system, or data-hoarding replay service.

The central compliance thesis is:

> The app coaches after the game. It does not dictate live decisions during the game.

Make that boundary enforceable across UI, API, workers, chat retrieval, optional future native capture, model calls, and data retention.

## Non-Negotiable Product Constraints

- No live tactical calls, hidden-information guesses, enemy tracking, alternate MMR/ELO systems, live report/chat previews, contextual live stats, or active-match model calls.
- Manual Riot ID lookup is only an unverified prototype preview. It must not create durable private account-linked features.
- Production saved profiles require RSO or another approved ownership-verification model.
- Privacy rights, unlinking, deletion, export, billing cancellation, and share revocation are available to all tiers.
- Consent must be source- and purpose-aware, not a single checkbox covering every future data use.
- Generated clips, embeddings, memory occurrences, model-context chunks, signed URLs, and share links must not outlive deleted sources in retrievable form.
- Compliance must be enforced through backend state, database constraints, route checks, and retrieval filters, not prompt text alone.

## Deliverables

Write the review to `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/evidence_spine_compliance_review_report.md` and do not modify `PLAN.md` directly.

Produce:

- Launch-gate checklist for Riot/compliance/privacy risks.
- Stricter post-game enforcement model if needed.
- Manual lookup vs verified account-linking rules.
- VOD/replay consent, retention, sharing, deletion, redaction, and model-provider risk review.
- Chat and retrieval privacy threat model.
- Git-diff style edits to `PLAN.md`, grouped by section.
- At least five questions the plan should answer before implementation.

If this compatibility handoff and `handoff-evidence-compliance.md` differ, follow `handoff-evidence-compliance.md`.
