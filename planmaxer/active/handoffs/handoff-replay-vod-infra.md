# Handoff: Server-Side Replay Rendering, VOD Pipeline, And Operations Review

**Date:** 2026-05-03
**Freshness audit:** 2026-05-08
**Target Reviewer:** Distributed systems, replay rendering, media pipeline, and operations expert
**Scope:** Fresh-eyes second-pass review of selected-window VOD, `.rofl` replay rendering, render-worker portability, and failure/credit semantics in `PLAN.md`.
**Canonical output path:** `planmaxer/active/reviews/replay_rendering_ops_review_report.md`

## Fresh-Agent Read Order

Read these before writing the review:

1. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - replay protocol, no native-first drift, no destructive operations, official-docs rule.
2. `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - authoritative product/spec source. Read fully.
3. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md` - skim P3A0, P3A, P3B0, P3B, P3.5, P9, and PF11 phase boundaries.
4. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md` - skim replay/VOD tests, state-machine transition tests, `T-L3B-CC-900`, and the critical compliance spine.
5. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md` - skim mock render-worker expectations and local MinIO/object-storage contracts.

Treat `PLAN.md` as authoritative if any handoff, review, TDD, strategy, bead, or generated prompt conflicts with it. Do not use older active handoffs that embed copied `PLAN.md` text as source context.

## Current Project Context

The repo is no longer greenfield. Current code exists in `apps/web`, `packages/coaching-schema`, `services/api`, `services/workers`, and `services/replay-renderer`, including mock replay-renderer contracts, VOD/replay API surfaces, replay upload UI, and many unit/e2e tests. Treat `PLAN.md` as the product/spec authority, but inspect the live implementation before finalizing recommendations.

As of 2026-05-08, a completion audit reported `CRITICAL_GAPS`. Replay/VOD-specific gaps include mock-only replay proof for the first external beta, missing monitored real-canary metrics, and beta success metrics that do not yet aggregate `.rofl` upload attempt rate and selected-window render success rate. These are not abstract future risks; they are current audit-fix work.

The plan has already been upgraded for FR IDs, Appendix A coverage, migration-boundary rows, validator/state-machine anchors, and cross-cutting constraints. The downstream TDD currently includes replay render canary tests, state-machine transition tests, migration boundary tests, and the replay-world-vs-player-POV guard.

The first VOD implementation is selected-window only. It must not promise full-game replay rendering, old-patch coverage, a production SLA, or desktop/native installation. The API/object-storage/job contract must survive moving render execution from Railway to a specialized host.

## Expert Framing

You are a distributed systems and media-infrastructure architect who has built asynchronous video pipelines, game replay/capture systems, worker fleets, private object-storage workflows, and cost-controlled AI analysis jobs. Draw from cloud rendering, FFmpeg pipelines, queue-backed media processing, game-client automation, temporal job orchestration, and production incident design.

Review the plan as an operational feasibility system. The product's premium promise depends on turning a user's downloaded `.rofl` into a watchable selected-window clip with minimal burden, honest failure states, and no live-game assistance.

## Mission

ULTRATHINK and be meticulous. Pressure-test the `.rofl` replay rendering architecture, VOD state machines, async job design, worker portability, cost controls, failure handling, and web UX implications in `PLAN.md`.

The plan deliberately says replay rendering is part of the early VOD evidence path, not a late convenience. Decide whether that is feasible, what must be narrowed, and what hidden risks need to become explicit before scaffold.

This is a fresh-eyes second pass. `PLAN.md` already splits Layer 3A selected-window VOD contract from Layer 3B replay-render canary. Your job is to stress-test whether that split is operationally exact enough for implementation agents.

## Reviewer Operating Protocol

1. Read the required source docs in the order above before reviewing.
2. Treat `PLAN.md` as authoritative over this handoff if wording conflicts.
3. Separate the stable web/API/object-storage/VOD contract from specialized render execution. The contract should survive Railway, cloud workstation, bare-metal render host, or another approved host.
4. Cross-check live code where relevant, especially render status contracts, private storage contracts, mock worker behavior, render-host metrics, replay upload UI, and VOD/replay tests.
5. For every proposed change, provide operational rationale and git-diff style edits grouped by `PLAN.md` section.
6. If you are running as a native coding agent, write your complete response to `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/replay_rendering_ops_review_report.md` and do not modify `PLAN.md` directly. If that review already exists, preserve useful prior findings and add a dated addendum or replacement rationale rather than silently discarding earlier work.

## User's Strong Beliefs To Engage With

- The normal user burden must stop at downloading/selecting/uploading the `.rofl` file.
- The product must not ask users to manually convert `.rofl`, use OBS, record full replays, trim clips, or manage codecs.
- Server-side render workers should render selected review windows first, not full games.
- Manual clip/VOD upload is fallback, not the core consumer workflow.
- Optional native/local capture is later and must not be required for the first VOD-backed reviewed-moment flow.
- Replay rendering is post-game/replay-only and must never become live tactical help, active-match model calls, or live Replay API assistance.

Challenge these if infrastructure reality demands it, but preserve the product's trust and friction constraints.

