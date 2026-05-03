# Review: Data, Backend, VOD, and Retrieval Architecture

Source reviewed: `PLAN.md` only. I did not use `MARKET_ANALYSIS.md` or any other research document.

## Executive assessment

`PLAN.md` has the right product thesis and the right high-level primitives: web first, Riot data as the scalable baseline, VOD/local logs as premium evidence, async video jobs, mistake memory, evidence-grounded chat, and shared schemas in a monorepo. The main architectural gap is that the current data model treats evidence as mostly embedded JSON inside reports and VOD findings. That is shippable for a prototype, but it is not strong enough for the product promise: “a coach reviewed your game.”

The first shippable architecture should be organized around a narrow evidence spine:

```text
raw source snapshots
  -> normalized match/player facts
  -> derived metrics
  -> evidence_items
  -> coaching_findings
  -> reports / mistake memory / chat chunks
```

Reports can still store rich JSON for rendering, but first-class `evidence_items`, `coaching_findings`, and `finding_evidence_refs` should exist from the MVP. This prevents Layer 5 VOD from forcing a painful migration and gives Layer 6 chat a safe retrieval substrate instead of vague report memory.

The strongest early cut is not “all tables in the plan.” It is a smaller model with stable identifiers, input digests, schema versions, idempotent jobs, and evidence rows. VOD, local logs, and chat can then append new evidence types without replacing the report system.

## Architecture principles I would add

1. **Raw data is immutable; analysis is versioned and replaceable.** A Riot match/timeline payload should be stored as an input snapshot. Derived metrics, findings, reports, chunks, and habits can be regenerated with new code and schema versions.

2. **Findings are not just report text.** A finding is a durable coaching assertion with a user, match, source label, confidence, impact, and one or more evidence references.

3. **Evidence refs are addressable.** Every major claim should point to a specific timeline event, metric window, VOD segment, local log window, or report section. A citation must be resolvable by the API into a user-visible evidence drawer payload.

4. **VOD writes into the same evidence/finding system as Riot reports.** Do not create a parallel VOD-only truth store that chat and mistake memory must special-case forever.

5. **Chat retrieves only published reviewed evidence within an explicit scope.** The chat service should not retrieve by semantic similarity alone. It should resolve scope first, filter by `user_id` and allowed matches, then retrieve.

6. **Desktop logs are late-arriving enrichment, not a separate live-coaching path.** Late, duplicate, or unmatched logs must be normal states. They should trigger report revision or enrichment only after match completion and linking.

---

## 1. MVP data model cut that preserves the long-term architecture

### Essential for Layers 1-2

These should exist for the first shippable product because they support match import, starter reports, evidence citations, quality checks, and future regeneration.

| Entity | Keep now? | Why |
|---|---:|---|
| `users` | Yes | Owns reports, VODs, chats, local logs, and privacy boundaries. |
| `riot_accounts` | Yes | PUUID is canonical. Store display Riot ID separately. |
| `matches` | Yes | Global match identity and metadata keyed by Riot match ID. |
| `riot_raw_snapshots` | Yes | Immutable match/timeline payloads with hashes and fetch metadata. Better than only large columns on `matches`. |
| `match_participants` | Yes | Minimal normalized stats for list pages, report generation, and scope filters. |
| `analysis_jobs` | Yes | Durable status/idempotency/observability for import and report generation. Redis alone is not enough. |
| `player_match_reports` | Yes | Versioned generated artifact, status, input digest, quality status, published revision. |
| `coaching_findings` | Yes | First-class, queryable major assertions. Use for reports, mistake memory, VOD later, and chat. |
| `evidence_items` | Yes | Durable citation targets from timeline events, metrics, VOD windows, local log windows, and report sections. |
| `finding_evidence_refs` | Yes | Many-to-many join between findings and evidence with role and confidence. |
| `report_quality_checks` | Yes | Blocks generic or unsupported reports before publication. |

The key change from the current draft is replacing `coaching_findings_json` as the only store for findings with first-class rows. The report JSON can still denormalize findings for fast rendering, but it should reference `coaching_finding.id` values.

### Essential fields for the MVP tables

The exact names can vary, but the concepts should be present.

```text
users
  id uuid primary key
  email nullable
  subscription_tier
  created_at
  updated_at

riot_accounts
  id uuid primary key
  user_id references users(id)
  puuid text not null
  game_name text
  tag_line text
  platform_region text not null
  routing_region text not null
  link_method text                 # manual, rso
  rso_linked_at timestamptz nullable
  created_at
  updated_at
  unique(user_id, puuid)

matches
  id uuid primary key
  riot_match_id text unique not null
  platform_region text not null
  routing_region text not null
  queue_id int
  game_version text
  game_creation timestamptz
  game_duration_seconds int
  imported_at timestamptz
  latest_match_snapshot_id uuid nullable
  latest_timeline_snapshot_id uuid nullable

riot_raw_snapshots
  id uuid primary key
  match_id references matches(id)
  source_type text                 # match_detail, timeline
  riot_match_id text not null
  endpoint text
  routing_region text
  fetched_at timestamptz not null
  payload_json jsonb not null
  payload_sha256 text not null
  parser_version text nullable
  unique(source_type, riot_match_id, payload_sha256)

match_participants
  id uuid primary key
  match_id references matches(id)
  puuid text not null
  champion_id int
  champion_name text nullable
  role text nullable
  lane text nullable
  team_id int
  win bool
  kills int
  deaths int
  assists int
  cs int
  gold int
  vision_score int
  damage int
  item_build_json jsonb
  runes_json jsonb
  participant_payload_path text     # pointer into raw match snapshot if needed
  unique(match_id, puuid)

analysis_jobs
  id uuid primary key
  user_id references users(id)
  match_id references matches(id) nullable
  job_type text                    # riot_import, report_generate, memory_update, etc.
  status text                      # queued, running, succeeded, failed, cancelled
  idempotency_key text unique
  input_digest text
  attempt_count int default 0
  max_attempts int default 3
  priority int default 0
  queued_at timestamptz
  started_at timestamptz nullable
  completed_at timestamptz nullable
  error_code text nullable
  error_message text nullable

player_match_reports
  id uuid primary key
  user_id references users(id)
  riot_account_id references riot_accounts(id)
  match_id references matches(id)
  puuid text not null
  tier text not null
  report_schema_version text not null
  generator_version text not null
  prompt_version text nullable
  model_version text nullable
  input_digest text not null
  supersedes_report_id uuid nullable
  status text                      # draft, quality_checking, published, limited_data, failed
  quality_status text              # pass, needs_revision, limited_data, fail
  report_payload_json jsonb not null
  generated_at timestamptz
  published_at timestamptz nullable

coaching_findings
  id uuid primary key
  user_id references users(id)
  match_id references matches(id)
  report_id references player_match_reports(id) nullable
  vod_analysis_job_id uuid nullable
  local_log_session_id uuid nullable
  finding_schema_version text not null
  finding_key text nullable         # stable semantic key if available
  pattern_key text nullable         # e.g. death_before_objective
  category text not null
  severity text not null
  title text not null
  what_happened text not null
  why_it_matters text not null
  better_play text nullable
  positive_feedback text nullable
  practice_habit text nullable
  source_label text not null        # confirmed_from_vod, supported_by_timeline, etc.
  confidence numeric not null
  impact_score numeric nullable
  game_time_start_ms int nullable
  game_time_end_ms int nullable
  video_time_start_ms int nullable
  video_time_end_ms int nullable
  payload_json jsonb not null
  created_at timestamptz not null

evidence_items
  id uuid primary key
  user_id references users(id)
  match_id references matches(id) nullable
  source_type text not null         # riot_timeline_event, derived_metric, vod_segment, local_log_window, report_section
  source_id text nullable           # row id or logical id in source system
  raw_snapshot_id references riot_raw_snapshots(id) nullable
  json_path text nullable           # stable path into raw payload when relevant
  title text not null
  summary text not null
  source_label text not null
  confidence numeric nullable
  game_time_start_ms int nullable
  game_time_end_ms int nullable
  video_asset_id uuid nullable
  video_time_start_ms int nullable
  video_time_end_ms int nullable
  payload_json jsonb not null
  created_at timestamptz not null

finding_evidence_refs
  id uuid primary key
  finding_id references coaching_findings(id)
  evidence_item_id references evidence_items(id)
  role text not null                # primary, supporting, context, limitation
  citation_summary text nullable
  confidence numeric nullable
  created_at timestamptz not null

report_quality_checks
  id uuid primary key
  report_id references player_match_reports(id)
  check_key text not null
  check_schema_version text not null
  status text not null              # pass, warn, fail
  blocking bool not null default false
  notes text nullable
  payload_json jsonb not null
  created_at timestamptz not null
```

