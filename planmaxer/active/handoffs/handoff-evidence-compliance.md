# Handoff: Evidence Spine, Data Model, Privacy, And Riot Compliance Review

**Date:** 2026-05-03
**Target Reviewer:** Evidence architecture, privacy, tenant isolation, and Riot compliance expert
**Scope:** Fresh-eyes second-pass review of source lineage, claim-level evidence, deletion propagation, account ownership, support labels, and post-game enforcement in `PLAN.md`.

## Expert Framing

You are a senior data architect and privacy/compliance engineer for evidence-heavy AI products. You have built systems where generated claims must be auditable, deletable, tenant-isolated, privacy-preserving, and legally defensible. Draw from healthcare audit trails, financial evidence chains, GDPR-style deletion propagation, multi-tenant retrieval systems, and game-platform policy compliance.

Review the plan as a trust architecture. The product wins only if coaching claims are evidence-backed, scoped, honest about uncertainty, and deletable all the way through derived artifacts.

## Mission

ULTRATHINK and be meticulous. Your job is to review and improve the evidence spine, database model, retention/deletion rules, support labels, tenant isolation, and Riot compliance boundaries in `PLAN.md`.

Do not merely check whether the plan has tables. Ask whether the data model can actually enforce the product promise: no uncited major claims, no live-match coaching, no cross-user retrieval, no source-deletion drift, no hidden-information claims, and no fake account ownership from manual Riot ID lookup.

This is a fresh-eyes second pass. `PLAN.md` already incorporates source objects/lineage, `coaching_claims`, canonical support labels, object-storage metadata, manual lookup boundaries, and a minimal post-game source-state gate. Your job is to decide whether those mechanisms are clear enough for implementation and complete enough for privacy/compliance risk.

## Reviewer Operating Protocol

1. Read `AGENTS.md` first, then read `PLAN.md` cover to cover before reviewing.
2. Treat `PLAN.md` as authoritative over this handoff if wording conflicts.
3. Review enforcement surfaces, not just prose: database shape, API gates, worker gates, retrieval filters, deletion jobs, object storage, share links, and product copy.
4. For every proposed change, explain the enforceability or compliance rationale and provide git-diff style edits grouped by `PLAN.md` section.
5. If you are running as a native coding agent, write your complete response to `planmaxer/active/reviews/evidence_spine_compliance_review_report.md` and do not modify `PLAN.md` directly.

## User's Strong Beliefs To Engage With

- Major coaching claims must flow through raw source snapshots -> normalized facts -> derived metrics -> evidence items -> coaching findings -> reports/memory/chat.
- `coaching_finding` is the durable assertion; `evidence_item` is the user-facing citation target.
- Chat retrieves only published reviewed evidence inside explicit user/match scope.
- Manual Riot ID lookup is an unverified prototype preview and must not create durable memory, private chat, paid account history, VOD ownership, or shareable long-term profiles.
- Deleting a source must delete or retrieval-disable all derived chunks, embeddings, clips, evidence refs, share links, and mistake-memory occurrences.

Challenge anything that weakens enforceability.

## Essential Context

This is a post-game League coaching product. It imports Riot match/timeline data, may render uploaded `.rofl` replays into video clips, may accept fallback video upload, and later may ingest local logs after the match. Generated reports, mistake memory, and chat must cite reviewed evidence and separate known facts from inferred interpretation and unknown gaps.

The plan includes privacy and compliance constraints around Riot policies, RSO/account ownership, legal boilerplate, free tier, server-side secrets, consent records, VOD retention, share links, chat deletion, and active-match lockout.

Current plan state:

