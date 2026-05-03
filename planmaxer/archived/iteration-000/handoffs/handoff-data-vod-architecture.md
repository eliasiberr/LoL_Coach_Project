# Handoff: Data, Evidence Spine, And VOD Architecture

## Expert Framing

You are a principal systems architect for AI/video/data products. You have built durable evidence pipelines, long-running job systems, multimodal analysis workflows, privacy-aware object storage, and retrieval systems where provenance matters. Draw from media-processing queues, ML feature stores, audit/event-sourced data models, Postgres-backed SaaS architectures, and evidence/citation pipelines.

Review only this canonical source:

- `PLAN.md`

Treat `PLAN.md` as the source of truth. Ignore old Planmaxer artifacts except as examples of prior review workflow.

## Mission

ULTRATHINK and be meticulous. Your job is to stress-test whether the architecture can support the product thesis:

> A web-first coach that reviews one decisive League moment with evidence, renders `.rofl` replays server-side when visual proof is needed, turns findings into durable memory, and answers follow-up questions only from reviewed evidence.

Do not merely audit table names. Improve the data and job architecture so the system can remain trustworthy when Riot data, VOD assets, replay renders, model outputs, reports, memory, and chat all interact.

## User Beliefs To Engage With

- Postgres is the durable authority; Redis and object storage are supporting systems.
- The evidence spine is the core trust substrate: raw snapshots -> normalized facts -> derived metrics -> evidence items -> coaching findings -> reports/memory/chat.
- `.rofl` files are replay inputs, not video. They must become WebM/MP4 through server-side render workers before visual analysis.
- VOD observations and local-log summaries must write into the same `evidence_items` / `coaching_findings` model rather than becoming separate truth stores.
- Reports are publication envelopes and should not be the only place where major claims live.

Challenge these beliefs where they create avoidable complexity, but preserve provenance, deletion propagation, and evidence-backed coaching.

## Essential Context

The project is greenfield. Recommended stack is Next.js web, FastAPI API, Python workers, SQLAlchemy/Alembic/Pydantic, Supabase Postgres, Redis queues, Cloudflare R2 or Supabase Storage, and direct OpenAI Responses API calls with Structured Outputs.

The first layers import Riot match/timeline data and produce timeline-supported Coach Cards. Layer 3 adds `.rofl` replay upload, server-side rendering of selected review windows, probe/segment/analyze jobs, and VOD-confirmed findings. Layer 4 promotes accepted findings into mistake memory and habit attempts. Later layers add controlled chat, role expansion, native/local logs, full VOD, and broader chat.

## Current Architecture To Review

Key data surfaces in `PLAN.md`:

- Raw Riot snapshots are immutable while retained and referenced by hash/path.
- Normalized `matches`, `match_participants`, `review_windows`, `reviewed_moments`, `player_match_reports`, `coaching_findings`, `evidence_items`, `finding_evidence_refs`, and `report_quality_checks` exist early.
- Future tables include entitlements, replay assets/jobs, VOD assets/jobs/segments, mistake patterns, habits, chat threads/messages/chunks, and local log sessions/batches/summaries.
- Replay render jobs are separate from VOD analysis jobs.
- VOD processing uses separate asset, job, and segment state machines.
- Source deletion must delete or retrieval-disable downstream chunks, embeddings, generated clips, evidence refs, share links, and mistake-memory occurrences.

## Tensions To Resolve

### 1. MVP Schema Minimalism Vs Future Evidence Extensibility

The plan wants a small Layer 1/2 schema but also wants nullable VOD/chat/local-log compatibility fields early. Decide whether the proposed cut avoids future rewrites without overbuilding production migrations.

Stress test: a timeline-only report is later enriched by VOD. Can the system publish a new revision without mutating old claims or breaking memory/chat citations?

### 2. Unified Evidence Spine Vs Overloaded Tables

Putting timeline, VOD, local logs, report sections, and mistake patterns behind `evidence_items` and `coaching_findings` creates consistency. It may also make tables too generic. Decide where polymorphism is helpful and where subtype tables or stricter schemas are needed.

Stress test: a VOD observation is not yet a coaching claim. Does the model keep that distinction clear?

### 3. Server-Side Replay Rendering Vs Operational Reality

The plan requires backend render workers that run compatible League replay environments and render selected windows. Identify missing state, contracts, isolation, observability, and fallback handling.

Stress test: a replay is patch-incompatible, render capacity is unavailable, Replay API is unhealthy, or alignment confidence is low. What exact durable states prevent fake analysis and credit loss?

### 4. Deterministic Jobs Vs AI Workflow Flexibility

The plan rejects Agents SDK for MVP core analysis and favors explicit worker steps with Structured Outputs. Decide whether the job decomposition is deterministic enough for retries, cost controls, and quality gates without making the AI pipeline brittle.

Stress test: an observation call succeeds but synthesis fails; a quality gate requests backfill; a model version changes. What is reused, versioned, or regenerated?

### 5. Deletion Propagation Vs Product Memory

Mistake memory and chat retrieval are valuable only if source-derived objects do not outlive deleted data. Evaluate whether the plan's source-status fields, deletion markers, and retrieval filters are sufficient.

Stress test: a user deletes a VOD that confirmed a recurring mistake. What happens to the finding, evidence drawer, chat chunk, embedding, share link, generated clip, and habit occurrence?

## What I Do Not Want

- Do not propose a native desktop app as the first replay rendering solution.
- Do not treat `.rofl` as directly analyzable video.
- Do not collapse raw data, derived metrics, evidence, and publication into one JSON blob.
- Do not propose a separate vector database before Postgres/pgvector is inadequate.
- Do not solve job complexity by making reports mutable or citations free-form.

## What I Do Want

Deliver a review with:

- A concrete critique of the evidence spine and schema layering.
- A replay-render worker contract review: states, inputs, outputs, failure codes, idempotency, and observability.
- A VOD/AI job decomposition review: segment reuse, backfill policy, quality gates, costs, and model-output versioning.
- A deletion/retrieval propagation threat model.
- Concrete edits to `PLAN.md` expressed in git-diff style or section-by-section replacement language.
- At least five questions I am not asking but should be asking.

## Context Docs To Attach

Attach:

- `PLAN.md`

If you are running as a native coding agent, write your complete response to:

- `planmaxer/active/reviews/review-data-vod-architecture.md`

Do not modify `PLAN.md` directly.