This is still MVP-scale. It does not require separate microservices, a dedicated vector database, or full VOD/local-log tables. It simply avoids burying the core trust mechanism in JSON arrays.

### Future-compatible stubs to define in shared schemas now, but migrate later

These should be defined in `packages/coaching-schema` early, but they do not all need production database tables in Layer 1.

| Future area | Define now | Create DB tables when |
|---|---|---|
| VOD evidence refs | `vod_asset_id`, `video_time_start_ms`, `video_time_end_ms`, `source_type=vod_segment` in evidence schema | Layer 5 |
| Local log evidence refs | `local_log_session_id`, game-time windows, source label `supported_by_local_log` | Layer 4 |
| Chat citations | Citation payload schema that points to evidence/finding IDs | Layer 6 |
| Mistake memory | `pattern_key` on finding now | Full `mistake_patterns` and `practice_habits` in Layer 3 |
| Embeddings | Chunk schema with `embedding_model` and `embedding_dim` | Layer 6, after model choice |

The purpose is to keep the report/finding/evidence API stable. VOD and local logs become new evidence sources, not new product silos.

### Defer or narrow for MVP

These current draft entities are useful but should not all be fully implemented at Layer 1/2.

| Entity | Recommendation |
|---|---|
| `local_game_logs` | Defer DB table until desktop layer. Replace the planned single `event_log_json` with `local_log_sessions` + `local_log_batches` later. |
| `vod_assets` | Defer full table until Layer 5, but make evidence schemas VOD-compatible now. |
| `vod_analysis_jobs` | Defer until Layer 5. Use the same `analysis_jobs` pattern when introduced. |
| `vod_findings` | Prefer not to create as a separate canonical findings table. VOD should write rows to `coaching_findings` with `vod_analysis_job_id`. If a VOD-specific table exists, it should be an extension table, not the source of truth. |
| `coach_chat_threads/messages` | Defer until Layer 6, but ensure report/finding/evidence rows are chat-ready now. |
| `coach_knowledge_chunks.embedding` | Defer. A fixed pgvector dimension before model choice can create avoidable migration pain. |
| `mistake_patterns/practice_habits` | Implement in Layer 3. For Layer 2, store one habit inside report JSON and finding rows. |

### Highest migration risks in the current draft

1. **`player_match_reports.coaching_findings_json` as primary finding storage.** This makes citations, mistake occurrences, VOD merging, and chat retrieval harder. Use first-class finding rows now.

2. **Separate `vod_findings` without a shared finding/evidence interface.** This creates two kinds of findings that mistake memory and chat must reconcile. Use `coaching_findings` as the canonical assertion table.

3. **`local_game_logs.event_log_json` as a single DB JSON blob.** Desktop logs can become large, duplicated, and late-arriving. Store raw batches in object storage or chunked rows with checksums, then normalize summaries.

4. **Overloaded `status` fields.** Asset upload status, job status, segment status, report publication status, and quality status are different state machines. Keep them separate.

5. **No input digest on generated reports.** Without a digest, regeneration cannot answer “what exact source inputs produced this report?”

6. **Embedding column without model/dimension versioning.** If chat starts with pgvector, store `embedding_model`, `embedding_dim`, and chunk version. Better: create the embedding column only when the model is chosen.

---

## 2. Raw storage vs normalization boundary

The plan’s “store raw first and normalize key participant stats” recommendation is correct, but it needs sharper boundaries.

### Raw snapshots

Raw snapshots should be immutable records of external inputs. Store:

- Riot match detail JSON.
- Riot timeline JSON.
- Fetch route and endpoint.
- Fetch timestamp.
- Payload hash.
- Parser/generator versions that consumed the snapshot.
- Optional response metadata if available.

Do not update the raw JSON in place unless the payload hash is identical. If Riot data changes or a re-fetch returns a different payload, create a new snapshot and update `matches.latest_*_snapshot_id`.

Why this matters: older reports must remain auditable even if Riot’s API shape changes or the analysis parser changes.

### Normalized match tables

Normalize only fields required for:

- Match list and report page UI.
- User/match/champion/role/queue/date filters.
- Common metrics and heuristics.
- Idempotency and joins.

For MVP this means `matches` and `match_participants`. If death/objective/item timing becomes frequent and expensive to parse from raw timeline JSON, add a narrow `match_timeline_events` table later:

```text
match_timeline_events
  id
  match_id
  event_type
  participant_id nullable
  puuid nullable
  game_time_ms
  payload_json
  raw_snapshot_id
  json_path
```

This table is not mandatory for Layer 1, but the `evidence_items.json_path` field should anticipate it.

### Derived metrics

Derived metrics are reproducible calculations, not raw truth. Examples:

- CS/min by phase.
- Gold swing windows.
- Death-before-objective windows.
- Unspent gold before key fights.
- Vision setup timing.
- Build/rune evaluations.

Store derived metrics either inside report input artifacts or in a small `player_match_metrics` table once reused across pages. Each derived metric should include:

```text
metric_key
metric_schema_version
input_digest
value_json
computed_at
```

Do not mix derived metrics into raw snapshot tables. A future report generator should be able to recompute them from snapshots and compare new outputs against old ones.

### Generated reports

A report is a versioned publication artifact. It should contain:

- `report_schema_version`.
- `generator_version`.
- `prompt_version` when AI text is used.
- `model_version` when model output is used.
- `input_digest` over raw snapshots, normalized facts, derived metrics, VOD observations, local log summaries, and prior mistake memory included in the prompt.
- `supersedes_report_id` for regenerations.
- `quality_status` and blocking quality checks.

