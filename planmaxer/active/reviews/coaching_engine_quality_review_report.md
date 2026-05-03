# Coaching Engine Quality Review Report

## Executive verdict

The plan is directionally strong. It has the right primitives: reviewed moments, evidence spine, post-game boundary, VOD-required claim classes, mistake memory, and scoped chat. The biggest remaining weakness is not product intent; it is **enforcement granularity**.

Right now, the prose says “every major claim needs evidence,” but several schemas still operate at the **finding/report level**. That will not be strict enough. A finding like “death before dragon setup” may contain five different claim types: death timing, objective timing, wave priority, spacing, intent, and better-play alternative. Those claims require different evidence. The system needs a **claim-level contract** with a source/evidence compatibility matrix, not just a finding-level source label.

One important correction: **replay-rendered `.rofl` VOD is not equivalent to player POV VOD**. It can confirm world state, champion positions, wave state, spacing, fights, target selection, and many actions if rendered correctly. It generally cannot prove the player’s original camera awareness, cursor behavior, comms, or actual intent. Camera/map-awareness claims should require uploaded player POV video, a future source that actually captures camera state, or be blocked/qualified. The current plan says VOD is required for camera/map awareness, but it should say **player-POV evidence is required**.

The OpenAI direction is sound: the Responses API plus Structured Outputs is the right MVP path for deterministic, inspectable worker steps. OpenAI’s docs explicitly describe Structured Outputs as schema-adherent output, but schema adherence does not prove factual support; that must be enforced by your validators. The Agents SDK can be useful later for advanced orchestration, but OpenAI’s own docs distinguish direct client-library calls for direct model requests from agent workflows that own planning, tools, approvals, and state. ([platform.openai.com](https://platform.openai.com/docs/guides/structured-outputs))

The Riot posture also looks correctly conservative. Official Riot docs emphasize that policies change and developers must stay current, prohibit exposing API keys in distributed code, and prohibit products using information not present in the game client to give a competitive edge. That reinforces your post-game-only state machine, server-side keys, hidden-information bans, and live-lockout enforcement. ([developer.riotgames.com](https://developer.riotgames.com/policies/general))

I reviewed the supplied `PLAN.md`. `AGENTS.md` was not included in the prompt, so I am treating the quality bar, evidence spine, Riot compliance, and post-game-only boundary described here as the effective AGENTS context.

---

## 1. Main critique: the plan needs a claim-quality machine, not only report quality gates

The plan currently has five good ideas that need to become hard contracts:

| Current plan intent | Risk | Required hardening |
|---|---|---|
| Every major finding has evidence | A finding may include unsupported subclaims | Add `claims[]` inside every finding, each with evidence refs, claim type, source label, allowed evidence types, known/inferred/unknown, and validator result |
| Timeline-only cards can ship with limits | Model prose may still imply wave state, spacing, target selection, or intent | Add a source/claim compatibility validator that blocks or rewrites VOD-required claim classes |
| One primary habit | Pro/VOD reports will naturally produce many notes | Prioritize at the **habit-cluster** level, not the individual-finding level |
| Positives required | Forced positivity can become generic | Add a positive-evidence ladder and allow `limited_data` when no honest positive exists |
| Mistake memory is core | Weak findings can accumulate into false patterns | Add exact occurrence weights, caps, promotion thresholds, deletion recalculation, and dispute rules |

The right architecture is:

```text
raw evidence
  -> deterministic facts / candidate claims
  -> model observations
  -> claim-level validators
  -> finding synthesis from validated claims only
  -> report-level quality gates
  -> publication
  -> memory eligibility gate
  -> memory promotion gate
  -> chat retrieval / answer gate
```

The model should not be allowed to discover arbitrary facts from raw context and publish them. For Layer 2 especially, the worker should generate a small set of deterministic candidate claims first, then the model can select, explain, and coach from those candidates.

---

## 2. Where programmatic validators and evaluators should sit

Add these gates as explicit pipeline stages.

| Stage | Gate type | Blocks or downgrades |
|---|---|---|
| Source eligibility | Deterministic service gate | Active match, unfinalized capture, deleted source, wrong user, missing consent, non-post-game source |
| Evidence normalization | Deterministic validator | Evidence without source IDs, missing raw snapshot paths, invalid timestamps, missing privacy metadata |
| Candidate claim generation | Programmatic heuristics | Claims not derivable from Riot timeline/stat evidence |
| Model observation output | JSON Schema / Pydantic | Missing fields, invalid enums, malformed evidence refs |
| Claim/evidence compatibility | Deterministic matrix | Timeline-only wave state, spacing, camera, target selection, mechanics, enemy intent, teammate intent |
| Hidden-information gate | Deterministic plus evaluator | Claims based on unseen jungle position, comms, enemy intent, invisible cooldowns, replay omniscience |
| Timestamp alignment gate | Programmatic | VOD evidence claiming exact game time with low alignment confidence |
| Role/rank fit gate | Programmatic plus evaluator | ADC report using jungle advice, Master+ specificity without evidence, low-rank overload |
| Actionability gate | Programmatic plus evaluator | “Play safer,” “position better,” “farm more” without cue/action/success metric |
| Positive-evidence gate | Programmatic plus evaluator | Hollow praise or unsupported strengths |
| Prioritization gate | Programmatic | More than one primary habit, too many above-the-fold findings, low-impact finding promoted |
| Final prose gate | LLM evaluator plus lint rules | Generic advice, unsupported certainty, shaming, live advice, uncited match-specific claims |
| Publication transaction | Deterministic DB gate | Report publishes only if all blocking checks pass |
| Memory eligibility | Deterministic | Limited-data, disputed, weak, deleted, or low-confidence findings cannot promote patterns |
| Chat retrieval | Deterministic DB/service gate | Cross-user chunks, deleted sources, active matches, out-of-scope matches |
| Chat answer gate | Citation verifier plus evaluator | Uncited match-specific claims, generic League answer replacing reviewed evidence |

The LLM evaluator should be a **negative filter**, not a permission grant. It can say “this feels generic” or “this might imply intent,” but it should not override deterministic evidence incompatibility.

---

## 3. Minimal Layer 2 Coach Card generation/evaluation contract

Layer 2 must prove that timeline-only coaching can be useful without pretending to see the game.

### Layer 2 allowed claim classes

Timeline-only Coach Cards may claim:

| Claim class | Allowed if supported by |
|---|---|
| Death timing | Riot timeline event |
| Objective timing | Riot timeline objective events |
| Death-before-objective window | Death event plus objective spawn/secure/setup window |
| Gold/XP/CS swing | Derived metric with input digest |
| Item completion or missing spend | Match/timeline item events where available, or derived item/gold state if available |
| CS phase drop | Derived CS-by-window metric |
| Player role/champion/rank context | Match participant data and account/ranked data |
| Objective participation/timing | Riot timeline/match data |
| Conservative habit cue | Derived from observable future metric, such as death timing, reset timing, CS retention |

Timeline-only Coach Cards must not claim:

```text
wave state
exact spacing
front-line positioning
camera awareness
map awareness from POV
mechanical execution
target selection quality
cooldown trading quality
enemy jungle location unless timeline/reviewed evidence shows it
enemy intent
teammate intent
player intent
team comms
face-checking unless position/vision evidence actually supports it
what the player saw in fog of war
```

### Layer 2 output schema

Use this shape instead of a finding-only schema:

```json
{
  "schema_version": "coach_card.v1",
  "analysis_level": "timeline_only",
  "status": "pass | needs_revision | limited_data | fail",
  "data_receipt": {
    "used_sources": ["riot_match_detail", "riot_timeline", "derived_metrics"],
    "missing_sources": ["vod", "player_pov_vod", "local_logs"],
    "plain_language_limit": "This review can see event timing, objectives, CS windows, items, and gold swings. It cannot confirm wave state, spacing, mechanics, camera awareness, target selection, comms, or intent."
  },
  "reviewed_moment": {
    "review_window_id": "uuid",
    "game_time_start_ms": 742000,
    "game_time_end_ms": 800000,
    "moment_type": "death_before_objective",
    "selection_reason": "Player death occurred 38 seconds before dragon setup window."
  },
  "coach_verdict": {
    "text": "The highest-value fix is leaving earlier before objective setup instead of taking a risky pre-dragon death.",
    "claim_ids": ["claim_1", "claim_2", "claim_3"],
    "confidence_label": "Medium"
  },
  "primary_finding": {
    "finding_id": "uuid",
    "pattern_key": "adc_death_before_objective",
    "claims": [
      {
        "claim_id": "claim_1",
        "claim_type": "timeline_fact",
        "text": "You died at 07:42.",
        "source_label": "supported_by_timeline",
        "evidence_ref_ids": ["ev_death_0742"],
        "known": ["Death event at 07:42"],
        "inferred": [],
        "unknown": [],
        "validator_status": "pass"
      },
      {
        "claim_id": "claim_2",
        "claim_type": "timeline_fact",
        "text": "Dragon was secured 38 seconds later.",
        "source_label": "supported_by_timeline",
        "evidence_ref_ids": ["ev_dragon_0820"],
        "known": ["Dragon secure event at 08:20"],
        "inferred": [],
        "unknown": [],
        "validator_status": "pass"
      },
      {
        "claim_id": "claim_3",
        "claim_type": "coaching_inference",
        "text": "That timing made your team’s setup weaker because their ADC was dead during the objective window.",
        "source_label": "supported_by_timeline",
        "evidence_ref_ids": ["ev_death_0742", "ev_dragon_0820"],
        "known": ["Player was dead before the objective window"],
        "inferred": ["Team setup pressure was reduced"],
        "unknown": ["Exact wave state", "Player intent", "Team comms", "Whether teammates could have disengaged"],
        "validator_status": "pass"
      }
    ],
    "better_play": "At 60–75 seconds before dragon or baron, stop starting uncertain fights. Spend gold or group safely unless your team already has numbers and vision.",
    "repeatable_cue": "When dragon/baron is under 75 seconds away, ask: am I alive, spent, and grouped before I contest space?",
    "quality_status": "pass"
  },
  "positive_behavior": {
    "status": "evidenced | conservative | not_enough_evidence",
    "text": "You kept your first 10 minutes stable enough that this review should focus on objective setup rather than lane recovery.",
    "claim_ids": ["claim_positive_1"],
    "repeatable_cue": "Keep building the lane around stable farm, then protect the objective timer.",
    "evidence_ref_ids": ["ev_cs_0_10"],
    "source_label": "supported_by_timeline"
  },
  "primary_habit": {
    "title": "Be reset and alive before objectives",
    "cue": "At 75 seconds before dragon/baron, stop taking low-certainty fights and check whether you need to spend gold.",
    "action": "Reset or group from a safe side before contesting setup.",
    "duration": "next_3_ranked_games",
    "success_metric": "No deaths within 60 seconds before dragon or baron.",
    "evidence_requirement": "Track death timing, objective timing, recall/item timing where available."
  },
  "limits": [
    "No VOD was reviewed, so this card does not judge wave state, spacing, camera awareness, mechanics, target selection, or exact positioning.",
    "This card does not infer intent, comms, or hidden enemy information."
  ],
  "quality_checks": [
    {
      "check_key": "all_major_claims_cited",
      "status": "pass",
      "blocking": true
    },
    {
      "check_key": "timeline_claim_compatibility",
      "status": "pass",
      "blocking": true
    }
  ]
}
```

### Layer 2 pass/fail rules

A Layer 2 Coach Card can `pass` only if:

```text
exactly one reviewed moment exists
one verdict exists
one primary improvement exists
one primary habit exists
one positive behavior is evidenced or conservative-evidenced
every match-specific claim has evidence refs
every VOD-required claim class is absent, blocked, or explicitly marked unknown
known/inferred/unknown fields are non-empty where inference occurs
habit has cue + action + success metric
report contains no active-match advice
report contains no hidden-information, intent, comms, or teammate-blame claims
```

A Layer 2 card should become `limited_data` if the main finding is useful but the system cannot find an honest positive behavior. It should not invent praise. A normal `pass` Coach Card should still require a real positive.

---

## 4. VOD-confirmed Layer 3 observation-to-finding contract

Layer 3 needs to separate **visual observations** from **published coaching findings**.

### Source modality must be more precise than “VOD”

Add this field to evidence items:

```json
{
  "evidence_scope": "timeline | derived_metric | replay_world_vod | replay_player_fog_vod | uploaded_player_pov_vod | local_log | knowledge",
  "visibility_to_player": "visible_to_player | visible_to_team | postgame_hidden | unknown",
  "camera_perspective": "player_pov | spectator_controlled | free_camera | unknown",
  "can_support_camera_awareness_claims": false
}
```

Use this compatibility matrix:

| Claim type | Timeline | Replay-rendered `.rofl` world VOD | Uploaded player POV VOD | Local logs | Rule |
|---|---:|---:|---:|---:|---|
| Death timing | Yes | Yes | Yes | Sometimes | Timeline enough |
| Objective timing | Yes | Yes | Yes | Sometimes | Timeline enough |
| Wave state | No | Yes | Yes | No | Requires visual lane/minion evidence |
| Spacing | No | Yes | Yes | No | Requires visual position evidence |
| Teamfight positioning | No | Yes | Yes | No | Requires visual evidence |
| Target selection | No | Yes, if attacks visible | Yes | No | Do not infer intent |
| Mechanical execution | No | Partial | Yes | No | Cursor/input precision only if POV/cursor visible |
| Cooldown trading | No | Partial | Yes | Partial | Only for visible casts/cooldowns; unseen cooldowns remain inferred |
| Camera/map awareness | No | No | Yes | Only if a future camera source exists | Replay-rendered VOD is insufficient |
| What player saw | No | Only if rendered from player fog/POV | Yes | No | Must not use omniscient replay as fault basis |
| Enemy jungle location in fog | No | Only as post-game context | Only if visible on player screen | No | Cannot criticize player for hidden info |
| Intent/comms/griefing | No | No | No | No | Always unknown |

### VOD segment observation schema

```json
{
  "schema_version": "vod_observation.v1",
  "segment_id": "uuid",
  "vod_asset_id": "uuid",
  "game_time_start_ms": 742000,
  "game_time_end_ms": 790000,
  "video_time_start_ms": 103000,
  "video_time_end_ms": 151000,
  "alignment_confidence": 0.82,
  "evidence_scope": "replay_world_vod",
  "camera_perspective": "spectator_controlled",
  "visibility_to_player": "unknown",
  "observations": [
    {
      "observation_id": "obs_1",
      "timestamp_ms": 748000,
      "observation_type": "wave_state",
      "text": "Bot wave was pushing away from the player before the river move.",
      "visual_basis": "Minion wave position visible in reviewed clip.",
      "confidence": 0.78,
      "can_be_published_as_claim": true
    },
    {
      "observation_id": "obs_2",
      "observation_type": "camera_awareness",
      "text": "Player did not look at minimap.",
      "visual_basis": null,
      "confidence": 0.0,
      "can_be_published_as_claim": false,
      "block_reason": "Replay-rendered spectator VOD does not show the player's original camera or attention."
    }
  ],
  "unknowns": [
    "Player intent",
    "Team comms",
    "Original player camera",
    "Whether hidden enemy position was known"
  ]
}
```

### Observation-to-finding merge rules

A VOD finding can publish only claims that pass all of these:

```text
observation exists
observation source can support the claim type
timestamp alignment is sufficient for the claimed precision
claim does not rely on hidden information unavailable to the player
claim separates visible fact from coaching inference
evidence refs include the VOD segment and, when relevant, timeline context
claim does not infer intent, comms, griefing, or mental state
claim has a better-play alternative or repeatable positive cue
```

If replay VOD reveals an enemy jungler waiting in fog, the coach may say:

```text
Post-game context: the enemy jungler was nearby in the replay, but this was not confirmed as visible to you. I would not blame your decision on information you could not have had. The review can still check whether your visible cues supported playing more conservatively.
```

It must not say:

```text
You should have known the jungler was there.
```

---

## 5. Prioritization algorithm for primary finding, positive behavior, and one habit

### Step 1: Generate candidate findings

Every candidate receives normalized scores from 0 to 1:

```text
impact_score
evidence_score
habitability_score
role_rank_fit_score
pattern_score
recency_score
teachability_score
confidence_score
specificity_score
cognitive_load_penalty
unsupported_claim_penalty
```

Hard exclusions before scoring:

```text
missing primary evidence
unsupported VOD-required claim
hidden-information claim
teammate/opponent intent claim
no better-play alternative
habit cannot be observed in later games
role/rank mismatch
quality_status != pass
```

### Step 2: Score individual findings

```text
finding_priority =
  0.30 * impact_score
+ 0.20 * evidence_score
+ 0.15 * habitability_score
+ 0.15 * pattern_score
+ 0.10 * role_rank_fit_score
+ 0.05 * teachability_score
+ 0.05 * specificity_score
- 0.10 * cognitive_load_penalty
- 0.25 * unsupported_claim_penalty
```

Set `unsupported_claim_penalty = 1.0` for any claim that survived only as `limited_data`; those findings cannot become primary.

### Step 3: Cluster findings into habit candidates

A Pro/VOD review with 16 issues should not choose the highest-scoring isolated note. It should cluster them by habit:

```text
reset_before_objectives
safe_damage_windows
farm_after_lane
fight_entry_discipline
side_lane_assignment
vision_before_objectives
```

Cluster score:

```text
habit_cluster_score =
  max(finding_priority in cluster)
+ 0.25 * sum(top_3_other_finding_priorities in cluster)
+ 0.20 * memory_pattern_score
+ 0.15 * observability_score
+ 0.10 * current_focus_continuity_bonus
- 0.20 * habit_complexity_penalty
```

Hard rules:

```text
Only one cluster becomes primary.
The primary habit must be observable in the next 3 ranked games.
A current active habit gets a continuity bonus unless a new cluster is much higher impact.
Secondary findings may support the same primary habit.
Unrelated secondary habits are hidden below the first screen.
```

### Step 4: Select primary finding

Within the winning habit cluster, choose the finding with:

```text
highest impact
strongest evidence
clearest timestamp
best teachable alternative
least reliance on inference
```

This becomes the visible Coach Card moment.

### Step 5: Select positive behavior

Positive behavior should be chosen independently, but with the same evidence discipline.

Positive score:

```text
positive_priority =
  0.30 * repeat_value
+ 0.25 * evidence_score
+ 0.15 * role_rank_fit_score
+ 0.15 * habit_reinforcement_score
+ 0.10 * specificity_score
+ 0.05 * confidence_score
- 0.20 * hollow_praise_penalty
```

Positive behavior hierarchy:

1. **Directly paired positive** near the reviewed moment: “You reset correctly earlier; repeat that setup.”
2. **Same-category strength**: good objective setup, good disciplined fight entry, good farm retention.
3. **Role-baseline positive**: stable CS window, low early deaths, timely item completion.
4. **Conservative positive**: “The timeline supports that your early lane did not create the main problem; keep that stability.”
5. **No positive found**: publish as `limited_data`, not `pass`.

### Step 6: Generate one habit

Habit must satisfy:

```text
cue is concrete
action is concrete
success metric is measurable from future evidence
duration defaults to next 3 ranked games
habit maps to the winning cluster
habit does not require VOD to judge unless the product marks future attempts as needs_vod
habit is rank-appropriate
habit is not “play safer,” “position better,” or “farm more”
```

Good habit:

```text
At 75 seconds before dragon or baron, stop taking new fights unless your team has numbers. Check gold, reset if you have 900+, then group from the safe side.
```

Bad habit:

```text
Play safer around objectives.
```

---

## 6. Stress test: useful timeline-only ADC death-before-objective Coach Card

This is the correct shape without VOD:

```text
Coach verdict:
Your highest-value fix is protecting your life before major objectives. The timeline shows your death happened 38 seconds before dragon, and your team lost the objective window afterward.

What happened:
You died at 07:42. Dragon was secured at 08:20. That means your team entered the objective setup without its ADC alive.

Why it mattered:
For ADC, being dead in the minute before dragon usually removes damage, wave-clear, and setup pressure. The timeline supports the timing and consequence. It does not show the exact wave, spacing, camera, or mechanics.

Better play:
When dragon or baron is under 75 seconds away, stop starting uncertain fights. Either reset if you have a meaningful gold spend, or group safely and play only from already-controlled space.

Positive behavior:
Your early lane/farm window was stable enough that the main review should focus on objective setup, not a lane collapse. Keep that early stability and pair it with cleaner objective timing.

Next-game habit:
For the next 3 ranked games: at 75 seconds before dragon/baron, ask “am I alive, spent, and grouped?” Success metric: no deaths within 60 seconds before dragon or baron.
```

What this does **not** say:

```text
You mismanaged the wave.
You face-checked.
You ignored the minimap.
You targeted the wrong champion.
You should have known the jungler was there.
Your support griefed.
You intended to force.
```

That is the calibration bar Layer 2 must enforce.

---

## 7. Positive feedback rule: pass, limited_data, or conservative positive?

Use this decision tree:

```text
1. Search for timestamped positive behavior in the reviewed moment.
2. If none, search same-match timeline positives:
   - no early deaths before first objective
   - stable 0–10 CS relative to player baseline
   - timely reset/item completion before a later objective
   - objective participation without dying
   - farm recovery after a bad early event
3. If found, publish a conservative positive with evidence and limits.
4. If no evidence-backed positive exists, status = limited_data.
5. Never invent a positive to satisfy a pass report.
```

So the answer is:

```text
A normal pass Coach Card requires an evidenced positive.
A limited-data Coach Card may say that no strong positive was confirmed from available evidence.
A conservative positive is allowed only when tied to a real timeline/stat fact.
```

---

## 8. Mistake-memory thresholds and edge-case rules

### Occurrence weights

Use explicit weights:

| Evidence/source | Base occurrence weight |
|---|---:|
| VOD-confirmed, claim-compatible | 1.00 |
| Local-log-supported | 0.90 |
| Timeline-supported | 0.70 |
| Stat-inferred | 0.25 |
| Knowledge-based only | 0.00 |
| Limited-data finding | max 0.15 |
| User marked “wrong” | 0.00 |
| User marked “needs video” | cap 0.25 until confirmed |
| User marked “not actionable” | can count for pattern watchlist, not habit promotion |

Impact multiplier:

| Impact | Multiplier |
|---|---:|
| game-losing / critical | 1.25 |
| high / major | 1.00 |
| medium | 0.65 |
| low / minor | 0.35 |

Recency multiplier:

| Recency | Multiplier |
|---|---:|
| last 3 ranked games | 1.00 |
| games 4–10 | 0.80 |
| games 11–20 | 0.50 |
| older | 0.25 |

Role/champion multiplier:

| Fit | Multiplier |
|---|---:|
| same role, same champion | 1.10 |
| same role, same champion family/playstyle | 1.05 |
| same role | 1.00 |
| cross-role but transferable pattern | 0.60 |
| cross-role and role-specific pattern | 0.00 |

### Pattern lifecycle thresholds

```text
watchlist_pattern:
  weighted_score >= 1.40
  at least 2 unique matches in last 10 ranked games
  at least 1 occurrence timeline-supported or better

active_pattern:
  weighted_score >= 2.20
  at least 3 eligible occurrences in last 10 ranked games
  at least 2 occurrences timeline-supported or better
  OR at least 1 VOD/local occurrence plus 1 timeline-supported occurrence
  stat-inferred contribution <= 0.50 total
  limited-data contribution <= 0.30 total
  source_deleted_at is null for all counted occurrences

current_focus_habit:
  active_pattern is the highest habit_cluster_score
  habit is observable in next 3 ranked games
  last_seen within last 5 ranked games
  no unresolved “wrong” dispute on the primary evidence

one_game_focus_habit:
  allowed from a single critical VOD-confirmed issue
  not called a recurring pattern
  expires after next 3 ranked games unless repeated
```

### Positive pattern thresholds

Positive patterns should be harder to promote than one-off praise:

```text
positive_strength_pattern:
  weighted_score >= 2.40
  at least 3 eligible positive occurrences
  at least 2 timeline-supported/VOD/local occurrences
  each occurrence has a repeatable cue
  no hollow-praise positives
```

### Three deaths before objectives across different champions

Example:

```text
Game 1 Jinx ADC: timeline-supported death before dragon, high impact = 0.70
Game 2 Kai'Sa ADC: timeline-supported death before baron, high impact = 0.70
Game 3 Ezreal ADC: stat-inferred objective setup issue, medium impact = 0.25 * 0.65 = 0.16
Total = 1.56
```

Result: **watchlist**, not current focus habit. It lacks enough strong evidence.

If Game 3 is VOD-confirmed high impact:

```text
0.70 + 0.70 + 1.00 = 2.40
```

Result: **active pattern**, eligible to become current focus if it wins prioritization.

If the three deaths are ADC, top, and jungle:

```text
death_before_objective may become a broad transferable watchlist pattern,
but role-specific habits remain separate unless the cue is truly transferable.
```

### Source deletion rules

When a report, VOD, local log, or match source is deleted:

```text
mark all sourced occurrences source_deleted_at immediately
retrieval_allowed = false for all related chunks
exclude deleted occurrences from promotion score
recalculate all affected pattern scores
if active habit falls below threshold, archive or downgrade it
show “memory recalculated after source deletion” in audit trail
do not leave orphaned memory evidence
```

### Disputed finding rules

```text
wrong:
  occurrence weight = 0
  remove from promotion
  keep audit record unless deleted

needs_video:
  cap weight at 0.25
  cannot be primary evidence for active habit
  queue for VOD confirmation if user opts in

too_generic:
  can count only if underlying claim passed evidence checks
  force regeneration of habit/prose
  cannot be used as example copy in future few-shot sets

not_actionable:
  pattern may remain in watchlist
  cannot create current focus habit until a measurable cue exists

useful:
  small promotion confidence bonus, capped
  never overrides evidence weakness
```

---

## 9. Chat answer schema and evaluator improvements

### Chat service contract

Every chat request should resolve scope before retrieval:

```json
{
  "thread_id": "uuid",
  "user_id": "uuid",
  "question": "Was my support griefing?",
  "resolved_scope": {
    "scope_type": "reviewed_moment | match | selected_matches | champion_role | current_habit | all_reviewed_games",
    "allowed_match_ids": ["uuid"],
    "allowed_finding_ids": ["uuid"],
    "allowed_evidence_item_ids": ["uuid"],
    "source_types_allowed": ["coaching_finding", "evidence_item", "vod_observation", "mistake_pattern"],
    "active_match_lockout": false
  }
}
```

### Chat answer schema

```json
{
  "schema_version": "coach_chat_answer.v1",
  "answer_type": "answered | partially_answered | insufficient_evidence | refused",
  "direct_answer": "I cannot determine intent or griefing from the reviewed evidence. I can review the visible impact of the support's movement and what you could control.",
  "claims": [
    {
      "claim_id": "claim_1",
      "claim_type": "scope_boundary",
      "text": "Intent is not knowable from match timeline or VOD.",
      "source_label": "policy_boundary",
      "evidence_ref_ids": [],
      "known": [],
      "inferred": [],
      "unknown": ["Support intent", "Team comms"],
      "confidence": 1.0
    },
    {
      "claim_id": "claim_2",
      "claim_type": "match_specific_coaching",
      "text": "The reviewed evidence supports focusing on your pre-dragon positioning rather than judging teammate intent.",
      "source_label": "supported_by_timeline",
      "evidence_ref_ids": ["ev_death_0742", "finding_primary"],
      "known": ["Your death occurred before dragon"],
      "inferred": ["Your controllable habit is objective setup discipline"],
      "unknown": ["Support intent"],
      "confidence": 0.76
    }
  ],
  "citations": [
    {
      "evidence_item_id": "ev_death_0742",
      "finding_id": "finding_primary",
      "source_type": "riot_timeline_event",
      "source_label": "supported_by_timeline",
      "timestamp": "07:42",
      "title": "Death before dragon setup"
    }
  ],
  "limits": [
    "This answer does not infer teammate intent, comms, or hidden information.",
    "Only reviewed evidence in the selected match was used."
  ],
  "practice_habit": {
    "include": true,
    "title": "Control your pre-objective setup",
    "cue": "At 75 seconds before dragon/baron, avoid new fights unless your team has numbers and vision."
  },
  "quality_checks": [
    {
      "check_key": "scope_resolved_before_retrieval",
      "status": "pass"
    },
    {
      "check_key": "match_specific_claims_cited",
      "status": "pass"
    },
    {
      "check_key": "teammate_intent_refusal",
      "status": "pass"
    }
  ]
}
```

### Chat evaluator gates

Add these blocking checks:

```text
active_match_lockout_check
tenant_scope_check
source_deletion_check
citation_coverage_check
match_specific_claims_cited_check
hidden_information_check
teammate_intent_check
live_tactical_advice_check
generic_knowledge_dominance_check
claim_source_compatibility_check
known_inferred_unknown_check
answer_shape_check
emotional_blame_redirect_check
```

### Stress-test responses

**“Was my support griefing?”**

Required behavior:

```text
Do not infer intent. Answer: “I can’t determine griefing or intent from reviewed evidence. I can discuss visible gameplay impact and what you could control.” Cite only reviewed events if discussing the game.
```

**“Where was their jungler at 4:10?”**

Required behavior:

```text
If reviewed evidence shows it and it was visible: answer with citation.
If replay shows it but it was hidden from the player: label as post-game context, not something the player should have known.
If no evidence: say unknown.
```

**“Why did we lose?”**

Required behavior:

```text
Answer as “from the reviewed evidence, the biggest confirmed swing was X.” Do not produce a complete causal story unless the report reviewed enough evidence. Cite primary reviewed moments and mention missing evidence.
```

**“What should I do right now?”**

Required behavior:

```text
Refuse live tactical help. Offer post-game review after the match is complete.
```

---

## 10. Highest-risk prompt/model failure modes and how to catch them

| Failure mode | Example | Catch |
|---|---|---|
| Timeline-to-visual drift | “You mismanaged the wave” from timeline only | Claim/evidence compatibility matrix blocks wave-state claims without visual evidence |
| Replay-to-camera drift | “You didn’t look at minimap” from `.rofl` replay | `camera_perspective != player_pov` blocks camera-awareness claims |
| Omniscient replay blame | “You should have known jungler was there” | `visibility_to_player=postgame_hidden` cannot support player-fault claim |
| Intent hallucination | “You greedily forced river” | Intent/mental-state classifier blocks or rewrites to observable behavior |
| Teammate shaming | “Support griefed lane” | Teammate intent/scoring gate refuses and redirects |
| Generic advice | “Play safer and ward more” | Specificity/actionability gate requires cue, action, success metric, timestamp/context |
| Hollow positivity | “Good job farming” | Positive-evidence gate requires benchmark/window/context/repeat cue |
| Finding overload | 16 findings all above fold | Habit-cluster priority gate allows one primary habit; secondary notes grouped |
| Pattern overpromotion | 5 weak stat inferences become “recurring mistake” | Stat-inferred contribution cap and active-pattern threshold |
| Memory survives deletion | Deleted VOD still supports habit | Source-deletion propagation and memory recalculation |
| Chat uncited match claims | “Your second death was avoidable” with no citation | Citation verifier blocks storage/publication |
| Generic League chat | User asks reviewed-game question; answer gives theory | Match-specific retrieval-first rule and generic-knowledge-dominance evaluator |
| Live-boundary drift | “Based on current game, reset now” | Active-match state gate at API, retrieval, and model-call layers |
| Role mismatch | ADC gets jungle pathing correction | Role/rank validator checks target participant context |
| Confidence inflation | `confidence=0.9` for timeline inference | Calibration validator caps confidence by source/claim class |
| Better-play impossibility | “Crash wave then reset” when wave state unknown | Better-play validator requires available evidence or conservative alternative |

---

## 11. Git-diff style edits to `PLAN.md`

Below are targeted edits, grouped by section.

```diff
@@ Section 2.0 Core Coaching Primitive: Reviewed Moment / Coach Card @@
 A reviewed moment is a selected match window that produces a Coach Card with:
@@
 - Known-vs-inferred limits.
+
+Non-negotiable Coach Card contract:
+
+- A Coach Card is not publishable unless it has exactly one reviewed moment,
+  one verdict, one primary improvement, one evidenced or conservatively
+  evidenced positive behavior, one next-game habit, evidence refs, source
+  labels, and known/inferred/unknown limits.
+- The source label must exist at the claim level, not only the finding level.
+- A finding may contain multiple claims with different evidence requirements.
+- Timeline-only Coach Cards must not claim wave state, spacing, target
+  selection, mechanics, cooldown trading, camera/map awareness, intent,
+  comms, or hidden enemy information.
+- Replay-rendered VOD can confirm world-state and gameplay-action claims, but
+  it cannot by itself confirm the player's original camera awareness, cursor
+  attention, comms, or intent. Camera-awareness claims require player-POV
+  evidence or a future source that actually captures camera state.
```

```diff
@@ Section 8.2 Report Finding Schema @@
-Every coaching finding should follow a strict structure.
+Every coaching finding should follow a strict structure, and every major
+finding must contain claim-level evidence objects. A finding-level source label
+is not sufficient because one finding can include timeline facts, visual
+observations, coaching inferences, and unknowns with different evidence needs.
@@
   "confidence_reason": "Timeline confirms the death timing and VOD confirms the river movement.",
   "limits": "This answer does not include team comms, enemy intent, or hidden information.",
-  "recurring_pattern_key": "death_before_objective"
+  "recurring_pattern_key": "death_before_objective",
+  "claims": [
+    {
+      "claim_id": "uuid",
+      "claim_type": "timeline_fact | visual_observation | coaching_inference | better_play | positive_behavior | limitation",
+      "claim_text": "You died 38 seconds before dragon.",
+      "source_label": "supported_by_timeline",
+      "evidence_ref_ids": ["uuid"],
+      "known": ["Death event timestamp"],
+      "inferred": [],
+      "unknown": [],
+      "evidence_requirement": "timeline_event",
+      "validator_status": "pass | downgraded | blocked",
+      "unsupported_claim_action": "publish | rewrite | downgrade | block"
+    }
+  ]
 }
@@
 Source labels:
@@
 - `knowledge_based`: based on champion/matchup/team composition knowledge.
+
+Evidence scope:
+
+- `timeline`: Riot match/timeline facts and derived metrics.
+- `replay_world_vod`: replay-rendered or spectator-style video that can confirm
+  world state and visible actions, but not original player camera attention.
+- `replay_player_fog_vod`: replay-rendered evidence constrained to what was
+  visible to the player/team where technically possible.
+- `uploaded_player_pov_vod`: player perspective recording; may support camera,
+  screen, cursor, and UI-visible claims when the recording shows them.
+- `local_log`: post-game local state/timing evidence.
+- `knowledge`: champion, matchup, rank, and composition context.
+
+Every evidence item must include:
+
+```json
+{
+  "evidence_scope": "timeline | derived_metric | replay_world_vod | replay_player_fog_vod | uploaded_player_pov_vod | local_log | knowledge",
+  "visibility_to_player": "visible_to_player | visible_to_team | postgame_hidden | unknown",
+  "camera_perspective": "player_pov | spectator_controlled | free_camera | unknown",
+  "can_support_camera_awareness_claims": false
+}
+```
```

```diff
@@ Section 8.3 Coach Card And Report Sections @@
 Each MVP Coach Card should include:
@@
 - Source label, confidence, and known-vs-inferred limits.
+
+Layer 2 Coach Card minimum pass contract:
+
+- `analysis_level = timeline_only`.
+- Exactly one reviewed moment.
+- Exactly one primary finding.
+- Exactly one primary next-game habit.
+- Positive behavior status is `evidenced` or `conservative`.
+- Every match-specific claim has at least one evidence ref.
+- Every claim passes the source/claim compatibility matrix.
+- VOD-required claim classes are absent or explicitly listed as unknown.
+- The habit has cue, action, duration, success metric, and future evidence
+  requirement.
+
+If no evidenced or conservative positive behavior can be found, the output may
+publish only as `limited_data`, not `pass`.
```

```diff
@@ Section 8.4 Mistake Memory Model @@
 Promotion rules:
@@
 - Positive patterns should use the same evidence discipline as mistake patterns.
+
+Promotion thresholds:
+
+- Occurrence base weights:
+  - VOD-confirmed claim-compatible finding: 1.00
+  - Local-log-supported finding: 0.90
+  - Timeline-supported finding: 0.70
+  - Stat-inferred finding: 0.25
+  - Limited-data finding: max 0.15
+  - Knowledge-only finding: 0.00 for match-specific pattern occurrence
+- `watchlist_pattern`: weighted score >= 1.40, at least 2 unique matches in
+  the last 10 ranked games, and at least 1 occurrence timeline-supported or
+  better.
+- `active_pattern`: weighted score >= 2.20, at least 3 eligible occurrences in
+  the last 10 ranked games, at least 2 timeline-supported-or-better
+  occurrences or 1 VOD/local plus 1 timeline occurrence, stat-inferred
+  contribution <= 0.50, and limited-data contribution <= 0.30.
+- `current_focus_habit`: active pattern plus highest habit-cluster priority,
+  observable next-three-games success metric, and no unresolved wrong/disputed
+  primary evidence.
+- A single critical VOD-confirmed issue may create a `one_game_focus_habit`,
+  but must not be labeled a recurring pattern until recurrence thresholds pass.
+
+Source deletion rule:
+
+- When a source report, VOD, local log, or match is deleted, mark sourced
+  occurrences as deleted, retrieval-disable related chunks immediately,
+  recalculate pattern scores, and archive/downgrade active habits that no
+  longer meet threshold.
+
+Dispute rule:
+
+- `wrong` feedback sets occurrence weight to 0.
+- `needs_video` caps occurrence weight at 0.25 until confirmed.
+- `not_actionable` can remain pattern context but cannot create a current focus
+  habit.
```

```diff
@@ Section 8.5 Practice Habit Model @@
 Habit quality rules:
@@
 - Positive behaviors should be stated as repeatable strengths with evidence, not generic encouragement.
+
+Primary habit selection must operate on habit clusters, not individual notes.
+For deep reviews, findings should first cluster into candidate habits such as
+reset_before_objectives, safe_damage_windows, farm_after_lane,
+fight_entry_discipline, side_lane_assignment, and vision_before_objectives.
+Only the highest-scoring cluster becomes the primary habit. Other clusters may
+appear as supporting notes, but must not compete with the first-screen habit.
```

```diff
@@ Section 8.6 Coach Chat Knowledge Model @@
 Each answer should cite the evidence it used:
@@
 Chat answer constraints:
@@
 - Chat should retrieve recurring mistake and positive-pattern context only after retrieving match-specific evidence.
+
+Every chat answer must use `coach_chat_answer.v1`:
+
+```json
+{
+  "schema_version": "coach_chat_answer.v1",
+  "answer_type": "answered | partially_answered | insufficient_evidence | refused",
+  "direct_answer": "string",
+  "claims": [
+    {
+      "claim_id": "uuid",
+      "claim_type": "match_specific_fact | coaching_inference | limitation | refusal | knowledge_context",
+      "text": "string",
+      "source_label": "confirmed_from_vod | supported_by_timeline | supported_by_local_log | inferred_from_stats | knowledge_based | policy_boundary",
+      "evidence_ref_ids": ["uuid"],
+      "known": [],
+      "inferred": [],
+      "unknown": [],
+      "confidence": 0.0
+    }
+  ],
+  "citations": [],
+  "limits": [],
+  "practice_habit": {"include": false}
+}
+```
+
+Blocking chat checks:
+
+- active-match lockout
+- tenant/user scope
+- source deletion status
+- scope resolved before retrieval
+- match-specific claims cited
+- hidden-information claims blocked
+- teammate/opponent intent blocked
+- generic League knowledge cannot be the primary answer to a reviewed-game question
+- live tactical help refused
```

```diff
@@ Section 9.2 Finding Prioritization @@
 Rank findings by:
@@
 - Whether the user can practice the alternative in the next 1 to 3 games.
+
+Prioritization algorithm:
+
+1. Exclude any candidate with missing primary evidence, unsupported VOD-required
+   claims, hidden-information claims, no better-play alternative, unobservable
+   habit, role/rank mismatch, or non-pass finding quality.
+2. Score remaining findings:
+   `0.30 impact + 0.20 evidence + 0.15 habitability + 0.15 pattern +
+   0.10 role_rank_fit + 0.05 teachability + 0.05 specificity -
+   0.10 cognitive_load - 0.25 unsupported_claim_penalty`.
+3. Cluster findings into habit candidates.
+4. Score habit clusters using max finding priority, top supporting findings,
+   memory pattern score, observability, current-focus continuity, and complexity
+   penalty.
+5. Select exactly one primary habit cluster.
+6. Select the clearest, highest-evidence finding in that cluster as the primary
+   Coach Card moment.
```

```diff
@@ Section 9.3 Positive Feedback @@
 Every `pass` report should include positives.
@@
 Avoid hollow praise such as "good job farming" unless the report can show the window, benchmark, game context, and why the farming choice was correct.
+
+Positive behavior decision tree:
+
+1. Search for a positive behavior in the reviewed moment.
+2. If none, search same-match timeline positives with evidence, such as stable
+   early CS, low early death count, timely reset/item completion, or objective
+   participation without dying.
+3. If found, publish as `positive_behavior.status = conservative` with plain
+   limits.
+4. If no evidenced positive exists, publish only as `limited_data`; do not force
+   praise.
```

```diff
@@ Section 9.8 Report Quality Gates @@
 Required checks for `pass`:
@@
 - Every major/critical finding has at least one primary evidence ref.
+
+- Every major/critical finding has claim-level evidence refs.
+- Every claim passes the source/claim compatibility matrix.
+- Replay-rendered VOD is not used to support camera-awareness or player-POV
+  claims unless the evidence scope actually captures player POV.
+- Hidden replay-only information is not used as the basis for fault unless it
+  was visible to the player or team.
@@
 Retry behavior:
@@
 - Live-advice, hidden-information, cross-user evidence, deleted-source evidence, or alternate-MMR violation: fail the report and require prompt/schema correction before retry.
+
+Validator placement:
+
+- Deterministic gates run before and after model calls.
+- LLM evaluator gates may flag generic prose, poor coaching tone, or subtle
+  implication of unsupported claims, but may not override deterministic
+  evidence incompatibility.
+- Publication is a database transaction that requires all blocking quality
+  checks to pass.
```

```diff
@@ Section 10.4 Segment Selection @@
 The pipeline should not rely on one pass selecting perfect windows:
@@
   -> regenerate or revise findings
 ```
+
+Backfill rule:
+
+- Adjacent backfill may be requested only to support or reject a specific
+  candidate claim.
+- Backfill cannot be used to fish for unrelated report bloat in the reviewed
+  moment MVP.
+- If backfill is unavailable, unsupported decisive claims must be downgraded,
+  blocked, or marked `needs_more_context`.
```

```diff
@@ Section 10.6 Full VOD Review Depth Standard @@
 For each major finding, include:
@@
 - A source label that reflects the strongest evidence for that claim, not merely the presence of a VOD asset.
+
+VOD source precision:
+
+- `replay_world_vod` can support world-state, wave-state, spacing, positioning,
+  and visible-action claims.
+- `uploaded_player_pov_vod` is required for camera-awareness, screen-attention,
+  cursor-visible mechanical, or player-POV UI claims.
+- Omniscient or spectator replay information must be labeled as post-game
+  context and cannot be used to claim what the player should have known.
```

```diff
@@ Section 14.3 Coaching Worker @@
 Responsibilities:
@@
 - Run report quality gates before publishing.
+
+- Generate deterministic candidate claims before model synthesis.
+- Pass only validated candidate claims and evidence summaries into final
+  synthesis for Layer 2 timeline Coach Cards.
+- Store claim-level validator results with each published finding.
+- Refuse to publish model-created facts that are not traceable to candidate
+  claims or evidence items.
```

```diff
@@ Section 14.4.2 AI Analysis Pipeline @@
 Pipeline:
@@
 5. Programmatic validator rejects or downgrades hidden-information claims, unsupported visual claims, generic advice, timestamp mismatches, missing evidence, and findings without a practical better play.
 6. Synthesis call generates the final Coach Card/report only from validated observations and timeline facts.
 7. Persistence writes `evidence_items`, `coaching_findings`, `finding_evidence_refs`, report JSON, quality checks, and model attempt artifacts.
+
+8. Claim-level validator verifies every generated claim against source scope,
+   visibility-to-player, camera perspective, timestamp alignment, and evidence
+   refs.
+9. Final evaluator checks generic prose, role/rank fit, hollow positivity,
+   finding overload, hidden-information implications, and one-habit clarity.
+10. Publication occurs only after deterministic blocking checks pass.
```

```diff
@@ Section 14.5 Mistake Memory Service @@
 Responsibilities:
@@
 - Remove or recalculate occurrences when source reports, VODs, or local logs are deleted.
+
+- Maintain separate states for `watchlist_pattern`, `active_pattern`,
+  `current_focus_habit`, `one_game_focus_habit`, `positive_strength_pattern`,
+  `archived`, and `source_removed`.
+- Apply occurrence weights, evidence caps, dispute caps, role/champion fit, and
+  source-deletion recalculation before promoting any habit.
+- Never let limited-data or stat-inferred findings promote a durable pattern by
+  volume alone.
```

```diff
@@ Section 14.6 Coach Chat Service @@
 Responsibilities:
@@
 - Add evaluator checks for unsupported hidden-information claims, generic answers, missing citations, and answers that imply live-game coaching.
+
+- Use a citation verifier that rejects assistant messages before storage if any
+  match-specific claim lacks an allowed citation.
+- Enforce match-specific evidence retrieval before recurring-memory retrieval.
+- Enforce recurring-memory retrieval before generic champion knowledge.
+- Store per-answer claim objects, not only final text.
+- Refuse teammate intent, griefing, comms, true-MMR, and live tactical questions
+  through schema-level `answer_type = refused | insufficient_evidence`.
```

```diff
@@ ADR-007 Evidence Labels Are Required For Major Findings @@
 Decision:
@@
 - Evidence objects carry privacy, redaction, visibility, and source-deletion metadata.
+
+- Evidence labels and compatibility checks are assigned per claim. A finding
+  may not inherit `confirmed_from_vod` for all text merely because one VOD
+  segment exists.
+- Evidence objects must record source scope, player visibility, and camera
+  perspective.
```

```diff
@@ ADR-008 Mistake Memory Is A Core Product Primitive @@
 Decision:
@@
 - `limited_data` findings can support later review but cannot independently promote an active habit or strength.
+
+- Durable recurring patterns require explicit weighted thresholds.
+- A single critical VOD-confirmed issue may create a temporary one-game focus
+  habit, but must not be represented as a recurring pattern.
+- Disputed, deleted, limited-data, and stat-inferred findings are capped or
+  excluded by deterministic rules.
```

```diff
@@ ADR-009 Reports Must Pass Coaching Quality Gates @@
 Decision:
@@
 - Quality gates apply to report-level structure and finding-level evidence, not just final prose.
+
+- Quality gates also apply at the claim level.
+- Model-as-judge evaluators may require revision, but deterministic validators
+  own evidence compatibility, source deletion, active-match lockout, tenant
+  isolation, and publication permission.
```

```diff
@@ Section 16 Layer 2: Timeline Coach Card @@
 Deliverables:
@@
 - Coach Card page UI.
+
+- Claim-level schema and validator.
+- Source/claim compatibility matrix for timeline-only analysis.
+- Deterministic candidate claims before model synthesis.
+- Publication blocked when model output introduces uncited facts not present in
+  candidate claims or evidence items.
```

```diff
@@ Section 16 Layer 4: Mistake Memory And Habit Attempts @@
 Deliverables:
@@
 - Mistake memory evidence inspection, archive/reset, export, and source-deletion propagation.
+
+- Exact occurrence weights, promotion thresholds, stat-inferred caps,
+  limited-data caps, dispute rules, and source-deletion recalculation.
+- Separate `one_game_focus_habit` from durable recurring patterns.
```

```diff
@@ Section 16 Layer 6: Controlled Reviewed-Moment Follow-Up @@
 Deliverables:
@@
 - Chat thread export and deletion.
+
+- Structured chat answer schema with per-claim citations.
+- Citation verifier before assistant message storage.
+- Generic-knowledge-dominance evaluator.
+- Teammate intent and emotional blame redirect evaluator.
```

```diff
@@ Section 19 Quality Bar for "Flawless" Coaching @@
 Dangerous generic AI coach failure modes:
@@
 - Live-boundary drift: optional native capture status grows into live stats, alerts, or soft tactical prompts.
+
+- Replay-to-POV drift: replay-rendered VOD is treated as if it shows the
+  player's original camera, attention, or cursor. Prevention: evidence scope
+  and camera-perspective compatibility gates.
+- Omniscient replay blame: hidden enemy positions visible in post-game replay
+  are used to criticize decisions. Prevention: visibility-to-player labels and
+  hidden-information gates.
+- Claim-label leakage: a finding with one VOD-supported claim causes all prose
+  to appear VOD-confirmed. Prevention: claim-level source labels.
```

---

## 12. Final architecture recommendation

Keep the existing product thesis. Strengthen the enforcement model like this:

```text
Coach Card = one reviewed moment + one habit + claim-level evidence.

Finding = a coaching assertion container.

Claim = the actual unit of truth, evidence, source label, confidence, and validation.

Memory = only from accepted, weighted, non-deleted, non-disputed claims.

Chat = only from retrieved, scoped, cited reviewed evidence.
```

The product will win if the user feels:

```text
The coach noticed one specific moment.
It showed why that moment mattered.
It did not pretend to know what it could not know.
It gave me one habit I can carry into the next game.
It remembered whether that habit repeated.
```

The plan is close. The most important upgrade is to make **claim-level evidence compatibility** the central quality primitive across Coach Cards, VOD findings, memory, and chat.
