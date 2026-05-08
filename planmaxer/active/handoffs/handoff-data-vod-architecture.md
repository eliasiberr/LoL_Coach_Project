# Compatibility Handoff: Data, Evidence Spine, And VOD Architecture

**Date:** 2026-05-03
**Freshness audit:** 2026-05-08
**Status:** Compatibility alias for the current split architecture handoffs.
**Preferred current handoffs:**

- `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/handoffs/handoff-evidence-compliance.md`
- `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/handoffs/handoff-replay-vod-infra.md`

**Canonical output paths:**

- Evidence/compliance: `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/evidence_spine_compliance_review_report.md`
- Replay/VOD ops: `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/replay_rendering_ops_review_report.md`

## Use This Safely

This file exists because older Planmaxer iterations used the `handoff-data-vod-architecture.md` name. Do not use any copied `PLAN.md` text from older versions of this file as source context. The authoritative plan is the live file at `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`.

The old combined domain is now intentionally split because it was too broad for one optimal expert pass:

- Data/evidence/privacy/compliance belongs to `handoff-evidence-compliance.md`.
- Replay rendering, selected-window VOD, media jobs, operations, and credit/failure semantics belong to `handoff-replay-vod-infra.md`.

If a reviewer must cover both in one session, read both current handoffs and produce two clearly separated sections in the appropriate review files.

Current-state warning: the repo now contains implemented web/API/worker/replay-renderer code and a Batch 12 `CRITICAL_GAPS` audit-fix lane. Do not treat this as a docs-only greenfield review. Read the preferred current handoffs and `lol-coach-product-pipeline/audit-report-batch-12.md` before writing or updating any review.

## Fresh-Agent Read Order

1. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - evidence spine, replay protocol, toolchain, privacy, no-deletion policy.
2. `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - authoritative source. Read fully.
3. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/handoffs/handoff-evidence-compliance.md` - canonical evidence/data/compliance mission.
4. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/handoffs/handoff-replay-vod-infra.md` - canonical replay/VOD operations mission.
5. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md` - skim B-EVIDENCE, B-LIFECYCLE, B-VOD, B-REPLAY, P0b, P3A/P3B, P4, P6.
6. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md` - skim migration boundary, evidence-spine, replay render canary, source deletion, and quality gate tests.

## Mission

ULTRATHINK and be meticulous. Stress-test whether the architecture can support the product thesis:

> A web-first coach that reviews one decisive League moment with evidence, renders `.rofl` replays server-side when visual proof is needed, turns findings into durable memory, and answers follow-up questions only from reviewed evidence.

Do not merely audit table names. Improve the data and job architecture so Riot data, VOD assets, replay renders, model outputs, reports, memory, and chat remain trustworthy when they interact.

## Non-Negotiable Architecture Constraints

- Postgres is the durable authority. Redis and object storage are supporting systems.
- The evidence spine is raw source snapshots -> normalized facts -> derived metrics -> evidence items -> coaching claims -> coaching findings -> reports/memory/chat.
- `.rofl` files are replay inputs, not video. They must become WebM/MP4 through server-side render workers before visual analysis.
- VOD observations and future local-log summaries write into the same evidence/finding model rather than separate truth stores.
- Reports are publication envelopes, not the only place where major claims live.
- Replay render jobs are separate from VOD analysis jobs.
- Source deletion must retrieval-disable downstream chunks, embeddings, clips, evidence refs, share links, signed URLs, memory occurrences, and content-bearing model artifacts.
- Layer 0-5 must not leak native/local capture, full-game VOD, broad chat, or full replay automation production surfaces.

## Deliverables

For data/evidence/compliance, write to `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/evidence_spine_compliance_review_report.md`.

For replay/VOD operations, write to `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/replay_rendering_ops_review_report.md`.

Do not modify `PLAN.md` directly.

Produce:

- Evidence spine and schema layering critique.
- Replay-render worker contract review: states, inputs, outputs, failure codes, idempotency, observability.
- VOD/AI job decomposition review: segment reuse, backfill, quality gates, costs, model-output versioning.
- Deletion/retrieval propagation threat model.
- Git-diff style edits to `PLAN.md`, grouped by section.
- At least five questions the plan should answer before implementation.

If this compatibility handoff differs from either canonical current handoff, follow the canonical current handoff for that domain.