Do not overwrite an old published report in place. Create a new report revision and mark the older report as superseded. This matters when a late local log or VOD upload enriches an already-published match.

### Evidence items

Evidence items are user-facing citation targets. They are not the same thing as raw data. A raw timeline payload might contain hundreds of events; an evidence item is the specific event/window/metric that supports a claim.

Examples:

```text
source_type=riot_timeline_event
summary="Player death 38 seconds before dragon"
raw_snapshot_id=<timeline snapshot>
json_path="$.info.frames[7].events[3]"
game_time_start_ms=462000

source_type=derived_metric
summary="CS/min dropped from 7.2 pre-10 to 4.3 from 10-20"
payload_json={...}

source_type=vod_segment
summary="Moved into river while bot wave was pushing away"
video_time_start_ms=450000
video_time_end_ms=468000
game_time_start_ms=450000
game_time_end_ms=468000
```

The evidence store is the bridge between raw inputs, generated reports, VOD review, mistake memory, and chat retrieval.

---

## 3. Schema and versioning recommendations

### Put shared schemas in `packages/coaching-schema`

The monorepo is justified because the product needs the same schemas across:

- API validation.
- Worker outputs.
- Web rendering.
- Report quality gates.
- Chat citation payloads.
- Desktop local-log event batches later.

Use `packages/coaching-schema` for TypeScript types plus JSON Schema or Zod schemas. Python workers can validate against generated JSON Schema if the backend stack is split.

### Version four different things separately

Avoid one generic `report_version` that tries to mean everything.

| Version | Meaning | Example |
|---|---|---|
| `report_schema_version` | Shape of the report payload | `report.v1` |
| `finding_schema_version` | Shape of a coaching finding | `finding.v1` |
| `evidence_schema_version` | Shape of evidence refs/items | `evidence.v1` |
| `generator_version` | Code/prompt/model package that produced output | `coach-engine.2026-05-02.1` |
| `input_digest` | Hash of exact source inputs | SHA-256 over snapshot IDs, metrics, local/VOD evidence, memory context |

A report can have the same schema version but a different generator version. A regenerated report can have the same inputs but better generation code. A local-log-enriched report can have a new input digest.

### Recommended `ReportEnvelope` schema

```json
{
  "schema_version": "report.v1",
  "report_id": "uuid",
  "user_id": "uuid",
  "match_id": "uuid",
  "puuid": "riot-puuid",
  "tier": "free | core | advanced | pro",
  "generator": {
    "generator_version": "coach-engine.2026-05-02.1",
    "prompt_version": "starter-report.v1",
    "model_version": "optional-model-id",
    "input_digest": "sha256"
  },
  "data_coverage": {
    "riot_match": true,
    "riot_timeline": true,
    "local_log": false,
    "vod": false,
    "limitations": ["No VOD available, so wave state and spacing are inferred only when timeline supports them."]
  },
  "sections": [],
  "finding_ids": ["uuid"],
  "primary_habit": {},
  "quality": {
    "status": "pass | needs_revision | limited_data | fail",
    "score": 0.86,
    "blocking_failures": []
  }
}
```

### Recommended `CoachingFinding` schema

The current report finding schema is directionally good. I would make it ID-based and evidence-ref based:

```json
{
  "schema_version": "finding.v1",
  "finding_id": "uuid",
  "match_id": "uuid",
  "report_id": "uuid",
  "category": "lane | tempo | vision | objective | teamfight | mechanics | recall | macro | build | rune | pathing | positive",
  "severity": "critical | major | minor | positive",
  "title": "Death before dragon setup",
  "what_happened": "You contested river without bot wave priority and died 38 seconds before dragon.",
  "why_it_matters": "Your death removed your team's ability to contest vision and gave the enemy a clean objective setup.",
  "better_play": "Crash the wave first, reset for item spike, then contest river with support after the wave bounce.",
  "practice_habit": "Before moving to river, ask: do we have wave priority and numbers?",
  "source_label": "supported_by_timeline",
  "confidence": 0.82,
  "impact_score": 0.74,
  "pattern_key": "death_before_objective",
  "game_time": {
    "start_ms": 450000,
    "end_ms": 468000
  },
  "video_time": null,
  "evidence_ref_ids": ["uuid", "uuid"],
  "limits": "No VOD was available, so bot wave priority is inferred from timing and events rather than visually confirmed."
}
```

### Recommended `EvidenceItem` schema

```json
{
  "schema_version": "evidence.v1",
  "evidence_item_id": "uuid",
  "user_id": "uuid",
  "match_id": "uuid",
  "source_type": "riot_timeline_event | riot_match_stat | derived_metric | report_section | vod_segment | vod_observation | local_log_window | mistake_pattern",
  "source_label": "confirmed_from_vod | supported_by_timeline | supported_by_local_log | inferred_from_stats | knowledge_based",
  "title": "Death 38 seconds before dragon",
  "summary": "The player died at 07:42; dragon was taken at 08:20.",
  "confidence": 0.86,
  "game_time": {
    "start_ms": 462000,
    "end_ms": 500000
  },
  "video": {
    "vod_asset_id": null,
    "start_ms": null,
    "end_ms": null
  },
  "raw_source": {
    "raw_snapshot_id": "uuid",
    "json_path": "$.info.frames[7].events[3]"
  },
  "payload": {}
}
```

### Recommended `QualityCheck` schema

Quality checks should be row-level and machine-readable:

```json
{
  "schema_version": "quality_check.v1",
  "check_key": "major_findings_have_evidence",
  "status": "pass | warn | fail",
  "blocking": true,
  "score": 1.0,
  "notes": "All major findings have at least one primary evidence ref.",
  "finding_ids": ["uuid"],
  "evidence_item_ids": ["uuid"]
}
```

Minimum report quality gates for Layer 2:

- At least one major or critical finding.
- Every major/critical finding has at least one primary evidence ref.
- Every major/critical finding has `why_it_matters` and `better_play`.
- At least one positive finding or explicit “no strong positive evidence found” limitation.
- One primary next-game habit.
- Source labels are present and consistent with evidence types.
- No VOD-confirmed label without VOD evidence.
- No local-log-supported label without local log evidence.
- Report has `data_coverage.limitations` when no VOD/local logs exist.

---

## 4. VOD job state machine improvements

The plan correctly says video analysis must be async and segmented. It needs separate state machines for asset upload, job orchestration, and segment analysis.

### VOD asset state

A VOD asset is the uploaded file and its metadata. It should not represent the whole analysis lifecycle.

```text
created
  -> upload_pending
  -> uploaded
  -> probing
  -> ready_for_analysis
  -> archived

terminal/error:
  upload_expired
  invalid_file
  probe_failed
  deleted
```

Important fields:

```text
vod_assets
  id
  user_id
  match_id nullable
  source_type                  # manual_upload, desktop_recording, replay_capture, clip
  storage_key                  # not public URI
  upload_id / multipart_upload_id nullable
  original_filename nullable
  content_type
  byte_size
  sha256 nullable
  duration_seconds nullable
  width nullable
  height nullable
  fps nullable
  has_audio nullable
  status
  game_time_offset_ms nullable # video_time + offset = game_time, or inverse as documented
  alignment_confidence nullable
  alignment_source nullable    # user_selected, timeline_sync, desktop_capture, unknown
  uploaded_at
  probed_at nullable
```

