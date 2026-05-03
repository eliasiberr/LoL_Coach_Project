# Server-Side Replay Rendering, VOD Pipeline, And Operations Review

**Date:** 2026-05-02  
**Scope:** Operational feasibility review of `.rofl` replay rendering, VOD state machines, async job design, worker portability, cost controls, failure handling, and web UX implications in `PLAN.md`.

> Note: `AGENTS.md` was not included in the prompt, so this report treats the user-supplied constraints and summaries as authoritative.

---

## Verdict

Layer 3 is **feasible only as a narrow private render canary**, not as a broad external-beta dependency. The plan is directionally right that `.rofl` rendering must become a first-class evidence path, because `.rofl` files are replay inputs, not video. But the current plan underestimates how different replay rendering is from normal VOD processing.

The key correction: **Layer 3 should be split into a stable VOD pipeline plus a narrowly scoped server-render canary.** The web/API/object-storage/job contract should ship before the render environment is fully proven. The first external beta should not depend on replay rendering success across old patches, all regions, all windows, or all replay files.

Current Riot docs support the conceptual mechanics: the Replay API exposes local playback, render, recording, and sequence endpoints, but it is disabled by default and must be enabled in `game.cfg`; it also records to a local filepath through the running replay-capable game client. That means replay rendering is not a decoder problem. It is controlled game-client automation plus capture/record/upload orchestration.

The largest feasibility risks are not in the AI pipeline. They are in **client runtime support, patch compatibility, automation policy, account/session handling, Windows/GPU/display environment, and operational isolation**. Riot’s support docs also say replays expire after a patch cycle, and the client exposes only recent downloaded replays to users, which confirms the plan’s patch-bound warning and makes old-patch support a product/ops decision, not a nice-to-have.

---

## 1. Feasibility Critique Of Layer 3

The plan is strongest where it says:

- user burden stops at downloading/selecting/uploading `.rofl`;
- render selected windows first;
- manual video upload is fallback, not default;
- `.rofl` is never treated as video;
- failures must be honest and non-billable;
- VOD observations become canonical evidence and findings.

The plan is weakest where it implies that a render worker is just another worker service. It is not. A replay render worker is closer to a **remote game-client workstation fleet** than a Python/Celery/FFmpeg worker.

League’s current system requirements create a concrete hosting constraint: Riot lists League as supported only on Windows and macOS, says other operating systems such as Linux are unsupported, and for Windows lists retail Windows versions, with Enterprise and Server not supported. It also requires DX11-level hardware and TPM 2.0 on supported Windows versions. Railway, meanwhile, runs services as containers, has ephemeral storage unless volumes are used, and explicitly says it is not well-equipped for GPU-compute workloads; its own guide also says Railway is CPU-based and does not offer GPU instances.

That does not mean the architecture is impossible. It means **Railway should host the API, queues, orchestrator, ordinary workers, and maybe video probing/packet preparation; it should not be assumed to host the League replay renderer**.

There is also a policy risk the plan should make explicit. Riot’s developer policy allows training tools that let players view their own match histories and aggregate stats, but disallows game-session-specific unknown information and apps that dictate player decisions. The post-game framing is aligned with that. However, Riot’s terms and privacy materials also prohibit unauthorized third-party programs, bots, trainers, scripts, and automation programs that interact with Riot services, and Riot says League Client API usage should be registered and described in the Developer Portal. A commercial server-side client automation fleet should be reviewed with Riot before it becomes a production dependency.

---

## 2. Smallest Credible Layer 3 Private Beta

The smallest credible Layer 3 should prove **one thing**:

> Can the backend turn a user-uploaded, current-patch `.rofl` for an imported ranked match into one private, watchable, selected-window clip, then attach one VOD-confirmed or VOD-limited finding without user conversion work?

### Layer 3A: VOD Pipeline Without Replay Render Dependency

This should ship first inside Layer 3:

- signed upload for `.rofl` and fallback video;
- private object storage metadata, checksum, consent, retention, delete propagation;
- `replay_asset`, `replay_render_job`, `vod_asset`, `vod_analysis_job`, `vod_segment`;
- asset/job/segment states;
- FFmpeg probe for already-rendered or manually uploaded videos;
- selected-window segmentation;
- visual observation schema;
- VOD evidence drawer;
- credit/unit pending-hold semantics;
- render job orchestration API that can point to any host.

This is not making manual video the core workflow. It is building the **stable contract** so the replay renderer can be swapped in without changing the product surface.

### Layer 3B: Replay-Render Canary

Scope should be deliberately narrow:

- one platform/region first, preferably the founder’s real beta region;
- current patch only, no patch archive;
- one render environment image/version active at a time;
- one user-uploaded `.rofl` linked to one imported match;
- one target participant;
- one selected window;
- 720p, 30fps, WebM first, MP4 remux/transcode only if needed;
- no audio by default;
- no full-game render;
- no multi-window bundles initially;
- no old-patch retry promise;
- no paid credit consumption unless the final Coach Card passes quality;
- hard concurrency cap, such as one or two render slots;
- private beta copy: “Replay rendering is in beta. If render fails, your review unit is restored and you can use fallback video.”

