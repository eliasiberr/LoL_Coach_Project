# Evidence Spine, Data Model, Privacy, And Riot Compliance Review

**Report date:** 2026-05-02  
**Subject:** Review of `PLAN.md` as a trust architecture for an evidence-heavy post-game League of Legends coaching product.

---

## Basis Of Review

This review is based on the supplied `PLAN.md`. `AGENTS.md` was referenced in the request, but its contents were not provided in the pasted context, so this report does not claim to have reviewed `AGENTS.md`.

Riot references used:
- Riot General Policies: https://developer.riotgames.com/policies/general
- Riot League of Legends developer documentation: https://developer.riotgames.com/docs/lol

Riot’s general policies are currently marked “Last Updated: March 11, 2025” and explicitly say developers must stay current with policy changes. Riot also requires product registration/auditing for changes, visible legal boilerplate, free-tier access for monetized products, transformative paid content, HTTPS/server-safe API keys, no unfair-advantage features, no alternative MMR/ELO systems, and no de-anonymization of players who cannot reasonably be identified from visible information.

---

## Executive Summary

The plan is directionally strong and unusually mature for a greenfield coaching product. It correctly centers the evidence spine, post-game boundary, deletion propagation, RSO/manual lookup distinction, and scoped chat. The main weakness is that several promises are still written as product rules rather than enforceable data invariants.

The most important changes to make before scaffold are:

1. **Add a claim layer under `coaching_findings`**, or enforce single-claim findings. A single `coaching_findings.source_label` cannot safely represent a card that mixes timeline facts, VOD observations, coaching interpretation, and knowledge-based alternatives.

2. **Add a source lifecycle / lineage registry.** Deletion, retrieval disabling, report revisioning, memory recalculation, and chat citation safety should not depend on ad hoc joins across VOD, reports, chunks, chat, and patterns.

3. **Separate Riot account profile lookup from verified user ownership.** Manual Riot ID lookup should not create a durable `riot_account` ownership relationship. It should create an expiring preview subject or lookup session.

4. **Make retrieval disabling synchronous.** Hard deletion can be async, but the first deletion transaction must immediately block retrieval, signed URLs, share links, pattern occurrences, and future model context.

5. **Rename `source_label` to a claim-support concept or standardize it hard.** Use canonical schema values like `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, and `limited_data`; map old phrases as deprecated aliases only.

6. **Treat server-side replay rendering as a Riot approval risk, not merely an engineering task.** Riot documents the Replay API as a local replay-control surface with playback, render, recording, and sequence endpoints, but that does not by itself settle whether a cloud render farm running compatible clients is approved for production.

---

## 1. Data-Model Critique And Concrete Schema Changes

### 1.1 Add `coaching_claims`

Current problem: `coaching_findings` has one `source_label`, one `confidence`, and one set of `known/inferred/unknown` fields. But real coach cards contain multiple assertions.

The dragon example proves the issue:

> “You died before dragon, lacked wave priority, and mispositioned in river.”

Those are not one evidence object. Death timing is timeline-supported. Wave priority usually needs VOD. River positioning needs VOD. The consequence may be timeline-supported plus coaching interpretation. The alternative play may be knowledge-based but grounded by match context.

Recommended model:

```text
coaching_findings
  id
  tenant_id
  user_id
  match_id
  report_id nullable
  reviewed_moment_id nullable
  title
  category
  severity
  impact_score
  overall_quality_status
  overall_support_label       # derived from child claims, not manually set
  primary_claim_id nullable
  memory_eligible
  publication_status          # draft | published | retracted | source_limited | deleted
  created_at
  published_at nullable
  source_deleted_at nullable

coaching_claims
  id
  finding_id
  tenant_id
  user_id
  match_id nullable
  claim_order
  claim_role                  # fact | interpretation | alternative | habit | positive | limitation
  claim_type                  # match_specific | coaching_interpretation | generic_knowledge | privacy_limit
  claim_text
  support_label               # vod_confirmed | timeline_supported | local_log_supported | stat_inferred | knowledge_based | limited_data
  confidence
  confidence_reason nullable
  known_json
  inferred_json
  unknown_json
  requires_vod boolean
  requires_local_log boolean
  hidden_information_risk boolean
  game_time_start_ms nullable
  game_time_end_ms nullable
  video_time_start_ms nullable
  video_time_end_ms nullable
  quality_status              # pass | limited_data | fail | retracted
  created_at
  source_deleted_at nullable
  retrieval_allowed
```

Then replace or supplement `finding_evidence_refs` with claim-level refs:

```text
claim_evidence_refs
  id
  claim_id
  evidence_item_id
  role                        # primary | supporting | context | limitation | contradiction
  citation_summary nullable
  created_at
```

Keep `finding_evidence_refs` only as a convenience summary for UI drawers. The quality gate should validate `coaching_claims`, not just `coaching_findings`.

### 1.2 Persist The Dragon Example Like This

```text
reviewed_moment
  title: "Dragon setup death at 07:42"

coaching_finding
  title: "River contest before dragon cost objective setup"
  overall_support_label: timeline_supported
  overall_quality_status: limited_data if no VOD; pass if VOD supports visual claims

claim 1
  claim_text: "You died at 07:42, 38 seconds before dragon."
  claim_role: fact
  support_label: timeline_supported
  evidence: Riot death event, dragon spawn/objective event
  confidence: high

claim 2
  claim_text: "Your death reduced your team's ability to contest river vision before the objective."
  claim_role: interpretation
  support_label: timeline_supported
  evidence: death event, objective timing, team objective outcome
  confidence: medium/high

claim 3, only publish if VOD exists
  claim_text: "You moved into river while bot wave priority was not secured."
  claim_role: fact or interpretation depending on visual certainty
  support_label: vod_confirmed
  evidence: VOD segment + optional timeline context
  confidence: medium/high

