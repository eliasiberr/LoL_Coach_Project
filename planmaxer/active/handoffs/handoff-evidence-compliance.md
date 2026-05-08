# Handoff: Evidence Spine, Data Model, Privacy, And Riot Compliance Review

**Date:** 2026-05-03
**Freshness audit:** 2026-05-08
**Target Reviewer:** Evidence architecture, privacy, tenant isolation, and Riot compliance expert
**Scope:** Fresh-eyes second-pass review of source lineage, claim-level evidence, deletion propagation, account ownership, support labels, and post-game enforcement in `PLAN.md`.
**Canonical output path:** `planmaxer/active/reviews/evidence_spine_compliance_review_report.md`

## Fresh-Agent Read Order

Read these before writing the review:

1. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - Riot compliance boundary, evidence spine, replay protocol, privacy, no-deletion/no-destructive-command rules.
2. `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - authoritative product/spec source. Read fully.
3. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md` - skim Critical Compliance Spine, Cross-Cutting Boundary Matrix, Migration Boundary Tests, and Source Deletion tests.
4. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md` - skim B-EVIDENCE, B-LIFECYCLE, B-COMPLIANCE, L0-L5 coherence, Manual Preview to RSO, and Schema Versioning.
5. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-architecture.md` - skim evidence-spine and compliance boundaries.

Treat `PLAN.md` as authoritative if any handoff, review, TDD, strategy, bead, or generated prompt conflicts with it. Do not use older active handoffs that embed copied `PLAN.md` text as source context.

## Current Project Context

The repo is no longer greenfield. Current code exists in `apps/web`, `packages/coaching-schema`, `packages/shared`, `packages/ui`, `services/api`, `services/workers`, and `services/replay-renderer`. Treat `PLAN.md` as the product/spec authority, but verify enforceability against the live implementation and Beads state before making recommendations.

As of 2026-05-08, execution has reached a completion-audit fix loop. `lol-coach-product-pipeline/audit-report-batch-12.md` reports `CRITICAL_GAPS`: legacy support labels still appear in code/migrations/tests; multiple Riot/coaching endpoints lack finalized source-session gating; Riot 429 retry handling is not route-aware across all Riot calls; the migration boundary verifier can pass without real DB introspection; TDD IDs are not all exact-searchable executable tests; beta success metrics are not fully measurable. Those gaps are directly relevant to this review and should be treated as current evidence, not hypothetical future risk.

The plan has already been upgraded for FR IDs, Appendix A coverage, row-level migration-boundary IDs, validator anchors, state-machine anchors, and cross-cutting constraint mapping. The downstream TDD currently covers 2,433 FRs with 2,725 test IDs, including cross-layer tests for `FR-CC-001` through `FR-CC-010`.

The highest-risk invariants are post-game-only behavior, no Riot keys client-side, tenant isolation, synchronous source-deletion retrieval disablement, manual-preview no-durable-features, active-match service lockout, claim-level evidence spine, canonical support labels, blocking quality gates, and replay-world VOD not being player POV.

## Expert Framing

You are a senior data architect and privacy/compliance engineer for evidence-heavy AI products. You have built systems where generated claims must be auditable, deletable, tenant-isolated, privacy-preserving, and legally defensible. Draw from healthcare audit trails, financial evidence chains, GDPR-style deletion propagation, multi-tenant retrieval systems, and game-platform policy compliance.

Review the plan as a trust architecture. The product wins only if coaching claims are evidence-backed, scoped, honest about uncertainty, and deletable all the way through derived artifacts.

## Mission

ULTRATHINK and be meticulous. Review and improve the evidence spine, database model, retention/deletion rules, support labels, tenant isolation, and Riot compliance boundaries in `PLAN.md`.

Do not merely check whether the plan has tables. Ask whether the data model can enforce the product promise: no uncited major claims, no live-match coaching, no cross-user retrieval, no source-deletion drift, no hidden-information claims, no fake account ownership from manual Riot ID lookup, and no privacy rights behind payment.

This is a fresh-eyes second pass. `PLAN.md` already incorporates source objects/lineage, `coaching_claims`, canonical support labels, object-storage metadata, manual lookup boundaries, and a minimal post-game source-state gate. Decide whether those mechanisms are clear enough for implementation and complete enough for privacy/compliance risk.

## Reviewer Operating Protocol

1. Read the required source docs in the order above before reviewing.
2. Treat `PLAN.md` as authoritative over this handoff if wording conflicts.
3. Review enforcement surfaces, not just prose: database shape, API gates, worker gates, retrieval filters, deletion jobs, object storage, share links, product copy, and future native/local capture states.
4. Cross-check live code where relevant, especially schema validation, API endpoint gates, Riot import/retry handling, migration isolation, source lifecycle, and deletion propagation tests.
5. For every proposed change, explain enforceability or compliance rationale and provide git-diff style edits grouped by `PLAN.md` section.
6. If you are running as a native coding agent, write your complete response to `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/evidence_spine_compliance_review_report.md` and do not modify `PLAN.md` directly. If that review already exists, preserve useful prior findings and add a dated addendum or replacement rationale rather than silently discarding earlier work.

## User's Strong Beliefs To Engage With