Success criteria:

- render success rate by current patch;
- median render queue age;
- median render duration per clip second;
- alignment confidence distribution;
- failure code distribution;
- percentage of jobs requiring manual fallback;
- percentage of reports downgraded to limited-data despite render success;
- user usefulness rating for VOD-confirmed finding.

Layer 3 should not claim production readiness until replay rendering survives at least one patch rollover. Patch rollover is where this system will fail in production if not explicitly tested.

---

## 3. Render-Worker Contract

The render-worker contract should be **host-portable and database-authoritative**. Redis may dispatch, but Postgres owns truth.

### Render Request Input

```json
{
  "schema_version": "replay_render_request.v1",
  "job_id": "uuid",
  "idempotency_key": "replay_asset_id:window_set_digest:render_profile:environment_family",
  "user_id": "uuid",
  "replay_asset": {
    "id": "uuid",
    "storage_key": "private/replays/...",
    "sha256": "hex",
    "byte_size": 1234567,
    "content_type": "application/octet-stream",
    "detected_patch": "optional",
    "riot_match_id": "EUW1_123",
    "platform_id": "EUW1",
    "uploaded_at": "timestamp"
  },
  "match_context": {
    "match_id": "uuid",
    "riot_match_id": "EUW1_123",
    "game_version": "16.9.1",
    "game_duration_ms": 1832000,
    "target_puuid": "encrypted-or-hashed-ref",
    "target_participant_id": 6,
    "champion_id": 222,
    "role": "BOTTOM",
    "queue_id": 420
  },
  "requested_windows": [
    {
      "window_id": "uuid",
      "segment_key": "death_before_dragon:game_742000_802000:v1",
      "game_time_start_ms": 712000,
      "game_time_end_ms": 812000,
      "priority": 1,
      "selection_reason": "death_before_objective",
      "required": true
    }
  ],
  "render_profile": {
    "profile_id": "lol_replay_720p30_webm_v1",
    "resolution": "1280x720",
    "fps": 30,
    "codec": "webm_vp9_or_supported_client_codec",
    "audio": false,
    "camera_mode": "target_locked_or_default_replay",
    "hud_mode": "default",
    "pre_seek_settle_ms": 5000,
    "recording_extra_preroll_ms": 3000,
    "recording_extra_postroll_ms": 3000,
    "max_output_bytes": 300000000,
    "max_render_wall_clock_seconds": 900
  },
  "storage": {
    "input_signed_get_url_ref": "opaque-secret-ref-not-logged",
    "output_bucket": "vod-private",
    "output_prefix": "private/rendered/{job_id}/",
    "upload_method": "worker_service_credentials_or_presigned_put",
    "kms_policy": "default"
  },
  "callback": {
    "api_base": "https://api.example.com",
    "status_endpoint": "/internal/replay-render/jobs/{job_id}/events",
    "auth_ref": "worker_identity"
  },
  "budget": {
    "max_attempts": 2,
    "max_windows": 1,
    "max_total_video_seconds": 120,
    "max_storage_bytes": 500000000
  }
}
```

Important: signed URLs must never be serialized into logs. Store an opaque secret reference or deliver credentials through worker identity. R2 supports presigned URLs for temporary object access without exposing credentials, and private Supabase buckets require auth or signed URLs for non-public access.

### Render Output

```json
{
  "schema_version": "replay_render_result.v1",
  "job_id": "uuid",
  "status": "succeeded",
  "render_environment": {
    "environment_id": "lol-render-win11-dx11-16.9.1-2026-05-02",
    "environment_family": "windows_gpu_workstation",
    "league_client_version": "16.9.1",
    "replay_api_openapi_hash": "sha256",
    "driver_version": "redacted",
    "worker_id": "worker-abc",
    "worker_region": "eu-west"
  },
  "outputs": [
    {
      "window_id": "uuid",
      "segment_key": "death_before_dragon:game_742000_802000:v1",
      "object_key": "private/rendered/{job_id}/{segment_key}.webm",
      "sha256": "hex",
      "byte_size": 78122344,
      "content_type": "video/webm",
      "duration_ms": 106000,
      "width": 1280,
      "height": 720,
      "fps": 30,
      "has_audio": false,
      "game_time_start_ms": 712000,
      "game_time_end_ms": 812000,
      "video_time_start_ms": 0,
      "video_time_end_ms": 106000,
      "alignment": {
        "confidence": "high",
        "method": "replay_api_time_seek_plus_timeline_anchor",
        "estimated_error_ms": 1500,
        "anchors": [
          {
            "type": "replay_playback_time",
            "game_time_ms": 712000,
            "video_time_ms": 0
          }
        ]
      }
    }
  ],
  "metrics": {
    "queue_wait_ms": 12000,
    "startup_ms": 87000,
    "seek_ms": 9000,
    "record_ms": 108000,
    "encode_ms": 0,
    "upload_ms": 11000,
    "total_wall_clock_ms": 229000
  },
  "logs": {
    "structured_log_key": "private/render-logs/{job_id}/events.jsonl",
    "redacted_text_log_key": "private/render-logs/{job_id}/worker.log"
  }
}
```