The `game_time_offset_ms` or equivalent time mapping is critical. A full recording may include loading screen, champ select overlay, post-game, or dead air. If the system cannot map video time to game time, it should still review video timestamps, but it must not pretend those are exact game-clock references.

### VOD analysis job state

A job is a requested review of one asset or asset group.

```text
queued
  -> selecting_windows
  -> windows_selected
  -> analyzing_segments
  -> merging_observations
  -> generating_findings
  -> quality_checking
  -> publishing
  -> completed

non-happy outcomes:
  -> completed_partial
  -> needs_more_context
  -> failed
  -> cancelled
```

Recommended fields:

```text
vod_analysis_jobs
  id
  user_id
  vod_asset_id
  match_id nullable
  requested_scope              # selected_moments, lane_phase, full_game
  tier
  status
  input_digest
  budget_policy_json           # max segments, max seconds, max model cost
  coverage_summary_json
  quality_status
  idempotency_key unique
  attempt_count
  started_at
  completed_at
  error_code nullable
  error_message nullable
```

### VOD segment state

Segment state should be per-window. This enables retries, partial results, and cost control.

```text
candidate
  -> selected
  -> queued
  -> running
  -> succeeded

terminal/alternate:
  skipped_budget
  skipped_duplicate
  failed_retryable
  failed_final
```

Recommended fields:

```text
vod_segments
  id
  job_id
  user_id
  vod_asset_id
  match_id nullable
  segment_key                  # deterministic, e.g. death_07_42_pre25_post10
  selection_reason             # death, objective, lane_phase, gold_swing, user_selected, quality_backfill
  priority
  game_time_start_ms nullable
  game_time_end_ms nullable
  video_time_start_ms
  video_time_end_ms
  status
  attempt_count
  model_version nullable
  cost_estimate_json nullable
  observation_json nullable
  evidence_item_id nullable
  created_at
  completed_at nullable
  unique(job_id, segment_key)
```

### Segment selection refinement

The initial segment strategy is good but should be formalized as a candidate generation and prioritization pipeline.

1. **Generate candidates from Riot timeline.** Deaths, objective fights, tower kills, major kill clusters, major gold swings, item-spike fights, recalls before objectives, and final decisive fights.

2. **Generate role-template candidates.**
   - Laners: first 8 minutes, first crash/reset, first roam, side-lane transition.
   - Junglers: first clear, first gank/invade/countergank, first objective setup, first reset.
   - Supports: first roam opportunity, recall sync, first objective vision setup, first engage/disengage fight.
   - ADC: lane trading window, first reset, first dragon fight, first mid-game teamfight, late-game decisive fight.

3. **Generate user-specified candidates.** If the user uploads a VOD and selects “review this timestamp,” that segment gets high priority.

4. **Score candidates.** Prioritize by match impact, severity likelihood, role relevance, evidence gap, and tier budget.

5. **Deduplicate overlapping windows.** Merge overlapping windows but preserve all selection reasons.

6. **Analyze high-priority windows first.** Publish partial results only when minimum quality coverage is met.

7. **Backfill when quality checks fail.** If the report identifies a decisive turning point but lacks video evidence, queue adjacent/preceding windows as `quality_backfill` segments.

### Handling the “45-minute VOD misses the decisive wave state” stress test

The pipeline should not rely on one pass selecting perfect windows. Add a second-pass review loop:

```text
candidate windows -> first-pass observations -> merge with Riot timeline
  -> identify unsupported decisive claims or missing context
  -> select backfill windows around those claims
  -> analyze backfill windows
  -> regenerate / revise findings
```

For example, if the first pass says a 12:40 death before dragon was costly but cannot verify the wave state, the quality gate should either:

- backfill the 60-90 seconds before the death, or
- downgrade the source label to `supported_by_timeline` / `inferred_from_stats`, with a visible limitation.

Do not call a selected-moment review a full VOD review unless coverage requirements are met.

### Partial results policy

For selected-moment reviews, allow `completed_partial` when:

- at least one high-priority segment succeeded;
- failed segments are listed;
- no unsupported VOD-confirmed claims are published;
- the UI clearly marks the review as partial.

For full-game reviews, require stricter coverage:

- lane/role template windows covered;
- all deaths or all high-impact deaths covered;
- top objective fights covered;
- decisive fight covered;
- quality checks pass or the report is labeled `limited_data` / `needs_more_context`.

### Cost controls

Use tier-specific budgets and stateful accounting:

```text
vod_budget_policy
  max_video_seconds_analyzed
  max_segments
  max_backfill_segments
  max_model_cost_cents
  allow_full_game_templates
  allow_user_requested_timestamp
```

Operational controls:

- pre-probe file size/duration before accepting job;
- reject or require upgrade for over-limit assets;
- segment before model calls;
- store segment outputs so retries do not rerun successful analysis;
- use deterministic `segment_key` to prevent duplicate processing;
- track cost per job and per segment;
- expose “analysis coverage” to the user.

---

## 5. Retrieval architecture for reviewed-game chat

The chat layer should be built on top of published findings and evidence, not raw report blobs alone.

### Minimum architecture

```text
user question
  -> scope resolver
  -> authorization + allowed match set
  -> retrieval filters
  -> hybrid retrieval over chunks/evidence/findings
  -> answer generation using only retrieved evidence
  -> citation verifier
  -> stored message with cited_evidence_json
```

### Scope resolver

Every thread should have a scope object. Examples:

```json
{
  "scope_type": "match",
  "match_ids": ["uuid"],
  "puuid": "riot-puuid"
}
```

```json
{
  "scope_type": "champion_recent",
  "champion_id": 222,
  "limit": 5,
  "queue_ids": [420],
  "puuid": "riot-puuid"
}
```

```json
{
  "scope_type": "all_reviewed",
  "puuid": "riot-puuid",
  "date_from": "2026-04-01",
  "date_to": "2026-05-02"
}
```

The resolver must convert user intent like “my last five Jinx games” into explicit match IDs before semantic retrieval runs. The chat service should retrieve only from matches where the user has a published report or completed/partial VOD review.

### Hard filters before semantic retrieval

Apply these filters before vector or full-text search:

```text
user_id = current_user.id
match_id IN resolved_allowed_match_ids
source_status IN ('published', 'completed', 'completed_partial')
quality_status IN ('pass', 'limited_data')
subscription_tier allows source_type
source_type IN allowed_source_types_for_thread
```

Optional filters:

```text
champion_id
role
queue_id
date range
category
severity
source_label
min_confidence
```

Do not retrieve a global vector index without a `user_id` filter. If pgvector is used, keep `user_id`, `match_id`, `source_type`, and `quality_status` as indexed columns in the same table. If an external vector DB is ever used, use user namespaces plus API-side authorization checks.

### Knowledge chunks

Create chunks from stable reviewed artifacts:

- `coaching_findings` rows.
- `evidence_items` rows.
- report sections.
- VOD observations and segment summaries.
- local log summaries later.
- active mistake patterns later.