claim 3, if VOD does not exist
  claim_text: "I cannot confirm the wave state or exact positioning without video."
  claim_role: limitation
  support_label: limited_data
  evidence: absence of VOD evidence
  confidence: high as a limitation

claim 4
  claim_text: "The better habit is to crash or stabilize bot wave before contesting river when dragon is under 60 seconds away."
  claim_role: habit
  support_label: knowledge_based, with timeline context
  evidence: champion/role knowledge + objective timing
  confidence: medium
```

This preserves the belief that `coaching_finding` is the durable coaching assertion while making evidence enforceable at the claim grain.

### 1.3 Add Source Lifecycle And Lineage Tables

Right now deletion propagation is described, but the schema lacks a durable graph that can answer: “What was derived from this VOD?” or “Which chat chunks must be disabled when this raw snapshot is deleted?”

Add:

```text
source_objects
  id
  tenant_id
  user_id nullable
  source_kind
    # riot_match_snapshot | riot_timeline_snapshot | derived_metric |
    # evidence_item | coaching_finding | coaching_claim |
    # report | replay_asset | vod_asset | vod_segment |
    # generated_clip | local_log_batch | local_log_summary |
    # chat_thread | chat_message | knowledge_chunk | model_attempt
  source_table
  source_pk
  match_id nullable
  riot_account_link_id nullable
  verification_level          # none | manual_preview | rso_verified | approved_verified
  ownership_scope             # user_owned | user_uploaded | public_lookup | system_generated | shared_match_raw
  lifecycle_status            # active | quarantined | processing | published | deletion_pending | retrieval_disabled | deleted | deidentified
  post_game_eligible_at nullable
  retention_expires_at nullable
  consent_record_id nullable
  source_hash nullable
  source_deleted_at nullable
  retrieval_disabled_at nullable
  deletion_request_id nullable
  created_at
  updated_at

source_lineage_edges
  id
  parent_source_object_id
  child_source_object_id
  derivation_type             # normalized_from | computed_from | cited_by | embedded_from | clipped_from | summarized_from | generated_from
  input_digest
  created_at
```

This can be lightweight in Layer 0 but pays for itself immediately. It gives you one deletion traversal path instead of bespoke deletion code per feature.

### 1.4 Add Object-Storage Metadata

Object storage deletion needs a database authority. Add:

```text
storage_objects
  id
  tenant_id
  user_id
  source_object_id
  bucket
  object_key_encrypted_or_tokenized
  content_type
  byte_size
  sha256 nullable
  privacy_class
  contains_audio
  contains_chat
  contains_third_party_identifiers
  signed_url_allowed
  delete_status              # active | revoke_urls | deletion_pending | deleted | delete_failed
  deletion_requested_at nullable
  deleted_at nullable
  deletion_verified_at nullable
  created_at
```

Do not rely on `vod_assets.deleted_at` alone. For clips, frames, generated thumbnails, replay files, and render logs, you need a storage inventory.

### 1.5 Split Riot Account Identity From User Ownership

The plan currently has `riot_accounts` with `user_id`, `puuid`, and `link_method`. That is dangerous because manual lookup can look like ownership.

Replace with:

```text
riot_account_profiles
  id
  puuid
  game_name
  tag_line
  platform_region nullable
  routing_region nullable
  last_refreshed_at
  profile_source              # riot_api
  created_at
  updated_at

user_riot_account_links
  id
  user_id
  riot_account_profile_id
  link_method                 # rso | approved_verification | manual_preview
  verification_level          # rso_verified | approved_verified | manual_preview
  verified_at nullable
  rso_subject nullable
  preview_session_id nullable
  durable_features_allowed boolean
  expires_at nullable
  revoked_at nullable
  created_at
```

Manual lookup should set:

```text
verification_level = manual_preview
durable_features_allowed = false
expires_at = short retention date
```

All memory, paid account history, private history chat, VOD-to-account ownership, exports claiming account ownership, and shareable profiles should require `verification_level in ('rso_verified', 'approved_verified')`.

Riot’s League docs state that RSO lets players safely link their Riot account and is available only to developers with Production Level API Keys; manual lookup should therefore remain a preview, not a production ownership substitute.

### 1.6 Add `user_match_subjects`

A match has ten participants. A report has one reviewed subject. Do not infer subject ownership from `match_id`.

```text
user_match_subjects
  id
  tenant_id
  user_id
  match_id
  puuid
  riot_account_profile_id nullable
  riot_account_link_id nullable
  subject_role
  champion_id
  subject_scope              # verified_user | manual_preview_target | uploaded_vod_target | sample
  ownership_verified boolean
  memory_allowed boolean
  private_chat_allowed boolean
  share_profile_allowed boolean
  retention_expires_at nullable
  created_at
```

Every report, finding, claim, memory occurrence, and chat thread should reference `user_match_subject_id`.

### 1.7 Add A Narrow `derived_metrics` Table Earlier

The plan says derived metrics may be report inputs or later a metrics table. That weakens the promised spine:

```text
raw source snapshots -> normalized facts -> derived metrics -> evidence_items
```

Add in Layer 1/2:

```text
derived_metrics
  id
  tenant_id
  user_id
  match_id
  user_match_subject_id
  metric_key                 # cs_phase | death_before_objective | unspent_gold_window | objective_setup_window
  metric_schema_version
  input_digest
  input_source_object_ids_json
  value_json
  confidence nullable
  created_at
  source_deleted_at nullable
  retrieval_allowed