### Failure Output

```json
{
  "schema_version": "replay_render_result.v1",
  "job_id": "uuid",
  "status": "failed_final",
  "failure_code": "unsupported_patch",
  "failure_stage": "patch_compatibility_check",
  "retryable": false,
  "user_visible_message_key": "replay_patch_not_supported",
  "technical_summary": "Replay requires client 16.8.x but supported environment is 16.9.x.",
  "artifacts": {
    "structured_log_key": "private/render-logs/{job_id}/events.jsonl",
    "diagnostic_bundle_key": "private/render-logs/{job_id}/diagnostic.zip"
  },
  "credit_action": "release_hold",
  "next_actions": ["fallback_video_upload", "timeline_only_review"]
}
```

### Failure Codes

Use explicit enums. Do not collapse these into `render_failed`.

```text
invalid_replay
replay_hash_mismatch
replay_upload_incomplete
replay_metadata_unreadable
match_link_failed
target_participant_not_found
unsupported_patch
patch_environment_missing
client_install_unavailable
client_launch_failed
client_auth_required
client_terms_or_update_blocked
client_update_in_progress
anti_cheat_or_policy_blocked
replay_api_disabled
replay_api_unavailable
replay_api_schema_changed
replay_load_failed
replay_seek_failed
recording_start_failed
recording_poll_timeout
recording_output_missing
recording_codec_unsupported
render_output_corrupt
render_output_too_large
upload_failed
checksum_mismatch
alignment_low
capacity_unavailable
worker_preempted
worker_unhealthy
budget_exceeded
user_cancelled
source_deleted
```

`client_auth_required`, `client_terms_or_update_blocked`, and `anti_cheat_or_policy_blocked` are especially important. If they appear even once, they should block expansion until policy and environment questions are resolved.

### Render Job States

Replace the current replay states with a more operational state machine:

```text
created
-> awaiting_upload
-> uploaded
-> checksum_verified
-> metadata_extracting
-> metadata_ready
-> match_linking
-> render_planning
-> waiting_for_supported_environment
-> queued_for_render
-> lease_acquired
-> worker_preflight
-> fetching_replay
-> environment_preparing
-> client_launching
-> replay_loading
-> replay_api_ready
-> seeking_window
-> recording_window
-> uploading_rendered_artifact
-> verifying_rendered_artifact
-> rendered_asset_created
-> ready_for_vod_probe
-> completed
```

Alternate/terminal states:

```text
needs_supported_environment
needs_user_fallback_video
needs_more_context
completed_partial
failed_retryable
failed_final
cancel_requested
cancelled
expired
source_deleted
```

This is verbose, but the UI can group it into simple labels. Ops needs the detail.

### Idempotency Keys

The plan’s keys are mostly right. Adjust render job idempotency:

```text
replay_asset_id
+ requested_window_set_digest
+ render_profile_id
+ environment_family
+ required_client_version
```

Do **not** include a specific worker ID. The same job should be retryable on another worker. Do include `required_client_version` or `patch_environment_version`, because the same `.rofl` may be retried against a newly available compatible environment.

Rendered output key:

```text
replay_render_job_id + segment_key + render_profile_id
```

Upload artifact key:

```text
object_key + sha256 + byte_size
```

---

## 4. Deployment Strategy

### Recommended Topology

```text
Railway / normal app host
  web app
  FastAPI API
  Redis
  scheduler/orchestrator
  Riot import worker
  report/quality worker
  video probe/packet worker where CPU-only is enough
  replay render dispatcher
  status/event ingestion

Specialized render host
  League-capable render environments
  worker agent
  short-lived object-storage credentials
  no public inbound route except worker-control channel if needed
  outbound only to API/object storage/provider endpoints
```

Railway remains valuable. It just should not be the first-choice place for League client rendering. Railway can deploy Docker-image services and ordinary workers, but the render workload likely needs display-capable graphics, Windows/macOS support, larger ephemeral scratch space, possibly durable client-version images, and a user-session-like desktop environment. Railway’s current docs do not establish that it can run that class of workload, and they explicitly say it is CPU-based/no GPU for relevant use cases.

### Fallback Host Strategy

Use a two-level fallback.

**Fallback A: specialized cloud workstation/GPU VM**

