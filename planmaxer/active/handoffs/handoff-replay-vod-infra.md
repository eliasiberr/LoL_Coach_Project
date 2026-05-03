# Handoff: Server-Side Replay Rendering, VOD Pipeline, And Operations Review

**Date:** 2026-05-03
**Target Reviewer:** Distributed systems, replay rendering, media pipeline, and operations expert
**Scope:** Fresh-eyes second-pass review of selected-window VOD, `.rofl` replay rendering, render-worker portability, and failure/credit semantics in `PLAN.md`.

## Expert Framing

You are a distributed systems and media-infrastructure architect who has built asynchronous video pipelines, game replay/capture systems, worker fleets, private object-storage workflows, and cost-controlled AI analysis jobs. Draw from cloud rendering, FFmpeg pipelines, queue-backed media processing, game-client automation, temporal job orchestration, and production incident design.

Review the plan as an operational feasibility system. The product's premium promise depends on turning a user's downloaded `.rofl` into a watchable selected-window clip with minimal burden, honest failure states, and no live-game assistance.

## Mission

ULTRATHINK and be meticulous. Your job is to pressure-test the `.rofl` replay rendering architecture, VOD state machines, async job design, worker portability, cost controls, failure handling, and web UX implications in `PLAN.md`.

The plan deliberately says replay rendering is part of the early VOD evidence path, not a late convenience. Your review should decide whether that is feasible, what must be narrowed, and what hidden risks need to become explicit before scaffold.

This is a fresh-eyes second pass. `PLAN.md` already contains a first-pass split between Layer 3A selected-window VOD contract and Layer 3B replay-render canary. Your job is to stress-test whether that split is operationally exact enough for implementation.

## Reviewer Operating Protocol

1. Read `AGENTS.md` first, then read `PLAN.md` cover to cover before reviewing.
2. Treat `PLAN.md` as authoritative over this handoff if wording conflicts.
3. Separate the stable web/API/object-storage/VOD contract from the specialized render host. The render host is an implementation detail; the contract should survive Railway, cloud workstation, bare-metal render box, or another approved host.
4. For every proposed change, provide operational rationale and git-diff style edits grouped by `PLAN.md` section.
5. If you are running as a native coding agent, write your complete response to `planmaxer/active/reviews/replay_rendering_ops_review_report.md` and do not modify `PLAN.md` directly.

## User's Strong Beliefs To Engage With

- The normal user burden must stop at downloading/selecting/uploading the `.rofl` file.
- The product must not ask users to manually convert `.rofl`, use OBS, record full replays, trim clips, or manage codecs.
- Server-side render workers should render selected review windows first, not full games.
- Manual clip/VOD upload is a fallback, not the core consumer workflow.
- Optional native/local capture is later and must not be required for the first VOD-backed reviewed-moment flow.

Challenge these if the infrastructure reality demands it, but preserve the product's trust and friction constraints.

## Essential Context

League `.rofl` files are patch/client-version-dependent replay inputs, not normal videos. The plan expects backend replay render workers to run compatible replay-capable League client environments, control replay playback where possible, seek selected windows, record WebM/MP4 segments, upload rendered outputs to private object storage, and then feed those outputs into the normal VOD analysis pipeline.

The first VOD shape is not full-game review. It is replay-rendered reviewed-moment VOD for selected windows, with manual video upload fallback when rendering fails due to patch incompatibility, capacity, Replay API failure, or user preference.

Current plan state:

- Layer 3A builds the selected-window VOD contract, object-storage workflow, signed upload/download flow, probe/segment model, fallback video, partial/limited result handling, and VOD analysis path.
- Layer 3B proves a narrow current-patch replay-render canary for one selected window, one target participant, one render profile, low concurrency, and no production SLA.
- Layer 3.5 introduces visible missing-evidence upgrade copy only after real VOD success/failure states exist.
- Layer 5 owns paid credit enforcement; before then, provisional usage/review units are internal and should not punish technical failures.

## Current Architecture To Review

Key plan sections:

- Sections 1.0, 2.1, 4.4, 4.5: platform strategy, VOD review, Replay API, user-provided video.
- Sections 10.0-10.4: VOD state model, upload flow, auto-record flow, replay capture flow, segment selection.
- Sections 13 and 13.1-13.4: web replay rendering UX and optional native capture boundaries.
- Sections 14.4, 14.4.1, 14.4.2, 14.7: video worker, replay render worker, AI analysis pipeline, operations.
- ADR-004, ADR-005, ADR-005.5, ADR-013.
- Layers 3A, 3B, and 3.5 in section 16 and the Selected-Window VOD and Replay Render checklist in section 17.

## Tensions To Resolve

### 1. Layer 3A Contract vs Layer 3B Render Feasibility

Current resolution: Layer 3A can ship the VOD contract and fallback pipeline before Layer 3B proves replay render execution.

Why it might be wrong: the boundary may still leak. If the API, UX, quality gates, or credit states implicitly assume render success, Layer 3A is not genuinely host-portable.

Stress test: what exact API objects, states, artifact records, and user-visible statuses let selected-window VOD work even while replay rendering is still a private canary?

### 2. Railway MVP Host vs Specialized Render Workers

Current resolution: Railway can host orchestration and ordinary workers; render execution should default to a specialized host class until proven otherwise.

Why it might be wrong: render workers may need GPU/graphics/Windows/client environments that ordinary Railway services cannot support. The plan may need a concrete "portable contract" and early fallback host strategy.

Stress test: if Railway cannot run the render environment, what stays unchanged in the API/job/object-storage contract?

### 3. Selected Windows vs Need For Context

Current resolution: render selected windows first to bound cost.

Why it might be wrong: some VOD claims require context before/after the selected moment: wave setup, recall sequence, objective setup, or fight entry. Too-narrow windows may cause bad coaching.

Stress test: what window sizes, pre-roll/backfill policy, and "needs_more_context" behavior prevent false certainty?

### 4. Replay Time Alignment vs Evidence Integrity

Current resolution: store game-time/video-time alignment fields and confidence; low alignment produces limited-data findings.

Why it might be wrong: timing drift or uncertain alignment can corrupt citations, habit tracking, and chat answers.

Stress test: how should the system publish a useful finding when video time is known but game time is uncertain?

### 5. Credit/Cost Handling vs Partial Results

Current resolution: failed technical jobs restore units/credits; partial jobs consume only if the user accepts a usable review.

Why it might be wrong: this needs exact state transitions and idempotency semantics before billing.

Stress test: render succeeds for one window, video analysis fails for another, quality gate downgrades the final result to limited_data. What does the user see and what is billed?

## What I Don't Want

- Do not propose making the user do manual conversion/recording as the normal product flow.
- Do not propose full-game rendering as the first default.
- Do not couple the web/API contract to a single render host.
- Do not ignore private object storage, signed URLs, checksums, retention, and deletion.
- Do not invent live-game features, overlays, active-match analysis, or Replay API live assistance.
- Do not hand-wave patch compatibility or failure codes.

## What I Do Want

Please produce:

- A feasibility critique of the Layer 3A/3B split and the exact minimum private canary scope.
- A recommended render-worker contract: inputs, outputs, state transitions, idempotency keys, logs, artifacts, and failure codes.
- A worker deployment strategy with a fallback if Railway cannot host rendering.
- A selected-window/backfill policy that protects coaching quality while bounding cost.
- A VOD/replay state-machine revision if needed, explicitly separating replay assets, render jobs, VOD assets, and VOD analysis jobs.
- A cost and credit policy for failures, partials, retries, and user cancellation.
- Git-diff style edits to `PLAN.md`, grouped by section.
- A list of infrastructure unknowns that must be researched against current Riot/client/platform docs before implementation.

## Context Docs To Attach

- `AGENTS.md`: especially replay rendering protocol, post-game boundary, and no native capture before its layer.
- `PLAN.md`: full plan; focus on sections 1.0, 2.1, 4.4, 4.5, 10, 13, 14.4, 14.7, 15, 16, and 17.