```

Evidence items can then point to `derived_metrics.id` rather than embedding metric calculations inside report JSON.

### 1.8 Add `model_attempt_artifacts`

The plan mentions model attempt artifacts but does not model them. For defensibility and deletion, add:

```text
model_attempt_artifacts
  id
  tenant_id
  user_id
  source_object_id nullable
  job_id
  purpose                    # observation | synthesis | evaluator | chat_answer
  provider
  model
  prompt_version
  input_digest
  output_schema_version nullable
  output_digest nullable
  cost_json nullable
  latency_ms nullable
  raw_input_storage_object_id nullable
  raw_output_storage_object_id nullable
  redacted_input_json nullable
  redacted_output_json nullable
  contains_user_content
  contains_vod_frames
  contains_chat
  retention_expires_at nullable
  source_deleted_at nullable
  retrieval_allowed false
  created_at
```

Operational audit may keep model name, prompt version, hashes, timestamps, cost, and status after deletion. Content-bearing inputs/outputs must be source-linked and deleted or redacted when the source is deleted.

### 1.9 Tenant Isolation Should Be Explicit

`user_id` filters are necessary but not enough. Add `tenant_id` to all private tables even if the first tenant is just the user. Use `tenant_id = user_id` for consumer accounts. This future-proofs coaches, teams, household accounts, and support tooling.

Minimum tables requiring `tenant_id`:

```text
user_riot_account_links
user_match_subjects
analysis_jobs
review_windows
reviewed_moments
player_match_reports
coaching_findings
coaching_claims
evidence_items
claim_evidence_refs
finding_evidence_refs
derived_metrics
vod_assets
replay_assets
vod_segments
mistake_patterns
mistake_pattern_occurrences
practice_habits
habit_attempts
coach_chat_threads
coach_chat_messages
coach_knowledge_chunks
source_objects
storage_objects
share_links
model_attempt_artifacts
```

Use Postgres RLS and API-side checks. For retrieval, never query vectors by semantic similarity before resolving tenant, user, source status, and match scope.

---

## 2. Source-Label Standardization

The current plan mixes:

```text
confirmed_from_vod
supported_by_timeline
supported_by_local_log
inferred_from_stats
```

with the preferred project labels:

```text
vod_confirmed
timeline_supported
local_log_supported
stat_inferred
knowledge_based
limited_data
```

Recommendation: standardize the schema now and keep old labels only as aliases during parsing.

Use this canonical enum:

```text
claim_support_label =
  vod_confirmed
  timeline_supported
  local_log_supported
  stat_inferred
  knowledge_based
  limited_data
```

Rename the field from `source_label` to `support_label` or `claim_support_label`. `source_type` should remain the concrete origin, such as `riot_timeline_event`, `derived_metric`, `vod_segment`, or `local_log_window`.

Why: `limited_data` is not a source. It is a support state. `knowledge_based` is not a source snapshot either; it is coaching context. Calling all of these `source_label` invites confusion.

Mapping:

| Deprecated label | Canonical schema label | UI label |
|---|---|---|
| `confirmed_from_vod` | `vod_confirmed` | Seen in video |
| `supported_by_timeline` | `timeline_supported` | Backed by timeline |
| `supported_by_local_log` | `local_log_supported` | Backed by local log |
| `inferred_from_stats` | `stat_inferred` | Estimated from stats |
| `knowledge_based` | `knowledge_based` | Coach context |
| none / weak | `limited_data` | Limited data |

Enforcement rule:

```text
vod_confirmed requires at least one primary evidence item with source_type in
('vod_segment', 'vod_observation') and source not deleted.

timeline_supported requires at least one primary evidence item with source_type in
('riot_timeline_event', 'riot_match_stat', 'derived_metric').

local_log_supported requires at least one primary evidence item with source_type in
('local_log_window', 'local_log_summary').

stat_inferred requires a limitation claim naming missing evidence.

knowledge_based cannot be used for a match-specific claim that says what happened.