## Essential Context

League `.rofl` files are patch/client-version-dependent replay inputs, not watchable videos. The plan expects backend replay render workers to run compatible replay-capable League client environments, control replay playback where possible, seek selected windows, record WebM/MP4 segments, upload rendered outputs to private object storage, and then feed those outputs into the normal VOD analysis pipeline.

Current layer shape:

- L3A builds selected-window VOD contracts, signed upload/download, object storage, VOD assets/jobs/segments, fallback video, partial results, and VOD analysis.
- L3B proves a current-patch replay-render canary for one selected window, one target participant, one render profile, low concurrency, and no production SLA.
- L3.5 exposes missing-evidence upgrade copy only after real VOD success/failure states exist.
- L5 owns paid credit enforcement; before then, provisional units should not punish technical failures.
- L9/full-game VOD and L11 automation remain later, gated expansions.

## Current Architecture To Review

Key `PLAN.md` sections:

- 1.0, 2.1, 4.4, 4.5: platform strategy, VOD review, Replay API, user-provided video.
- 8.1 and 8.2: replay/VOD entities, source lifecycle, claim/evidence compatibility.
- 10.0-10.6: VOD state model, upload flow, replay capture flow, segment selection, VOD standards.
- 13.0-13.4: web replay rendering UX and optional native boundaries.
- 14.4, 14.4.1, 14.4.2, 14.7: video worker, render worker, AI analysis, operations.
- ADR-004, ADR-005, ADR-005.5, ADR-013.
- Section 16 Layers 3A, 3B, 3.5, 9, and 11.

Implementation files to sample before final recommendations:

- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/replay_contract.py`, `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/render_status.py`, and `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/storage_contract.py` - current API-side VOD/replay contract.
- `/Users/elias/Desktop/LoL_Coach_Project/services/api/src/app/review_window_selection.py` - selected-window and full-game boundary behavior.
- `/Users/elias/Desktop/LoL_Coach_Project/services/replay-renderer/src/replay_renderer/render_host.py` and `/Users/elias/Desktop/LoL_Coach_Project/services/replay-renderer/src/replay_renderer/mock_worker.py` - render-host canary and mock contract.
- `/Users/elias/Desktop/LoL_Coach_Project/services/workers/src/workers/vod_segments.py` and `/Users/elias/Desktop/LoL_Coach_Project/services/workers/src/workers/video_probe.py` - worker-side segment/probe behavior.
- `/Users/elias/Desktop/LoL_Coach_Project/apps/web/app/replay-upload/page.tsx` - current user-facing replay upload surface.
- `/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/audit-report-batch-12.md` - current replay/beta audit gaps.

## Tensions To Resolve

### 1. Layer 3A Contract vs Layer 3B Render Feasibility

Stress test: what exact API objects, states, artifact records, and user-visible statuses let selected-window VOD work even while replay rendering is still a private canary?

### 2. Railway MVP Host vs Specialized Render Workers

Stress test: if Railway cannot run the render environment, what stays unchanged in the API/job/object-storage contract?

### 3. Selected Windows vs Need For Context

Stress test: what window sizes, pre-roll/backfill policy, and `needs_more_context` behavior prevent false certainty while bounding cost?

### 4. Replay Time Alignment vs Evidence Integrity

Stress test: how should the system publish a useful finding when video time is known but game time is uncertain?

### 5. Credit/Cost Handling vs Partial Results

Stress test: render succeeds for one window, video analysis fails for another, quality gate downgrades the final result to `limited_data`. What does the user see and what is billed?

## What I Don't Want

- User-managed conversion, OBS, trimming, codecs, or full replay recording as normal flow.
- Full-game rendering as the first default.
- Coupling the web/API contract to one render host.
- Ignoring private object storage, signed URLs, checksums, retention, deletion, and audit logs.
- Live-game features, overlays, active-match analysis, live Replay API assistance, or active-match model calls.
- Hand-waved patch compatibility, alignment uncertainty, failure codes, queue idempotency, or credit restoration.

## What I Do Want

Produce:

- A feasibility critique of the Layer 3A/3B split and exact minimum private canary scope.
- A recommended render-worker contract: inputs, outputs, state transitions, idempotency keys, logs, artifacts, checksums, environment versions, and failure codes.
- A deployment strategy with a fallback if Railway cannot host rendering.
- A selected-window/backfill policy that protects coaching quality while bounding cost.
- A VOD/replay state-machine revision if needed, explicitly separating replay assets, render jobs, VOD assets, VOD analysis jobs, and segments.
- A cost and credit policy for failures, partials, retries, cancellation, and user-accepted limited results.
- Git-diff style edits to `PLAN.md`, grouped by section.
- Infrastructure unknowns that must be researched against current Riot/client/platform docs before implementation.
- At least five questions the plan should answer before scaffold.

## Review Quality Bar

The review is only useful if a fresh implementation agent can turn it into precise plan edits, TDD updates, or beads. Be concrete about state names, transition rules, failure enum classes, hosted-vs-portable contract boundaries, and which claims must downgrade instead of publish.