Test AWS/GCP/Azure-style GPU workstations or bare-metal hosts with display-capable GPUs. AWS documents gaming/NVIDIA GRID drivers for GPU-backed EC2 instances, and Google documents Windows GPU workstations with display-capable GPUs, but this only solves graphics/display plumbing; it does not solve Riot support, Windows retail-vs-server support, client automation, account, or policy approval.

**Fallback B: controlled physical render box**

For the first canary, a single locked-down physical Windows 11 render machine may be more realistic than cloud. It can satisfy GPU/display/TPM constraints more naturally, reveal patch/client behavior faster, and avoid pretending a cloud provider solved client support. The API contract remains identical.

The important architecture decision:

> The render host is an implementation detail. The API contract, job states, object keys, idempotency, logs, and failure codes must not change when moving from local physical box to cloud GPU VM to managed fleet.

### Worker Lease Model

Use pull-based leases:

1. Worker registers capability:

```json
{
  "worker_id": "worker-abc",
  "environment_family": "windows_gpu_workstation",
  "supported_client_versions": ["16.9.1"],
  "render_profiles": ["lol_replay_720p30_webm_v1"],
  "max_concurrent_jobs": 1,
  "health": "healthy"
}
```

2. Worker asks for a lease:

```text
POST /internal/render-workers/lease
```

3. API returns one eligible job and lease expiry.

4. Worker heartbeats with current phase and progress.

5. If heartbeat expires, job returns to `failed_retryable` or `queued_for_render` depending on stage and attempt count.

6. Worker never decides credit consumption. It only reports render facts.

---

## 5. Selected-Window And Backfill Policy

The current plan says “selected windows first,” which is correct. But it needs specific windows and a non-hallucination backfill rule.

### Default Selected Moment Windows

For the first ADC beta:

```text
death_before_objective:
  base: 35s before death -> 12s after death
  context: if objective spawn/secure is relevant, include until objective event if within +45s
  hard cap: 100s

unsafe_damage_window / teamfight_positioning:
  base: 20s before first damage/engage -> 15s after death/fight exit
  hard cap: 75s

bad_reset / unspent_gold_before_fight:
  base: 35s before recall-decision point or rotation -> 20s after fight start/death
  optional backfill: prior wave crash/recall opportunity
  hard cap: 120s

farm_drop_after_lane:
  not eligible for first replay-render canary unless user selects a timestamp
  reason: often needs broader map context and repeated windows

positive_disciplined_fight_entry:
  base: 15s before fight entry -> 20s after contribution/exit
  hard cap: 60s
```

### Backfill Rules

Backfill should be allowed only when it protects truthfulness:

```text
max_initial_windows = 1
max_initial_seconds = 100
max_backfill_windows = 1
max_backfill_seconds = 60
max_total_rendered_seconds_private_beta = 160
```

Backfill triggers:

- the finding depends on wave state but the wave state is not visible in the selected clip;
- the finding depends on recall opportunity but the selected clip starts after the opportunity;
- the finding depends on objective setup and the clip starts after the first river move;
- the model/evaluator says a major claim would be unsupported without prior context;
- video/game alignment is medium and a second anchor event is needed.

Backfill should not trigger merely because the model wants more detail. It should trigger only when a **planned publishable claim** would otherwise be false-certainty.

### `needs_more_context`

Use `needs_more_context` when:

- the selected clip shows the outcome but not the decision point;
- the clip supports “what happened” but not “better play”;
- the VOD contradicts the timeline heuristic;
- there is no positive behavior visible and the report would invent one;
- the main finding would require lane/wave/objective context outside the cap.

User-facing copy:

> “We rendered the moment, but the clip starts after the key setup decision. I can give a limited timing review, or you can use one more review window to check the setup.”

Private beta behavior: do not charge unless the user accepts the limited review or approves additional backfill.

---

## 6. Evidence Integrity And Alignment Policy

The plan’s alignment fields are right, but the publication rules need sharpening.

### Alignment Levels

```text
high:
  estimated error <= 2s
  evidence may cite game time and video time
  UI can show "12:42 / clip 00:31"

medium:
  estimated error <= 7s
  evidence may cite approximate game window and exact video time
  UI should show "about 12:42 / clip 00:31"

low:
  estimated error > 7s or unknown
  evidence cites video time only
  game-time claims must come from Riot timeline separately
```

### Publishing When Video Time Is Known But Game Time Is Uncertain

Allowed:

> “In the rendered clip at 00:31, you step forward before your frontline can enter. Riot timeline separately confirms your death occurred at 12:42, but this clip’s exact game-clock alignment is uncertain.”

Not allowed:

> “At exactly 12:42, you stepped forward too early.”

Data model addition:

```text
evidence_items.alignment_status
  high | medium | low | unaligned

evidence_items.time_citation_mode
  game_time_and_video_time | approximate_game_time_and_video_time | video_time_only
```

For `alignment_low`, do not memory-promote the VOD finding unless the underlying pattern is also supported by timeline evidence.