limited_data cannot be memory-promoted and cannot be used for critical findings.
```

---

## 3. Minimal But Future-Safe Layer 0-4 Migration Boundary

The plan’s current layer model is good but still too broad in Layer 0/2 and too vague about which future shapes are schema stubs versus migrations. I would draw the boundary like this.

| Layer | Production migrations | Shared schema stubs only | Must not migrate yet |
|---|---|---|---|
| **Layer 0** | `users`, `tenants`, `tenant_memberships` if needed, `consent_records`, `privacy_deletion_requests`, `export_requests`, `source_objects`, `source_lineage_edges`, `storage_objects`, `analysis_jobs`, enum tables, schema-version registry, `model_attempt_artifacts` minimal | report/finding/evidence/claim JSON schemas, VOD/chat/habit citation shapes | VOD assets, chat messages, practice habits, paid credits |
| **Layer 1** | `riot_account_profiles`, `user_riot_account_links`, `manual_lookup_sessions`, `matches`, `riot_raw_snapshots`, `match_participants`, `user_match_subjects`, `derived_metrics`, initial `evidence_items`, `review_windows` | habit, chat, VOD target schemas | durable memory, private history chat, account-linked paid history from manual lookup |
| **Layer 2** | `player_match_reports`, `reviewed_moments`, `coaching_findings`, `coaching_claims`, `claim_evidence_refs`, optional summary `finding_evidence_refs`, `report_quality_checks` | chat answer schema, VOD observation schema | `coach_knowledge_chunks`, `coach_chat_messages`, VOD assets |
| **Layer 2.5** | `subscription_entitlements`, `usage_events`, `report_entitlement_snapshots`; `share_links` only if sharing ships | credit ledger schema, billing event schema | Stripe billing records, VOD credit ledger, chat |
| **Layer 3** | `replay_assets`, `replay_render_jobs`, `vod_assets`, `vod_analysis_jobs`, `vod_segments`, render environments/worker heartbeats if needed, VOD consent-specific fields, clip/share tables if clip sharing ships | full-game VOD schema, native local logs | persistent memory writes unless Layer 4 active; broad chat chunks |
| **Layer 4** | `mistake_patterns`, `mistake_pattern_occurrences`, `practice_habits`, `habit_attempts`, `user_feedback_on_findings` | chat memory citations | paid credits unless Layer 5 active; native local capture |

One key adjustment: **Layer 0 should include the source lifecycle primitives**, not because all features exist, but because deletion and retrieval control need a common substrate from day one.

---

## 4. Deletion Propagation Matrix

The deletion rule should be two-phase:

1. **Synchronous safety transaction:** set `retrieval_allowed=false`, revoke share links, revoke signed URL eligibility, mark descendant source objects `deletion_pending` or `retrieval_disabled`, and block future model/retrieval jobs.
2. **Async destruction/revision jobs:** hard-delete object storage, delete or null embeddings, redact model artifacts, revise reports, recalculate memory, and verify completion.

| Deleted target | Immediate synchronous action | Async deletion / revision | What may remain | Chat/retrieval outcome |
|---|---|---|---|---|
| Raw Riot match/timeline source for this user | Disable the user’s `source_object`; set descendant evidence/chunks `retrieval_allowed=false` | Delete user-scoped evidence, report chunks, derived metrics, memory occurrences; if raw snapshot is shared by another user, retain only shared raw under separate access | Minimal audit: match id hash, deletion request id, timestamps, parser/generator versions | Chat cannot retrieve raw snapshots or derived chunks. Existing reports must hide/retract affected claims |
| Raw Riot snapshot shared by multiple users | Disable only the deleting user’s source instance and lineage | Delete/deidentify raw only when no other active lawful/user-scoped source references it | Refcount/audit row without user association | No cross-user exposure; raw snapshots never directly retrievable by chat |
| Derived metrics | Disable evidence items and claims sourced only from that metric | Delete metric payload or mark deleted; recompute report if retained | Metric key, version, input digest may remain | No retrieval; claims downgrade/retract |
| `.rofl` replay asset | Revoke signed URLs; mark replay, render jobs, rendered VOD descendants deletion-pending | Delete replay object, render logs containing content, rendered outputs if derived solely from replay | Replay asset tombstone with status, hash, deletion request | No replay/VOD evidence retrieval |
| VOD asset | Revoke signed URLs; set VOD, clips, VOD evidence, VOD chunks, VOD claims `retrieval_allowed=false` | Delete video, frames, thumbnails, clips; redact VOD model artifacts; revise reports; recalc memory | VOD tombstone with no playable object key; operational cost/status audit | Chat cannot cite VOD. Existing answers with VOD citations show “source deleted” or are redacted |
| Generated clips | Revoke clip/share URLs immediately | Delete clip objects, thumbnails, clip evidence items, clip chunks | Clip tombstone, deletion audit | Clip-linked findings lose clip affordance; claims may remain only if independently supported |
| Evidence items | Set `evidence_status=source_deleted`, `retrieval_allowed=false` | Delete payload or redact sensitive fields; update claim refs | Tombstone evidence id so reports can say evidence was deleted | Evidence drawer shows unavailable/deleted; no chunk retrieval |
| Coaching claims/findings | If source deletion invalidates support, set claim `quality_status=retracted` or `limited_data`; finding `publication_status=source_limited` | Create new report revision or dynamically hide invalid claims; recalc memory | Finding id and redacted title/status may remain for audit | Chat can only retrieve remaining published claims |
| Report JSON | Mark report stale/source-limited; renderer must resolve live claim/evidence status, not trust embedded JSON | Create deletion revision with affected findings removed or downgraded | Prior report revision metadata, schema/generator/input digests | Chat retrieves only current published/deletion-safe chunks |
| Knowledge chunks / embeddings | Set `retrieval_allowed=false` synchronously | Delete chunk rows or null content/embedding; verify vector deletion | Source hash and deletion audit | Retrieval query excludes before semantic ranking |
| Chat thread | If thread deletion: mark messages deleted and disable citations | Delete/redact messages, chunks, embeddings, model artifacts tied to thread | Audit: thread id, deletion request, timestamps | No retrieval or export except deletion audit |
| Chat message citing deleted source | Mark affected citation deleted; optionally mark assistant message `source_redacted` | Redact source-derived sentence spans if source-specific deletion requires it | User message may remain unless thread/account deleted | Chat UI shows citation unavailable; message not used as future context |
| Mistake pattern occurrence | Disable occurrence immediately | Remove occurrence and recompute pattern score, confidence, active habit eligibility | Pattern may remain if supported by other occurrences | Memory cannot cite deleted occurrence |
| Practice habit | If solely sourced from deleted occurrences, mark `needs_recalculation` | Recalculate or archive habit | Habit history if still user-retained and deidentified | Chat can cite only remaining evidence |
| Share links | Revoke immediately | Delete shared rendered page/cache/export objects | Share-link tombstone | Public access returns revoked/deleted |
| Local log batch | Disable local-log evidence, claims, chunks | Delete batch object, summaries if source-specific deletion; recalc claims | Session tombstone and upload audit | No local-log retrieval |
| Model attempt artifacts | Set retrieval false and block inspection | Delete/redact raw inputs/outputs, VOD frames, source snippets, chat content | Non-content audit: model, prompt version, cost, hashes, timestamps | Never used as retrieval context |
| Billing records | Do not delete legally required billing records through gameplay deletion | Remove gameplay references from billing metadata | Invoice/payment audit with minimal product identifiers | Not retrievable by coach/chat |

Specific VOD deletion stress test:

> User deletes one VOD but keeps account and reports.

What remains: the account link, match row, Riot timeline evidence, non-VOD report claims, non-VOD memory occurrences, billing audit, and report revision metadata. What changes: VOD storage objects are deleted, generated clips/frames are deleted, VOD evidence items become tombstones, VOD-supported claims are retracted or downgraded, report JSON is revised or dynamically filtered, VOD chunks/embeddings are disabled/deleted, share links are revoked, and mistake-memory occurrences sourced from the VOD are removed and pattern scores recalculated.

---

## 5. Manual Riot ID Preview Enforcement

Riot’s League docs list training tools for players viewing their own match histories and aggregate stats among approved production-key examples, while unapproved examples include game-session-specific information previously unknown to the player, decision-dictating apps, and public custom-match history unless the player opts in or it is made available to them using RSO.

Manual lookup must therefore be treated as a lookup of a public/account identifier, not a proof that the signed-in user owns the account.

### 5.1 Data-Layer Enforcement

Manual preview should create:

```text
manual_lookup_sessions
  id
  user_id
  riot_account_profile_id
  preview_label
  expires_at
  rate_limit_bucket
  abuse_flags_json
  created_at