Recommended chunk table for Layer 6:

```text
coach_knowledge_chunks
  id
  user_id
  match_id nullable
  report_id nullable
  finding_id nullable
  evidence_item_id nullable
  vod_analysis_job_id nullable
  source_type
  source_status
  chunk_schema_version
  source_version
  source_hash
  champion_id nullable
  role nullable
  queue_id nullable
  game_time_start_ms nullable
  game_time_end_ms nullable
  video_time_start_ms nullable
  video_time_end_ms nullable
  title
  content
  metadata_json
  embedding_model nullable
  embedding_dim nullable
  embedding nullable
  created_at
```

Start with Postgres full-text search if needed. Add pgvector when semantic matching becomes necessary. The important MVP requirement is not vector sophistication; it is strict scoping and citation fidelity.

### Citation payload

Every chat answer should store and return citations that the UI can render into an evidence drawer:

```json
{
  "citation_id": "uuid",
  "evidence_item_id": "uuid",
  "finding_id": "uuid-or-null",
  "source_type": "vod_segment | riot_timeline_event | derived_metric | report_section | local_log_window | mistake_pattern",
  "source_label": "confirmed_from_vod",
  "match_id": "uuid",
  "riot_match_id": "EUW1_1234567890",
  "champion_id": 222,
  "role": "BOTTOM",
  "title": "Face-check before dragon setup",
  "summary": "You walked into river before bot wave was secured and died before dragon setup.",
  "game_time_start_ms": 760000,
  "game_time_end_ms": 788000,
  "video_asset_id": "uuid-or-null",
  "video_time_start_ms": 752000,
  "video_time_end_ms": 780000,
  "confidence": 0.84,
  "ui_target": {
    "type": "report_finding | video_timestamp | timeline_event",
    "id": "uuid"
  }
}
```

Do not include raw object storage URIs in citations. The API should generate short-lived signed clip/video URLs after authorization.

### Answer policy

For game-specific questions:

- If retrieved evidence supports the answer, answer directly and cite it.
- If evidence is partial, answer with confidence and limitations.
- If evidence is missing, say so and explain what would be needed, such as VOD for wave state or camera behavior.
- Do not answer from generic League knowledge alone unless the user explicitly asks for general education. Even then, label it as general knowledge, not reviewed-game evidence.

### The “last five Jinx games” stress test

The correct flow:

1. Resolve the current user’s PUUID/account.
2. Query that user’s published reviewed matches where champion is Jinx, ordered by game creation descending, limit 5.
3. Retrieve only chunks/findings/evidence with `user_id=current_user.id` and those match IDs.
4. Generate an answer comparing repeated findings/patterns.
5. Cite at least one evidence item per major cross-match claim, or cite a mistake pattern occurrence list when Layer 3 exists.
6. If fewer than five reviewed Jinx games exist, say the exact count reviewed.

The unsafe flow to avoid:

```text
embed("last five Jinx games") -> vector search across all chunks -> answer
```

That risks cross-user leakage and uncited generic advice.

---

## 6. Desktop local-log ingestion recommendations

The desktop app should be introduced later, but the architecture should anticipate late-arriving, duplicated, and unmatched logs.

### Replace `local_game_logs.event_log_json` with sessions and batches

A single JSON blob will be too large and too hard to dedupe. Use:

```text
local_log_sessions
  id
  user_id
  desktop_device_id
  client_session_id unique
  match_id nullable
  puuid nullable
  platform_region nullable
  detected_game_start_at nullable
  detected_game_end_at nullable
  status                     # recording, upload_pending, uploaded, matched, unmatched, ignored, deleted
  link_confidence nullable
  link_method nullable       # riot_match_time_window, manual_user_link, desktop_metadata
  event_schema_version
  desktop_app_version
  created_at
  uploaded_at nullable
  matched_at nullable

local_log_batches
  id
  session_id
  user_id
  batch_index
  sequence_start
  sequence_end
  storage_key nullable       # for compressed raw batch in object storage
  event_count
  byte_size
  sha256
  previous_batch_sha256 nullable
  uploaded_at
  unique(session_id, batch_index)

local_log_summaries
  id
  session_id
  user_id
  match_id nullable
  summary_schema_version
  input_digest
  summary_json
  created_at
```

### Event format

Use an append-only event stream with sequence numbers and checksums:

```json
{
  "schema_version": "local_log_event.v1",
  "client_session_id": "uuid",
  "sequence_number": 1842,
  "captured_at_utc": "2026-05-02T20:14:12.123Z",
  "captured_monotonic_ms": 533812,
  "game_time_ms": 742000,
  "event_type": "active_player_stats | item_state | ability_state | exposed_game_event | heartbeat",
  "source": "live_client_data_api",
  "payload": {},
  "previous_event_hash": "sha256-or-null",
  "event_hash": "sha256"
}
```

The hash chain does not make logs tamper-proof against a malicious client, but it does detect corruption, dropped batches, duplicate uploads, and accidental reorderings.

### Device pairing and secrets

- Desktop registers a device with the API after web login.
- The API issues short-lived upload tokens.
- The desktop binary never contains Riot API secrets.
- Local logs are uploaded only after match completion or replay/session completion.
- Desktop UI during game should show logging/recording status only, not recommendations.

### Match linking

Late or unmatched logs are normal. Do not assume `match_id` is known at upload time.

Match linking should use a confidence score:

```text
candidate match if:
  same user/PUUID
  match game_creation close to local session start
  game_duration close to local observed duration
  champion/role/team metadata compatible when available
  platform region compatible
```

States:

```text
uploaded_unmatched
  -> matched_high_confidence
  -> matched_low_confidence_requires_user_confirmation
  -> no_match_found
```

When a log links to a match after the original report was published, enqueue a new report revision with `source_label=supported_by_local_log` where appropriate. Do not silently mutate the old report.

### Duplicate and late uploads

Use idempotency keys:

```text
session: desktop_device_id + client_session_id
batch: client_session_id + batch_index + sha256
summary: session_id + summary_schema_version + input_digest
```

If a batch is uploaded twice, return success and do not create a duplicate. If a late batch arrives after summarization, mark the summary stale and enqueue a re-summary job.

---

## 7. Operational risks and controls

### Riot API rate limits and ingestion correctness

Risks:

- User-triggered imports can stampede Riot endpoints.
- Regional/platform routing mistakes can create missing or duplicated imports.
- Reports can run before both match detail and timeline are fetched.
- Re-fetches can overwrite raw data and break auditability.

Controls:

- Use route-aware rate limit buckets in the Riot client.
- Persist import jobs with idempotency keys.
- Unique constraint on `matches.riot_match_id`.
- Unique constraint on `match_participants(match_id, puuid)`.
- Create separate job steps for match list, match detail, timeline, normalization, and report generation.
- Do not queue report generation until required snapshots exist.
- Store raw snapshots by hash; do not overwrite prior snapshots.
- Cache static metadata by game version.

### Queue and retry behavior

Keep a simple worker architecture, but make jobs durable.

Recommended queues:

```text
riot_import
report_generate
quality_check
memory_update
vod_probe
vod_segment_select
vod_segment_analyze
vod_merge_publish
retrieval_chunk_build
local_log_ingest
```

This does not mean separate microservices. A single worker service can consume multiple queues. The point is operational isolation: a long VOD queue should not block Riot imports or report generation.

Retry rules:

- Retry transient HTTP/provider failures with exponential backoff.
- Honor provider retry headers when available.
- Store attempts and terminal errors.
- Use dead-letter states for repeated failures.
- Never rerun expensive successful segment analysis just because a later merge step failed.
- Treat model outputs as attempt artifacts; publish only after quality checks pass.

### Idempotency

Use idempotency keys everywhere jobs cross system boundaries:

| Workflow | Idempotency key |
|---|---|
| Match import | `riot_match_id + source_type` |
| Raw snapshot | `source_type + riot_match_id + payload_sha256` |
| Report generation | `user_id + match_id + puuid + tier + input_digest + report_schema_version + generator_version` |
| VOD upload completion | `vod_asset_id + sha256` |
| VOD segment | `job_id + segment_key` |
| Local log batch | `client_session_id + batch_index + sha256` |
| Knowledge chunk | `source_type + source_id + source_hash + chunk_schema_version` |

### Object storage

Risks:

- Raw VOD files are large and private.
- Signed upload completion can be spoofed if not verified.
- Citations can accidentally expose permanent storage URIs.
- Generated clips can proliferate and increase cost.

Controls:

- Store private `storage_key`, not public URL.
- Use signed upload URLs with size/content-type limits.
- Verify object existence, size, and checksum before marking upload complete.
- Keep lifecycle policies for raw videos, temporary clips, thumbnails, and failed uploads.
- Generate signed playback URLs only after authorization.
- Store clip references as object keys and evidence IDs, not public links.
- Track object storage cost by user/job/tier.

### Observability

Minimum instrumentation:

- Correlation ID from API request through queue jobs.
- Job status history and attempt logs.
- Queue depth and job age by queue.
- Riot API calls by route, region, status, retry count, and rate-limit waits.
- Report generation latency and quality status distribution.
- Evidence coverage: percentage of major findings with primary evidence refs.
- VOD processing: uploaded minutes, analyzed seconds, segment success rate, partial completion rate, cost estimate/actual.
- Chat retrieval: resolved scope size, retrieved chunk count, citation count, refusal/limited-evidence rate.
- Cross-user retrieval guardrail tests in CI.

Do not log full VOD URLs, raw local logs, private chat content, or full Riot payloads in application logs. Use IDs and hashes.

### Quality gates as operational control

Quality gates should be part of the worker pipeline, not only prompt instructions.

Report publication should require:

```text
report_generate -> quality_check -> publish
```

VOD publication should require:

```text
segment observations -> merge -> finding generation -> quality_check -> publish or completed_partial/needs_more_context
```

Chat answers should run a lightweight citation verifier before storage:

- Does every game-specific claim have at least one cited evidence item?
- Are all cited evidence items in the user’s resolved scope?
- Are source labels compatible with evidence types?
- If no evidence is found, did the answer state the limitation instead of inventing?

---

## 8. Recommended implementation sequence

This keeps the MVP small while preserving the VOD/chat path.

### Layer 0

- Scaffold monorepo.
- Add `packages/coaching-schema` with `EvidenceItem`, `EvidenceRef`, `CoachingFinding`, `ReportEnvelope`, and `QualityCheck` schemas.
- Add migrations for users/accounts/matches/raw snapshots/participants/jobs/reports/findings/evidence/quality checks.
- Add local Postgres/Redis.

### Layer 1

- Manual Riot ID input.
- Resolve/store PUUID.
- Fetch match IDs, match detail, timeline.
- Store raw snapshots by hash.
- Normalize match and participant rows.
- Create evidence items for a small set of timeline facts: deaths, objectives, item completions if available from timeline parsing, and derived CS phase metrics.

### Layer 2

- Generate a starter report using only Riot match/timeline evidence.
- Store major claims as `coaching_findings` rows.
- Store report JSON that references finding IDs.
- Run quality checks before publishing.
- Render evidence drawer from `evidence_items` and `finding_evidence_refs`.

### Layer 3

- Add `mistake_patterns`, `mistake_pattern_occurrences`, and `practice_habits`.
- Promote repeated `pattern_key` occurrences.
- Feed active pattern context into future report generation.

### Layer 4

- Add desktop device pairing.
- Add local log sessions/batches/summaries.
- Link late logs to matches and generate report revisions.

### Layer 5

- Add VOD assets/jobs/segments.
- VOD segments write observations to `evidence_items` and findings to `coaching_findings`.
- Existing report, mistake memory, evidence drawer, and chat architecture continue to work.

### Layer 6

- Build knowledge chunks from published findings/evidence/report sections.
- Add strict scope resolver and retrieval filters.
- Add cited chat answers.

---

## 9. Concrete `PLAN.md` edits in git-diff style

Below are the edits I would make to `PLAN.md`. They are expressed as patch-style additions/replacements, not applied directly.

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@
 ## 7. System Architecture
