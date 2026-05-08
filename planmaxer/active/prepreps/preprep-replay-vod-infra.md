# Pre-Prep: Integrate Server-Side Replay Rendering, VOD Pipeline, And Operations Feedback

## Freshness Guard - 2026-05-08

This pre-prep now runs against an implemented monorepo, not a docs-only plan. Before integrating review feedback, read `lol-coach-product-pipeline/audit-report-batch-12.md` and `docs/plan-hub/status/lol-coach-product.yaml` so you do not overwrite current audit-fix context or reintroduce stale Phase 0a/greenfield assumptions.

Use this after receiving the reviewer response generated from `planmaxer/active/handoffs/handoff-replay-vod-infra.md`.

Review doc path: `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/replay_rendering_ops_review_report.md`

## Step 1: Pre-Prep Research

Read, in this order:

1. `AGENTS.md`
2. `PLAN.md`
3. `planmaxer/active/handoffs/handoff-replay-vod-infra.md`
4. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/replay_rendering_ops_review_report.md`

Build a precise mental model of:

- `.rofl` as replay input, not watchable video.
- Server-side render workers as backend infrastructure.
- Selected-window rendering before full-game rendering.
- Manual video upload as fallback.
- Replay asset, replay render job, VOD asset, VOD analysis job, and segment states.
- Private object storage, signed URLs, checksums, retention, deletion, and credit/failure behavior.
- Portability of render-worker contract if Railway cannot host the environment.

Section-level edit surface:

- Primary: `PLAN.md` sections 1.0, 2.1, 4.4, 4.5, 10, 13, 14.4, 14.4.1, 14.4.2, 14.7, ADR-004, ADR-005, ADR-005.5, ADR-013, section 16 Layer 3/9/11, and section 17 Reviewed Moment VOD MVP.
- Shared: sections 3, 5, 7, 8, 9, 12, 18, 19, and 20 only when replay/VOD changes affect product, privacy, evidence, or quality wording.

Do not delete files. Do not create implementation scaffolding. Edit `PLAN.md` in place.

## Step 2: Feedback Integration

Use the reviewer response at:

`/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/replay_rendering_ops_review_report.md`

For each recommendation, classify it as:

- `accept`: improves feasibility, reliability, cost control, or user experience without violating product boundaries.
- `partial`: valuable but needs narrower Layer 3 scope or explicit fallback.
- `reject`: shifts burden to the user, requires desktop/native for the first `.rofl` flow, creates live assistance, or overbuilds full-game rendering too early.
- `defer`: valid for full-game VOD, native capture, or later automation layers.

Integration rules:

- Preserve normal `.rofl` UX as web upload/selection plus backend render workers.
- Preserve selected-window-first rendering.
- Keep manual video upload as fallback, not default.
- Keep optional native/local capture deferred until its entry criteria are met.
- Keep render workers post-game/replay-only.
- Make failures honest and visible; never fake VOD analysis when rendering or alignment fails.

Expected edits:

- Define the minimum credible Layer 3 private beta scope.
- Add or tighten render-worker contract fields: inputs, outputs, status, logs, checksums, environment version, patch/client compatibility, and failure codes.
- Clarify host portability and what API/job contracts remain stable if rendering moves off Railway.
- Add pre-roll/backfill/needs-more-context policy for selected windows.
- Tighten credit/refund behavior for render failures, partial analysis, limited-data results, cancellation, and retries.
- Add operational unknowns that must be researched before implementation.

## Step 3: Fresh-Eyes Optimization

After editing, reread touched sections and check:

- Does Layer 3 remain small enough to ship after Layers 0-2?
- Does the web UX avoid user-managed conversion, OBS, trimming, and codecs?
- Are replay failures specific and actionable?
- Are video-time/game-time alignment limits reflected in evidence and report output?
- Are private storage and deletion semantics clear for replay files, rendered clips, VOD assets, and evidence?
- Are cost controls explicit before paid credits begin?
- Is the render-worker contract portable?

Fix contradictions with small targeted edits.

## Step 4: Sync Pass

Update any affected summaries:

- ADR-004, ADR-005, ADR-005.5, ADR-013.
- Layer 3, Layer 9, and Layer 11.
- Section 17 Reviewed Moment VOD MVP checklist.
- Section 18 replay rendering open questions.
- Section 19 quality bar and failure modes.
- Section 22 immediate next step.

Run targeted `rg -n` searches for `.rofl`, "render", "Replay API", "manual", "fallback", "native", "credit", and "alignment" to catch stale wording.