```

It should not create a durable ownership row except perhaps:

```text
user_riot_account_links.verification_level = manual_preview
durable_features_allowed = false
```

Hard gates:

```text
mistake_patterns requires ownership_verified = true
practice_habits from account history requires ownership_verified = true
coach_chat over reviewed history requires ownership_verified = true
shareable profile requires ownership_verified = true
paid account history requires ownership_verified = true
VOD-to-account ownership claim requires ownership_verified = true
```

### 5.2 API Enforcement

Endpoints should fail unless the subject is verified:

```text
POST /memory/promote
POST /chat/threads/history-scope
POST /profiles/share
POST /account-history/paid-sync
POST /vod/link-to-owned-account
POST /exports/account-profile
```

Allowed for manual preview:

```text
recent match lookup preview
one expiring demo Coach Card
timeline-only limited-data analysis
sample/current-session UI
```

### 5.3 UX Enforcement

Use copy like:

```text
Manual Riot ID lookup preview.
This shows a limited analysis of the selected Riot ID. It does not prove this is your account.
Verify ownership before saving long-term memory, private reviewed-history chat, VOD-to-account linking, paid account history, or shareable progress profiles.
```

Avoid:

```text
Your Riot account
Your match history
Your long-term profile
Your VOD library
```

### 5.4 Replay/VOD Stress Test

> A user enters someone else’s Riot ID and uploads a `.rofl` claiming it is their game.

Required behavior:

```text
1. Store the upload as user_uploaded_unverified.
2. Try to match replay metadata and selected participant.
3. If target PUUID does not match a verified user account link, do not create account-owned memory.
4. Do not create private reviewed-history chat.
5. Do not create paid account-linked history.
6. Do not create a shareable long-term profile.
7. Show analysis only as an expiring uploaded-replay preview or standalone uploaded-review artifact.
8. Label the subject as "selected participant", not "you", unless verified.
9. If sharing exists at all, block profile sharing and default to no public sharing for manual preview.
```

---

## 6. Post-Game State Machine: Minimal Web-Only Model

Do not overbuild native capture in Layer 0, but do add a source-state gate now.

Minimal table:

```text
source_sessions
  id
  tenant_id
  user_id
  source_kind                 # riot_completed_match | manual_vod_upload | replay_upload | local_capture_future
  match_id nullable
  user_match_subject_id nullable
  state                       # created | ingesting | unfinalized | post_game_eligible | processing | published | quarantined | deleted
  active_match_detected boolean default false
  finalized_at nullable
  post_game_eligible_at nullable
  analysis_allowed_at nullable
  source_deleted_at nullable
  created_at
```

For Layer 1/2 Riot API imports, `riot_completed_match` can become `post_game_eligible` after match detail/timeline import. For manual VOD/replay upload, require upload completion plus user attestation or metadata confidence that it is post-game. For future native capture, `active_match_detected=true` keeps the source quarantined until match finalization.

Every analysis, chat, and retrieval endpoint should call:

```text
can_use_for_coaching(source_session_id):
  state in ('post_game_eligible', 'published')
  active_match_detected = false
  analysis_allowed_at is not null
  source_deleted_at is null
  consent is valid
```

Riot’s Live Client Data API exposes active in-game information such as current player scores, items, summoner spells, events, and game stats via local endpoints. That makes the quarantine rule important: those endpoints may be a capture source later, but active game data must not become live coaching, contextual stats, model context, or chat retrieval.

---

## 7. Riot Compliance Risks And Rewrites

### Risk 1: Server-Side Replay Rendering May Need Explicit Riot Review

The plan treats `.rofl` server rendering as essential infrastructure. Product-wise, that is sensible. Compliance-wise, it should be flagged as a dependency requiring Riot review, because the public Replay API docs describe replay camera/playback/render/recording endpoints but do not by themselves answer whether running replay-capable League clients in controlled cloud workers is acceptable at scale.

Rewrite:

```text
Server-side replay rendering is a compliance-sensitive beta capability.
Before public production launch, the exact render-worker architecture, client/version management, replay-control usage, storage flow, and user consent flow must be disclosed in the Riot Developer Portal product description or reviewed through the appropriate Riot channel.
If approval, client feasibility, or patch compatibility is uncertain, the product must fall back to timeline-only review or user-provided video without pretending the replay was visually reviewed.
```

### Risk 2: “Static Pre-Game Overlays Are Acceptable” Is Not Your Product

The plan mentions static pre-game overlays in approved direction. That is true in Riot’s examples, but it is not core to this product. Remove it from product positioning to avoid accidental overlay drift.

Rewrite:

```text
This product is not an overlay product. It is a post-game training and reviewed-match coaching product.
Any future overlay or native UI is limited to capture status and must go through separate compliance review.
```

### Risk 3: Live Client Data Could Accidentally Become Live Stats

The plan says not to show live contextual stats, which is correct. Add backend invariants:

```text
Live Client Data records are capture-only and quarantined while a match is active.
They cannot be queried by report generation, chat retrieval, evidence drawers, model calls, notification systems, or user-facing analytics until a finalized post-game source_session exists.
```

### Risk 4: Custom Match History And Manual Lookup

Riot’s League docs prohibit public display of a player’s custom-match history unless the player specifically opts in, otherwise custom match data may only be made available to the player using RSO.

Add:

```text
Manual lookup preview must exclude public custom-match history unless a Riot-approved opt-in model exists.
For production, custom-match history tied to a player profile requires RSO or Riot-approved ownership/opt-in verification.
```

### Risk 5: Alternative Ranking Language

The plan already blocks MMR/ELO replacement language. Strengthen this with schema and evaluator checks:

```text
Forbidden phrases and concepts include true MMR, hidden ELO estimate, real rank, teammate rank score, deserved rank, and any proprietary ladder-equivalent rating.
Progress can be expressed only as habit trends, evidence-backed pattern frequency, and reviewed-match improvement.
```

Riot’s general and League policies both prohibit alternatives for official skill ranking systems such as MMR or ELO calculators.

---

## 8. Quality Gates To Add

Current quality gates are good but should move from report-level prose checks to claim-level structural checks.

Add these blocking checks:

```text
claim_has_primary_evidence:
  every major match-specific claim has at least one primary claim_evidence_ref