- Major coaching claims flow through raw source snapshots -> normalized facts -> derived metrics -> evidence items -> coaching claims -> coaching findings -> reports/memory/chat.
- `coaching_finding` is the durable user-facing coaching unit; `coaching_claims` are the enforceable citation grain; `evidence_item` is the user-facing citation target.
- Chat retrieves only published reviewed evidence inside explicit user/match/source scope.
- Manual Riot ID lookup is an unverified prototype preview and must not create durable memory, private chat, paid account history, VOD ownership, or shareable long-term profiles.
- Deleting a source must delete or retrieval-disable descendant chunks, embeddings, clips, evidence refs, signed URLs, share links, memory occurrences, and content-bearing model artifacts.
- Riot API keys and secrets stay server-side only.

Challenge anything that weakens enforceability.

## Essential Context

This is a post-game League coaching product. It imports Riot match/timeline data, may render uploaded `.rofl` replays into video clips, may accept fallback video upload, and later may ingest local logs after the match. Generated reports, mistake memory, and chat must cite reviewed evidence and separate known facts from inferred interpretation and unknown gaps.

Current plan state:

- L0 creates `source_sessions`, `source_objects`, `source_lineage_edges`, storage metadata, deletion/export requests, and support-label enums.
- L2 persists `coaching_findings`, `coaching_claims`, claim/evidence refs, and quality checks so evidence support is claim-level.
- Canonical support labels are `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, and `limited_data`.
- Manual Riot ID lookup is an unverified preview path and must not create ownership-dependent features.
- Chat retrieval, memory promotion, report publication, and VOD use must all join against source state, tenant/user scope, deletion status, quality status, and post-game eligibility.

## Current Architecture To Review

Key `PLAN.md` sections:

- 3 and 3.1-3.6: Riot compliance and post-game state machine.
- 4.1-4.6: data sources, RSO, Live Client Data, Replay API, retention.
- 7.1 and 8: evidence spine and data model draft.
- 8.2-8.6: finding schema, evidence schema, mistake memory, chat knowledge model.
- 9.8-9.9: quality gates and chat behavior.
- 12.8 and 14.1-14.7: privacy/legal surfaces and backend controls.
- ADR-001, ADR-007, ADR-010, ADR-012.
- Section 16 L0-L6, plus L8 only as future gated native/local capture context.

Implementation files to sample before final recommendations:

- `/Users/elias/Desktop/LoL_Coach_Project/packages/coaching-schema/src/index.ts` - canonical support labels, evidence scopes, finding/claim/report validators.
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/main.py` - route-level tenant scope, source-session state, privacy/delete endpoints, VOD/replay endpoints.
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/source_lifecycle.py` and `/Users/elias/Desktop/LoL_Coach_Project/services/workers/src/workers/source_lifecycle.py` - deletion/retrieval-disable behavior.
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/migrations/layer_isolation.py` and `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/migrations/verify_layer_isolation.py` - layer migration boundary.
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/riot.py` - manual-preview account boundaries, route-aware Riot calls, raw snapshot lineage.
- `/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/audit-report-batch-12.md` - current compliance and audit-fix gaps.

## Tensions To Resolve

### 1. Rich Future Schema vs Layer-Gated MVP Migrations

Stress test: what exact schema belongs in L0, L2, L2.5, L3A/L3B/3.5, and L4 so implementation agents do not migrate future production surfaces early?

### 2. Evidence Labels vs Claim-Level Evidence

Stress test: a Coach Card says the player died before dragon, lacked wave priority, and mispositioned in river. Timeline supports death timing; VOD is required for wave/spacing. How should that persist and publish?

### 3. Deletion Propagation vs Immutable Audit

Stress test: user deletes one VOD but keeps the account and reports. What remains, what is tombstoned, what is retrieval-disabled, what gets hard-deleted, and what audit metadata may survive?

### 4. Manual Riot ID Preview vs Production Account Ownership

Stress test: a user enters someone else's Riot ID and uploads a `.rofl` claiming it is their game. What blocks durable memory, private chat, account-linked paid history, shareable profile claims, and ownership language?

### 5. Post-Game State Machine vs Web-Only Early Product

Stress test: what is the minimal L0/L1/L2 source-state model that keeps report generation, chat retrieval, evidence drawers, model calls, and later native capture enforcement clean without overbuilding?

## What I Don't Want

- Secrets in frontend, native apps, local config, logs, crash reports, fixtures, cassettes, or bundles.
- Generic vector retrieval without hard `tenant_id`, `user_id`, match, source, and deletion filters before semantic ranking.
- Generated report JSON as the only evidence store.
- Deletion as best-effort without immediate retrieval disabling.
- Riot compliance as copy-only.
- Live coaching, active-match retrieval, hidden-information guesses, teammate scoring, or MMR/ELO replacement.

## What I Do Want

Produce:

- A data-model critique with concrete schema changes or simplifications.
- A support-label and evidence-scope standardization recommendation.
- A minimal-but-future-safe L0-L4 migration boundary.
- A deletion propagation matrix for raw Riot data, replay files, VOD assets, generated clips, findings, claims, evidence refs, report JSON, chunks/embeddings, chat, memory occurrences, share links, signed URLs, and model artifacts.
- Enforcement points for manual Riot ID preview vs verified account linking.
- Riot compliance risks and launch gates, with notes where current official Riot docs or legal review must be checked.
- Git-diff style edits to `PLAN.md`, grouped by section.
- Questions the plan should resolve before scaffold.

## Review Quality Bar

The review is only useful if a fresh implementation agent can turn it into precise plan edits, TDD updates, migrations, validators, or beads. Be concrete about tables, fields, indexes/constraints, route and worker gates, deletion transaction order, retrieval filters, and layer boundaries.