---

## 7. VOD/Replay State-Machine Revision

Current state machines are good but not operational enough. Revise Section 10.0 around four separate state families.

### `replay_assets`

```text
created
-> upload_pending
-> uploaded
-> checksum_verified
-> metadata_extracting
-> metadata_ready
-> linked_to_match
-> renderable_candidate

terminal:
upload_expired | invalid_replay | match_link_failed | deleted
```

### `replay_render_jobs`

```text
created
-> render_planning
-> waiting_for_supported_environment
-> queued
-> leased
-> worker_preflight
-> rendering
-> artifact_uploading
-> artifact_verifying
-> completed

alternate:
needs_supported_environment
needs_user_fallback_video
completed_partial
failed_retryable
failed_final
cancel_requested
cancelled
source_deleted
```

### `vod_assets`

```text
created
-> upload_pending
-> uploaded
-> checksum_verified
-> probing
-> ready_for_analysis
-> analysis_linked
-> archived

terminal:
upload_expired | invalid_file | probe_failed | deleted
```

### `vod_analysis_jobs`

```text
created
-> credit_hold_pending
-> queued
-> selecting_segments
-> analyzing_segments
-> merging_observations
-> generating_findings
-> quality_checking
-> awaiting_user_acceptance_for_partial
-> publishing
-> completed

alternate:
completed_partial
limited_data
needs_more_context
failed_retryable
failed_final
cancel_requested
cancelled
source_deleted
```

Separate `limited_data` from `completed_partial`. They are not the same:

- `completed_partial`: not all requested windows completed.
- `limited_data`: completed evidence is insufficient for strong claims.
- A job can be both partial and limited; store one primary status plus flags.

---

## 8. Cost And Credit Policy

The current principle is right: failed technical jobs do not consume credits; partial jobs consume only if accepted. The plan needs exact billing states.

### Credit Ledger States

```text
not_required_private_beta
hold_pending
held
released
consumed
refunded
expired
disputed
```

### Job-To-Credit Transitions

```text
job created
  -> hold_pending

user confirms processing
  -> held

technical failure before usable review
  -> released

render succeeds, analysis fails, no usable finding
  -> released

render succeeds, one usable limited-data finding
  -> awaiting_user_acceptance_for_partial

user accepts partial/limited result
  -> consumed at discounted or declared cost

user rejects partial/limited result
  -> released

quality gate pass
  -> consumed

user cancellation before worker lease
  -> released

user cancellation after render started
  -> released for private beta; later may become cancellation policy, but do not charge until usable review exists

source deleted before publication
  -> released

provider/model cost overrun caused by system retry
  -> not user-billable
```

### Hard Case

> Render succeeds for one window, video analysis fails for another, quality gate downgrades final result to limited_data.

Recommended behavior:

- UI status: `Limited result — 1 of 2 windows reviewed`.
- Show coverage:
  - Window A: rendered, analyzed, finding available.
  - Window B: rendered or render failed? analysis failed; no claim made.
- Show reason:
  - “We could not analyze the second window reliably, so I’m not using it for coaching claims.”
- Billing:
  - selected-moment review: ask acceptance before consuming 1 credit;
  - multi-window bundle: consume prorated units only if pricing supports it, otherwise ask accept/refund;
  - private beta: do not consume provisional unit unless user clicks “Keep this review.”
- Memory:
  - do not promote limited-data findings;
  - store as weak supporting context only.

---

## 9. Web UX Implications

The web UX should not expose internal state names, but it must expose failure honesty.

Use these grouped states:

```text
Replay uploaded
Checking replay
Waiting for compatible renderer
Rendering selected moment
Checking rendered clip
Analyzing clip
Composing Coach Card
Ready
Limited result
Could not render replay
```

Failure copy should be specific:

- `unsupported_patch`: “League replays are patch-bound. This replay needs a client version we do not currently have available.”
- `replay_api_unavailable`: “The render environment could not control replay playback. We are retrying on a healthy renderer.”
- `alignment_low`: “The clip rendered, but we could not align it precisely to game clock. We’ll cite clip time and timeline facts separately.”
- `capacity_unavailable`: “All replay renderers are busy. Your review unit is still reserved, not consumed.”
- `client_terms_or_update_blocked`: “Replay rendering is temporarily unavailable while we verify the client environment. Your review unit was restored.”

The fallback CTA should be present but not framed as homework:

> “Use fallback video instead”  
> “Continue with timeline-only review”  
> “Delete replay”

Do not say: “Record the replay with OBS.” That violates the product promise.

---

## 10. Git-Diff Style Edits To `PLAN.md`

### Sections 1.0 / 2.1 / ADR-004 / ADR-005.5: Narrow The Promise