support_label_matches_evidence:
  vod_confirmed requires VOD evidence
  timeline_supported requires timeline/match/derived evidence
  local_log_supported requires local-log evidence
  knowledge_based cannot describe match-specific observed behavior

claim_scope_is_user_authorized:
  all evidence belongs to current tenant/user and resolved match scope

source_not_deleted:
  no claim, finding, report, chat answer, or chunk cites deleted/retrieval-disabled evidence

manual_preview_not_durable:
  manual preview subjects cannot create memory, private history chat, paid account history, or shareable profile claims

active_source_lockout:
  source_session must be post_game_eligible or published

hidden_information_guard:
  claims about comms, intent, unseen jungle pathing, fog positions, unobserved cooldowns, or hidden players fail unless explicitly cited by visible evidence

report_json_consistency:
  report_payload_json finding IDs and claim IDs must resolve to published, non-deleted rows at render time

chat_answer_claims_cited:
  every match-specific chat answer must have structured answer claims with evidence refs before storage
```

---

## 9. Chat Retrieval Enforcement

The plan’s retrieval strategy is strong. Add two missing pieces.

### 9.1 Store Answer Claims, Not Just Messages

```text
coach_chat_answer_claims
  id
  message_id
  tenant_id
  user_id
  match_id nullable
  claim_text
  claim_type
  support_label
  confidence
  limits
  created_at

coach_chat_answer_citations
  id
  answer_claim_id
  evidence_item_id
  coaching_claim_id nullable
  role
  created_at
```

Do not store an assistant message as final until the citation verifier validates these rows.

### 9.2 Retrieval Query Must Join Source State

A safe retrieval query should conceptually look like:

```sql
SELECT c.*
FROM coach_knowledge_chunks c
JOIN source_objects s
  ON s.id = c.source_object_id
WHERE c.tenant_id = :tenant_id
  AND c.user_id = :user_id
  AND c.match_id = ANY(:allowed_match_ids)
  AND c.retrieval_allowed = true
  AND c.source_deleted_at IS NULL
  AND s.lifecycle_status IN ('published', 'active')
  AND s.retrieval_disabled_at IS NULL
  AND c.quality_status IN ('pass', 'limited_data')
  AND c.source_type = ANY(:allowed_source_types_for_tier)
ORDER BY c.embedding <=> :query_embedding
LIMIT :k;
```

The key rule is: **scope first, semantic ranking second**.

---

## 10. Git-Diff Style Edits To `PLAN.md`

### Section 7.1 — Evidence Spine

```diff
@@ 7.1 Evidence Spine @@
 raw source snapshots
   -> normalized match/player facts
   -> derived metrics
   -> evidence_items
-  -> coaching_findings
+  -> coaching_claims
+  -> coaching_findings
   -> reports / mistake memory / chat chunks

+The enforceable citation grain is the coaching claim. A coaching finding is the
+durable coaching unit shown to the user, but it may contain multiple claims.
+Each match-specific major claim must have its own support label, confidence,
+known/inferred/unknown fields, and evidence references.
+
+The backend must maintain a source lifecycle and lineage graph. Every raw source,
+derived metric, evidence item, claim, finding, report, VOD asset, clip, chat
+chunk, embedding, memory occurrence, and model attempt should either register as
+a source object or be reachable through source lineage. Deletion and retrieval
+disablement must traverse this graph.
```

### Section 8.1 — Core Entities And MVP Cut

```diff
@@ 8.1 Core Entities And MVP Cut @@
 Layer 1/2 core tables:

 - `users`
+- `tenants` or an explicit single-user tenant model
 - `consent_records`, `privacy_deletion_requests`, `export_requests`, `share_links`
-- `riot_accounts`
+- `source_objects`
+- `source_lineage_edges`
+- `storage_objects`
+- `riot_account_profiles`
+- `user_riot_account_links`
+- `manual_lookup_sessions`
 - `matches`
 - `riot_raw_snapshots`
 - `match_participants`
+- `user_match_subjects`
+- `derived_metrics`
 - `analysis_jobs`
 - `review_windows`
 - `reviewed_moments`
 - `player_match_reports`
 - `coaching_findings`
+- `coaching_claims`
 - `evidence_items`
+- `claim_evidence_refs`
 - `finding_evidence_refs`
 - `report_quality_checks`
+- `model_attempt_artifacts`

+Manual Riot ID lookup must not create a durable ownership relationship. It may
+create an expiring preview session or a `user_riot_account_link` with
+`verification_level=manual_preview`, `durable_features_allowed=false`, and
+short retention. Production saved account features require `rso_verified` or an
+approved equivalent verification level.
```

### Section 8.2 — Finding Schema

```diff
@@ 8.2 Report Finding Schema @@
-Every coaching finding should follow a strict structure.
+Every coaching finding should follow a strict structure, but evidence labels
+are enforced at the claim level.