+
+### 7.1 Evidence Spine
+
+The backend should be organized around a durable evidence spine:
+
+~~~text
+raw source snapshots
+  -> normalized match/player facts
+  -> derived metrics
+  -> evidence_items
+  -> coaching_findings
+  -> reports / mistake memory / chat chunks
+~~~
+
+Reports may store rich JSON for rendering, but major coaching claims should not live only inside report JSON. A major finding is a durable row with evidence references, source label, confidence, and schema version. VOD observations and local-log summaries should write into the same evidence/finding model instead of creating separate truth stores.
+
+This keeps the MVP small while preserving the long-term path: Riot timeline findings, VOD-confirmed findings, local-log-supported findings, mistake memory occurrences, and chat citations all point to the same evidence primitives.
```

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@
-### 8.1 Core Entities
+### 8.1 Core Entities And MVP Cut
+
+The full data model should be introduced in layers. The MVP should include enough schema to import matches, generate starter reports, cite durable evidence, run quality checks, and avoid rewrites when VOD/local-log evidence arrives later.
+
+MVP tables:
+
+~~~text
+users
+  id
+  email
+  created_at
+  updated_at
+  subscription_tier
+
+riot_accounts
+  id
+  user_id
+  puuid
+  game_name
+  tag_line
+  platform_region
+  routing_region
+  link_method
+  rso_linked_at nullable
+  created_at
+  updated_at
+
+matches
+  id
+  riot_match_id
+  platform_region
+  routing_region
+  queue_id
+  game_version
+  game_creation
+  game_duration_seconds
+  imported_at
+  latest_match_snapshot_id nullable
+  latest_timeline_snapshot_id nullable
+
+riot_raw_snapshots
+  id
+  match_id
+  source_type                 # match_detail | timeline
+  riot_match_id
+  endpoint
+  routing_region
+  fetched_at
+  payload_json
+  payload_sha256
+  parser_version nullable
+
+match_participants
+  id
+  match_id
+  puuid
+  champion_id
+  champion_name nullable
+  role nullable
+  lane nullable
+  team_id
+  win
+  kills
+  deaths
+  assists
+  cs
+  gold
+  vision_score
+  damage
+  item_build_json
+  runes_json
+  participant_payload_path nullable
+
+analysis_jobs
+  id
+  user_id
+  match_id nullable
+  job_type
+  status
+  idempotency_key
+  input_digest nullable
+  attempt_count
+  max_attempts
+  priority
+  queued_at
+  started_at nullable
+  completed_at nullable
+  error_code nullable
+  error_message nullable
+
+player_match_reports
+  id
+  user_id
+  riot_account_id
+  match_id
+  puuid
+  tier
+  report_schema_version
+  generator_version
+  prompt_version nullable
+  model_version nullable
+  input_digest
+  supersedes_report_id nullable
+  status                    # draft | quality_checking | published | limited_data | failed
+  quality_status            # pass | needs_revision | limited_data | fail
+  report_payload_json
+  generated_at
+  published_at nullable
+
+coaching_findings
+  id
+  user_id
+  match_id
+  report_id nullable
+  vod_analysis_job_id nullable
+  local_log_session_id nullable
+  finding_schema_version
+  finding_key nullable
+  pattern_key nullable
+  category
+  severity
+  title
+  what_happened
+  why_it_matters
+  better_play nullable
+  positive_feedback nullable
+  practice_habit nullable
+  source_label
+  confidence
+  impact_score nullable
+  game_time_start_ms nullable
+  game_time_end_ms nullable
+  video_time_start_ms nullable
+  video_time_end_ms nullable
+  payload_json
+  created_at
+
+evidence_items
+  id
+  user_id
+  match_id nullable
+  source_type                # riot_timeline_event | derived_metric | report_section | vod_segment | local_log_window | mistake_pattern
+  source_id nullable
+  raw_snapshot_id nullable
+  json_path nullable
+  title
+  summary
+  source_label
+  confidence nullable
+  game_time_start_ms nullable
+  game_time_end_ms nullable
+  video_asset_id nullable
+  video_time_start_ms nullable
+  video_time_end_ms nullable
+  payload_json
+  created_at
+
+finding_evidence_refs
+  id
+  finding_id
+  evidence_item_id
+  role                      # primary | supporting | context | limitation
+  citation_summary nullable
+  confidence nullable
+  created_at
+
+report_quality_checks
+  id
+  report_id
+  check_key
+  check_schema_version
+  status                    # pass | warn | fail
+  blocking
+  notes nullable
+  payload_json
+  created_at
+~~~
+
+Future tables should be added when their layers start:
+
+- Layer 3: `mistake_patterns`, `mistake_pattern_occurrences`, `practice_habits`.
+- Layer 4: `desktop_devices`, `local_log_sessions`, `local_log_batches`, `local_log_summaries`.
+- Layer 5: `vod_assets`, `vod_analysis_jobs`, `vod_segments`.
+- Layer 6: `coach_chat_threads`, `coach_chat_messages`, `coach_knowledge_chunks`.
+
+Important migration rule: do not make `coaching_findings_json` the only durable store for findings. Reports can denormalize findings for rendering, but top findings must have stable row IDs and evidence references so VOD, mistake memory, and chat can reuse them.
```

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@
 ### 8.2 Report Finding Schema
 
 Every coaching finding should follow a strict structure.