```diff
- A backend replay-rendering service starts as part of the VOD/replay beta because `.rofl` replay rendering is essential to the premium coaching promise.
+ A backend replay-rendering service starts as a Layer 3 private render canary because `.rofl` replay rendering is essential to the premium coaching promise.
+ The public contract must be stable before render hosting is proven: users upload `.rofl`, the backend creates replay/render/VOD jobs, and failures restore review units.
+ The first render canary is current-patch, selected-window, one-region/one-environment, low-concurrency, and non-SLA. Broader patch coverage, multi-window bundles, full-game rendering, and paid availability wait until render success, patch rollover, policy, and cost gates pass.

- Ship replay-rendered reviewed-moment review first where technically possible.
+ Ship the selected-window VOD pipeline first, then attach replay-rendering as the preferred input path where the current-patch render canary is available. Manual video upload remains fallback, not normal workflow.
```

### Section 4.4: Add Replay API Operational Caveat

```diff
 Required uses:
 ...
 - Upload rendered outputs to private object storage only after explicit user consent or configured post-game replay-render consent.

+ Operational caveat:
+ - The Replay API is a local game-client API exposed by the running replay-capable client. It is not a cloud decoder for `.rofl` files.
+ - Render workers must verify that Replay API is enabled, reachable, schema-compatible, and able to record to a local path before accepting a job lease.
+ - Any use of League Client/Game Client APIs, client automation, service accounts, cloud/VM environments, or commercial replay rendering must be reviewed against current Riot Developer Portal policies, Riot terms, and counsel-approved guidance before production.
```

### Section 6.1 / 6.3: Railway Split

```diff
- Deployment: Railway for the MVP API, web app if not on Vercel, Redis, AI/video workers, and non-specialized backend services
+ Deployment: Railway for the MVP API, web app if not on Vercel, Redis, AI/video workers, render orchestration, and non-specialized backend services.
+ Replay rendering is a specialized host class. Railway may run the dispatcher, but the League replay renderer should default to a portable worker contract that can run on a Windows/macOS-capable GPU/display host, cloud workstation, bare-metal render box, or other approved environment.

- Replay render worker service: start on Railway only if the render environment is feasible there; otherwise deploy the same worker contract to a specialized host.
+ Replay render worker service: do not assume Railway feasibility. Prove render feasibility on a single approved specialized host first; keep Railway as the orchestrator and ordinary-worker platform.
```

### Section 10.0: Replace Replay State Model

```diff
- Replay asset states:
+ Replay asset states:
  created -> replay_upload_pending -> replay_uploaded -> metadata_extracted
-   -> render_requested -> queued_for_render_worker -> rendering -> rendered_asset_uploaded
-   -> ready_for_probe
+   -> checksum_verified -> linked_to_match -> renderable_candidate

 terminal/error:
- invalid_replay | unsupported_patch | render_capacity_unavailable | replay_api_unavailable |
- render_failed | user_cancelled | upload_expired | deleted
+ upload_expired | invalid_replay | match_link_failed | deleted

+ Replay render job states:
+ created -> render_planning -> waiting_for_supported_environment -> queued
+   -> leased -> worker_preflight -> rendering -> artifact_uploading
+   -> artifact_verifying -> completed
+
+ alternate/terminal:
+ needs_supported_environment | needs_user_fallback_video | completed_partial |
+ failed_retryable | failed_final | cancel_requested | cancelled |
+ source_deleted
```

### Section 10.1: Credit And Partial Acceptance

```diff
- Provisional review units or paid credits are consumed only if a usable review is produced.
+ A review unit/credit enters `held` only after user confirmation. It is consumed only after a `pass` review is published or after the user explicitly accepts a partial/limited review.
+ Technical failures, unsupported patches, render-capacity failures, Replay API failures, source deletion before publication, and quality-gate failures with no usable review release the hold automatically.
+ Partial/limited results enter `awaiting_user_acceptance_for_partial`; rejecting the partial releases the hold, accepting it consumes the declared unit/credit cost.
```

### Section 10.3: Add Canary Constraints

```diff
 Early releases should render selected windows first, not whole games by default.
+ The first render canary supports only current-patch replays, one selected window, one target participant, one render profile, and a hard concurrency cap.
+ Patch archives, old-patch replay support, multiple simultaneous windows, role-phase bundles, and full-game rendering are explicitly out of scope until the canary survives at least one patch rollover and meets render success/cost targets.
```

### Section 10.4: Add Concrete Windows

```diff
 MVP reviewed-moment segment strategy:
 - Analyze only the selected review window.
 - Use adjacent backfill only when quality checks need a small amount of missing context to avoid an unsupported decisive claim.
 - Do not run broad full-game candidate analysis for the first reviewed-moment VOD product.
+
+ Initial ADC private-beta caps:
+ - Default death-before-objective window: 35s before death to 12s after death, extended to objective event only if within +45s, hard cap 100s.
+ - Default teamfight/unsafe-damage window: 20s before engage or first major damage to 15s after fight exit/death, hard cap 75s.
+ - Default bad-reset window: 35s before rotation/recall decision to 20s after fight start/death, hard cap 120s.
+ - Maximum initial windows: 1.
+ - Maximum backfill windows: 1.
+ - Maximum total rendered seconds in private beta: 160.
+ - `needs_more_context` is required when the selected clip shows only the outcome, not the decision point needed for the major claim.
```