-Every coaching finding should also be stored as a durable `coaching_findings` row.
+Every coaching finding should be stored as a durable `coaching_findings` row.
+Every major assertion inside that finding should be stored as a
+`coaching_claims` row. Report JSON should reference `finding_id` and
+`claim_id` values rather than being the only place where assertions exist.
```

```diff
@@ Source labels @@
-Source labels:
+Canonical claim support labels:

-- `confirmed_from_vod`
-- `supported_by_timeline`
-- `supported_by_local_log`
-- `inferred_from_stats`
+- `vod_confirmed`
+- `timeline_supported`
+- `local_log_supported`
+- `stat_inferred`
 - `knowledge_based`
+- `limited_data`

+Deprecated aliases such as `confirmed_from_vod`, `supported_by_timeline`,
+`supported_by_local_log`, and `inferred_from_stats` may be accepted only by a
+backward-compatible parser and must be normalized before persistence.
+
+Prefer the schema field name `support_label` or `claim_support_label`.
+Keep `source_type` for concrete origins such as `riot_timeline_event`,
+`derived_metric`, `vod_segment`, or `local_log_window`.
```

### Section 8.4 — Mistake Memory Model

```diff
@@ 8.4 Mistake Memory Model @@
-1. A report or VOD review creates a finding.
-2. The finding is mapped to a normalized `pattern_key`.
+1. A report or VOD review creates one or more evidence-backed coaching claims
+   inside a durable finding.
+2. Memory promotion evaluates claim-level support labels, evidence refs,
+   source status, subject verification, and finding quality.
+3. The finding or claim is mapped to a normalized `pattern_key`.

+Manual-preview subjects are not memory-eligible. A mistake pattern occurrence
+requires a verified account subject unless an explicitly approved non-RSO
+ownership-verification model exists.
+
+When a source is deleted, occurrences sourced from affected claims are disabled
+immediately and pattern scores are recalculated. Patterns may remain active only
+if independently supported by non-deleted occurrences.
```

### Section 8.6 — Coach Chat Knowledge Model

```diff
@@ 8.6 Coach Chat Knowledge Model @@
-Retrieval must resolve scope before semantic search.
+Retrieval must resolve tenant, user, source status, deletion status, and scope
+before semantic search.

 Hard retrieval filters:

 ```text
+tenant_id = current_tenant.id
 user_id = current_user.id
 match_id in resolved_allowed_match_ids
-source_status in ('published', 'completed', 'completed_partial')
+source lifecycle status in ('published', 'active')
+retrieval_allowed = true
+source_deleted_at is null
 quality_status in ('pass', 'limited_data')
 source_type allowed by subscription tier
 source_type in allowed_source_types_for_thread
 ```

+Chat answers must be stored as structured answer claims plus citations before
+the assistant message is finalized. A match-specific chat answer without
+citations fails validation and is not stored.
```

### Section 9.8 — Report Quality Gates

```diff
@@ 9.8 Report Quality Gates @@
 Required checks for `pass`:

+- Every major match-specific claim is represented as a `coaching_claims` row.
+- Every major match-specific claim has at least one primary claim-level evidence ref.
+- The claim support label matches the concrete evidence source.
+- No report JSON claim is rendered unless its referenced finding, claim, and
+  evidence rows are still published and retrieval-allowed.
+- Manual-preview subjects cannot create durable memory, private history chat,
+  paid account history, VOD-to-account ownership, or shareable profile claims.
+- Deletion-disabled evidence cannot be cited by reports, chat, memory, or chunks.
```

### Section 12.8 — Privacy, Consent, And Legal Surfaces

```diff
@@ 12.8 Privacy, Consent, And Legal Surfaces @@
 - Privacy/Data settings with export data, delete account, unlink Riot account, delete VODs, delete reports, delete chat, delete local logs, delete clips, revoke share links, reset mistake memory, and view consent history.

+Deletion UI must explain source-specific consequences:
+deleting a VOD removes playable video, generated clips, VOD-sourced evidence,
+VOD-sourced chat retrieval, VOD-sourced memory occurrences, and public share
+links. Reports may remain only after affected claims are removed, retracted, or
+downgraded to the remaining non-deleted evidence.
+
+The first deletion transaction must disable retrieval and sharing. Hard deletion
+from object storage, vector indexes, model artifacts, and report revisions may
+complete asynchronously but must be tracked to completion.
```

### Section 14.1 — API Service

```diff
@@ 14.1 API Service @@
 Responsibilities:

+- Source lifecycle registry and lineage traversal.
+- Synchronous retrieval-disablement for deletion requests.
+- Tenant isolation enforcement and RLS-safe query patterns.
+- Manual-preview versus verified-account authorization gates.
 - Account unlinking and source-deletion propagation.
```

### Section 14.4.1 — Replay Render Worker

```diff
@@ 14.4.1 Replay Render Worker @@
 Replay rendering is backend infrastructure, not a browser task and not a required desktop app.