+
+Every coaching finding should also be stored as a durable `coaching_findings` row. The report JSON should reference `finding_id` values rather than being the only place where findings exist.
@@
-  "evidence": [
+  "evidence_ref_ids": ["uuid", "uuid"],
+  "evidence": [
@@
-  "source_label": "confirmed_from_vod",
+  "source_label": "confirmed_from_vod",
   "confidence": 0.82,
   "recurring_pattern_key": "death_before_objective"
 }
 ```
+
+Evidence references should point to `evidence_items` rows. An evidence item is a user-facing citation target backed by raw Riot snapshots, derived metrics, VOD segments, local-log windows, or report sections.
+
+Minimum evidence item shape:
+
+~~~json
+{
+  "schema_version": "evidence.v1",
+  "evidence_item_id": "uuid",
+  "source_type": "riot_timeline_event | derived_metric | vod_segment | local_log_window | report_section | mistake_pattern",
+  "source_label": "confirmed_from_vod | supported_by_timeline | supported_by_local_log | inferred_from_stats | knowledge_based",
+  "title": "Death 38 seconds before dragon",
+  "summary": "The player died at 07:42 and dragon was secured at 08:20.",
+  "match_id": "uuid",
+  "game_time_start_ms": 462000,
+  "game_time_end_ms": 500000,
+  "video_asset_id": null,
+  "video_time_start_ms": null,
+  "video_time_end_ms": null,
+  "raw_snapshot_id": "uuid-or-null",
+  "json_path": "$.info.frames[7].events[3]",
+  "confidence": 0.86,
+  "payload": {}
+}
+~~~
```

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@
 ### 8.6 Coach Chat Knowledge Model
@@
 Higher-tier chat must use a retrieval layer over reviewed games instead of answering from vague memory.
+
+Retrieval must resolve scope before semantic search. A thread scope such as "this match", "selected matches", "last five Jinx games", or "all reviewed games" should be converted into an explicit allow-list of match IDs for the current user. Only then should full-text/vector retrieval run.
+
+Hard retrieval filters:
+
+~~~text
+user_id = current_user.id
+match_id in resolved_allowed_match_ids
+source_status in ('published', 'completed', 'completed_partial')
+quality_status in ('pass', 'limited_data')
+source_type allowed by subscription tier
+~~~
+
+Optional filters:
+
+~~~text
+champion_id
+role
+queue_id
+date range
+category
+severity
+source_label
+min_confidence
+~~~
+
+Chat should retrieve from `coach_knowledge_chunks`, but chunks should be generated from durable `coaching_findings`, `evidence_items`, report sections, VOD observations, local-log summaries, and mistake patterns. The citation payload returned to the UI should include `evidence_item_id`, `finding_id`, `match_id`, source label, confidence, game time, optional video time, and a UI target. It should never expose raw object-storage URIs.
```

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@
 ## 10. VOD Review Pipeline
+
+### 10.0 VOD State Model
+
+VOD processing should use separate state machines for assets, jobs, and segments.
+
+Asset states:
+
+~~~text
+created -> upload_pending -> uploaded -> probing -> ready_for_analysis -> archived
+
+terminal/error:
+upload_expired | invalid_file | probe_failed | deleted
+~~~
+
+Job states:
+
+~~~text
+queued
+  -> selecting_windows
+  -> windows_selected
+  -> analyzing_segments
+  -> merging_observations
+  -> generating_findings
+  -> quality_checking
+  -> publishing
+  -> completed
+
+alternate terminal states:
+completed_partial | needs_more_context | failed | cancelled
+~~~
+
+Segment states:
+
+~~~text
+candidate -> selected -> queued -> running -> succeeded
+
+terminal/alternate:
+skipped_budget | skipped_duplicate | failed_retryable | failed_final
+~~~
+
+Each segment should have a deterministic `segment_key`, selection reason, priority, game-time range when known, video-time range, attempt count, model version, cost estimate, and observation payload. Segment-level state allows retries and partial results without reprocessing successful windows.
```

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@
 ### 10.4 Segment Selection
 
 Initial segment strategy:
@@
 - Final decisive fight.
 
 Full-game review can still segment the video internally so the model never needs to process an entire match as one huge blob.
+
+Segment selection should be implemented as candidate generation plus priority scoring:
+
+1. Generate timeline candidates from deaths, objectives, tower kills, kill clusters, gold swings, recall/item-spike windows, and decisive fights.
+2. Generate role-template candidates: lane phase, first crash/reset, jungle first clear, support roam windows, ADC teamfight windows, side-lane transition.
+3. Add user-selected timestamps when the user asks for a specific moment.
+4. Score candidates by likely game impact, role relevance, evidence gap, confidence, and tier budget.
+5. Merge overlapping windows while preserving all selection reasons.
+6. Analyze high-priority windows first.
+7. If quality checks identify unsupported decisive claims, queue adjacent backfill windows and rerun merge/quality checks.
+
+For selected-moment reviews, `completed_partial` is acceptable if the UI clearly lists missing/failed windows. For full-game reviews, require coverage of the role template, high-impact deaths, major objective fights, and decisive fight, or publish as `limited_data` / `needs_more_context`.
```

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@
 ### 10.1 Upload Flow
@@
 4. Worker probes metadata with FFmpeg.
+5. Worker records video/game-clock alignment when known.
-5. Worker segments video into review windows.
-6. AI extracts observations per segment.
-7. Coaching engine merges observations with Riot timeline.
-8. Final report is generated.
-9. User sees timestamped report and clip-linked findings.
+6. Worker segments video into review windows.
+7. AI extracts observations per segment.
+8. Segment observations are stored as `evidence_items`.
+9. Coaching engine merges observations with Riot timeline and writes `coaching_findings`.
+10. Quality gates validate evidence coverage and source labels.
+11. Final report is generated or marked partial/limited.
+12. User sees timestamped findings and clip-linked evidence.
+
+If video time cannot be aligned to game time, findings may cite video timestamps but must not claim exact game-clock alignment. Store alignment source and confidence on the VOD asset/job.
```

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@
 ### 13.2 During Game
@@
 Avoid:
@@
 - Any overlay that blocks key UI.
+
+### 13.3 Local Log Integrity And Upload Semantics
+
+The desktop companion should write append-only local event logs with sequence numbers, monotonic capture time, game time when available, event type, payload, and hash chaining. Logs should upload after match completion as batches, not as one large JSON blob.
+
+Recommended later tables:
+
+~~~text
+local_log_sessions
+  id
+  user_id
+  desktop_device_id
+  client_session_id
+  match_id nullable
+  status                    # upload_pending | uploaded_unmatched | matched | no_match_found | deleted
+  link_confidence nullable
+  link_method nullable
+  event_schema_version
+  desktop_app_version
+  created_at
+  uploaded_at nullable
+  matched_at nullable
+
+local_log_batches
+  id
+  session_id
+  batch_index
+  sequence_start
+  sequence_end
+  storage_key nullable
+  event_count
+  byte_size
+  sha256
+  previous_batch_sha256 nullable
+  uploaded_at
+~~~
+
+Late, duplicated, or unmatched uploads are normal. Use idempotency keys based on `client_session_id`, `batch_index`, and checksum. Match linking should be confidence-scored using PUUID, observed start/end time, duration, champion/role metadata when available, and platform region. A late matched log should enqueue a new report revision instead of mutating an old published report.
```

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@
 ## 14. Backend Services
@@
 ### 14.6 Coach Chat Service
@@
 - Version chat prompts and answer schemas the same way report schemas are versioned.
+
+### 14.7 Operational Controls
+
+The MVP should use a compact service architecture, but jobs must be durable and observable.
+
+Recommended queues:
+
+~~~text
+riot_import
+report_generate
+quality_check
+memory_update
+vod_probe
+vod_segment_select
+vod_segment_analyze
+vod_merge_publish
+retrieval_chunk_build
+local_log_ingest
+~~~
+
+A single worker service can consume multiple queues. The queue split exists to prevent long VOD work from blocking Riot imports, report generation, or chat chunk updates.
+
+Required controls:
+
+- Route-aware Riot API rate limiting and retry handling.
+- Idempotency keys for imports, report generation, VOD segments, local log batches, and knowledge chunks.
+- Dead-letter states for repeated job failures.
+- Private object storage keys, signed uploads/downloads, checksum verification, and lifecycle cleanup for raw VODs/clips.
+- Correlation IDs from API request through worker jobs.
+- Metrics for queue depth, job age, Riot API retries, report quality pass/fail rate, evidence coverage, VOD segment success rate, processing cost, and chat citation coverage.
+- Tests that assert chat retrieval always filters by `user_id` and resolved match scope.
```

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@
 ### Coaching MVP
 
 - [ ] Define report JSON schema.
 - [ ] Define evidence reference schema.
+- [ ] Add `evidence_items` table and API evidence drawer shape.
+- [ ] Add `coaching_findings` table for durable finding rows.
+- [ ] Add `finding_evidence_refs` join table.
+- [ ] Add report `input_digest`, `generator_version`, `prompt_version`, and `supersedes_report_id`.
 - [ ] Define finding source labels.
@@
 - [ ] Add first report quality checks.
+- [ ] Block publication when a major finding lacks primary evidence.
 - [ ] Generate first report.
 - [ ] Render first report in web UI.
+- [ ] Render citations by resolving `evidence_item_id`, not by trusting free-form text.
@@
 ### VOD MVP
 
 - [ ] Define upload model.
 - [ ] Add signed upload endpoint.
 - [ ] Add processing job model.
+- [ ] Add separate asset/job/segment states.
+- [ ] Add deterministic segment keys and segment-level retries.
+- [ ] Add video-time to game-time alignment fields and confidence.
 - [ ] Add FFmpeg metadata probe.
 - [ ] Add segment selection from match timeline.
+- [ ] Store segment observations as `evidence_items`.
@@
 - [ ] Attach evidence timestamps to every major VOD finding.
+- [ ] Write VOD findings into canonical `coaching_findings` rows.
 - [ ] Write VOD findings into mistake memory.
 - [ ] Add first manual VOD analysis pass.
@@
 ### Coach Chat MVP
@@
 - [ ] Generate chunks from completed reports.
 - [ ] Generate chunks from VOD findings.
+- [ ] Generate chunks from `coaching_findings` and `evidence_items`.
+- [ ] Implement scope resolver before retrieval.
 - [ ] Add retrieval filtered by user and match scope.
+- [ ] Add citation verifier before storing assistant messages.
 - [ ] Add chat endpoint with cited evidence.
```

---

## Bottom line

The architecture should not grow into microservices yet, but it does need a stronger data contract than “report JSON plus VOD findings.” The MVP should ship with a canonical evidence/finding layer, immutable raw snapshots, versioned generated artifacts, durable jobs, and strict quality gates. That small amount of backend discipline is what lets the product honestly claim that coaching feedback is traceable to reviewed evidence.

With that spine in place, later VOD review, desktop local logs, mistake memory, and chat retrieval become additive layers instead of schema rewrites.