- Source lineage starts in Layer 0 through `source_objects`, `source_lineage_edges`, storage metadata, deletion/export requests, and support-label enums.
- Layer 2 persists `coaching_findings`, `coaching_claims`, claim/evidence refs, and quality checks so evidence support is claim-level.
- Canonical support labels are `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, and `limited_data`.
- Manual Riot ID lookup is an unverified preview path and must not create durable account-owned memory, paid account history, private chat, VOD ownership, or shareable long-term profiles.
- Chat retrieval, memory promotion, report publication, and VOD use must all join against source state, tenant/user scope, deletion status, and post-game eligibility.

## Current Architecture To Review

Key plan sections:

- Sections 3 and 3.1-3.6: Riot compliance and post-game state machine.
- Sections 4.1-4.6: data sources, RSO, Live Client Data, Replay API, retention.
- Sections 7.1 and 8: evidence spine and data model draft.
- Sections 8.2-8.6: finding schema, evidence schema, mistake memory, chat knowledge model.
- Sections 9.8-9.9: quality gates and chat behavior.
- Sections 12.8 and 14.1-14.7: privacy/legal surfaces and backend controls.
- ADR-001, ADR-007, ADR-010, ADR-012.

Potential issue to inspect closely: support-label terminology has been standardized in the current plan, but stale aliases or ambiguous UI wording may still appear. Confirm whether deprecated labels are fully normalized before persistence and whether UI labels remain clearly mapped to schema labels.

## Tensions To Resolve

### 1. Rich Future Schema vs Layer-Gated MVP Migrations

Current resolution: the plan documents target tables for VOD, chat, local logs, credits, and memory, but uses a Layer 0-4 migration boundary to migrate only layer-active tables plus future-safe schema stubs.

Why it might be wrong: too much future schema in the plan can confuse implementation, but too little early schema can force rewrites when VOD/chat arrives.

Stress test: what exact schema belongs in Layer 0, Layer 2, Layer 2.5a, Layer 3A/3B/3.5, and Layer 4?

### 2. Evidence Labels vs Claim-Level Evidence

Current resolution: each major finding contains claim-level support through `coaching_claims`, confidence, evidence refs, and known/inferred/unknown limits.

Why it might be wrong: if `coaching_findings` only has one `source_label`, a finding containing multiple claims may require claim-level substructure or stricter finding boundaries.

Stress test: a single Coach Card says the player died before dragon, lacked wave priority, and mispositioned in river. Timeline supports death timing, VOD is required for wave/spacing. How should that persist?

### 3. Deletion Propagation vs Immutable Audit

Current resolution: raw snapshots are append-only while retained, but deletion requests must delete, tombstone, or deidentify sources and disable derived retrieval.

Why it might be wrong: privacy deletion, billing audit, model attempt artifacts, report revision history, object storage, vector embeddings, and share links can pull in different directions.

Stress test: user deletes one VOD but keeps the account and reports. What exact objects remain, what changes to `source_deleted_at`, and what can chat retrieve?

### 4. Manual Riot ID Preview vs Production Account Ownership

Current resolution: manual lookup is allowed for prototype preview but cannot create durable ownership-dependent features.

Why it might be wrong: the boundary may leak through reports, share links, VOD linking, upgrade prompts, or cached history.

Stress test: a user enters someone else's Riot ID and uploads a `.rofl` claiming it is their game. What blocks durable memory, private chat, account-linked paid history, and shareable profile claims?

### 5. Post-Game State Machine vs Web-Only Early Product

Current resolution: active-match quarantine is mostly relevant to future native capture, but Layer 0/1/2 add a minimal source-state gate so report generation, chat retrieval, evidence drawers, model calls, and analytics use only post-game eligible sources.

Why it might be wrong: overbuilding active-session state before native capture could slow MVP, but underbuilding it can make later compliance brittle.

Stress test: what is the minimal Layer 0/1/2 source-state model that keeps later active-match enforcement clean?

## What I Don't Want

- Do not propose moving secrets into frontend, native apps, local config, logs, or bundles.
- Do not propose generic vector retrieval without hard `user_id` and scope filters.
- Do not suggest storing all report evidence only in generated JSON.
- Do not make deletion "best effort" without specifying retrieval disabling.
- Do not hand-wave Riot compliance as copy-only; review enforceable backend/product states.
- Do not recommend building live coaching or active-match retrieval.

## What I Do Want

Please produce:

- A data-model critique with concrete schema changes or simplifications.
- A support-label standardization recommendation.
- A minimal-but-future-safe Layer 0-4 migration boundary.
- A deletion propagation matrix for raw Riot data, VOD/replay assets, generated clips, findings, report JSON, chunks/embeddings, chat, memory occurrences, share links, and model artifacts.
- Enforcement points for manual Riot ID preview vs verified account linking.
- Riot compliance risks in the current plan and how to rewrite them.
- Git-diff style edits to `PLAN.md`, grouped by section.
- Questions I did not ask but should resolve before scaffold.

## Context Docs To Attach

- `AGENTS.md`: especially Riot compliance boundary, evidence spine, replay rendering protocol, and package/tooling rules.
- `PLAN.md`: full plan; focus on sections 3, 4, 7, 8, 9.8, 9.9, 12.8, 14, 15, and 16.