+Replay rendering is also a compliance-sensitive production dependency. Before
+public launch, the render-worker architecture, replay-control usage, client
+environment, and storage/consent flow must be represented accurately in the Riot
+Developer Portal product description or otherwise reviewed through the
+appropriate Riot channel. If approval, patch compatibility, or render capacity
+is uncertain, the product must fall back to timeline-only review or
+user-provided video without pretending visual review occurred.
```

### ADR-007 — Evidence Labels

```diff
@@ ADR-007: Evidence Labels Are Required For Major Findings @@
-Evidence labels are assigned per major claim, not just per report.
+Evidence labels are assigned per major claim, not just per report or finding.
+The canonical persisted labels are `vod_confirmed`, `timeline_supported`,
+`local_log_supported`, `stat_inferred`, `knowledge_based`, and `limited_data`.
+Deprecated phrase labels are normalized before persistence.
+
+If a finding contains multiple major claims with different support levels, the
+claims must be persisted separately under the finding or the finding must be
+split into atomic findings.
```

### ADR-010 — Privacy And Consent

```diff
@@ ADR-010: Privacy And Consent Are Product Primitives @@
-Deleting a source must delete or retrieval-disable derived findings, knowledge chunks, embeddings, clips, share links, and mistake-memory occurrences.
+Deleting a source must synchronously retrieval-disable descendant findings,
+claims, evidence refs, knowledge chunks, embeddings, clips, signed URLs, share
+links, and mistake-memory occurrences. Hard deletion and report revision may be
+asynchronous, but retrieval disablement is not best effort.
+
+Content-bearing model attempt artifacts are derived artifacts and must be
+deleted or redacted when their source is deleted. Minimal non-content operational
+audit may remain.
```

### ADR-012 — Raw Inputs, Derived Metrics, Evidence, And Publications

```diff
@@ ADR-012 @@
-Derived metrics are reproducible artifacts with schema versions and input digests.
+Derived metrics are first-class reproducible artifacts with schema versions,
+input digests, source lineage, deletion status, and retrieval eligibility.
```

### Section 16 — MVP Build Layers

```diff
@@ Layer 0 @@
 - Database schema/migrations.
+- Tenant/user isolation primitives.
+- Source lifecycle and lineage tables.
+- Object storage metadata table.
+- Canonical claim support label enum.
+- Minimal model attempt artifact table.
```

```diff
@@ Layer 1 @@
 - Manual Riot ID lookup preview clearly labeled as unverified.
+- Manual lookup sessions with short retention and no durable ownership claims.
+- Riot account profile table separated from user account link verification.
+- User match subject table with ownership/memory/chat/share eligibility flags.
+- Narrow derived metrics table for citation-worthy metrics.
```

```diff
@@ Layer 2 @@
 - Major claims stored as `coaching_findings` rows.
+- Major claims stored as `coaching_claims` rows under durable
+  `coaching_findings`.
 - Evidence citations stored through `evidence_items` and `finding_evidence_refs`.
+- Claim-level citations stored through `claim_evidence_refs`.
```

```diff
@@ Layer 3 @@
 - VOD upload consent, retention controls, private-by-default assets, deletion propagation, and redacted sharing flow.
+- VOD/replay deletion must synchronously revoke signed URLs, share links,
+  VOD-derived evidence, VOD-derived chunks, and VOD-derived memory eligibility
+  before asynchronous hard deletion.
```

```diff
@@ Layer 4 @@
 - Verified account-linking gate for production saved profiles, or an approved alternative ownership-verification model.
+- Manual-preview findings are not eligible for pattern occurrence writes,
+  active habits, private reviewed-history chat, account-linked paid history, or
+  shareable progress profiles.
```

---

## 11. Questions To Resolve Before Scaffold

1. **Will raw Riot snapshots be globally shared or user-scoped?** If shared, you need per-user source objects and deletion refcounts so one user’s deletion does not break another user’s valid report.

2. **Does deleting a VOD rewrite reports or dynamically filter reports?** Pick one. My recommendation: dynamic filtering immediately, then create a new report revision asynchronously.

3. **Are assistant chat messages source-derived artifacts?** If yes, source deletion should redact assistant answer spans that relied on the deleted source. If no, explain this in privacy copy.

4. **What exact non-RSO ownership model would be acceptable?** “Approved alternative ownership verification” needs a concrete future definition, not a placeholder, because it gates memory, chat, paid history, and exports.

5. **Can users analyze someone else’s uploaded replay or VOD as a standalone coaching artifact?** If yes, the product needs separate “uploaded content review” terms that do not claim Riot account ownership.

6. **What source-deletion SLA do you want?** Retrieval disabling should be immediate. Hard deletion from object storage/vector/model artifacts needs a measurable completion target and retry/escalation path.

7. **What is the retention policy for model attempt artifacts?** Decide separately for raw prompts, frame packets, structured outputs, evaluator outputs, and non-content audit metadata.

8. **What counts as “published reviewed evidence”?** Chat should not retrieve draft findings, failed findings, raw model outputs, raw Riot JSON, unreviewed VOD observations, or active/unfinalized local logs.

9. **What is the compliance approval path for server-side replay rendering?** This is the highest non-obvious Riot risk in the plan.

10. **Will support/admin tooling ever inspect user reports, VODs, or chat?** If yes, add admin access audit, reason codes, least-privilege roles, and user-visible policy disclosures.

11. **How are third-party player identifiers redacted in shared reports?** Define defaults for Riot IDs, champion names, chat text, voice, club/team identifiers, and VOD overlays.

12. **What exact data is exported?** Export should include reports, findings, claims, evidence summaries, consent records, memory patterns, and chat, but probably not raw third-party-heavy Riot JSON unless carefully scoped/redacted.

13. **What happens when Riot policy changes?** Add a compliance review checklist tied to Developer Portal product changes, because Riot’s current general policy explicitly expects developers to adhere to policy changes over time.

---

## Final Recommendation

Keep the plan’s core thesis. Do not collapse it into generic retrieval or report JSON. But before implementation, tighten the architecture around five enforceable primitives:

```text
verified subject
source lifecycle
claim-level evidence
synchronous retrieval disabling
scope-first retrieval
```

With those in place, the product promise becomes technically enforceable:

```text
No uncited major claims.
No live-match coaching.
No cross-user retrieval.
No deleted-source drift.
No hidden-information claims.
No fake account ownership from manual lookup.
```

That is the trust architecture this product needs.