### Section 13: Add Failure UX Constraints

```diff
 Failure state: unsupported patch, invalid replay, render capacity unavailable, render failed, low alignment confidence, fallback upload available.
+ Failure states must map one-to-one to backend failure codes and must disclose whether the user can retry, wait for capacity, continue timeline-only, upload fallback video, or delete the source.
+ The UI must not convert a technical render failure into user homework. Fallback upload is offered as an option, not presented as the normal path.
```

### Section 14.4.1: Replace With Explicit Worker Contract

```diff
 Responsibilities:
 ...
 - Emit structured failure codes such as `invalid_replay`, `unsupported_patch`, `render_capacity_unavailable`, `replay_api_unavailable`, `render_failed`, `user_cancelled`, and `alignment_low`.
+ - Emit structured phase-level status events: worker_preflight, fetching_replay, environment_preparing, client_launching, replay_loading, replay_api_ready, seeking_window, recording_window, uploading_rendered_artifact, verifying_rendered_artifact.
+ - Register worker capabilities: supported client versions, render profiles, environment family, max concurrency, health, and Replay API schema hash.
+ - Acquire jobs through short-lived leases; heartbeat during each phase; release or fail jobs on lease expiry.
+ - Never decide billing. Workers report facts; the API/credit service decides hold release, partial acceptance, or consumption.
+ - Never log signed URLs, user secrets, Riot API keys, raw private video URLs, chat text, or full replay object URLs.
+
+ Required failure enum:
+ invalid_replay | replay_hash_mismatch | replay_upload_incomplete |
+ replay_metadata_unreadable | match_link_failed | target_participant_not_found |
+ unsupported_patch | patch_environment_missing | client_install_unavailable |
+ client_launch_failed | client_auth_required | client_terms_or_update_blocked |
+ anti_cheat_or_policy_blocked | replay_api_disabled | replay_api_unavailable |
+ replay_api_schema_changed | replay_load_failed | replay_seek_failed |
+ recording_start_failed | recording_poll_timeout | recording_output_missing |
+ recording_codec_unsupported | render_output_corrupt | render_output_too_large |
+ upload_failed | checksum_mismatch | alignment_low | capacity_unavailable |
+ worker_preempted | worker_unhealthy | budget_exceeded | user_cancelled |
+ source_deleted
```

### Section 14.7: Deployment Topology

```diff
- Replay render worker service: start on Railway only if the render environment is feasible there; otherwise deploy the same worker contract to a specialized host.
+ Replay render dispatcher/orchestrator: Railway-compatible.
+ Replay render execution workers: specialized host by default until proven otherwise.
+ The render execution host must satisfy League client OS/GPU/display/client-version requirements, Replay API readiness, object-storage access, isolation, log redaction, and policy approval.
+ The API contract must not change when moving render execution among Railway, cloud GPU/workstation VM, bare-metal render box, Kubernetes, or another provider.
```

### Section 16 Layer 3: Split Layer 3A And 3B

```diff
- ### Layer 3: Replay-Rendered Reviewed-Moment VOD
+ ### Layer 3A: Selected-Window VOD Contract And Pipeline

 Goal:
+ - Build the durable VOD/replay contract, object-storage workflow, states, consent, probe, segment, evidence, and credit-hold semantics without depending on render-host success.

 Deliverables:
+ - Replay asset model, render job model, VOD asset model, VOD analysis job model, VOD segment model.
+ - Signed upload, private object storage, checksums, retention, deletion propagation.
+ - Render status APIs and host-portable worker lease contract.
+ - Manual fallback video upload path for pipeline validation.
+ - FFmpeg probe, selected-window segment extraction, VOD evidence drawer.
+ - Partial/limited result acceptance and review-unit restoration semantics.

+ ### Layer 3B: Replay Render Canary
+
+ Goal:
  - Let users provide a downloaded `.rofl` replay ... without manual conversion.
+
+ Private-beta constraints:
+ - Current patch only.
+ - One selected window.
+ - One target participant.
+ - One render profile.
+ - One supported environment family.
+ - Hard concurrency cap.
+ - No paid credit consumption unless quality passes or the user accepts a limited result.
+ - No full-game rendering or patch archive promise.
```

### Section 17 Checklist: Add Research Gates

```diff
 - [ ] Define server-side replay rendering protocol, including `.rofl` input policy, render worker environments, replay controls, render output handling, and failure states.
+ - [ ] Verify Riot policy position for server-side commercial replay-client automation before production.
+ - [ ] Verify whether replay playback/rendering can run without a user Riot account session, and if not, define an approved service-account/session model.
+ - [ ] Verify supported OS/runtime for render workers, including Windows retail vs Windows Server, TPM, GPU/display, and anti-cheat behavior.
+ - [ ] Run a patch-rollover replay render test and document unsupported-patch behavior.
+ - [ ] Implement render-worker capability registration and lease/heartbeat protocol.
+ - [ ] Implement render failure enum and user-visible message mapping before first private beta.
+ - [ ] Define alignment confidence thresholds and publication rules for video-time-only evidence.
```

---

## 11. Infrastructure Unknowns To Research Before Implementation

These should be explicit blockers, not general “research.”

1. **Riot approval for server-side replay rendering.** The product must describe use of Replay API, League client automation, cloud/hosted render environments, account/session handling, and commercial VOD review in the Developer Portal before production. Riot requires products serving players to be registered and says League Client API usage should be described to them.

2. **Whether a `.rofl` can be launched and rendered without a normal user account session.** If a Riot account is required on the render host, the plan needs an approved service-account model. Do not use user credentials.

3. **Whether cloud/VM/client automation violates or triggers anti-cheat/third-party-app restrictions.** Riot prohibits unauthorized automation programs interacting with Riot services, and support docs warn unauthorized third-party apps can cause account risk. The render worker must be classified and approved as post-game replay tooling, not treated as generic automation.

4. **Supported OS reality.** Current support docs list League as Windows/macOS only, Linux unsupported, and Windows Server not supported. This directly challenges Linux container hosting and ordinary Windows Server GPU VMs.

5. **TPM/GPU/display requirements in cloud.** Windows requirements include TPM 2.0 and DX11-level hardware; render hosts must prove the League client, replay playback, and recording work under those constraints.

6. **Replay API enablement and schema stability.** Replay API is disabled by default and depends on client config plus locally generated Swagger/OpenAPI specs. Worker preflight must hash/validate schema per environment.

7. **Patch/client-version management.** Replays expire after patch cycle from the user perspective, and Data Dragon versions are not always equivalent to regional client versions. The system needs a supported-environment matrix keyed by actual replay/client compatibility, not just Data Dragon version.

8. **Replay metadata extraction safety.** Determine what can be parsed from `.rofl` without launching the client, and whether that parsing is stable enough to trust for patch/match linking.

9. **Recording codec behavior.** Replay API recording requires specifying codec/output filepath, but supported codecs and output behavior may vary by client/environment. Treat codec support as a per-environment capability, not a global assumption.

10. **Camera targeting reliability.** The beta must determine whether target-locked camera can be automated reliably enough for ADC review. If not, the quality gate must downgrade claims that require camera/player perspective.

11. **Object-storage implementation.** Pick R2 or Supabase Storage early and implement private buckets, short-lived signed URLs, checksum verification, lifecycle cleanup, and deletion propagation. R2 and Supabase both support signed/private access patterns, but their upload and lifecycle semantics differ.

12. **Railway boundary.** Railway is fine for orchestration and ordinary workers, but render execution should be assumed specialized until proven. Railway containers, ephemeral limits, and no-GPU posture are mismatched with a replay game-client renderer.

13. **AI video input strategy.** The OpenAI Responses API supports text/image inputs and Structured Outputs, so the worker should packetize frames/clips into structured observation calls rather than assuming native full-video ingestion.

---

## Final Architectural Recommendation

Keep the product promise, but narrow the first proof:

> **Layer 3 should not mean “production replay render farm.” It should mean “the web product has a durable replay/VOD contract, and a private canary can render one current-patch selected window into private object storage and produce one honest VOD-backed Coach Card.”**

That preserves the core trust constraint: the user does not convert, record, trim, or manage codecs. It also avoids betting the first external beta on the riskiest subsystem before patch compatibility, host support, Riot review, worker isolation, and failure economics are proven.

---

## Sources Referenced In The Review

- Riot League of Legends developer docs: <https://developer.riotgames.com/docs/lol>
- Riot Replays FAQ and replay expiration notes: <https://support-leagueoflegends.riotgames.com/hc/en-us/articles/234965248-Replays-FAQ-Pro-Tips>
- League of Legends system requirements: <https://support-leagueoflegends.riotgames.com/hc/en-us/articles/201752654-Minimum-and-Recommended-System-Requirements-League-of-Legends>
- Riot Games Terms of Service: <https://www.riotgames.com/en/terms-of-service>
- Railway services/docs: <https://docs.railway.com/services>
- Cloudflare R2 presigned URLs: <https://developers.cloudflare.com/r2/api/s3/presigned-urls/>
- AWS EC2 NVIDIA gaming driver docs: <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/nvidia-gaming-driver.html>
- OpenAI Responses API overview: <https://developers.openai.com/api/reference/responses/overview/>
