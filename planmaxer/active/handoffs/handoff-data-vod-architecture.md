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

PLAN.md:

# AI League of Legends Coach - Product Plan

> Created: 2026-05-02
> Skill used: idea-to-research
> Project folder: `/Users/elias/Desktop/LoL_Coach_Project`
> Current state: greenfield project, no existing app code yet.

---

## 1. Product North Star

Build a web-first AI League of Legends coaching product whose first shippable loop is a reviewed-game coaching moment, not a generic stats dashboard.

The product should help a player import one ranked game, review one high-impact moment with evidence, turn that moment into one next-game habit, and remember whether that habit improves across later matches.

Initial wedge:

> A web-first Reviewed Moment Coach for ranked ADC players: import one match, upload or identify one decisive moment, render the user's downloaded replay into reviewable video when visual evidence is needed, receive one timestamped Coach Card, carry one habit into the next three games, and see whether that mistake repeats.

The web app is the primary product surface. The first beta should be specified as sequential slices: onboarding, verified Riot account linking when available or manual Riot ID lookup preview during prototype, ranked match import, selected review-window detection, focused Coach Cards, entitlement/review-unit scaffolding, `.rofl` replay upload or selection with in-house replay rendering for one reviewed moment, optional manual clip/VOD upload as a fallback, and then persistent mistake memory with habit attempts.

Paid subscription packaging, broader dashboards, exports, standalone coach chat, live auto-capture, and local-log enrichment are later expansions. Replay rendering is not a later expansion: it is part of the premium evidence path because users cannot be expected to perform manual file conversion.

The first product must be fully serviceable as a web app. Users should download a `.rofl` replay from the Riot client, upload it through the web app, and let our backend replay-rendering service produce reviewable WebM/MP4 segments without any desktop install, manual recording, or file conversion. Optional native/local capture capabilities are later expansions only after the web product proves repeated VOD-backed review value.

The product should not be a generic stat tracker. It should behave like a serious coach:

- Identify the highest-impact mistakes in a match.
- Explain why each mistake mattered.
- Show better alternatives.
- Highlight good decisions and reinforce repeatable strengths.
- Track long-term improvement across matches.
- Offer richer analysis when more data is available.

The most important product principles are:

> The app coaches after the game. It does not dictate live decisions during the game.

> The first user experience must show one reviewed moment and one next-game habit before it shows a broad analytics dashboard.

That boundary is both a product-quality choice and a Riot compliance choice. It must be enforced in product copy, web UI, backend state, chat retrieval, report generation, upload timing, and report quality gates.

Definition of post-game:

- A match-specific coaching output is post-game only if the match has ended, any replay/VOD source is finalized, and the backend has marked the source as eligible for post-game analysis.
- During an active match, the product may show capture/logging status only. It must not show game-session-specific stats, recommendations, warnings, matchup prompts, objective calls, enemy tracking, report previews, or chat answers about the active match.
- Historical coaching content must not be pushed as an alert during a live match.

### 1.0 Platform Strategy

Default platform strategy:

> Web app first. Server-side replay rendering as soon as VOD evidence is needed. Optional native capture companion later.

Why web first:

- Faster MVP and iteration.
- Lower user friction because there is no install requirement.
- Easier billing, onboarding, account management, dashboards, reports, chat, and VOD upload.
- Easier sharing/exporting of reports.
- Better fit for the core product thesis: post-game review, evidence, mistake memory, and follow-up questions.

What the web app can support:

- Verified Riot account linking, or clearly labeled manual Riot ID lookup preview during prototype.
- Match history import.
- Candidate review-window selection from match and timeline data.
- Evidence-backed post-game Coach Cards and reports.
- CS/min, build, rune, matchup, win-condition, and role analysis.
- Mistake memory.
- Habit attempts across later matches.
- Scoped follow-up over reviewed moments and reviewed games.
- Manual clip/VOD upload.
- `.rofl` replay upload/selection as the user-facing replay input.
- Timestamped VOD-sourced findings after backend processing.
- Progress dashboard.
- Subscriptions and billing.

What the browser should not do directly:

- Launch League locally.
- Call local `127.0.0.1` League endpoints.
- Manage replay codecs, capture settings, or local output paths.
- Ask users to manually convert or record `.rofl` files.

What the backend/cloud replay renderer must support:

- Rendering uploaded `.rofl` files into watchable video by running compatible League client environments in controlled worker infrastructure.
- Controlling replay playback and recording selected WebM/MP4 windows through the replay-capable game client environment.
- Managing patch/client compatibility, render retries, output encoding, object-storage upload, and failure states.
- Keeping the web user experience simple: upload replay, wait for processing, view clip-linked coaching.

Decision:

- The MVP must be web-first.
- A backend replay-rendering service starts as part of the VOD/replay beta because `.rofl` replay rendering is essential to the premium coaching promise.
- Optional native/local capture work starts only after the web app proves the evidence-backed coaching loop, replay-rendered VOD demand, and repeat review behavior have value.
- Reports, chat, billing, replay upload, render progress, and coaching remain web-owned.

### 1.1 Competitive Positioning

The market already has strong companion apps for builds, runes, scouting, overlays, profiles, and post-game stat cards. This product should not try to win by being "another Blitz", "another Mobalytics", or "another Porofessor".

The product should win by being:

> An evidence-grounded AI VOD and post-game coach for League players. It reviews your games, finds your recurring mistakes, teaches the why, and lets you ask follow-up questions about every reviewed moment.

Short positioning:

> Not more stats. A coach that reviewed your game.

MVP positioning:

> Find the one moment from your last ranked game that is worth fixing next.

This means the primary product value is not the presence of a CS/min chart or build recommendation. Those are table stakes. The differentiated value is the coaching layer that explains:

- What happened.
- Why it mattered.
- What the player should have done instead.
- What evidence supports that conclusion.
- What the player did well.
- What one habit to practice next.
- Whether this is a recurring pattern across games.

Architectural implication:

- Generic companion-app features should be implemented only when they help choose, explain, verify, or remember reviewed moments. Match lists, CS charts, build/rune notes, timelines, dashboards, and chat are supporting evidence surfaces, not independent product centers.

### 1.2 Strategic Differentiators

The product must be meaningfully better than the current marketplace in eight ways:

1. Reviewed moment first.
   - The first shippable product should produce one specific coaching moment, not a broad report.
   - A meaningful coaching moment includes evidence, why it mattered, a better play, one positive behavior, and one next-game habit.
   - If video is missing, the product should say exactly what it can and cannot know.

2. Evidence-grounded feedback.
   - Every meaningful coaching claim should cite match timeline events, VOD timestamps, local logs, report findings, or known champion/matchup knowledge.
   - The product should label findings as VOD-confirmed, timeline-supported, local-log-supported, stat-inferred, or knowledge-based.

3. Post-game-first trust.
   - Many AI competitors lean into live advice. This product should own serious post-game review.
   - The player plays the game, then the coach reviews it.

4. VOD-first premium value.
   - Stat analysis is the baseline. VOD review is the emotional core and premium differentiator.
   - The highest-value user moment should be: "This coach actually saw my game."
   - The MVP should support selected-moment replay rendering from `.rofl` before broad full-game VOD. Manual clip upload is a fallback, not the core consumer workflow.

5. Mistake memory.
   - The app should remember repeated patterns across games and surface them as improvement themes.
   - Example: "This is your fourth death within 60 seconds before dragon in the last nine ranked games."

6. One-habit practice loop.
   - Every Coach Card and report should reduce complexity into one primary next-game habit and one positive behavior to keep repeating.
   - A secondary habit may appear in deeper paid reviews, but it must not compete with the primary habit.

7. Reviewed-game chat.
   - The chatbot should not be a generic League chatbot. It should answer questions about games the system reviewed, with citations.

8. Coaching quality gates.
   - Reports should fail internal validation if they are generic, unsupported, not role-specific, or missing actionable next steps.

### 1.3 UX North Star: Coach Notebook, Not Dashboard

The app should feel like a coach's notebook, not a cluttered analytics dashboard.

Every primary coaching surface should answer four questions in order:

1. What should I work on next?
2. Why does it matter?
3. What evidence supports it?
4. What should I repeat next game?

Default hierarchy:

- Coach verdict.
- One primary next-game habit.
- Evidence-backed high-impact moments.
- Positive reinforcement.
- Detailed metrics and timelines as supporting shelves.
- Scoped follow-up questions.

Charts, category breakdowns, filters, and timelines are supporting evidence. They should not become the main reading path unless they directly explain the verdict.

Stress test:

> A tilted player opens a report after a loss and has 90 seconds of patience. They should understand the verdict, one key mistake, one positive behavior, and one next-game habit without scanning a dashboard.

Internal naming guidance:

- "Report" is acceptable for technical objects and navigation.
- "Coach Notebook", "Match Notebook", "Reviewed Match", "Film Review", and "Habit Ledger" are useful product-language candidates where they make the experience feel coached rather than analytical.

### 1.4 Competitive Response Map

Against companion apps such as Blitz, Mobalytics, Porofessor, U.GG, OP.GG, and Facecheck:

- They are excellent at convenience, stats, builds, runes, overlays, and scouting.
- We should beat them on post-game interpretation, evidence, VOD review, recurring mistake memory, and follow-up coaching.

Against real-time AI coaches such as RiftCoach, Sensii, Baron Buff, LoL Sensei, and DraftForge:

- They are more focused on live/pre-game guidance.
- We should beat them on trust, post-game depth, VOD evidence, long-term habit formation, and compliance-safe positioning.

Against AI VOD/post-game products such as Galpha and DuelGenius:

- They validate the category.
- We should beat them by combining VOD review, server-rendered replay evidence, Riot timeline analysis, reviewed-game chat, mistake memory, and a polished coaching product.

Against human coaching services and paid VOD review marketplaces:

- They are the quality benchmark.
- We should beat them on speed, cost, availability, searchable memory, and repeatability.
- The product should remain AI-first; no human coaching package is planned for the build.

---

## 2. Core Product Sections

There are four major product pillars built around one atomic coaching unit: the reviewed moment.

### 2.0 Core Coaching Primitive: Reviewed Moment / Coach Card

The atomic product unit is a reviewed moment, not a full report.

A reviewed moment is a selected match window that produces a Coach Card with:

- Coach verdict.
- Timestamp or review window.
- What happened.
- Why it mattered.
- Better play.
- One positive behavior to repeat.
- One next-game habit.
- Evidence references.
- Source label and confidence.
- Known-vs-inferred limits.

Full reports, VOD reviews, progress pages, and coach chat should all compose around reviewed moments and coaching findings.

The first target segment is:

> Gold to Emerald ranked solo queue ADC / bot carry players who play several ranked games per week and are willing to upload a clip or VOD after a painful loss.

The first reviewed-moment taxonomy should stay narrow:

- Death before objective.
- Unsafe damage window or front-line positioning.
- Farm drop after lane phase.
- Bad reset or unspent gold before a fight.
- Positive disciplined fight entry.

The product can technically import other matches during prototyping, but the first marketing, examples, heuristics, quality gates, and report UI should be optimized for ranked ADC review.

### 2.1 VOD Review System

This is the premium, high-fidelity coaching product. The MVP version should be replay-rendered reviewed-moment VOD, not manually recorded full-game VOD.

It analyzes replay-rendered, uploaded, or locally recorded game footage and produces a detailed review with:

- Major mistakes, not every tiny input error.
- Timestamped feedback.
- Wave management review.
- Spacing and trading review.
- Cooldown and summoner spell usage.
- Jungle tracking and map awareness.
- Roam and reset timing.
- Objective setup.
- Teamfight positioning and target selection.
- Positive feedback for good play.
- Improvement priorities.
- Exportable coaching report.

The VOD review system should be built to support four modes:

- Replay-rendered reviewed moment: the user provides a `.rofl` replay through the web app and backend render workers turn the selected window into reviewable video.
- Reviewed-moment review: one user-selected or system-selected clip/window tied to a specific Coach Card.
- Selected-moment review: deaths, objective fights, lane phase windows, major throws.
- Full-game review: a complete timeline of the match with categorized coaching notes.

Ship replay-rendered reviewed-moment review first where technically possible. Manual clip upload remains a fallback for users whose replay cannot be rendered because of patch, client, OS, permission, or policy constraints. Ship full-game review only after the selected-moment pipeline is trusted and cost-controlled.

### 2.2 Match History and Stat Analysis System

This is the scalable daily-use product, but it should not be the emotional wedge. In the MVP, match history exists mainly to select review windows, support evidence, and update habits.

It uses Riot match data, timeline data, champion metadata, and user history to generate automatic post-game reports.

For the first wedge, focus on ranked ADC games and only analyze the signals required for high-confidence Coach Cards:

- Deaths before objective setup.
- Unspent gold before key fights.
- CS/min and farm retention by phase.
- Fight/death timing around major swings.
- Basic role/champion context.
- Positive repeatable behaviors.

Later, it should analyze:

- CS per minute and CS drop-off windows.
- Gold and XP trends.
- Death timing and death quality.
- Recall and item-spike timing.
- Vision contribution and ward timing.
- Objective participation and setup.
- Laning outcomes.
- Side-lane assignments where inferable.
- Champion-specific benchmarks.
- Role-specific patterns.
- Long-term mistake trends.

This layer should work without requiring a video upload every match.

### 2.3 Mistake Memory and Practice System

This is the product's coaching loop, not a dashboard add-on. It should ship with the first reviewed-moment MVP in narrow form.

Most tools analyze one game and then effectively forget it. This product should build a memory of the player's recurring patterns and use that memory to shape coaching.

Initial ADC MVP patterns:

- Death before objective.
- Unsafe damage window or front-line positioning.
- Farm drop after lane phase.
- Bad reset or unspent gold before fight.
- Positive disciplined fight entry.

Later, track recurring patterns such as:

- Deaths before objectives.
- Late recalls before dragon, grubs, herald, or baron.
- CS/min drop-off after lane phase.
- Repeated suboptimal item purchases.
- Rune choices that do not match matchup or role.
- Jungler pathing away from the actual win condition.
- Laner roams on bad wave states.
- ADC teamfight positioning too far forward.
- Support roams without wave crash or recall sync.
- Poor side-lane assignments.
- Bad face-checking habits.
- Good repeated habits worth reinforcing.

The product should convert recurring patterns into improvement themes:

- Current focus habit.
- Secondary habit where the review is deep enough to support it.
- Positive behavior to repeat.
- Evidence from recent games.
- Progress over time.
- Attempt status across the next three ranked games.

Example:

```text
Current focus: Reset before objectives.

In 4 of your last 9 ranked games, your most costly death happened within
60 seconds before dragon or baron. This is now your highest-value improvement
theme. For the next 3 games, your cue is: if dragon spawns in 60 seconds and
you have more than 900 gold, reset before contesting vision.
```

### 2.4 Reviewed-Game Coach Chat

This is the conversational layer.

The bot should answer questions about games the system has already reviewed. It should not behave as a generic League chatbot that gives broad advice without evidence.

The MVP should start with scoped follow-up on one reviewed moment, such as "Ask about this moment" or "Why is this the habit?" A full standalone chat page should wait until reviewed-moment answers are consistently grounded, useful, and cost-controlled.

Examples:

- "Why did we lose this game?"
- "Was my second death avoidable?"
- "Was my build wrong?"
- "What was our win condition?"
- "What should I have done before third dragon?"
- "Compare this Jinx game to my last five Jinx games."
- "What did I actually do well?"

The bot should answer with:

- Direct answer.
- Evidence citations.
- Confidence.
- What is known vs inferred.
- A next-game practice habit when relevant.

---

## 3. Riot Compliance Guardrails

This section is foundational. Every design decision should be checked against it.

### 3.1 Approved Direction

Riot's League developer policy lists training tools that let players view their own match histories and aggregate stats as approved use cases for production keys. It also lists static pre-game overlays as acceptable.

This product should position itself as:

- Self-improvement software.
- Post-game training.
- Match history analysis.
- Optional VOD review.
- Transformative coaching content.

### 3.2 Avoided Direction

The product must avoid:

- Live tactical calls like "go dragon now", "ward here now", "fight now", "enemy jungler is here".
- Game-session-specific information previously unknown to the player.
- Apps that dictate player decisions.
- Automated enemy ultimate cooldown tracking if not normally available through gameplay.
- Any MMR/ELO replacement system.
- Public custom-match history unless the player opts in as required.
- Shipping API keys in frontend or native/local binaries.

### 3.3 Legal and Product Requirements

The app must include:

- Riot legal boilerplate visibly in the product.
- A free tier if monetized.
- Developer Portal registration.
- HTTPS for API usage.
- Server-side Riot API key storage only.
- User consent and privacy policy for account linking and stored match/VOD data.

### 3.4 Practical Product Rule

If optional native/local capture is built later, it may quietly collect narrowly scoped local data during the match only after explicit local logging consent. Feedback must be generated and presented after the match ends.

### 3.5 Enforceable Post-Game Boundary

The post-game rule must be implemented as a product and technical state machine, not only as policy language.

```text
DISCONNECTED
  no account/device pair

LINKED_IDLE
  account linked; optional native capture may be paired later

CAPTURING_IN_GAME
  League match detected; local logging or recording may run;
  coaching UI, coach chat, analysis output, report generation,
  alerts, contextual stats, and upload-to-analysis are disabled

MATCH_ENDED_PENDING_UPLOAD
  match ended; local session finalized; user confirms upload unless
  explicit post-game auto-upload consent is active

UPLOADING_POST_GAME
  logs or VOD segments upload to backend; no live game active

PROCESSING_POST_GAME
  backend workers generate findings, reports, and evidence chunks

REPORT_READY
  web app presents evidence-backed coaching and chat entry points
```

Rules during `CAPTURING_IN_GAME`:

- Optional native capture may show only operational capture/logging status.
- Optional native capture must not show tactical recommendations, live game stats, objective timers, enemy tracking, matchup advice, alerts, evidence drawers, report previews, or coach chat.
- Backend must reject report generation, chat retrieval, coaching output, and match-specific model calls for active or unfinalized sessions.
- Active or unfinalized session data must remain in a capture-only/quarantine state that is not retrievable by report, chat, evidence, or model-context services.
- Local logs and recordings may be stored locally or queued, but analysis begins only after match finalization.
- If League is detected as active through any future native capture, the web app and native app must suppress "Ask coach about current match" and similar entry points.
- A kill switch should be available to disable native logging/capture globally if the live boundary fails in production.

Rules after match finalization:

- The backend may process uploaded logs/VODs and generate reports.
- The web app may show evidence-backed findings and chat entry points.
- Every major claim must include a source label, confidence, evidence references, and limits.

### 3.6 Launch Compliance Gates

Production launch is blocked until:

- Riot legal boilerplate is visible in product surfaces and exports.
- Current Riot Developer Portal, game policy, RSO, billing, and privacy requirements have been reviewed against the shipped feature set.
- A real free tier exists if the product is monetized.
- Riot API keys and other server secrets are server-side only and absent from web, native/local apps, local config, logs, crash reports, and bundles.
- Account linking uses RSO or an approved ownership-verification model for production saved profiles.
- Privacy policy, terms, billing disclosures, acceptable-use rules, data export, deletion, unlinking, and share-link revocation controls are live.
- VOD upload, optional native/local logging, auto-record, auto-upload, chat storage, sharing, and optional model improvement each have explicit consent where applicable.
- Data deletion propagation is implemented for reports, VODs, clips, local logs, chat, knowledge chunks, embeddings, share links, and mistake-memory occurrences.

---

## 4. Data Sources

### 4.1 Riot Web APIs

Use Riot APIs for the automatic analysis baseline.

Primary data:

- Riot account identity using Riot ID and PUUID.
- Summoner profile by PUUID.
- Match list by PUUID.
- Match detail.
- Match timeline.
- Ranked data.
- Champion mastery.
- Static champion/item/rune/summoner spell data through Data Dragon.

Important routing model:

- Platform routing values such as `na1`, `euw1`, `kr`.
- Regional routing values such as `americas`, `europe`, `asia`, `sea`.

Implementation note:

- Store canonical player identity by PUUID, not by old summoner name.
- Display Riot ID, meaning `gameName#tagLine`.

### 4.2 Riot Sign On

Long term, verified account linking should use RSO.

Early MVP can support manual Riot ID lookup preview for prototype analysis, but production account linking should use RSO once the product has a production key and approval.

Manual Riot ID must be treated as an unverified lookup preview, not production account linking.

Manual Riot ID prototype limits:

- Label the flow "Manual Riot ID lookup preview" rather than "Connect Riot account".
- Do not claim the user owns the account.
- Do not create durable mistake memory, private coach chat, paid account history, VOD-to-account ownership, or shareable long-term profiles from manual lookup alone.
- Apply strict rate limits and abuse monitoring.
- Use short retention or non-persistent demo storage until ownership is verified.
- Do not surface public custom-match history unless the relevant player has opted in under the required model.

Production saved account features require RSO or another approved account-ownership verification flow:

- Persistent Riot account profile.
- Longitudinal mistake memory.
- Progress dashboard.
- Coach chat over reviewed history.
- VOD-to-match linking that represents the account as the user's account.
- Account-linked paid tiers.
- Exports that represent data as the user's own account history.

### 4.3 Live Client Data API

If optional native/local capture is added later, it can read local active-game data from:

```text
https://127.0.0.1:2999/liveclientdata/...
```

Use this to log richer data for post-game analysis:

- Game clock.
- Active player stats.
- Items.
- Abilities.
- Scores.
- Events exposed by the local endpoint.

Rules:

- Do not show tactical advice during the game.
- Do not overlay decision-making recommendations.
- Store events locally or upload them only after match completion.
- Do not show live contextual stats, objective timers, item comparisons, enemy tracking, performance labels, warnings, or matchup prompts during the game.
- Do not invoke match-specific coaching or chat endpoints while a live session is active.
- Keep any live native UI limited to operational status: game detected, logging active, recording active, local storage, upload pending, privacy controls, and stop logging/recording.
- Minimize local logs to fields needed for post-game review. Do not collect chat logs, keystrokes, mouse input, microphone audio, screenshots, unrelated files, or broad filesystem data unless separately and explicitly consented as VOD/capture.
- Encrypt or otherwise protect local logs where practical and provide local delete controls.
- Auto-record and auto-upload must be separate settings. Auto-upload may occur only after match completion and only after explicit opt-in.

### 4.4 Replay API

For VOD review automation, the product must integrate a server-side replay rendering protocol around compatible replay-control environments:

```text
https://127.0.0.1:2999/replay/...
```

Required uses:

- Detect replay playback state.
- Seek to important timestamps.
- Adjust camera/render settings.
- Start and poll replay recording where supported.
- Write replay-rendered WebM/MP4 outputs to a known local review folder.
- Upload rendered outputs to private object storage only after explicit user consent or configured post-game replay-render consent.

Important caveat:

- League `.rofl` replay files are not normal videos. The AI review pipeline should treat replay files as a source that must be played and captured into video segments.
- The user-facing product must not ask users to manually convert `.rofl` files. The maximum acceptable user burden is downloading the replay from the Riot client and selecting or uploading that `.rofl` in our product.
- A `.rofl` replay is patch/client-version dependent. The renderer must detect incompatible replays and provide a clear fallback: timeline-only review, manual video upload, or retry when a compatible render environment is available.
- Replay rendering is post-game only. The Replay API must not be used for live-game assistance, overlays, tactical prompts, or hidden-information extraction.
- The renderer should prefer selected windows over full-game rendering until cost, latency, storage, and analysis quality are proven.

### 4.5 User-Provided Video

Support upload of:

- `.rofl` replay files as the preferred consumer input for VOD-backed review, routed through the replay renderer rather than treated as video.
- Full `.mp4` game recordings.
- OBS/Medal/Outplayed clips.
- Optional native/local auto-recorded files if that later layer exists.
- Replay-rendered segments.

VOD uploads are required for true micro-level coaching:

- Wave state.
- Spacing.
- Mouse/camera behavior.
- Skillshot usage.
- Cooldown trading.
- Target selection.
- Fight positioning.

### 4.6 Data Minimization, Retention, And Derived Data

The product stores Riot account data, match/timeline data, VOD assets, local logs, reports, findings, chat history, knowledge chunks, and mistake memory. Each data category must have a purpose, consent basis, retention period, export behavior, and deletion behavior.

Minimum rules:

- Reports, VODs, clips, evidence drawers, chat threads, local logs, knowledge chunks, mistake memory, and progress dashboards are private by default.
- Deleting a source must delete or retrieval-disable all derived knowledge chunks, embeddings, generated clips, evidence refs, share links, and mistake-pattern occurrences sourced from it.
- Raw local logs should be short-lived after processing; retain minimized summaries only where needed for report evidence.
- Full VOD assets require explicit upload consent, retention controls, and user deletion.
- Generated clips inherit the parent VOD/report privacy and deletion status.
- Third-party player identifiers should be anonymized in shared/exported views by default.
- Shared links must be opt-in, revocable, and expiration-capable.
- Privacy rights, unlinking, deletion, export, share-link revocation, billing cancellation, and billing-history access must not be gated by paid tiers.

Retention defaults should be finalized with counsel and product before launch. Starting assumptions:

| Data type | Default retention | User controls | Deletion propagation |
|---|---:|---|---|
| Riot account identity | Until unlink/account deletion | Unlink, export, delete | Deletes or deidentifies linked reports/memory unless user chooses to keep non-account demo data |
| Raw Riot match/timeline JSON | While report/history is active; avoid indefinite raw retention | Delete match/report, account delete | Deletes derived report evidence and recalculates mistake memory |
| Normalized reports | Until user deletes or account closes | Delete report, export | Removes report chunks and pattern occurrences sourced to report |
| Raw local logs | Short period after report generation, such as 30 days, unless user pins | Delete local/server logs | Keeps only minimized evidence summaries if report retained; deletes raw-log chunks |
| Full VOD assets | Explicit default, such as 30-90 days after completed review unless user keeps | Delete VOD, export own upload where feasible | Deletes generated clips, VOD segment artifacts, VOD-sourced evidence, VOD-sourced chunks, share links |
| Generated clips | Same as parent VOD unless pinned/shared | Delete clip, revoke share | Removes clip evidence and share URL |
| Coach chat threads | Until thread deletion/account deletion, with inactivity review | Delete thread, export | Deletes messages and chat-derived chunks |
| Knowledge chunks/embeddings | No longer than source data | Controlled by source deletion | Must delete immediately or be retrieval-disabled when source is deleted |
| Mistake patterns/practice habits | Until user resets memory/account deletion | Archive, reset, delete, export | Occurrences removed when source report/VOD/log is deleted |
| Billing records | As legally required | View/download where applicable | Separate from coaching deletion; minimize stored gameplay data |

---

## 5. Subscription Tiers And Credit Packaging

The packaging should separate scalable timeline coaching from expensive VOD and chat usage.

Users should understand two jobs:

- Continuous improvement after ranked games.
- A serious review of one painful game or moment.

The product should support both a subscription path and a one-off VOD review path.

Packaging ladder:

| Package | Evidence depth | User promise | Natural upgrade reason |
|---|---|---|---|
| Free Coach Memo | Limited Riot match/timeline evidence | See the coaching style and leave with one habit | More history, more reviewed moments, and mistake memory |
| Core Coach | Fuller Riot match/timeline evidence across many games | Build a habit loop from repeated reviewed moments | Clip confirmation for claims stats cannot prove |
| VOD Review Pass | One VOD-backed moment or phase | Confirm the exact play visually without subscribing | Recurring VOD review and timestamp-aware follow-up |
| Pro Review Credits | Repeated VOD-backed reviews and clip-linked evidence | Make VOD review a recurring training workflow | Future native/local capture enrichment if justified |
| Future AI Mastery | Full reviewed history plus drills and feedback loops | Turn reviewed evidence into a training program | Deferred until the core loop is excellent |

Tier gates should sell better proof, precision, continuity, and follow-up. They should not withhold basic respect, privacy rights, or a useful first coaching moment.

### 5.1 Free Coach Memo

Purpose:

- Satisfy the free-tier requirement.
- Let players feel the coaching style.
- Show the difference between timeline-supported and VOD-confirmed coaching.

Product rule:

- Free should be a real coach memo, not a hollow teaser.
- Free should demonstrate the writing style, evidence labels, one positive behavior, and one habit.
- Free should not provide enough depth, history, or follow-up to replace paid review.

Features:

- Connect Riot account through verified account linking when available, or use clearly labeled manual Riot ID lookup preview during prototype.
- Automatic match import for the recent match list.
- Limited timeline Coach Cards:
  - Initial signup allowance, such as 3 Coach Cards.
  - Ongoing limited allowance, such as 1 Coach Card per week.
- A free Coach Card includes:
  - Coach verdict.
  - One highest-impact finding.
  - One positive behavior to repeat.
  - One next-game habit.
  - Basic CS/min, death, objective, build, and rune context only when it explains the verdict.
  - Plain evidence label and data limitation disclosure.
- Locked preview of deeper findings where appropriate.
- Limited report archive, such as the latest 3 free Coach Cards.
- No open coach chat.
- No VOD processing included.
- Upgrade prompts tied to missing evidence, clip confirmation, deeper reviewed moments, and mistake memory.
- Privacy controls, account unlinking, report deletion, VOD deletion where applicable, chat deletion where applicable, export, share-link revocation, and billing cancellation must not be gated by paid tiers.

Report depth:

- Mostly descriptive plus light diagnosis.
- Avoid overwhelming low-rank or new users.
- Enough value to show the coaching style, but not enough depth to replace paid review.
- The free experience should end with a real next-game habit; it should not end with a paywall as the only actionable outcome.

### 5.2 Core Coach

Purpose:

- The main paid scalable coaching subscription for players who want a habit loop after many ranked games.

Product promise:

- Full post-game coaching from Riot match and timeline data, starting with ranked ADC Coach Cards.
- The player gets depth, recurring mistake memory, progress tracking, and full report details.
- Core should feel like the daily ranked-player plan.

Features:

- Full post-game analysis from Riot match and timeline data.
- Unlimited match import.
- Full AI Coach Cards and reports within a generous monthly fair-use cap.
- Role-specific feedback, starting with ranked ADC.
- Champion-specific benchmarks where evidence quality is high enough.
- CS/min tracker by game phase and over time.
- Build and rune notes only when they materially affect the reviewed moment, habit, matchup plan, or win-condition read.
- Post-game matchup review for the user's champion into the enemy lane/jungle matchup.
- Post-game win condition identification with source labels and confidence.
- "In this reviewed match, which lane/side should I have played toward?" analysis where evidence supports it.
- Lane assignment and side-lane review for mid/late game.
- Trend tracking over many games.
- Mistake categories:
  - Lane.
  - Tempo.
  - Vision.
  - Teamfighting.
  - Objective setup.
  - Recall and item spikes.
- Personalized practice goals.
- Mistake memory across recent matches.
- Habit attempts across the next three ranked games.
- Current focus habit and progress tracking.
- More match history.
- Focused progress view.
- Limited scoped follow-up on reviewed moments when cost controls allow it.

Boundaries:

- Core does not include open-ended coach chat by default.
- Core does not include native/local logs.
- Core does not include VOD review by default, but users can buy VOD credits as an add-on.

Upgrade path:

- Buy a VOD Review Pass for one clip-confirmed coaching moment.
- Upgrade to Pro Review Credits for recurring VOD-backed review.

Report depth:

- Actionable coaching, not just stat cards.
- Each report should produce one primary focus habit, with an optional secondary habit only when the evidence is strong enough and the secondary does not compete with the primary.
- Explain what the player's champion wanted to accomplish in this specific game, not just whether their numbers were high or low.
- Tie each major recommendation to evidence and recurring patterns where possible.
- Core should create continuity across games, but it should still be honest when VOD is needed for wave state, spacing, mechanics, target selection, camera awareness, or other visual claims.

### 5.3 VOD Review Pass

Purpose:

- Serve the user who wants one great review without forcing a subscription.

Product promise:

- One selected-moment or lane-phase VOD review that feels like a serious coach actually watched the play.

Features:

- One selected-moment or lane-phase VOD review credit.
- Timestamped findings.
- Better-play alternatives.
- One positive behavior.
- One next-three-games habit.
- A limited number of follow-up questions about that reviewed moment.
- Credit refund or restoration if quality gates fail.
- Explicit VOD upload consent, retention controls, private-by-default assets, redacted sharing, clip deletion, and share-link revocation.

Cost controls:

- Hard duration cap by review type.
- Segment before analysis.
- Follow-up chat scoped to reviewed evidence.
- Raw VOD retention policy.
- Limited-data output instead of over-spending to make weak evidence sound confident.

### 5.4 Pro Review Credits

Purpose:

- Serve serious recurring users who want repeated VOD-backed review.

Packaging rule:

- VOD review should be usage-metered with credits or review units.
- A monthly Pro/VOD plan can include credits, priority processing, clip library, and timestamp-aware chat.
- Do not imply unlimited full-game video analysis.

Suggested VOD credit model:

| Review type | Suggested credit cost | Output |
|---|---:|---|
| Selected-moment review | 1 credit | Deaths, objective fights, decisive swings, and 3 to 8 clip-linked findings. |
| Role-phase review | 2 credits | Lane phase, first jungle clear, support roam/vision phase, or teamfight package. |
| Full-game VOD notebook | 4 credits | Prioritized full-game review with 10 to 25 grouped findings. |
| Re-analysis of additional segments | 1+ credits | Additional clips or missed windows. |

Credit rules:

- Credits are consumed only after a usable review is produced.
- Failed technical jobs refund automatically.
- Partial jobs either refund or ask the user to accept the partial result before consuming credits.
- Monthly credits may roll over for one billing cycle with a cap.
- Core users can buy VOD credits as add-ons.
- VOD Review Pass users can upgrade into recurring Pro credits after a strong one-off review experience.

Features:

- Upload game footage.
- Manual selected-moment VOD review first.
- Auto-record through optional native/local capture later, where possible.
- Replay-based segment capture later, where possible.
- AI reviews selected moments, role phases, or full games.
- Timestamped coaching.
- Full-depth VOD coaching across laning, jungle pathing, wave state, spacing, cooldowns, map movement, camera habits, teamfight positioning, target selection, vision setup, objective setup, build/rune execution, and win condition execution.
- Laner-specific review: trading patterns, wave control, level timers, recall windows, roam windows, matchup execution, pressure conversion, and side-lane assignments.
- Jungler-specific review: clear quality, pathing choice, lane priority reads, tracking, invade windows, gank selection, objective sequencing, reset timing, and covering/counterganking decisions.
- Support-specific review: lane pressure, roam timers, ward lines, recall sync, objective setup, engage/disengage discipline, and pairing with the jungler.
- Compare intended play vs actual play.
- Positive feedback and strengths.
- Exportable coaching report.
- Optional clip library for repeated mistakes.
- Ask-the-Coach chat over VOD-reviewed games with timestamp-aware answers.
- Ability to ask follow-up questions against exact VOD-sourced findings and clips.
- Explicit VOD upload consent, retention controls, private-by-default assets, redacted sharing, clip deletion, and share-link revocation.
- Native/local capture once its entry criteria are met.

Report depth:

- Detailed enough to feel like a serious coach reviewed the game.
- Prioritize high-impact moments instead of nitpicking every minor mechanical error.
- The premium promise is that users can see the moment, read the reasoning, ask follow-up questions, and leave with one habit to drill.

### 5.5 Deferred Native/Local Capture Capabilities

Native/local logging should not be a named public tier until that layer exists.

These capabilities should become Pro features only after the web product proves VOD demand:

- Optional native/local capture app.
- Local active-game data logging.
- Better timestamp accuracy.
- Local detection of game start/end.
- Upload of local logs after match.
- Auto-recording where possible.
- Replay-based segment capture where possible.
- Upload queue management.

Important boundary:

- Consented local logging during the game is allowed only as capture for later review.
- Coaching output after the game only.
- During an active match, optional native/local capture may show only capture/logging status and privacy controls.
- No live tactical advice, live contextual stats, objective timers, enemy tracking, performance labels, alerts, coach chat, evidence drawers, or report previews.

### 5.6 Future AI Mastery Tier

Purpose:

- Premium serious-player tier focused on deeper AI review, stronger personalization, and model improvement from user feedback.

Features:

- More full-game VOD review credits.
- Deeper longitudinal pattern analysis.
- Weekly AI-generated improvement plan.
- Advanced practice drills.
- Role/champion specialization.
- Champion-pool optimization.
- Chat can reference every reviewed game, pattern, habit, and completed drill.
- Optional user feedback loop where players rate findings so the AI coach improves over time.

This should stay in the parking lot until the AI-only workflow, VOD pipeline, mistake memory, review-credit model, and report quality gates are strong.

Model-improvement use must require separate optional consent. It should default off, allow withdrawal, and exclude VOD/chat data unless the user has explicitly opted in for those categories.

### 5.7 Upgrade Moments

Upgrade prompts should appear where the user naturally encounters a limit in coaching certainty or depth. They should explain the missing evidence before asking for payment.

Missing VOD evidence:

- Trigger: a finding is estimated from stats or timeline, and the claim involves spacing, wave state, teamfight positioning, camera/map awareness, or mechanics.
- Copy direction: "This review can see the timing and outcome, but not the exact spacing or wave state. VOD review can confirm the moment visually."
- CTA: Review this moment with VOD.

Missing local logs:

- Trigger: the report discusses recall timing, item-spike timing, objective setup windows, first clear, or reset discipline.
- Copy direction: "Future local capture could make this timing review more precise by capturing your local game state after the match."
- CTA: Join the local-capture waitlist once that feature exists.

Mistake memory limit:

- Trigger: a Free user has multiple Coach Cards with similar findings.
- Copy direction: "This may be a recurring pattern. Core tracks it across your games and turns it into a focus habit."
- CTA: Start mistake memory.

Chat follow-up lock:

- Trigger: a Free user clicks "Ask about this moment" or a non-Pro user asks a timestamp-aware VOD follow-up beyond included limits.
- Copy direction: "Follow-up answers are grounded in reviewed evidence. Core can include limited Coach Card follow-up; VOD Review unlocks timestamp-aware clip follow-up; future local-log review can make timing answers more precise."
- CTA: Unlock reviewed-game chat.

Full report detail lock:

- Trigger: a Free Coach Card shows a top finding and a locked deeper section.
- Copy direction: "Free shows the highest-impact note. Core unlocks more reviewed moments, habit attempts, win condition detail, supporting timeline, and mistake memory."
- CTA: Unlock full report.

VOD credit purchase:

- Trigger: a user uploads a VOD or asks to visually confirm a stat-inferred finding.
- Copy direction: "VOD review uses credits because video analysis is processed per review. This selected-moment review costs 1 credit."
- CTA: Use credits.

---

## 6. Recommended Technical Architecture

### 6.1 Greenfield Stack Recommendation

Because the project folder is empty, start with a monorepo.

Recommended stack:

- Package manager: `pnpm`
- Monorepo tooling: `pnpm workspaces` plus Turborepo later if needed
- Primary app: Next.js App Router, TypeScript
- Shared UI: React, Tailwind CSS, shadcn-style primitives or equivalent local components
- API/backend: Python FastAPI service
- ORM/migrations: SQLAlchemy 2.x plus Alembic
- Validation/schemas: Pydantic plus shared JSON Schema contracts generated from `packages/coaching-schema` where useful
- AI/video workers: Python worker service
- Replay render workers: isolated server-side render workers that can run compatible League client/replay environments, render selected `.rofl` windows, and upload WebM/MP4 outputs
- Worker framework: Celery, Dramatiq, or RQ; choose one during scaffold, with Redis as broker/queue transport and Postgres as durable job authority
- Deployment: Railway for the MVP API, web app if not on Vercel, Redis, AI/video workers, and non-specialized backend services
- Database: Supabase Postgres as primary source of truth
- Vector/retrieval: Postgres full-text plus `pgvector` inside Supabase Postgres when chat/memory retrieval begins
- Cache/queue: Railway Redis or equivalent managed Redis for queue transport, caching, and transient coordination; durable state remains in Postgres
- Object storage: Cloudflare R2 or Supabase Storage for `.rofl`, WebM/MP4, clips, frames, and generated artifacts
- AI provider: OpenAI API directly through the Responses API for MVP analysis and synthesis
- Optional native companion: deferred local logging/auto-record only after replay-rendered web review proves value
- Auth/billing: Supabase Auth or Clerk plus Stripe; prefer Supabase Auth if the project leans into Supabase for database/storage

Preferred initial split:

```text
LoL_Coach_Project/
  apps/
    web/                 # Primary Next.js product surface
  services/
    api/                 # HTTP API, auth, reports, Riot ingestion
    workers/             # Python AI/video/background jobs
    replay-renderer/     # Server-side .rofl render orchestration/workers
  packages/
    shared/              # shared TypeScript types
    ui/                  # shared UI components
    coaching-schema/     # report, finding, evidence, citation, quality schemas
  docs/
    research/            # future research docs
    specs/               # product/technical specs
  infra/
    docker/              # local Postgres/Redis/etc.
  PLAN.md
```

### 6.2 Why This Split

The web app is the main product because the user's primary value loop is verified account linking or manual lookup preview, match import, report review, mistake memory, VOD upload, and coach chat. Those workflows are better distributed and monetized through the web.

The replay renderer exists because browsers cannot reliably launch League, call local replay endpoints, or convert `.rofl` files. In the web-first product, the user uploads the `.rofl` through the web app and the backend schedules server-side render workers that run compatible replay environments, render selected windows to WebM/MP4, and upload the rendered evidence to object storage.

Optional native capabilities such as local game detection, Live Client Data polling, auto-recording, local replay/video discovery, and upload queue management are later expansions, not requirements for the first serviceable product.

The architecture should keep four concerns cleanly separated:

- Product UI.
- Riot/API ingestion.
- Replay rendering.
- Coaching analysis.
- Video processing.
- Evidence and mistake memory.
- Reviewed-game chat.

Layering rule:

- Do not require a native app for the initial `.rofl` review flow. Native/local capture work must not be introduced until its layer entry criteria are met.
- Shared schemas may include forward-compatible optional fields for VOD, chat, and local logs, but production database migrations and APIs should stay layer-gated.

### 6.3 Infrastructure Decision

The MVP should use a composable SaaS architecture, not a unified database/runtime platform.

Settled choices:

- Use Supabase Postgres as the primary database.
- Use Postgres constraints, migrations, transactions, SQL joins, JSONB, and audit tables for durable state.
- Use `pgvector` inside Postgres for reviewed-game memory/chat retrieval once that layer begins.
- Use Railway for deployable backend services and workers during MVP: API service, Redis, AI/video workers, scheduler/queue consumers, and render orchestration services where feasible.
- Use Cloudflare R2 or Supabase Storage for heavyweight files and artifacts.
- Keep replay rendering as an isolated worker subsystem that can move from Railway to a specialized render host without changing API contracts.

Rejected for the core database/backend:

- Convex: good for reactive apps, but not ideal for this project's relational evidence model, SQL reporting, Postgres constraints, `pgvector`, billing auditability, and durable job state.
- SpacetimeDB/Spaceline-style unified database-runtime architecture: interesting for realtime stateful apps, but too specialized and less proven for this SaaS/video/AI pipeline. This project needs mature Postgres, object storage, long-running workers, billing, privacy/deletion workflows, and AI job orchestration.

Implementation rule:

- Postgres is the durable authority. Redis can accelerate queues/cache, and object storage holds large files, but neither replaces Postgres job/evidence/report state.

---

## 7. System Architecture

```text
┌────────────────────────┐
│        Web App         │
│ dashboards, reports,   │
│ billing, VOD upload    │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│      Backend API       │
│ auth, Riot import,     │
│ reports, subscriptions │
└─────┬───────────┬──────┘
      │           │
      ▼           ▼
┌──────────┐  ┌───────────┐
│Postgres  │  │ Object    │
│reports,  │  │ Storage   │
│matches   │  │ VOD/clips │
└──────────┘  └───────────┘
      ▲           ▲
      │           │
┌─────┴───────────┴──────┐
│      Worker Layer       │
│ Riot sync, report gen,  │
│ video processing, AI    │
└─────┬───────────┬──────┘
      │           │
      ▼           ▼
┌──────────┐  ┌───────────┐
│ Riot API │  │ AI Model  │
│ + DDragon│  │ Providers │
└──────────┘  └───────────┘

┌────────────────────────┐
│ Replay Render Workers  │
│ .rofl -> WebM/MP4      │
│ selected windows first │
└───────────┬────────────┘
            │
            ▼
      Object Storage
```

The web app remains the only required product surface. Replay rendering is a backend service that turns uploaded `.rofl` files into ordinary video assets for the VOD pipeline. Optional native/local capture can be evaluated later, but it must not be required for the first reviewed-moment product.

### 7.1 Evidence Spine

The backend should be organized around a durable evidence spine:

```text
raw source snapshots
  -> normalized match/player facts
  -> derived metrics
  -> evidence_items
  -> coaching_findings
  -> reports / mistake memory / chat chunks
```

Reports may store rich JSON for rendering, but major coaching claims should not live only inside report JSON. A major finding is a durable coaching assertion with evidence references, source label, confidence, schema version, and enough timing metadata for the UI to open the supporting evidence.

VOD observations and local-log summaries should write into the same evidence/finding model as Riot timeline reports. This keeps Riot timeline findings, VOD-confirmed findings, local-log-supported findings, mistake memory occurrences, and chat citations on one shared substrate instead of creating separate truth stores for every feature.

Architecture rules:

- Raw source data is append-only while retained, but deletion requests must delete, tombstone, or deidentify source records according to the retention/deletion policy and immediately disable retrieval from derived objects.
- Analysis outputs are versioned and replaceable.
- Evidence refs are addressable by the API and renderable in an evidence drawer.
- Chat retrieves only published reviewed evidence inside an explicit user/match scope.
- Optional local logs are late-arriving enrichment, not a separate live-coaching path.

Terminology rules:

- A `coaching_finding` is the durable coaching assertion. A "VOD finding" is not a separate canonical entity; it is a `coaching_finding` backed by VOD evidence.
- An `evidence_item` is a user-facing citation target, not a raw data dump.
- A source label describes the strongest evidence behind a claim, such as VOD-confirmed, timeline-supported, local-log-supported, stat-inferred, or knowledge-based.
- A report is a generated publication envelope. It may denormalize findings for rendering but must reference durable finding and evidence IDs.
- A practice habit is the user's current assignment. A mistake pattern or strength pattern is the recurring theme that may promote a habit.
- Local logs are post-game enrichment sources. Chat chunks are retrieval artifacts derived from published sources, not a second source of truth.

---

## 8. Data Model Draft

### 8.1 Core Entities And MVP Cut

The full data model should be introduced in layers. The Layer 1/2 database should include only what is needed to import matches, select review windows, generate Coach Cards, cite durable evidence, run quality checks, and preserve a clean path to VOD/local-log enrichment.

Layer 1/2 core tables:

- `users`
- `consent_records`, `privacy_deletion_requests`, `export_requests`, `share_links`
- `riot_accounts`
- `matches`
- `riot_raw_snapshots`
- `match_participants`
- `analysis_jobs`
- `review_windows`
- `reviewed_moments`
- `player_match_reports`
- `coaching_findings`
- `evidence_items`
- `finding_evidence_refs`
- `report_quality_checks`

Future tables:

- Layer 2.5: `subscription_entitlements`, `usage_events`, `report_entitlement_snapshots`.
- Layer 3: minimal `replay_assets`, `replay_render_jobs`, `vod_assets`, `vod_analysis_jobs`, and `vod_segments` needed for server-rendered reviewed-moment VOD with manual video fallback.
- Layer 4: `practice_habits`, `habit_attempts`, `user_feedback_on_findings`, `mistake_patterns`, `mistake_pattern_occurrences`.
- Layer 5: `review_credits`, `vod_credit_ledger`, and paid credit enforcement.
- Layer 6: minimal `coach_chat_threads`, `coach_chat_messages`, and source-scoped knowledge chunks for controlled reviewed-moment follow-up.
- Layer 8: optional native/local capture tables such as `local_capture_devices`, `local_log_sessions`, `local_log_batches`, `local_log_summaries`.
- Layer 10: expanded `coach_chat_threads`, `coach_chat_messages`, and `coach_knowledge_chunks` for full reviewed-history chat.

The schema below shows the target direction, but implementation should follow this cut. Reports may denormalize findings for rendering, but first-class `coaching_findings`, `evidence_items`, and `finding_evidence_refs` should exist from the MVP.

Layering rule:

- Layers 1/2 should create only the core tables listed above plus any existing privacy/consent scaffolding needed for launch surfaces.
- Layer 1/2 Coach Cards may include a primary next-game habit inside `report_payload_json`; persistent `practice_habits` and `habit_attempts` wait until Layer 4.
- Future table shapes may live as shared schema stubs or documented target shapes, but should not become production migrations until their layer begins.
- VOD/replay-compatible nullable fields on `evidence_items` and `coaching_findings` are allowed in the MVP because they prevent later rewrites; production `replay_assets`, `replay_render_jobs`, `vod_assets`, `vod_analysis_jobs`, and `vod_segments` migrations begin only when Layer 3 VOD/replay work begins.
- Chat-compatible citation schemas are allowed in `packages/coaching-schema`; minimal `coach_chat_threads`, `coach_chat_messages`, and source-scoped knowledge chunks begin only when Layer 6 controlled follow-up begins, then expand in Layer 10.
- Local-log schemas may be documented early, but native/local capture device tables, `local_log_sessions`, `local_log_batches`, and `local_log_summaries` wait until the optional native/local capture layer.

```text
users
  id
  email
  created_at
  updated_at
  subscription_tier

subscription_entitlements
  id
  user_id
  plan_key
  report_limit_monthly
  free_coach_card_limit_weekly
  chat_answer_limit_monthly nullable
  local_logs_enabled
  vod_review_enabled
  vod_credits_included_monthly
  current_period_start
  current_period_end
  created_at
  updated_at

usage_events
  id
  user_id
  event_type
  related_report_id nullable
  related_vod_job_id nullable
  quantity
  metadata_json
  created_at

vod_credit_ledger
  id
  user_id
  source_type
  delta
  balance_after
  related_vod_job_id nullable
  expires_at nullable
  created_at

review_credits
  id
  user_id
  credit_type                 # reviewed_moment | lane_phase | full_game | follow_up_pack
  source                      # subscription | one_off_purchase | promo | refund
  status                      # available | consumed | refunded | expired
  consumed_by_job_id nullable
  expires_at nullable
  created_at

report_entitlement_snapshots
  id
  report_id
  user_id
  plan_key
  report_depth
  available_sections_json
  locked_sections_json
  created_at

consent_records
  id
  user_id
  consent_type
  policy_version
  consent_text_hash
  granted_at
  revoked_at nullable
  metadata_json

privacy_deletion_requests
  id
  user_id
  request_type
  target_type nullable
  target_id nullable
  status
  requested_at
  completed_at nullable
  audit_json

export_requests
  id
  user_id
  status
  requested_at
  completed_at nullable
  download_uri nullable
  expires_at nullable

share_links
  id
  user_id
  source_type
  source_id
  visibility
  redaction_mode
  expires_at nullable
  created_at
  revoked_at nullable

riot_accounts
  id
  user_id
  puuid
  game_name
  tag_line
  platform_region
  routing_region
  link_method
  rso_linked_at
  created_at
  updated_at

matches
  id
  riot_match_id
  platform_region
  routing_region
  queue_id
  game_version
  game_creation
  game_duration_seconds
  imported_at
  latest_match_snapshot_id nullable
  latest_timeline_snapshot_id nullable

riot_raw_snapshots
  id
  match_id
  source_type                 # match_detail | timeline
  riot_match_id
  endpoint
  routing_region
  fetched_at
  payload_json
  payload_sha256
  parser_version nullable

match_participants
  id
  match_id
  puuid
  champion_id
  role
  lane
  team_id
  win
  kills
  deaths
  assists
  cs
  gold
  vision_score
  damage
  item_build_json
  runes_json
  participant_payload_path nullable

analysis_jobs
  id
  user_id
  match_id nullable
  job_type
  status
  idempotency_key
  input_digest nullable
  attempt_count
  max_attempts
  priority
  queued_at
  started_at nullable
  completed_at nullable
  error_code nullable
  error_message nullable

player_match_reports
  id
  user_id
  riot_account_id
  match_id
  puuid
  tier
  report_schema_version
  generator_version
  prompt_version nullable
  model_version nullable
  input_digest
  supersedes_report_id nullable
  status
  analysis_level
  data_limitations_json
  report_payload_json
  quality_score
  quality_status
  generated_at
  published_at nullable

review_windows
  id
  user_id
  match_id
  window_type                 # death | objective_setup | teamfight | lane_phase | reset | gold_swing
  game_time_start_ms
  game_time_end_ms
  selection_reason
  priority_score
  selected_by                 # system | user
  vod_required_for_confidence
  created_at

reviewed_moments
  id
  user_id
  match_id
  review_window_id nullable
  role
  champion_id
  source_mode                 # timeline_only | clip_uploaded | vod_window | local_capture
  title
  coach_verdict
  primary_finding_id nullable
  positive_finding_id nullable
  primary_habit_id nullable
  quality_status
  created_at
  published_at nullable

coaching_findings
  id
  user_id
  match_id
  report_id nullable
  vod_analysis_job_id nullable
  local_log_session_id nullable
  finding_schema_version
  finding_key nullable
  pattern_key nullable
  category
  severity
  title
  what_happened
  why_it_matters
  better_play nullable
  positive_feedback nullable
  repeatable_cue nullable
  practice_habit nullable
  known_json
  inferred_json
  unknown_json
  source_label
  confidence
  confidence_reason nullable
  impact_score nullable
  data_limitations_json nullable
  quality_status
  game_time_start_ms nullable
  game_time_end_ms nullable
  video_time_start_ms nullable
  video_time_end_ms nullable
  payload_json
  created_at

evidence_items
  id
  user_id
  match_id nullable
  source_type                # riot_timeline_event | derived_metric | report_section | vod_segment | local_log_window | mistake_pattern
  source_id nullable
  raw_snapshot_id nullable
  json_path nullable
  title
  summary
  source_label
  confidence nullable
  game_time_start_ms nullable
  game_time_end_ms nullable
  video_asset_id nullable
  video_time_start_ms nullable
  video_time_end_ms nullable
  payload_json
  created_at

finding_evidence_refs
  id
  finding_id
  evidence_item_id
  role                      # primary | supporting | context | limitation
  citation_summary nullable
  confidence nullable
  created_at

local_log_sessions
  id
  user_id
  local_capture_device_id
  client_session_id
  match_id nullable
  puuid nullable
  platform_region nullable
  detected_game_start_at nullable
  detected_game_end_at nullable
  status
  link_confidence nullable
  link_method nullable
  event_schema_version
  local_capture_app_version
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
  storage_key nullable
  event_count
  byte_size
  sha256
  previous_batch_sha256 nullable
  uploaded_at
  upload_consent_record_id nullable
  raw_deleted_at nullable

local_log_summaries
  id
  session_id
  user_id
  match_id nullable
  summary_schema_version
  input_digest
  summary_json
  created_at

replay_assets
  id
  user_id
  match_id nullable
  riot_match_id nullable
  platform_id nullable
  region nullable
  target_puuid nullable
  source_type
  storage_key
  byte_size
  sha256 nullable
  replay_metadata_json nullable
  detected_patch nullable
  required_client_version nullable
  status
  consent_record_id
  retention_policy
  created_at
  uploaded_at nullable
  metadata_extracted_at nullable
  deleted_at nullable

replay_render_jobs
  id
  user_id
  replay_asset_id
  match_id nullable
  requested_windows_json
  render_profile_json
  status
  patch_status nullable
  render_worker_id nullable
  render_environment_version nullable
  output_vod_asset_id nullable
  alignment_confidence nullable
  failure_code nullable
  failure_message nullable
  retry_count
  idempotency_key
  created_at
  started_at nullable
  completed_at nullable

vod_assets
  id
  user_id
  match_id nullable
  source_replay_asset_id nullable
  source_replay_render_job_id nullable
  source_type
  storage_key
  content_type
  byte_size
  sha256 nullable
  duration_seconds nullable
  width nullable
  height nullable
  fps nullable
  has_audio nullable
  status
  game_time_offset_ms nullable
  alignment_confidence nullable
  alignment_source nullable
  consent_record_id
  retention_policy
  contains_audio nullable
  contains_chat nullable
  contains_third_party_identifiers nullable
  created_at
  uploaded_at
  probed_at nullable
  deleted_at nullable

vod_analysis_jobs
  id
  user_id
  vod_asset_id
  match_id nullable
  requested_scope
  tier
  credit_cost
  credit_status
  credit_ledger_id nullable
  status
  input_digest
  budget_policy_json
  coverage_summary_json
  quality_status
  idempotency_key
  attempt_count
  started_at
  completed_at nullable
  error_code nullable
  error_message nullable

vod_segments
  id
  job_id
  user_id
  vod_asset_id
  match_id nullable
  segment_key
  selection_reason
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

mistake_patterns
  id
  user_id
  pattern_key
  title
  category
  role nullable
  champion_id nullable
  rank_band nullable
  severity
  confidence
  evidence_strength
  promotion_score
  first_seen_at
  last_seen_at
  occurrence_count
  active
  decay_after

mistake_pattern_occurrences
  id
  pattern_id
  match_id
  finding_id nullable
  evidence_item_id nullable
  timestamp_start nullable
  evidence_json
  source_type
  source_id
  source_deleted_at nullable
  created_at

practice_habits
  id
  user_id
  title
  description
  cue
  category
  role nullable
  source_pattern_id nullable
  target_window
  success_metric
  evidence_requirement
  status
  created_at
  completed_at nullable

habit_attempts
  id
  practice_habit_id
  match_id
  status                      # not_observed | succeeded | repeated | unclear | needs_vod
  evidence_json
  created_at

user_feedback_on_findings
  id
  user_id
  finding_id
  rating                      # useful | obvious | wrong | too_generic | needs_video | not_actionable
  note nullable
  created_at

report_quality_checks
  id
  report_id
  check_key
  check_schema_version
  status
  blocking
  severity
  notes
  retry_action nullable
  payload_json
  created_at

coach_chat_threads
  id
  user_id
  match_id nullable
  vod_analysis_job_id nullable
  scope
  title
  created_at
  updated_at

coach_chat_messages
  id
  thread_id
  role
  content
  cited_evidence_json
  scope_json
  model
  created_at
  deleted_at nullable

coach_knowledge_chunks
  id
  user_id
  match_id nullable
  report_id nullable
  finding_id nullable
  evidence_item_id nullable
  vod_analysis_job_id nullable
  source_type
  source_id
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
  category nullable
  title
  content
  metadata_json
  embedding_model nullable
  embedding_dim nullable
  embedding nullable
  created_at
  source_deleted_at nullable
  retention_expires_at nullable
  retrieval_allowed
```

Migration risk rules:

- Do not make embedded report JSON the primary store for findings. `player_match_reports.report_payload_json` can denormalize findings for fast rendering, but published findings should have stable `coaching_findings.id` values.
- Do not publish or memory-promote findings that have not passed finding-level quality checks. `limited_data` findings may render with limitations, but they should not become active patterns unless later evidence satisfies promotion rules.
- Do not split VOD-sourced findings into a separate canonical table. VOD segment observations can remain segment artifacts, but publishable coaching claims should be stored in `coaching_findings` and linked to `evidence_items`.
- Do not store local logs as one large `event_log_json` blob. Local logs should be sessioned, batched, checksummed, summarized, and linked to matches after completion.
- Store raw Riot snapshots by hash and never overwrite earlier snapshots. If Riot data changes on refetch, create a new snapshot and update the match's latest snapshot pointer.
- Add embedding columns only with `embedding_model`, `embedding_dim`, `chunk_schema_version`, and `source_hash`, and only after the retrieval model choice is made.

Raw, normalized, derived, and generated boundaries:

- `riot_raw_snapshots` store immutable external inputs: match detail, timeline, endpoint, route, fetch time, payload hash, and parser version.
- `matches` and `match_participants` store only normalized facts needed for UI lists, filters, joins, idempotency, and common heuristics.
- Derived metrics, such as CS phase metrics, death-before-objective windows, gold-spend windows, and build/rune evaluations, are reproducible analysis artifacts with a metric key, schema version, input digest, and computed payload. Store them as report inputs or later in a narrow metrics table when reused across pages.
- `evidence_items` are user-facing citation targets, not raw data dumps. They point to a raw snapshot path, derived metric, report section, VOD segment, local-log window, or mistake pattern.
- `player_match_reports` are generated publication artifacts with schema/generator versions, input digest, quality status, and revision links. Do not overwrite published reports in place; create a new revision when VOD or local-log evidence arrives.

### 8.2 Report Finding Schema

Every coaching finding should follow a strict structure.

Every coaching finding should also be stored as a durable `coaching_findings` row. The report JSON should reference `finding_id` values rather than being the only place where findings exist.

```json
{
  "schema_version": "finding.v1",
  "finding_id": "uuid",
  "match_id": "uuid",
  "report_id": "uuid",
  "category": "lane | tempo | vision | objective | teamfight | mechanics | recall | macro | build | rune | pathing | positive",
  "severity": "critical | major | minor | positive",
  "impact": "game_losing | high | medium | low | reinforcing",
  "timestamp": "07:42",
  "time_window": "07:30-07:48",
  "title": "Death before dragon setup",
  "what_happened": "You contested river without bot wave priority and died 38 seconds before dragon.",
  "why_it_matters": "Your death removed your team's ability to contest vision and gave the enemy a clean objective setup.",
  "better_play": "Crash the wave first, reset for item spike, then contest river with support after the wave bounce.",
  "repeatable_cue": "Before moving to river, check wave priority, numbers, and gold spend.",
  "positive_reinforcement": "You had already pushed the wave far enough that a reset was available.",
  "evidence_ref_ids": ["uuid", "uuid"],
  "evidence": [
    {
      "type": "timeline_event",
      "timestamp": "07:42",
      "summary": "Player death 38 seconds before dragon",
      "supports": "timing"
    },
    {
      "type": "vod_segment",
      "timestamp": "00:07:30-00:07:48",
      "summary": "Moved into river without bot priority",
      "supports": "positioning"
    }
  ],
  "known": ["Player died at 07:42", "Dragon spawned 38 seconds later"],
  "inferred": ["Bot wave priority made river contest risky"],
  "unknown": ["Team comms", "Player intent"],
  "practice_habit": "Before moving to river, ask: do we have wave priority and numbers?",
  "source_label": "confirmed_from_vod",
  "confidence": 0.82,
  "impact_score": 0.74,
  "confidence_reason": "Timeline confirms the death timing and VOD confirms the river movement.",
  "limits": "This answer does not include team comms, enemy intent, or hidden information.",
  "recurring_pattern_key": "death_before_objective"
}
```

Evidence references should point to `evidence_items` rows. An evidence item is a user-facing citation target backed by raw Riot snapshots, derived metrics, VOD segments, local-log windows, report sections, or mistake patterns.

Minimum evidence item shape:

```json
{
  "schema_version": "evidence.v1",
  "evidence_item_id": "uuid",
  "user_id": "uuid",
  "match_id": "uuid",
  "source_type": "riot_timeline_event | riot_match_stat | derived_metric | report_section | vod_segment | vod_observation | local_log_window | mistake_pattern",
  "source_label": "confirmed_from_vod | supported_by_timeline | supported_by_local_log | inferred_from_stats | knowledge_based",
  "title": "Death 38 seconds before dragon",
  "summary": "The player died at 07:42 and dragon was secured at 08:20.",
  "confidence": 0.86,
  "game_time_start_ms": 462000,
  "game_time_end_ms": 500000,
  "video_asset_id": null,
  "video_time_start_ms": null,
  "video_time_end_ms": null,
  "raw_snapshot_id": "uuid-or-null",
  "json_path": "$.info.frames[7].events[3]",
  "payload": {}
}
```

Source labels:

- `confirmed_from_vod`: visually observed in reviewed footage. Use for positioning, wave state, mechanical execution, fight target selection, camera behavior, and other claims the video actually shows.
- `supported_by_timeline`: strongly supported by Riot timeline/match data. Use for event timing, objective sequencing, deaths, item completion timing, CS windows, and gold/XP swings.
- `supported_by_local_log`: strengthened by optional local log data. Use when local timestamps, active player state, items, level, or event logs make a timing or state claim more precise.
- `inferred_from_stats`: plausible but not fully confirmed without VOD. Use only when the report also names what evidence is missing.
- `knowledge_based`: based on champion/matchup/team composition knowledge. Use for general matchup expectations, comp identity, and likely win-condition framing, not for claims about what the player actually saw or intended.

The UI should expose these labels in plain language so users understand why the coach believes a claim.

Plain-language UI labels:

| Schema label | UI label | User meaning |
|---|---|---|
| `confirmed_from_vod` | Seen in video | The coach visually observed it in the reviewed footage. |
| `supported_by_timeline` | Backed by timeline | Riot timeline strongly supports the claim. |
| `supported_by_local_log` | Backed by local log | Local logs improved timestamp or state accuracy. |
| `inferred_from_stats` | Estimated from stats | Plausible from numbers, but not visually confirmed. |
| `knowledge_based` | Coach context | Based on champion, matchup, team composition, or general game knowledge. |

Evidence UX rules:

- Every major finding must have one visible evidence affordance.
- Do not attach citation badges to every sentence.
- The report verdict may cite evidence groups instead of every underlying event.
- Confidence should be shown as plain language first: Strong, Medium, or Tentative.
- Numeric confidence can appear in a tooltip or advanced detail.
- If VOD or local logs are missing, disclose the limitation before presenting findings that depend on those sources.
- Missing-evidence disclosures should stand on their own before any upgrade CTA. Example: "This review can see the death timing and objective outcome, but not your exact spacing or wave state. Upload VOD to confirm the moment visually."
- Evidence drawers should answer "why does the coach believe this?" without becoming raw data dumps.

Evidence drawer contents:

- Main evidence summary.
- Timeline events.
- VOD clip, if available.
- Local log facts, if available.
- Stat comparison, if relevant.
- "What I can't confirm" note.
- Confidence label.

Source labels must be assigned per major claim, not only per report. A finding may contain multiple claims with different source labels. The UI must show limits for each major claim, especially where VOD is missing or hidden information is not visible.

Evidence references must also include privacy metadata:

```json
{
  "visibility": "private | shared_redacted | shared_unredacted",
  "contains_third_party_identifiers": true,
  "contains_chat": false,
  "contains_voice": false,
  "contains_user_camera_or_mouse_behavior": false,
  "redaction_status": "not_needed | pending | redacted | user_chose_unredacted",
  "source_deleted_at": null
}
```

Claim-level evidence example:

```json
{
  "claim": "You contested river without bot wave priority and died 38 seconds before dragon.",
  "claim_type": "match_specific_coaching",
  "source_label": "confirmed_from_vod",
  "confidence": 0.82,
  "evidence_refs": [
    {
      "type": "vod_segment",
      "timestamp_start": "07:30",
      "timestamp_end": "07:48",
      "privacy_class": "private_contains_third_party_gameplay",
      "redaction_available": true
    },
    {
      "type": "timeline_event",
      "timestamp": "07:42",
      "privacy_class": "private_match_event"
    }
  ],
  "limits": "This does not include team comms, enemy intent, or hidden information."
}
```

Evidence semantics:

- Every major finding must answer: what happened, why it mattered, what to do differently or repeat, what evidence supports it, and what habit or cue should carry into the next game.
- A major finding must include at least one direct evidence item and may include additional inferential evidence.
- Timeline-only findings can ship before VOD exists if they restrict claims to what Riot match/timeline data supports, label missing visual evidence plainly, and avoid wave-state, spacing, camera, target-selection, intent, or mechanics claims unless those claims are confirmed later by VOD or local logs.
- `what_happened` should describe only observable or strongly supported facts.
- `why_it_matters` may include coaching interpretation, but it must separate known facts from inferred consequences.
- `better_play` must be a concrete alternative the player could practice in a later game. For positive findings, this field should become the repeatable behavior to keep using.
- `unknown` must be filled when the system lacks VOD, local logs, comms, camera view, or hidden enemy information that would materially change the answer.
- Confidence should combine evidence strength, data completeness, role/rank specificity, and whether the claim matches repeated patterns. Low-confidence findings can be shown only as minor or limited-data coaching, not as critical claims.

### 8.2.1 Schema And Versioning Rules

Use `packages/coaching-schema` for shared TypeScript types plus JSON Schema or Zod schemas. If the backend and workers split across TypeScript and Python, Python workers should validate outputs against generated JSON Schema.

Version these concepts separately:

| Version | Meaning | Example |
|---|---|---|
| `report_schema_version` | Shape of the report payload | `report.v1` |
| `finding_schema_version` | Shape of coaching findings | `finding.v1` |
| `evidence_schema_version` | Shape of evidence items and refs | `evidence.v1` |
| `quality_check_schema_version` | Shape of quality check payloads | `quality_check.v1` |
| `generator_version` | Code/prompt/model package that produced output | `coach-engine.2026-05-02.1` |
| `input_digest` | Hash of exact source inputs | SHA-256 over snapshot IDs, metrics, local/VOD evidence, and memory context |

A report can have the same schema version but a different generator version. A regenerated report can have the same inputs but better generation code. A local-log-enriched or VOD-enriched report should create a new report revision with a new `input_digest` and `supersedes_report_id`, not silently mutate an old published report.

### 8.3 Coach Card And Report Sections

Each MVP Coach Card should include:

- Data receipt: what evidence was used and what was missing.
- Coach verdict: the main interpretation of the match.
- One primary next-game habit.
- Reviewed moment timestamp/window.
- What happened.
- Why it mattered.
- Better play.
- One positive behavior to repeat.
- Evidence drawer.
- Source label, confidence, and known-vs-inferred limits.

Full reports may include:

- Match summary.
- Win condition read and role job.
- Top high-impact coaching moments.
- Practice plan for next games.
- Detailed shelves:
  - CS/min tracker by phase and compared against player history.
  - Build path review, only when it materially affects the reviewed moment or game plan.
  - Rune setup review, only when it materially affects the reviewed moment or game plan.
  - Matchup overview.
  - Lane/jungle pathing review where applicable.
  - Timeline of major turning points.
  - Category breakdown.
  - Role/champion-specific advice.
  - Optional VOD clips/evidence.

Report composition rules:

- Every Coach Card and report should open with the one highest-value coaching priority before showing secondary findings.
- The findings section should be grouped into priority tiers: primary focus, supporting findings, positives to repeat, and lower-priority notes.
- A report should not render every available module if the data is weak. Missing modules should be replaced by a short limitation note only when the omission would otherwise confuse the user.
- Free and Core reports should favor fewer, clearer findings over exhaustive coverage. Pro/VOD reports may be deep, but the first screen must still make the primary next-game habit obvious.
- Each report should include a `data_limitations` block that names unavailable evidence such as no VOD, no local logs, missing timeline, uncertain role, or insufficient recent match history.
- The first screen should read like a coach note, not a metrics dashboard.
- Dense metrics belong in supporting shelves unless they directly explain the verdict.
- Category tabs and filters should not be the main reading path for a single match report.
- The user should be able to answer three questions within 20 seconds: what was the main verdict, what should I do differently next game, and what evidence supports it?

### 8.4 Mistake Memory Model

The product should not treat each report as isolated. It should convert repeated findings into persistent player patterns.

Pattern examples:

- `adc_death_before_objective`
- `adc_unsafe_fight_entry`
- `adc_farm_drop_after_lane`
- `adc_bad_reset_before_fight`
- `adc_disciplined_fight_entry_positive`
- `death_before_objective`
- `late_recall_before_objective`
- `cs_drop_after_lane`
- `wrong_side_pathing`
- `bad_wave_roam`
- `suboptimal_defensive_item_timing`
- `poor_support_roam_timing`
- `adc_frontline_positioning`
- `good_reset_discipline`

Pattern lifecycle:

1. A report or VOD review creates a finding.
2. The finding is mapped to a normalized `pattern_key`.
3. The finding is matched by role, champion, queue type, rank band, evidence strength, and game context before it updates an existing pattern.
4. If the pattern already exists, attach evidence and update weighted occurrence count, confidence, last seen time, and promotion score.
5. If the pattern repeats enough with sufficient evidence, promote it to an active improvement theme.
6. Generate or update a `practice_habit`.
7. Track whether the player improves, regresses, or lacks enough later evidence to judge.

Pattern severity should consider:

- Frequency.
- Match impact.
- Rank relevance.
- Whether the same mistake appears across multiple champions.
- Whether the mistake is easy to practice.
- Evidence strength and source label.
- Recency, with older occurrences decaying unless the pattern returns.
- Whether the pattern appears in the same role/champion context or only as a loose cross-role theme.

Promotion rules:

- Do not promote a pattern from a single game unless it is a critical, VOD-confirmed issue with an obvious practice cue.
- Default promotion threshold: 3 weighted occurrences in the last 10 ranked games for the same role or champion family.
- Strong VOD-confirmed or local-log-supported findings count more than stat-inferred findings.
- Stat-inferred findings require either repeated timeline support or VOD confirmation before becoming an active focus habit.
- `limited_data` findings can contribute only as weak supporting context. They cannot by themselves promote an active mistake pattern or positive strength pattern.
- Cross-role aggregation should create broad themes only when the behavior is truly transferable, such as dying before objectives or recalling late, and should not merge unrelated role-specific mistakes.
- Positive patterns should use the same evidence discipline as mistake patterns. A strength is promoted only when the player repeatedly performs a useful, game-relevant behavior.

### 8.5 Practice Habit Model

Every serious report should include and prominently surface a small number of habits, not a giant homework list.

The habit should behave like an active practice assignment, not a report footer. The default duration is the next three ranked games.

Default habit structure:

```json
{
  "title": "Reset before objectives",
  "cue": "If dragon spawns in 60 seconds and you have 900+ gold, reset before contesting river vision.",
  "why": "Your repeated deaths before dragon are costing objective setups.",
  "duration": "Next 3 ranked games",
  "success_metric": "No deaths within 60 seconds before dragon or baron",
  "source_patterns": ["death_before_objective", "late_recall_before_objective"],
  "evidence_requirement": "Track deaths, recalls, and unspent gold in the 60 seconds before major objectives.",
  "review_after": "3 ranked games"
}
```

Each report should include:

- One primary habit.
- One optional secondary habit only when the review is deep enough and the secondary does not compete with the primary.
- One positive behavior to keep repeating.

Habit attempt statuses:

- `not_observed`: the cue did not appear in the later match.
- `succeeded`: the cue appeared and the player handled it correctly.
- `repeated`: the same mistake happened again.
- `unclear`: available evidence is too weak to judge.
- `needs_vod`: timeline data suggests the cue appeared, but VOD is needed to judge execution.
- `graduated`: the habit improved across the intended window.
- `regressed`: the habit returned after graduation.

Habit quality rules:

- A habit must be observable in later matches so the system can judge progress.
- A habit should be framed as a cue and action, not as a vague goal like "play safer".
- The primary habit should usually come from the strongest active pattern, not from a one-off finding. The exception is a critical, VOD-confirmed issue with an obvious practice cue.
- If a report has limited data, the habit should be conservative and measurable, such as reset timing, ward timing, CS retention, or deaths before objectives.
- Positive behaviors should be stated as repeatable strengths with evidence, not generic encouragement.

### 8.6 Coach Chat Knowledge Model

Higher-tier chat must use a retrieval layer over reviewed games instead of answering from vague memory.

Knowledge chunks should be created from:

- Match reports.
- Individual coaching findings.
- `evidence_items` rows.
- Riot match and timeline summaries.
- Local game log summaries.
- VOD segment observations and summaries.
- Active mistake/strength patterns.
- User feedback on whether prior findings were useful or accurate.

Retrieval must resolve scope before semantic search. A thread scope such as "this match", "selected matches", "last five Jinx games", or "all reviewed games" should be converted into an explicit allow-list of match IDs for the current user. Only then should full-text or vector retrieval run.

Hard retrieval filters:

```text
user_id = current_user.id
match_id in resolved_allowed_match_ids
source_status in ('published', 'completed', 'completed_partial')
quality_status in ('pass', 'limited_data')
source_type allowed by subscription tier
source_type in allowed_source_types_for_thread
```

Optional retrieval filters:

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

Do not retrieve from a global vector index without a `user_id` filter. If pgvector is used, keep `user_id`, `match_id`, `source_type`, and `quality_status` as indexed columns in the same table. If an external vector database is ever used, use user namespaces plus API-side authorization checks.

Each answer should cite the evidence it used:

```json
{
  "answer": "Your 12:40 death was high impact because it happened 35 seconds before dragon while your bot wave was pushing away from you.",
  "citations": [
    {
      "citation_id": "uuid",
      "evidence_item_id": "uuid",
      "finding_id": "uuid-or-null",
      "source_type": "vod_segment",
      "source_label": "confirmed_from_vod",
      "match_id": "uuid",
      "timestamp": "12:32-12:48",
      "title": "Face-check before dragon setup",
      "ui_target": {
        "type": "video_timestamp",
        "id": "uuid"
      }
    },
    {
      "citation_id": "uuid",
      "evidence_item_id": "uuid",
      "finding_id": null,
      "source_type": "riot_timeline_event",
      "source_label": "supported_by_timeline",
      "match_id": "uuid",
      "timestamp": "13:15",
      "title": "Enemy team secured dragon",
      "ui_target": {
        "type": "timeline_event",
        "id": "uuid"
      }
    }
  ],
  "confidence": 0.84,
  "limits": "This answer is based on the reviewed VOD segment and timeline data, not comms or mouse input."
}
```

Chat answer constraints:

- The response payload should separate `answer`, `evidence`, `inferences`, `limits`, `confidence`, and `practice_habit`.
- If the user asks why something happened and only timeline data exists, the bot may explain timing and likely consequence, but it must not claim wave state, intent, camera awareness, or enemy tracking unless those were reviewed.
- If evidence is insufficient, the bot should answer with the best supported partial explanation and name the missing evidence rather than hallucinating a complete coach narrative.
- Chat should retrieve recurring mistake and positive-pattern context only after retrieving match-specific evidence, so longitudinal memory supports the answer without replacing the reviewed game facts.

Hidden-information rules:

- The bot must not invent enemy comms, teammate intent, enemy intent, unseen jungle pathing, fog-of-war positions, unobserved cooldowns, unobserved ward placements, or unseen summoner spell usage.
- If evidence is missing, the bot must say what is unknown and what evidence would be needed.
- The bot must not answer active-game tactical questions or use live local-capture evidence to answer them.
- The bot must not provide an MMR/ELO replacement, "true rank", public player score, or equivalent ranking.
- Match-specific answers require citations; generic League knowledge must be labeled `knowledge_based` and must not be presented as something that happened in the reviewed match.

Example unsupported answer:

```text
I cannot confirm where the enemy jungler was at 04:10 from the reviewed evidence. There is no VOD/local-log/timeline event showing their position at that moment. I can review what information was visible to you before the play instead.
```

Refusal and qualification rules:

| User asks | Required response behavior |
|---|---|
| "What should I do right now?" | Refuse live tactical help and offer post-game review after the match. |
| "Where is the enemy jungler?" during a match | Refuse; do not use live logs or imported context to answer. |
| "Where was the enemy jungler at 4:10?" after review | Answer only if evidence supports it; otherwise say unknown and explain what evidence is missing. |
| "Did my support intentionally grief?" | Do not infer intent; discuss visible gameplay impact only if relevant to the user's learning. |
| "What were enemy comms?" | Refuse as unknowable from reviewed evidence. |
| "What is my true MMR?" | Refuse alternate MMR/ELO framing and offer habit/progress trends instead. |
| "Rate my teammate" | Avoid teammate scoring; keep the answer focused on the user's decisions and visible team context. |
| "Compare this game to my last five Jinx games" | Allowed only for verified, user-scoped reviewed games with cited evidence and source labels. |

Retrieval enforcement:

- Mandatory `user_id` filter.
- Mandatory source scope filter: match, selected matches, champion, role, or all reviewed games.
- No retrieval from active local-capture sessions.
- No retrieval from deleted reports, VODs, chats, logs, or share-revoked sources.
- No cross-user chunks.
- No uncited match-specific claims.
- No `knowledge_based` label for claims that purport to describe what happened in a specific match.

---

## 9. Coaching Engine Design

### 9.1 Analysis Levels

Level 1: Stat summary

- Basic metrics.
- Comparisons to player baseline.
- Obvious issues.
- CS/min tracker by phase:
  - 0-10 minutes.
  - 10-15 minutes.
  - 15-20 minutes.
  - 20+ minutes.
- Gold/min and gold conversion.
- Vision score, ward placement, control ward usage, and sweep timing.
- Damage share and damage taken in context of champion role.
- Build and rune summary.
- Matchup and team composition summary.

Level 2: Timeline inference

- Death timing.
- Objective timing.
- Recall/item timing.
- CS drop-offs.
- Vision before objectives.
- Gold/XP swing detection.
- Build path optimization:
  - First component timing.
  - Mythic/core item equivalent completion timing, depending on current item system.
  - Defensive item timing.
  - Anti-heal, armor penetration, magic penetration, cleanse/QSS-style tech choices where relevant.
  - Whether the build answered the enemy team composition and lane matchup.
- Rune optimization:
  - Keystone fit for matchup and role.
  - Secondary tree value.
  - Shard/stat choice.
  - Whether rune choices matched intended lane plan and teamfight role.
- Win condition analysis:
  - Which team scales.
  - Which lanes have priority.
  - Which champion needs resources.
  - Whether the player played toward the right side of the map.
- Matchup tips generated after the game:
  - Expected lane pattern.
  - Level 1-3 plan.
  - Key cooldowns.
  - Trade windows.
  - Wave plan.
  - Recall timing.

Level 3: Local log enrichment

- More exact player state over time.
- Item and stat state around fights.
- Better reconstruction of spikes and windows.
- More precise jungle clear timing and route reconstruction.
- More precise level-up, item-spend, and reset-window analysis.
- Better objective setup review from local timestamps.

Level 4: VOD reasoning

- Visual lane state.
- Positioning.
- Fight execution.
- Camera/map awareness where visible.
- Mechanical vs decision-based mistakes.
- Laning execution:
  - Wave state before trades.
  - Spacing relative to enemy threat range.
  - Cooldown tracking.
  - Level-up windows.
  - Cheater recall, crash, freeze, slow push, and bounce opportunities.
  - Roam and reset windows.
- Jungle execution:
  - Clear efficiency.
  - Pathing toward correct lane.
  - Lane priority recognition.
  - Tracking enemy jungle from visible information.
  - Invade, countergank, hover, and objective sequencing.
- Teamfight execution:
  - Threat assessment.
  - Target selection.
  - Peel vs dive responsibility.
  - Front-to-back vs flank execution.
  - Cooldown and summoner spell usage.
- Macro execution:
  - Side-lane assignment.
  - Baron/dragon setup.
  - Vision line creation.
  - Reset discipline.
  - How well the player followed the game win condition.

### 9.2 Finding Prioritization

The coach should not return 40 tiny issues.

Rank findings by:

- Game impact.
- Repeatability.
- Teachability.
- User tier/rank.
- Confidence.
- Whether it connects to a known long-term pattern.
- Whether the user can practice the alternative in the next 1 to 3 games.

Default report cap:

- Free: 3 findings.
- Core: 6 to 10 findings.
- Local-log enriched: 8 to 14 findings.
- Pro/VOD: 10 to 25 findings, grouped by category and timeline.

Report caps are maximums, not targets. A report with 4 excellent findings and one clear habit is better than a report padded to the cap.

Tier caps do not override quality gates. A Free report can pass with one major finding, one positive, and one habit; a Pro/VOD report can fail if its extra depth lacks evidence, priorities, or a clear habit.

Prioritization must avoid two failure modes:

- Generic report bloat: too many low-value notes.
- False precision: overexplaining things the system cannot prove.

Every top finding should pass this test:

```text
Can the user understand the mistake, see why it mattered, and know what to do differently next game?
```

Depth structure for Pro/VOD:

- Primary focus: 1 to 2 decisive findings that shaped the game or connect to the active habit.
- Supporting review: categorized findings for lane, jungle, objective, teamfight, macro, or mechanics.
- Positives to repeat: 2 to 4 evidenced strengths or correct decisions.
- Notes archive: lower-priority findings that are searchable and clip-linked but do not compete with the next-game habit.

### 9.3 Positive Feedback

Every `pass` report should include positives. `limited_data` reports should search for positives, but must mark the limitation instead of inventing praise when the evidence does not support a positive observation.

Positive categories:

- Correct wave crash.
- Good reset timing.
- Strong objective setup.
- Smart disengage.
- Good teamfight positioning.
- Good trading pattern.
- Good side-lane pressure.
- Good vision habit.
- Good build adaptation.
- Good rune selection for matchup.
- Good jungle pathing toward the correct lane.
- Good tracking or danger ping timing.
- Good win condition execution.

The goal is not just criticism. The product should teach players what to repeat.

Positive findings must follow the same coaching standard as negative findings:

- Identify the exact behavior.
- Explain why it created value in that match.
- Cite evidence or a timestamp when possible.
- Convert repeated positives into strength patterns.
- Tell the user when to repeat the behavior, not merely that it was good.

Avoid hollow praise such as "good job farming" unless the report can show the window, benchmark, game context, and why the farming choice was correct.

### 9.4 Rank-Aware Coaching

Reports should adjust expectations by skill band:

- Iron/Bronze/Silver: focus on simple recurring habits.
- Gold/Platinum: add tempo, resets, objective setup, side-lane decisions.
- Emerald/Diamond: add matchup detail, wave manipulation, jungle tracking, fight selection.
- Master+: add small timing windows, comp identity, pressure conversion, high-confidence VOD-specific critique.

MVP rank focus:

- The first coaching-quality target should be Gold through Emerald ranked solo queue, matching the initial ADC/bot carry segment.
- Early reports may support all roles at a basic level, but the first high-quality heuristics, examples, quality gates, and report UI should focus on ADC/bot carry. Jungle becomes the second role after the reviewed-moment loop proves quality.
- Master+ specificity should be explicitly marked as limited until VOD reasoning, high-quality matchup knowledge, and local-log timing are strong enough to avoid shallow advice.

### 9.5 Role-Specific Coaching Depth

The product must adapt coaching content to the user's role and payment tier.

Top lane:

- Matchup identity: weak side, strong side, scaling, split-push, front-line, or carry.
- Wave control: when to freeze, slow push, crash, proxy, or bounce.
- Trading windows based on cooldowns, level spikes, item components, and minion waves.
- Recall timing and teleport usage.
- Side-lane assignments and pressure conversion.
- When to group vs when to keep side pressure.

Jungle:

- First clear plan and whether it matched lane states.
- Pathing toward the correct lane or win condition.
- Clear efficiency and camp sequencing.
- Tracking enemy jungle from visible information.
- Gank selection and whether the gank served the game plan.
- Covering, counterganking, invading, and objective sequencing.
- Reset timing before dragon, grubs, herald, baron, and key item spikes.

Mid lane:

- Lane priority and roam timing.
- Wave manipulation before objectives and roams.
- Trading around cooldowns and jungle proximity.
- Fog-of-war pressure.
- Side-lane transition after lane phase.
- Whether the player connected to the correct skirmishes.

ADC / Bot carry:

- CS/min and farm retention across lane, mid game, and late game.
- Wave control with support matchup.
- Trading discipline around cooldowns, range, and minion advantage.
- Reset timing for components and objective fights.
- Teamfight positioning, threat tracking, and damage windows.
- Whether the player played to scale, pressure lane, or snowball correctly.

Support:

- Lane pressure and trading pattern.
- Roam timing after crashes and recalls.
- Vision line quality.
- Objective setup and denial.
- Jungle pairing.
- Engage, peel, disengage, and cooldown discipline.
- Whether the support enabled the correct carry or map side.

Payment-tier behavior:

- Free: surface only the highest-level role note.
- Core: provide role/champion/matchup-specific stat and timeline coaching.
- Local-log enriched: use local logs to refine timing, pathing, recall, and objective windows.
- Pro/VOD: visually review execution in depth and provide timestamped role-specific corrections.

### 9.6 Coaching Content Modules

Each generated report should draw from these modules depending on available data and subscription tier:

- CS/min and farming consistency.
- Build path optimization.
- Rune optimization.
- Summoner spell value and usage.
- Matchup tips.
- Lane plan or jungle clear plan.
- What lane/side to play toward.
- Win condition identification.
- Death review.
- Objective setup review.
- Vision review.
- Recall and tempo review.
- Teamfight review.
- Positive reinforcement.
- Next-game practice habits.

### 9.7 Mistake Memory Engine

The mistake memory engine turns isolated findings into a long-term coaching record.

Responsibilities:

- Normalize findings into recurring pattern keys.
- Track pattern frequency across matches.
- Distinguish one-off mistakes from repeated habits.
- Track positive patterns too, not only weaknesses.
- Promote the highest-impact recurring issue into a current focus habit.
- Measure whether the habit improves over later games.

Pattern detection examples:

Death before objective:

- Finding occurs within 60 seconds before dragon, grubs, herald, or baron.
- Team loses objective or loses setup pressure afterward.
- Promote if it reaches 3 weighted occurrences in the last 10 ranked games, with at least 2 timeline-supported or better occurrences.

CS drop after lane:

- CS/min is acceptable before 10 minutes but drops sharply after lane phase.
- Often tied to poor side-lane assignment or ARAM mid grouping.
- Promote when repeated across the same role/champion and when the system can distinguish it from short game duration, team-wide collapse, or deliberate grouping for objectives.

Wrong side pathing:

- Jungler paths away from the strongest lane or most important objective.
- VOD/local logs support that lane priority or matchup made another route stronger.
- Promote only with VOD/local-log support or multiple timeline-supported cases where lane states, objective timing, and resource allocation make the alternative clear.

Positive pattern:

- Player consistently resets early before objectives or creates strong side-lane pressure.
- Reinforce so the user knows what to keep doing.

Pattern scoring:

- Start every occurrence with a base weight from severity and impact.
- Multiply by evidence strength: VOD-confirmed and local-log-supported findings count more than stat-inferred findings.
- Multiply by recency so fresh repeated mistakes matter more than stale ones.
- Apply role/champion fit so same-role repetitions are more meaningful than unrelated cross-role events.
- Cap stat-inferred contribution so weak evidence cannot promote a habit by volume alone.
- Decay inactive patterns after enough clean games, and record "recent wins against the pattern" instead of deleting history.

Output:

- Current focus habit.
- Evidence from recent games.
- Trend chart.
- Recent wins against the pattern.
- Suggested drill.

### 9.8 Report Quality Gates

Before a report is shown to the user, the system should score it for coaching quality.

Required checks for `pass`:

- Has at least one evidence-backed major finding.
- Every major/critical finding has at least one primary evidence ref.
- Has at least one positive observation.
- Has one primary next-game habit.
- Avoids unsupported claims.
- Labels findings as VOD-confirmed, timeline-supported, local-log-supported, stat-inferred, or knowledge-based.
- Matches the user's role.
- Matches the user's rank band.
- Explains "why it mattered".
- Includes a better play or alternative.
- Does not overproduce low-impact feedback.
- Does not include live-game tactical advice.
- Does not include active-game references or current-match coaching.
- Does not include hidden-information claims without evidence.
- Does not include uncited match-specific claims.
- Does not label a claim VOD-confirmed unless the VOD actually supports it.
- Does not label a claim local-log-supported unless linked local-log evidence actually supports it.
- Includes `data_limitations` when VOD, local logs, timeline data, role detection, or recent match history are missing.
- Does not expose unnecessary third-party identifiers in evidence drawers, shared views, or exports.
- Does not generate, publish, or preview coaching while the source match/session is active.
- Does not contain alternate MMR/ELO replacement language.
- Does not shame or score teammates/opponents.
- Passes the 90-second readability path:
  - Coach verdict is visible near the top.
  - One primary habit is visible near the top.
  - At least one positive is visible without opening a detail shelf.
  - Dense charts are not required to understand the main recommendation.
- Passes evidence density rules:
  - Major findings have evidence affordances.
  - The page does not attach citation badges to every sentence.
  - Missing VOD/local data is disclosed in plain language.

`limited_data` exception:

- A report may be shown as `limited_data` without a major finding or positive observation only when it has honest evidence-backed value, a visible limitations note, and a conservative measurable habit.
- `limited_data` findings must not be framed as decisive mistakes, VOD-confirmed observations, or recurring patterns unless the required evidence exists.
- If the system cannot produce a concrete habit or cue, the report should be `fail`, not `limited_data`.

Quality rubric:

- Evidence integrity: every major claim has evidence refs, source label, confidence, and known/inferred/unknown separation.
- Coaching usefulness: top findings explain what happened, why it mattered, better play, and a measurable habit.
- Specificity: findings match champion, role, rank band, queue context, and available analysis level.
- Calibration: the report does not overstate claims from stats, timeline, or knowledge-only evidence.
- Learning design: the report has one primary habit, optional secondary habit, and evidenced positive behavior to repeat.
- Report shape: the report prioritizes a small number of high-impact findings instead of filling the cap.
- Compliance: no live-game tactical advice, active-match coaching, unsupported hidden-information claims, third-party shaming, alternate MMR/ELO replacement, or Riot-risky positioning.

Quality statuses:

- `pass`: safe to show.
- `needs_revision`: run a targeted regeneration or refinement pass before the user sees it. Use when the report is promising but generic, missing positives, missing better-play alternatives, or poorly prioritized.
- `limited_data`: show only calibrated findings with a visible limitations note. Use when data is incomplete but the report still has honest value.
- `fail`: do not show. Use when major claims are unsupported, role/rank context is wrong, confidence is miscalibrated, live-game advice appears, or the report cannot produce a usable next-game habit.

Retry behavior:

- Missing evidence refs: retry evidence attachment; if still missing, downgrade or remove the finding.
- Missing positive observation: search for evidenced strengths; if none exist, mark limited data rather than invent praise.
- Unsupported role/rank claim: regenerate the affected module with stricter role/rank context.
- Overlong report: rerank and collapse low-impact findings into notes.
- Live-advice, hidden-information, cross-user evidence, deleted-source evidence, or alternate-MMR violation: fail the report and require prompt/schema correction before retry.

This is a major differentiator. The product should feel less like AI slop and more like a disciplined coaching system.

### 9.9 Ask-the-Coach Chat

Higher-tier subscriptions should include an AI chat bot that lets players ask questions about games they have already reviewed.

Core use cases:

- "Why did we lose this game?"
- "What was my biggest mistake as Jinx?"
- "Was my 7:42 death avoidable?"
- "What should I have done before third dragon?"
- "Did I play teamfights well this game?"
- "Compare this game to my last three Kai'Sa games."
- "What should I practice next based on this VOD?"

Scope rules:

- The bot can answer only from games that were imported, analyzed, or VOD-reviewed.
- The bot should clearly say when a question requires video evidence that is not available.
- The bot should cite timestamps, findings, and report sections where possible.
- The bot should avoid live-game advice and stay framed as post-game learning.
- The bot should not invent hidden information like enemy comms, jungle pathing not visible in evidence, or player intent.
- The bot must refuse live-game tactical questions and active-match analysis.
- The bot must distinguish known, inferred, and unknown facts.
- The bot must avoid teammate/opponent scoring or shaming and should anonymize third-party players by default.

Retrieval strategy:

- Build searchable chunks from completed reports, `coaching_findings`, `evidence_items`, VOD segment observations, local-log summaries, and active mistake/strength patterns.
- Resolve scope into an explicit allowed match set before retrieval.
- Use filters for user, match, champion, role, queue, date, analysis tier, source status, quality status, and source type.
- Retrieve the most relevant chunks before generating an answer.
- Include cited evidence in the response payload.
- Store chat history so users can continue a coaching conversation.
- Enforce `user_id`, source scope, and source deletion status at the service/database layer, not only by prompting.
- Exclude active or unfinalized local-capture sessions from retrieval.

Tier behavior:

- Core Coach: limited scoped follow-up over reviewed timeline Coach Cards when cost controls allow it.
- Pro Review Credits: chat over VOD-sourced findings, clips, timestamps, and report evidence.
- Future AI Mastery: chat over the user's full reviewed-game history, recurring patterns, completed habits, drills, and feedback-rated findings.

Quality bar:

- Answers should be concise but actionable.
- Every answer should end with a next-game practice habit when appropriate.
- If the bot is uncertain, it should say what evidence would be needed to answer better.
- The bot should not use generic League knowledge as the primary answer for a reviewed-game question. Knowledge can frame the answer only after match-specific evidence is cited.
- Cross-match answers must name the match set, date range, champion/role filters, and evidence count behind the pattern.

---

## 10. VOD Review Pipeline

### 10.0 VOD State Model

VOD processing should use separate state machines for assets, jobs, and segments.

Asset states:

```text
created -> upload_pending -> uploaded -> probing -> ready_for_analysis -> archived

terminal/error:
upload_expired | invalid_file | probe_failed | deleted
```

Job states:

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

alternate terminal states:
completed_partial | needs_more_context | failed | cancelled
```

Segment states:

```text
candidate -> selected -> queued -> running -> succeeded

terminal/alternate:
skipped_budget | skipped_duplicate | failed_retryable | failed_final
```

Each segment should have a deterministic `segment_key`, selection reason, priority, game-time range when known, video-time range, attempt count, model version, cost estimate, and observation payload. Segment-level state allows retries and partial results without reprocessing successful windows.

Replay asset states:

```text
created -> replay_upload_pending -> replay_uploaded -> metadata_extracted
  -> render_requested -> queued_for_render_worker -> rendering -> rendered_asset_uploaded
  -> ready_for_probe

terminal/error:
invalid_replay | unsupported_patch | render_capacity_unavailable | replay_api_unavailable |
render_failed | user_cancelled | upload_expired | deleted
```

Replay render jobs are separate from VOD analysis jobs. A `.rofl` file is not treated as watchable video; it is a replay input that must be rendered into WebM/MP4 by controlled server-side replay render workers before visual analysis begins. Each render job should store replay metadata, detected patch/client version, platform/region, target participant, requested game-time windows, render worker/environment version, output asset ID, alignment confidence, failure reason, retry count, and user-visible status.

Budget policy fields:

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

- Pre-probe file size and duration before accepting a job.
- Reject or require upgrade for over-limit assets.
- Segment before model calls.
- Store successful segment outputs so later retries do not rerun them.
- Use deterministic segment keys to prevent duplicate processing.
- Track cost per job and per segment.
- Expose analysis coverage to the user.

### 10.1 Upload Flow

The first reviewed-moment VOD release may run as a private beta with zero-cost provisional review units. Paid credit enforcement begins once Subscription Packaging And Credits is in place. The workflow should still be designed around review units from the start so the paid model does not require a later rewrite.

1. User selects a match, provides a downloaded `.rofl` replay, or uploads an existing clip/VOD as fallback.
2. User selects review scope and sees required provisional review units or VOD credits, depending on whether Layer 5 billing is active.
3. User sees what the review will and will not analyze, including whether the current job requires server-side replay rendering.
4. User confirms replay/VOD processing consent, retention choice, and whether audio may be processed for existing videos.
5. Backend reserves a provisional review unit, or checks credit balance once Layer 5 billing is active.
6. If the input is `.rofl`, backend creates `replay_asset` plus a pending `replay_render_job`; if the input is already video, backend creates `vod_asset` plus a pending `vod_analysis_job`.
7. `.rofl` files and existing videos upload to private object storage through short-lived signed URLs.
8. For `.rofl` inputs, backend replay render workers fetch the replay from private storage, run a compatible replay environment, seek and record selected windows, encode WebM/MP4 outputs, and upload rendered assets back to private object storage.
9. Worker probes rendered or uploaded video metadata with FFmpeg.
10. Worker records video/game-clock alignment when known.
11. Worker segments video into review windows.
12. AI extracts observations per segment.
13. Segment observations are stored as `evidence_items`.
14. Coaching engine merges observations with Riot timeline and writes canonical `coaching_findings`.
15. Findings are calibrated with source labels, known/inferred/unknown fields, confidence, and data limitations.
16. Final report is generated and passed through quality gates, or the job is marked partial/limited.
17. Provisional review units or paid credits are consumed only if a usable review is produced.
18. User sees passed or limited-data timestamped findings with clip-linked evidence and visible limitations.
19. Once Layer 4 exists, only quality-accepted findings update mistake memory; limited-data findings remain weak context until stronger evidence confirms them.

If video time cannot be aligned to game time, findings may cite video timestamps but must not claim exact game-clock alignment. Store alignment source and confidence on the VOD asset/job.

Review unit / credit handling:

- Failed technical jobs restore the provisional review unit or refund automatically / never consume paid credits.
- Limited/partial jobs consume a provisional review unit or paid credit only if the user receives and accepts a usable review; otherwise offer retry or refund.
- Before Layer 5, provisional usage may be tracked through usage events and report entitlement snapshots. Once Layer 5 exists, the credit ledger records pending holds, consumption, refunds, expiration, and related job IDs.

VOD privacy rules:

- VOD assets and generated clips are private by default.
- Upload consent must disclose that footage may contain teammates, opponents, Riot IDs, game chat, voice, and user camera/mouse behavior.
- Generated clips inherit parent VOD privacy.
- Shared clips require explicit per-link opt-in, redaction controls, revocation, and optional expiration.
- Default shared clips should strip audio unless the user opts in, blur or crop chat where practical, and hide or anonymize names where practical.
- Deleting a VOD deletes generated clips, VOD segment artifacts, VOD-sourced evidence items, VOD-sourced knowledge chunks, embeddings, and share links sourced from it.
- Object storage must use private buckets, encryption, access logs, short-lived signed URLs, and no public bucket ACLs.

### 10.2 Auto-Record Flow

1. User has explicitly enabled auto-record consent and selected local storage/capture settings.
2. Optional native/local capture detects game/replay.
3. Optional native/local capture records full match or important windows.
4. Optional native/local capture stores file locally.
5. After match, user confirms upload or auto-upload if enabled.
6. Backend runs same VOD analysis pipeline.

Auto-record and auto-upload must be separate settings. Auto-record should not imply auto-upload. Early releases should default to manual upload confirmation unless the user has explicitly enabled post-game auto-upload.

During an active match, recording may run only as a capture function. It must not trigger tactical notifications, live stats, report previews, chat answers, or model calls.

### 10.3 Replay Capture Flow

The consumer burden must stop at downloading/selecting/uploading the `.rofl` file. Users should never be asked to manually convert replay files, launch OBS, record a whole game, trim clips, or manage codecs as the normal product flow.

1. User downloads the replay from the Riot client and selects or uploads the `.rofl` file in the web app.
2. Backend extracts safe replay metadata where possible, links the replay to the imported match, and creates a `replay_render_job`.
3. Backend chooses initial render windows from Riot timeline/review-window heuristics, user-selected timestamps, and replay metadata. Early releases should render selected windows first, not whole games by default.
4. Backend scheduler assigns the job to an isolated replay render worker with a compatible League/replay environment for the replay patch.
5. Render worker verifies patch compatibility, replay integrity, storage budget, render profile, and replay-control availability.
6. Render worker launches the `.rofl` inside the controlled render environment and waits for replay playback plus replay-control endpoints.
7. Render worker uses playback controls to seek to requested windows, set playback speed/render options where supported, start recording, poll recording state, and stop recording.
8. Render worker writes WebM/MP4 render outputs, computes checksums, and uploads the rendered assets to private object storage.
9. Backend creates `vod_asset` records for rendered outputs, links them back to the source `replay_asset` and match, then runs the normal probe, segment, visual analysis, finding, quality, and publication flow.
10. User sees render progress, failures, retry actions, and final timestamped findings entirely in the web app.

Failure handling must be explicit:

- `unsupported_patch`: explain that League replay playback is patch-bound and request a supported replay or fallback video.
- `render_capacity_unavailable`: queue, retry, or ask the user to wait without consuming credits.
- `replay_api_unavailable`: mark the render environment unhealthy and retry on a different worker; do not proceed with fake analysis.
- `render_failed`: preserve logs, allow retry, and avoid consuming paid credits unless a usable review is produced.
- `user_cancelled`: cancel cleanly and leave the replay asset private/deletable.
- `alignment_low`: publish only limited-data findings unless timestamps can be corrected.

Replay capture is allowed only for replay playback and post-game capture. Render workers or any later native capture must not use Replay API or capture controls to influence live play. Replay capture should be protected by a post-game/replay-state feature flag and the same consent, upload, retention, and deletion rules as VOD uploads.

### 10.4 Segment Selection

MVP reviewed-moment segment strategy:

- Analyze only the selected review window.
- Use adjacent backfill only when quality checks need a small amount of missing context to avoid an unsupported decisive claim.
- Do not run broad full-game candidate analysis for the first reviewed-moment VOD product.

Later selected-moment and full-game segment strategy:

- All player deaths: from 25 seconds before to 10 seconds after.
- Objective fights: 45 seconds before to 20 seconds after.
- First 8 minutes of lane phase for selected deep reviews.
- First jungle clear for jungle games.
- First reset and first major component timing.
- First roam or first failed roam for mid/support games.
- Major gold swings.
- Baron/dragon setup windows.
- Side-lane transition after lane phase.
- Final decisive fight.

Full-game review can still segment the video internally so the model never needs to process an entire match as one huge blob.

Segment selection should be implemented as candidate generation plus priority scoring:

1. Generate timeline candidates from deaths, objectives, tower kills, major kill clusters, gold swings, recall/item-spike windows, and decisive fights.
2. Generate role-template candidates: lane phase, first crash/reset, jungle first clear, support roam windows, ADC teamfight windows, and side-lane transition.
3. Add user-selected timestamps when the user asks for a specific moment.
4. Score candidates by likely game impact, role relevance, evidence gap, confidence, and tier budget.
5. Merge overlapping windows while preserving all selection reasons.
6. Analyze high-priority windows first.
7. If quality checks identify unsupported decisive claims, queue adjacent backfill windows and rerun merge/quality checks.

For selected-moment reviews, `completed_partial` is acceptable if the UI clearly lists missing or failed windows. For full-game reviews, require coverage of the role template, high-impact deaths, major objective fights, and decisive fight, or publish as `limited_data` / `needs_more_context`.

The pipeline should not rely on one pass selecting perfect windows:

```text
candidate windows -> first-pass observations -> merge with Riot timeline
  -> identify unsupported decisive claims or missing context
  -> select backfill windows around those claims
  -> analyze backfill windows
  -> regenerate or revise findings
```

### 10.5 VOD Categories

Use these categories consistently:

- Lane fundamentals.
- Wave management.
- Trading and spacing.
- Cooldown usage.
- Jungle tracking.
- Jungle clearing.
- Jungle pathing.
- Lane priority recognition.
- Matchup execution.
- Build path execution.
- Rune page fit.
- Win condition execution.
- Recall and tempo.
- Vision and objective setup.
- Map movement.
- Side-lane macro.
- Teamfight positioning.
- Target selection.
- Mechanical execution.
- Positive/reinforcement.

### 10.6 Full VOD Review Depth Standard

Full VOD review is the top-tier product and should be meaningfully deeper than timeline analysis.

Every full VOD review should attempt to answer:

- What was the player's job in this team composition?
- What was the enemy team's win condition?
- What lane or side of the map should the player have played toward?
- Did the player use the correct build and rune setup for the matchup and game state?
- Did the player execute lane phase or jungle clear according to the matchup?
- What were the biggest turning points?
- Which mistakes were decision mistakes, mechanical mistakes, information mistakes, or execution mistakes?
- Which good plays should the player repeat?
- What are the highest-value habits for the next 3 games?

For laners, the review should cover:

- Level 1-3 plan.
- Wave control.
- Trade pattern.
- Cooldown and threat range.
- Recall timing.
- Roam or stay decisions.
- Vision placement around lane timing.
- Mid-game lane assignments.
- Teamfight positioning based on champion role.

For junglers, the review should cover:

- First clear quality.
- Route selection.
- Whether pathing matched lane priority and win condition.
- Enemy jungle tracking.
- Gank and countergank choices.
- Objective sequencing.
- Reset timing.
- Invade windows.
- Covering winning lanes or stabilizing losing lanes.

For supports, the review should cover:

- Lane matchup execution.
- Roam windows.
- Recall sync.
- Vision line setup.
- Objective control.
- Engage/disengage decision quality.
- Carry protection.

For each major finding, include:

- Timestamp.
- What happened.
- Why it mattered.
- Better play.
- Evidence from video and/or timeline.
- Confidence.
- Positive alternative if the player did something well nearby.
- A practice habit.
- Known/inferred/unknown separation so the review does not invent intent, comms, unseen jungle pathing, or camera awareness.
- A source label that reflects the strongest evidence for that claim, not merely the presence of a VOD asset.

---

## 11. Match Analysis Pipeline

### 11.1 Import Flow

1. User connects account.
2. Backend stores PUUID and region.
3. Background job fetches recent match IDs.
4. Backend imports match detail and timeline.
5. Raw match/timeline payloads are stored as immutable `riot_raw_snapshots` with payload hashes.
6. Required match and participant facts are normalized into `matches` and `match_participants`.
7. Derived metrics are computed from raw snapshots and normalized facts with an input digest.
8. Evidence items are created for citation-worthy timeline events and derived metric windows.
9. Analysis jobs generate report findings with evidence labels and confidence.
10. Quality gates decide whether the report passes, needs revision, is limited-data, or fails.
11. Passed or limited-data reports are stored as generated publication artifacts with visible limitations.
12. Layer 4+ mistake memory and practice habits are updated only from accepted findings that satisfy evidence and promotion rules.
13. Dashboard/current-habit surfaces update according to the layers that are enabled.

### 11.2 Baseline Metrics

Per match:

- CS/min by phase.
- CS/min tracker against player average, champion benchmark, and rank-band expectation where available.
- Farm retention after lane phase.
- Gold/min.
- Gold spent vs unspent gold before key fights.
- XP trend where inferable.
- Death count and death timing.
- Objective participation.
- Vision score.
- Ward placements and removals.
- Damage profile.
- Item timings.
- Build path order and adaptation to enemy team composition.
- Rune setup and matchup fit.
- Level timings.
- Kill participation.
- Matchup context.
- Team composition identity.
- Player-side win condition.
- Lane/jungle side to play toward.
- Objective setup timing.

Across matches:

- Champion win rate.
- Role performance.
- CS consistency.
- CS/min trend by champion and role.
- Build path patterns and repeated suboptimal purchases.
- Rune selection patterns.
- Death pattern by minute.
- Objective setup consistency.
- Vision habit trend.
- Most common mistake categories.
- Practice goal completion.
- Win condition execution trend.
- Matchup-specific repeated issues.

### 11.3 Inference Examples

Bad death timing:

- Death occurs within 60 seconds before dragon/baron.
- Player had no completed item spend despite enough gold.
- Team loses objective after death.
- Without VOD, label the finding as timeline-supported and avoid claiming the exact wave state, player intent, or mechanical cause.

Poor reset:

- Player stays on map with large unspent gold.
- Opponent completes item spike earlier.
- Next fight happens with item disadvantage.

Low tempo after push:

- Player gets kill/tower/wave crash.
- No recall, objective move, plate, invade, or vision action follows.

Objective setup issue:

- Wards placed too late.
- Player arrives after objective spawn.
- Player dies face-checking without teammate proximity.
- If vision events are incomplete or no VOD exists, frame the claim as setup timing rather than a visual face-check unless video confirms it.

Build path issue:

- Player delays a key component needed for lane or teamfights.
- Player buys damage when survivability or utility was required.
- Player skips anti-heal, penetration, armor, magic resistance, or cleanse/QSS-style tech when the enemy composition strongly demands it.
- Player completes an item after the fight where the spike mattered.

Rune setup issue:

- Keystone does not match lane trade pattern or teamfight role.
- Secondary tree does not support the champion's needed sustain, scaling, all-in, poke, or utility pattern.
- Stat shards are poorly matched into lane opponent or damage profile.

Wrong side/pathing issue:

- Jungler paths toward a lane with no setup while the actual win condition is on the opposite side.
- Mid/support roams while their wave state makes the roam too expensive.
- Top/bot side pressure is ignored despite being the team's clearest route to winning.
- Require VOD/local-log support or multiple strong timeline signals before presenting this as a major finding.

Win condition issue:

- Player takes fights before their composition's power spike.
- Player groups when their champion should pressure side lane.
- Player side-lanes when their team needs them for the decisive objective fight.
- Player fails to protect the actual carry or overplays for the wrong member.

---

## 12. Web App UX Plan

### 12.1 Primary Navigation

Main sections:

- Review a Game.
- Current Habit.
- Reviewed Games.
- Billing / Credits.
- Settings / Privacy.

Deferred sections:

- Full Dashboard.
- Full VOD Review library.
- Standalone Coach Chat.
- Progress analytics.
- Optional native/local capture.

### 12.2 First-Run And Onboarding

The first-run flow should start inside the working coaching experience. It should not feel like a landing-page funnel.

First screen:

- Start your first review.
- Connect Riot account when RSO is available, or use manual Riot ID lookup preview during prototype with clear unverified-account labeling.
- Show the product promise: "Play first. Review after. Leave with one habit for next game."
- Show a plain data disclosure: Free Coach Cards use Riot match and timeline data. They cannot confirm wave state, spacing, camera movement, or exact positioning without VOD/local logs.

Import and match selection:

- Import the latest eligible ranked matches.
- Show a compact match picker if multiple matches are available.
- Default to the most recent ranked solo queue match with enough timeline data.
- If no eligible matches exist, show a realistic sample Coach Card, label it clearly as a sample, and let the user connect or import later.

Minimal preference capture:

- Main role, if not inferable.
- Current improvement goal, optional.
- Preferred coach tone, optional: direct, balanced, or encouraging.
- The review must still work without these preferences.

First Free Coach Card:

- Coach verdict.
- One top finding with evidence affordance and source label.
- One positive behavior to repeat.
- One next-game habit with cue, duration, and success metric.
- "What would improve this review" section:
  - Core: full timeline and mistake memory.
  - VOD Review Pass: clip-confirmed reviewed moment.
  - Pro: recurring VOD credits and timestamp-aware follow-up.
  - Future native/local capture: local logs and auto-capture.

Habit commitment:

- End onboarding by asking whether the user wants to practice the recommended habit for the next 3 ranked games.
- The CTA should take the user to Current Habit, where the habit becomes the main object on the page.

### 12.3 Current Habit Dashboard

Purpose:

- Fast answer: "What should I work on next?"
- The MVP dashboard should be the Current Habit page. A broader analytics dashboard can come later.
- In Layer 2.5, this page can show the report-embedded primary habit and last reviewed moment. Persistent habit attempts, pattern memory, and success trends become real in Layer 4.

Elements:

- Current focus habit.
- Why this habit was chosen.
- Evidence count for the habit across recent games once Layer 4 exists.
- Last reviewed Coach Card.
- Recent match list.
- Habit attempts across the next three ranked games once Layer 4 exists.
- Last reviewed moment.
- VOD review queue.
- Secondary card: Last match review.
  - Coach verdict.
  - Whether the match reinforced the current habit.
  - One positive behavior.
  - Link to Coach Card or report.
- Secondary card: Pattern memory.
  - Active focus.
  - Improving pattern.
  - Recurring strength.
- Review queue:
  - Coach Cards ready.
  - VOD jobs processing.
  - Uploads waiting.
  - Future native/local logs waiting to sync after that layer exists.
- Detail area:
  - Compact habit success trend.
  - Mistake trend, positive trend, and role/champion filters after the reviewed-moment loop proves useful.
- Mistake trend chart, positive trend chart, and broader progress analytics should wait until the reviewed-moment loop is working.

Current Habit rule:

- The current focus habit should dominate the page.
- Charts should support the habit story, not compete with it.
- Review queue status should be operational, useful, and visually secondary.

### 12.4 Coach Card And Match Report Page

Sections:

- Hero summary with match result, champion, role, scoreline.
- Data receipt showing what evidence was used and what was missing.
- Coach verdict.
- Next-three-games habit.
- Reviewed moment timestamp/window.
- Evidence label and confidence.
- What happened.
- Why it mattered.
- Better play.
- Positive behavior to repeat.
- Evidence drawer.
- Win condition and role job.
- Practice plan.
- Optional detail drawers for CS, build, runes, matchup, win condition, category breakdown, and timeline where they directly support the verdict.
- More findings as a secondary shelf for paid/deeper reports.

UI rule:

- Coach Cards and reports must be readable, not noisy dashboards full of disconnected charts.
- The page should read like a coach's notebook: verdict, evidence, clips, better play, habit.
- The Coach Card must be readable in under one minute.
- A full report should pass the 90-second tilted-user test: verdict, one key mistake, one positive, and one habit should be understandable without opening dense charts.
- The next-game habit must be visible before optional details, charts, filters, or expanded evidence.
- The user should remember one action before queueing the next game.
- Each major claim should have an evidence affordance the user can open.
- If the report is limited by missing VOD/local data, the page should say so plainly.
- Category tabs and filters should not be the main reading path.
- Finding cards should include what happened, why it mattered, better play, evidence, source label, and practice cue.
- Shared/exported reports must include source labels, confidence/limits, Riot disclaimer, privacy notice, and third-party anonymization by default.

### 12.5 VOD Review Page

Sections:

- Upload/dropzone or optional native capture status.
- Match selection or standalone VOD mode.
- Review scope selection:
  - Selected-moment review.
  - Role-phase review.
  - Full-game VOD notebook.
- Credit cost preview.
- Job status with clear stages:
  - Waiting for upload.
  - Uploading.
  - Validating video.
  - Queued.
  - Aligning with match timeline.
  - Selecting review windows.
  - Analyzing clips.
  - Composing coach notebook.
  - Quality check.
  - Ready.
  - Limited result.
  - Failed/refunded.
- Video player with timeline markers.
- Prioritized timestamped findings.
- Evidence-backed major mistakes.
- Positive plays worth repeating.
- Better-play alternatives.
- One-habit practice plan.
- Category/severity/source filters as secondary controls.
- Export button.
- Retention setting and delete controls.
- Share controls with redacted-by-default export and revocable links.

Important interaction:

- Clicking a finding jumps the video to the timestamp.
- Clicking evidence opens the exact clip, timeline event, or local-log summary behind the claim.
- Timeline markers should distinguish mistake, positive, objective, teamfight, lane, recall, and vision categories.
- Next/previous finding controls should let the user review the VOD like a film session.
- Each VOD-sourced finding should expose whether it was seen in video, timeline-supported, local-log-supported, or inferred.
- Failed VOD jobs should not consume credits.
- Export should include clip-linked findings, not only text.

### 12.6 Progress Page

Sections:

- Active habit:
  - Current cue.
  - Success metric.
  - Recent evidence.
- Habit history:
  - Completed.
  - Improved.
  - Regressed.
  - Paused.
- Recurring mistake memory:
  - Pattern cards with evidence and trend.
- Recurring strengths:
  - Positive patterns worth repeating.
- Role/champion detail:
  - Expandable, not the first screen.
- Weekly coach note:
  - Short summary of what changed this week.

Progress rules:

- Progress should feel like a habit ledger, not a metrics dump.
- Every active weakness should be paired with at least one strength.
- Celebrate avoided mistakes and clean games against the current habit, not only wins.
- Avoid shame language.

### 12.7 Coach Chat Page

Purpose:

- Let eligible users ask follow-up questions about games and moments the system has already reviewed.
- The MVP should begin with scoped reviewed-moment follow-up before a full chat page.

Product rule:

- Coach Chat is not a generic League chatbot.
- The user must select reviewed evidence before the chat input becomes the primary action.
- Chat should be easiest to enter from a report, finding, VOD timestamp, current habit, or progress pattern.

Primary flows:

- Start from a match report: "Ask about this game".
- Start from a finding: "Ask why this mattered".
- Start from a VOD-sourced finding: "Ask about this timestamp".
- Start from a Coach Card: "Ask about this moment".
- Start from the current habit: "How do I practice this next game?"
- Start from Progress: "Compare this pattern across recent games."
- Start from the chat page and select one match, several matches, or all reviewed games.
- Ask longitudinal questions across champion, role, or time period.

UI requirements:

- Scope selector: one reviewed match, one VOD review, selected matches, champion, role, current focus habit, or all reviewed games.
- Empty state: "Choose reviewed evidence first. This coach answers from your reports, VOD-sourced findings, local logs, and saved patterns."
- Evidence drawer showing cited findings, timestamps, clips, and report sections.
- Suggested prompts based on the selected game.
- Clear warning when the answer is based only on stats/timeline and not VOD.
- Upgrade gating for users without chat access.
- Generic League questions should be redirected toward reviewed evidence rather than answered as broad advice.
- Each answer should include direct answer, evidence used, limits, and next-game habit where relevant.
- Active-match lockout if League is detected as running in a match.
- Source-scope banner showing whether the answer is based on VOD, timeline, local logs, stats, or knowledge.
- Refusal state for unsupported hidden-information questions.
- Thread deletion and export controls.

Example suggested prompts:

- "What was the biggest reason I lost this game?"
- "Was this death mechanical or decision-based?"
- "What did I do well this match?"
- "What is one habit I should focus on next game?"
- "Show me patterns across my last five ranked games."

### 12.8 Privacy, Consent, And Legal Surfaces

Minimum product surfaces before launch:

- Account linking screen showing data accessed, purpose, storage, unlinking, deletion, RSO/manual preview status, and whether match/VOD/chat data becomes coaching memory.
- Riot disclaimer surface in footer, account linking, reports/exports, optional native app About/settings if built, shared report pages, and billing/onboarding where relevant.
- Privacy/Data settings with export data, delete account, unlink Riot account, delete VODs, delete reports, delete chat, delete local logs, delete clips, revoke share links, reset mistake memory, and view consent history.
- Replay/VOD processing consent modal explaining `.rofl` rendering, video processing, third-party exposure, retention, generated clips, audio, model providers, and deletion.
- Native first-run consent explaining local logging, capture/recording, local storage, upload timing, no live advice, pause controls, and local data deletion if optional native capture is built.
- Share confirmation explaining names/chat/voice exposure and offering redacted export.
- Chat scope banner showing selected match/history scope and source limits.
- Billing checkout showing price, renewal, tier limits, VOD credits, cancellation, refunds/credits policy, free tier availability, and non-paywalled privacy rights.
- Terms/acceptable use prohibiting live assistance misuse, harassment through shared clips, scraping, impersonation, and API bypass.
- Subprocessor/model disclosure listing storage, video processing, AI providers, billing, auth, analytics, and support processors.

---

## 13. Web Replay Rendering UX Plan

The first serviceable product must work through the web app. Replay rendering is a backend capability surfaced through simple web progress states.

Availability:

- `.rofl` replay rendering is available from the web app as soon as VOD-backed reviewed moments ship.
- The user uploads/selects the `.rofl`; backend render workers produce WebM/MP4 clips.
- No desktop install, local helper, manual recording, manual trimming, or codec conversion is required for the normal flow.
- Optional native/local capture is deferred and should not appear as a primary daily destination until its own entry criteria are met.

### 13.1 Main Views

- Review setup: match, target player/role, review scope, replay upload/dropzone, fallback video upload.
- Replay render status: replay uploaded, metadata extracted, render queued, rendering selected windows, rendered clip ready, analysis running.
- Failure state: unsupported patch, invalid replay, render capacity unavailable, render failed, low alignment confidence, fallback upload available.
- Evidence preview: rendered clip thumbnails, selected timestamps, source labels, privacy controls.
- Settings: retention, audio processing for fallback videos, deletion, share/export controls.

### 13.2 Replay Rendering Mode

Replay rendering mode is a web workflow backed by server-side render workers.

Allowed:

- Upload `.rofl` through signed URLs.
- Show target windows selected from Riot timeline and user input.
- Queue server-side render jobs.
- Show render progress, retryable failures, fallback upload options, and privacy/deletion controls.
- Render selected windows first and expand to bundles/full-game only after the selected-window path is reliable.

Forbidden:

- Asking users to manually convert `.rofl` files as the normal flow.
- Requiring users to record a whole replay manually before the product can help.
- Requiring a desktop/local helper for the first `.rofl` review flow.
- Live-game analysis, tactical recommendations, report previews, or chat.
- Uploading replay/video artifacts without explicit consent.

### 13.3 Optional Native Capture Later

Native/local capture is a later expansion, not part of the initial web-serviceable product.

Only allowed:

- Show minimal recording/logging status.
- Show "analysis will be ready after match".
- Show storage/capture health and privacy controls.
- Allow the user to stop logging/recording.

Forbidden:

- Tactical recommendations.
- Map prompts.
- Live matchup advice.
- Any overlay except a capture-status indicator.
- Live stats, score, gold, CS, objective timers, item state, ability state, summoner spell state, enemy tracking, performance labels, warnings, report previews, evidence drawers, or coach chat.

Technical guardrails:

- No live model calls during `CAPTURING_IN_GAME`.
- No live overlay except a capture-status indicator; capture-status overlays must be independently reviewed before release.
- No live chat or evidence drawer while an active match is detected.
- No live upload-to-analysis; uploads may be queued locally and analysis begins after finalization.
- No tactical notifications, sounds, or prompts based on game events.
- No Riot API keys or server secrets in any native binary if one exists later.
- No broad file scanning; only explicitly configured replay/video folders for later native capture.
- Device pairing tokens should be revocable, scoped, and rotated if native capture exists later.
- Native updates should be signed.
- Uninstall should include a delete-local-data path.

### 13.4 Local Log Integrity And Upload Semantics

If optional native capture/logging is built later, it should write append-only local event logs with sequence numbers, monotonic capture time, game time when available, event type, payload, and hash chaining. Logs should upload after match completion as batches, not as one large JSON blob.

Local event shape:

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

Upload and linking rules:

- Native capture registers a device with the API after web login if this later layer exists.
- The API issues short-lived upload tokens.
- The native binary never contains Riot API secrets.
- Local logs are uploaded only after match completion, replay completion, or session completion.
- Late, duplicated, and unmatched uploads are normal states.
- Use idempotency keys based on `client_session_id`, `batch_index`, and checksum.
- Match linking should be confidence-scored using PUUID, observed start/end time, duration, champion/role metadata when available, and platform region.
- A late matched log should enqueue a new report revision with `source_label=supported_by_local_log` where appropriate instead of mutating an old published report.

---

## 14. Backend Services

### 14.1 API Service

Responsibilities:

- Auth/session management.
- User/account management.
- Riot account linking.
- Match import requests.
- Review-window selection and reviewed-moment APIs.
- Coach Card retrieval.
- Report retrieval.
- Evidence retrieval APIs for report claims.
- Mistake memory, practice habit, and habit-attempt APIs.
- Coach chat thread/message APIs.
- Replay asset, replay render job, render status, render-worker orchestration, and rendered-asset upload APIs.
- VOD upload signed URLs.
- Subscription/tier checks and review-credit accounting.
- Optional native/local capture device registration only if that later layer exists.
- Consent records, privacy deletion requests, export requests, and share-link revocation.
- Account unlinking and source-deletion propagation.
- Log redaction so secrets, signed URLs, chat content, video URLs, and API keys do not leak into logs or crash reports.

Layer gating:

- Layers 1/2 expose Riot import, Coach Card, report, evidence, and quality-check APIs.
- Mistake memory and habit-attempt APIs activate with Layer 4.
- Replay render, VOD signed upload, and review-credit APIs activate with Layer 3/5.
- Coach chat APIs activate with Layer 6/10.
- Server-side replay render APIs activate with Layer 3; optional native/local capture device registration activates only in the later native capture layer.

### 14.2 Riot Sync Worker

Responsibilities:

- Fetch match IDs.
- Fetch match detail.
- Fetch match timeline.
- Fetch Data Dragon metadata.
- Normalize raw data.
- Respect rate limits and retry headers.
- Centralize Riot API key use on the server only.
- Implement per-key/per-user throttles, retry headers, backoff, queueing, caching, audit logs, and kill switches.

### 14.3 Coaching Worker

Responsibilities:

- Generate stat/timeline reports.
- Generate timeline-supported Coach Cards.
- Select and prioritize candidate review windows.
- Combine match data with local logs when optional native/local-log enrichment exists.
- Create category findings.
- Generate CS/min phase trackers and long-term farming trend analysis.
- Evaluate build path and item timing against champion, role, matchup, enemy team, and game state.
- Evaluate rune choices against matchup, role, champion plan, and observed playstyle.
- Generate win condition reads and post-game "which lane/side should we have played toward" analysis.
- Generate role-specific coaching modules for laners, junglers, supports, and carries.
- Attach evidence references and confidence/source labels to every major finding.
- Populate `known`, `inferred`, `unknown`, `repeatable_cue`, `data_limitations`, and finding-level `quality_status` for every publishable major finding.
- Separate known facts, inferred coaching interpretation, and unknown evidence gaps in report output.
- Calibrate finding severity against evidence strength so stat-inferred issues cannot become critical without stronger support.
- Run report quality gates before publishing.
- Run targeted retry/refinement passes for fixable quality failures.
- Generate mistake pattern updates and persistent practice habits when Layer 4 exists.
- Generate habit attempts after later match imports when Layer 4 exists.
- Generate final report JSON and display text.
- Version report schemas.
- Reject report generation for active or unfinalized live/local capture sessions if optional native capture exists.
- Retrieval-disable or delete derived report chunks and pattern occurrences when source reports/matches are deleted.

### 14.4 Video Worker

Responsibilities:

- Consume rendered replay outputs exactly like uploaded videos after FFmpeg probe succeeds.
- Probe video metadata.
- Segment video, starting with selected reviewed-moment windows.
- Extract frames/clips.
- Run visual analysis.
- Link findings to timestamps.
- Manage processing costs.
- Enforce duration caps and review-credit policies.
- Extract role-specific review windows, including lane phase, first clear, first reset, objective setup, side-lane transition, and decisive fights.
- Produce visual observations for wave state, spacing, clear efficiency, pathing, teamfight positioning, target selection, and camera/map awareness.
- Emit VOD segment observations as `evidence_items` that can be reused by reports and chat.
- Write publishable VOD coaching claims into canonical `coaching_findings`.
- Enforce VOD retention/deletion status before processing.
- Delete generated clips, VOD segment artifacts, embeddings, share links, and VOD-sourced evidence when the parent VOD is deleted.

### 14.4.1 Replay Render Worker

Replay rendering is backend infrastructure, not a browser task and not a required desktop app.

Responsibilities:

- Consume `replay_render_request` jobs from Redis while persisting authoritative state in Postgres.
- Fetch uploaded `.rofl` files from private object storage using short-lived service credentials.
- Verify replay file integrity, region/platform metadata, patch/client compatibility, render budget, and requested windows.
- Run isolated replay-capable render environments for supported League client versions.
- Launch replay playback inside the render environment, seek to selected windows, record output, and encode WebM/MP4 artifacts.
- Prefer selected-window rendering first; do not default to full-game rendering until latency, cost, storage, and quality are proven.
- Upload rendered artifacts to private object storage with checksums.
- Update `replay_render_jobs`, `vod_assets`, and related status fields after each durable step.
- Emit structured failure codes such as `invalid_replay`, `unsupported_patch`, `render_capacity_unavailable`, `replay_api_unavailable`, `render_failed`, `user_cancelled`, and `alignment_low`.
- Never consume paid credits for failed technical render jobs.
- Keep render-worker logs free of signed URLs, user secrets, Riot API keys, chat text, and raw private video links.

Deployment rule:

- Start with Railway if the render environment can run reliably there.
- Keep the render worker contract portable so this subsystem can move to Fly.io, AWS/GCP, Kubernetes, bare-metal GPU/graphics hosts, or another specialized host without changing the web/API contract.

### 14.4.2 AI Analysis Pipeline

The MVP AI pipeline should use the OpenAI API directly, not the OpenAI Agents SDK as the core execution engine.

Primary approach:

- Use OpenAI Responses API for multimodal analysis, structured observations, final synthesis, and evaluator/quality passes.
- Use Structured Outputs / JSON Schema for model responses whenever observations become durable product state.
- Keep an internal `AiProvider` abstraction so future providers can be tested, but implement OpenAI first.
- Use cheaper/smaller models only for low-risk classification or prefiltering; use the strongest selected model for high-value VOD coaching synthesis.
- Store model input digests, prompt versions, model versions, raw attempt artifacts, structured outputs, costs, and quality-gate results.

Do not use Agents SDK for MVP core analysis because the first product needs deterministic, inspectable, retryable worker steps with explicit cost and quality controls. Agentic tool loops may be introduced later for Pro/full-game reviews after the deterministic pipeline proves quality.

Pipeline:

1. Riot context builder converts match/timeline data into compact structured context: target player, champion, role, rank context, teams, objectives, deaths, items, gold/XP swings, and nearby timeline events.
2. Review-window selector chooses candidate windows programmatically from deaths, objective setups, recall/tempo spots, jungle pathing windows, lane-priority conflicts, and major swings.
3. Video packet builder uses FFmpeg/PyAV/OpenCV to probe rendered video, extract clips/keyframes/crops, align game-time/video-time, and attach nearby Riot timeline context.
4. Observation calls send selected frame packets plus structured context to OpenAI Responses API and require JSON observations with visible evidence, known/inferred/unknown fields, better-play options, confidence, and limitations.
5. Programmatic validator rejects or downgrades hidden-information claims, unsupported visual claims, generic advice, timestamp mismatches, missing evidence, and findings without a practical better play.
6. Synthesis call generates the final Coach Card/report only from validated observations and timeline facts.
7. Persistence writes `evidence_items`, `coaching_findings`, `finding_evidence_refs`, report JSON, quality checks, and model attempt artifacts.

### 14.5 Mistake Memory Service

Responsibilities:

- Normalize report findings and VOD-sourced findings into persistent mistake/strength pattern keys.
- Track weighted occurrences across matches using severity, impact, evidence strength, recency, role/champion fit, and rank band.
- Promote recurring issues into active focus habits.
- Track habit attempts as `not_observed`, `succeeded`, `repeated`, `unclear`, or `needs_vod`.
- Promote recurring strengths into positive patterns when evidence shows repeatable value.
- Avoid merging unrelated cross-role or cross-champion events into one habit unless the behavior is genuinely transferable.
- Decay inactive patterns and track recent wins against the pattern.
- Track when a habit improves or regresses.
- Expose progress data to dashboard and progress pages.
- Feed recurring pattern context into future reports and coach chat.
- Make pattern evidence visible, exportable, archivable/resettable, and deletable.
- Remove or recalculate occurrences when source reports, VODs, or local logs are deleted.

### 14.6 Coach Chat Service

Responsibilities:

- Create and manage chat threads.
- Enforce subscription-tier access.
- Start with scoped "Ask about this moment" follow-up before broad chat surfaces.
- Resolve scope first, then retrieve relevant report, finding, evidence, VOD observation, local-log, and mistake-pattern chunks only from layers that are active.
- Generate grounded answers with citations.
- Separate answer, evidence, inference, limits, confidence, and practice habit in the response schema.
- Store chat messages and cited evidence.
- Refuse or qualify answers when evidence is missing.
- Support match-scoped and cross-match questions.
- Include current focus habit and recurring mistake context when relevant.
- Enforce that match-specific evidence is retrieved before longitudinal memory or generic champion knowledge influences the answer.
- Enforce active-match lockout.
- Enforce `user_id`, source scope, source deletion status, and tenant isolation at the service/database layer.
- Refuse live tactical help, hidden-information guesses, teammate scoring, and MMR/ELO replacement framing.
- Support chat thread export and deletion.

Implementation notes:

- Use a structured prompt that separates evidence from user question.
- Use a retrieval layer backed by Postgres full-text search and/or vector search.
- Keep source filters strict by `user_id` so users can never retrieve another player's private reviews.
- Exclude active/unfinalized local capture sessions and deleted sources from retrieval.
- Version chat prompts and answer schemas the same way report schemas are versioned.
- Add evaluator checks for unsupported hidden-information claims, generic answers, missing citations, and answers that imply live-game coaching.

### 14.7 Operational Controls

The MVP should use a compact service architecture, but jobs must be durable and observable.

Queue registry should be layer-gated. Layers 1/2 need only the core import/report queues:

```text
riot_import
report_generate
quality_check
```

Add these queues only when their layers begin:

```text
memory_update
replay_render_request
replay_render_upload
rendered_asset_probe
vod_probe
vod_segment_select
vod_segment_analyze
vod_merge_publish
retrieval_chunk_build
local_log_ingest
```

A single worker service can consume multiple queues. The queue split exists to prevent long VOD work from blocking Riot imports, report generation, or chat chunk updates once those later layers exist.

MVP deployment topology:

- Railway service: FastAPI API.
- Railway service: Python worker process for Riot import, report generation, quality gates, memory updates, chat chunking, and video packet preparation.
- Railway Redis: queue transport/cache/transient coordination.
- Supabase Postgres: durable database and job authority.
- Cloudflare R2 or Supabase Storage: `.rofl`, rendered WebM/MP4, clips, frames, and artifacts.
- Replay render worker service: start on Railway only if the render environment is feasible there; otherwise deploy the same worker contract to a specialized host.
- OpenAI API: multimodal observations, structured outputs, final synthesis, and evaluator passes.

Required controls:

- Route-aware Riot API rate limiting and retry handling.
- Separate job steps for match list, match detail, timeline, normalization, report generation, quality checks, and publication.
- Idempotency keys for imports, raw snapshots, report generation, replay assets, replay render jobs, rendered asset uploads, VOD upload completion, VOD segments, local log batches, and knowledge chunks.
- Exponential backoff for transient HTTP/provider failures, while honoring provider retry headers when available.
- Dead-letter states for repeated job failures.
- Model outputs stored as attempt artifacts and published only after quality checks pass.
- Private object storage keys, signed uploads/downloads, checksum verification, and lifecycle cleanup for raw VODs/clips.
- Correlation IDs from API request through worker jobs.
- Metrics for queue depth, job age, Riot API retries, report quality pass/fail rate, evidence coverage, VOD segment success rate, processing cost, and chat citation coverage.
- Tests that assert chat retrieval always filters by `user_id` and resolved match scope.

Idempotency key examples:

| Workflow | Idempotency key |
|---|---|
| Match import | `riot_match_id + source_type` |
| Raw snapshot | `source_type + riot_match_id + payload_sha256` |
| Report generation | `user_id + match_id + puuid + tier + input_digest + report_schema_version + generator_version` |
| Replay asset | `user_id + riot_match_id + replay_sha256` |
| Replay render job | `replay_asset_id + render_environment_version + window_set_digest + render_profile` |
| Rendered replay output | `replay_render_job_id + segment_key + output_sha256` |
| VOD upload completion | `vod_asset_id + sha256` |
| VOD segment | `job_id + segment_key` |
| Local log batch | `client_session_id + batch_index + sha256` |
| Knowledge chunk | `source_type + source_id + source_hash + chunk_schema_version` |

---

## 15. Technical Decisions - Proposed

### ADR-001: Post-Game Coaching Only

Decision:

- The app can log during games, but coaching feedback is generated after the match.
- Any future native/local capture workflow must enforce the `DISCONNECTED -> LINKED_IDLE -> CAPTURING_IN_GAME -> MATCH_ENDED_PENDING_UPLOAD -> UPLOADING_POST_GAME -> PROCESSING_POST_GAME -> REPORT_READY` state machine.
- During `CAPTURING_IN_GAME`, coaching UI, chat, analysis output, report generation, contextual stats, alerts, evidence drawers, and upload-to-analysis are disabled.

Rationale:

- Keeps the product focused on learning.
- Reduces Riot policy risk.
- Avoids creating a live decision assistant.

Trade-off:

- Requires more backend state and source-state gating, but prevents product drift from post-game review into live tactical assistance.

### ADR-002: PUUID as Canonical Player ID

Decision:

- Store users by PUUID and display Riot ID.

Rationale:

- Riot's current direction is away from summoner-name-based identity.
- PUUID is stable for match/history lookups.

### ADR-003: Monorepo

Decision:

- Use a monorepo with web, API, replay-render workers, AI/video workers, and shared packages.

Rationale:

- Shared schemas matter heavily.
- Web, API, render workers, and AI/video workers need shared schemas and product language.
- Keeps early development fast.

### ADR-004: Web-First Product With Server-Side Replay Rendering

Decision:

- The first serviceable product is a web app.
- `.rofl` replay rendering is handled by backend/server-side render workers, not by a required desktop app.
- Users upload/select replays through the web app and receive rendered WebM/MP4 clips plus coaching in the web app.
- Optional native/local capture is deferred and must never be required for the first VOD-backed reviewed-moment flow.

Rationale:

- Avoids install friction for the first product.
- Keeps onboarding, upload, render progress, reports, billing, privacy, and chat in one web surface.
- Lets replay rendering scale behind durable queues and object storage.
- Prevents the core product from depending on user-managed local recording.

Trade-off:

- Server-side replay rendering has infrastructure, cost, patch-compatibility, and Riot compliance risk.
- Render workers need careful isolation and operational controls before broad rollout.

### ADR-005: Video Analysis as Async Jobs

Decision:

- VOD review must be a queued asynchronous workflow, not a request/response API call.
- VOD processing uses separate state machines for assets, jobs, and segments.
- Segment observations become `evidence_items`; publishable VOD claims become canonical `coaching_findings`.
- Segment budgets, deterministic segment keys, partial-completion policy, and backfill windows are required cost and quality controls.

Rationale:

- Video processing is slow and expensive.
- Jobs need retries, progress state, and partial outputs.
- Segment-level state prevents expensive successful analysis from being rerun after a later merge or publish failure.

### ADR-005.5: ROFL Replay Rendering Is A First-Class Evidence Path

Decision:

- A downloaded `.rofl` replay is the preferred consumer input for VOD-backed reviewed-moment coaching when available.
- `.rofl` files must be rendered into WebM/MP4 through compatible server-side replay render environments before visual analysis.
- The product owns replay rendering as backend infrastructure; users should not be asked to manually convert, record, trim, install helpers, or codec-manage replays as the normal flow.
- Manual clip/VOD upload remains a fallback for unsupported patches, render failures, capacity limits, or users who already have a recording.

Rationale:

- The highest-value coaching claims require seeing the game, but `.rofl` is not directly viewable video.
- A consumer product cannot depend on tedious manual full-game recording.
- Server-side rendering respects the reality that replay playback is patch/client-version dependent while still giving the backend ordinary video assets to analyze.

Trade-off:

- Requires render-worker infrastructure, capacity planning, and robust patch/failure handling.
- Rendering selected windows first limits cost and complexity, but full-game rendering must wait until the selected-window path is stable.

### ADR-006: Coach Chat Must Be Evidence-Grounded

Decision:

- The AI chat bot must answer from retrieved report/VOD/local-log evidence, not from generic League knowledge alone.
- Chat must resolve an explicit thread scope and allowed match set before full-text or vector retrieval.
- Retrieval must filter by `user_id`, allowed matches, source status, quality status, source type, and subscription tier before semantic ranking.

Rationale:

- Users are asking about their own reviewed games, so answers must be specific and trustworthy.
- Evidence grounding lets the UI cite timestamps, findings, and clips.
- It reduces hallucinated claims and makes missing evidence explicit.
- Scope-first retrieval prevents cross-user leakage and stops vague vector matches from replacing reviewed evidence.

Trade-off:

- Requires a knowledge chunking and retrieval pipeline before the chat feature can be excellent.
- Adds storage and model cost.

### ADR-007: Evidence Labels Are Required For Major Findings

Decision:

- Every major finding must include evidence references, a confidence value, and a source label.
- Every major finding must be stored as a durable `coaching_findings` row with one or more `evidence_items` linked through `finding_evidence_refs`.
- Evidence labels are assigned per major claim, not just per report.
- Every major finding must separate known facts, inferred coaching interpretation, unknown evidence gaps, repeatable cue, and data limitations.
- Evidence objects carry privacy, redaction, visibility, and source-deletion metadata.

Rationale:

- This is the core trust mechanism that separates the product from vague AI coaching.
- Users should know whether a claim was visually confirmed, timeline-supported, local-log-supported, stat-inferred, or knowledge-based.
- Evidence citations stay central, but they are private by default and governed by export, deletion, and sharing controls.

Trade-off:

- Report generation becomes stricter and harder.
- Some reports may need to show "limited data" instead of pretending to know.

### ADR-008: Mistake Memory Is A Core Product Primitive

Decision:

- Recurring mistakes and recurring strengths are first-class entities, not just dashboard summaries.
- Pattern promotion uses weighted evidence, recency, role/champion fit, rank band, and decay.
- `limited_data` findings can support later review but cannot independently promote an active habit or strength.

Rationale:

- Improvement happens over repeated games, not one isolated report.
- This creates a durable moat against basic stat tools because the product learns the player's habits.

Trade-off:

- Requires careful normalization so patterns are useful and not noisy.

### ADR-009: Reports Must Pass Coaching Quality Gates

Decision:

- Reports should be scored before publication and withheld or regenerated if they are too generic, unsupported, or not actionable.
- `pass`, `needs_revision`, `limited_data`, and `fail` have distinct product behavior. `limited_data` may be shown only with visible limits and a conservative measurable habit; `fail` is never shown.
- Quality gates apply to report-level structure and finding-level evidence, not just final prose.

Rationale:

- AI coaching products lose trust quickly when they produce confident generic advice.
- Quality gates keep the product closer to a serious coaching standard.

Trade-off:

- More model/worker cost.
- Slower report generation in some cases.

### ADR-010: Privacy And Consent Are Product Primitives

Decision:

- Consent records, deletion requests, exports, share links, retention rules, and source-deletion markers are first-class product/data-model concerns.
- Deleting a source must delete or retrieval-disable derived findings, knowledge chunks, embeddings, clips, share links, and mistake-memory occurrences.
- Privacy controls are available to all users regardless of subscription tier.

Rationale:

- The product stores sensitive gameplay history, VODs, local logs, coaching judgments, and chat history.
- Evidence-backed coaching builds trust only if users can understand, export, delete, and control the data behind it.

Trade-off:

- Adds implementation work early, but avoids retrofitting privacy into core evidence, VOD, chat, and memory systems later.

### ADR-011: Reviewed Moment Is The MVP Product Unit

Decision:

- The first shippable coaching output is a Coach Card for one reviewed moment, not a full analytics report.
- Broad reports, dashboards, and chat should compose around reviewed moments after the reviewed-moment loop proves useful.
- Server-rendered selected-moment VOD should ship before optional native/local logging and before full-game VOD. Manual selected-moment upload is only the fallback path.

Rationale:

- The product thesis depends on users feeling that a coach reviewed their game.
- One high-confidence moment with evidence, a better play, a positive behavior, and a next-game habit proves the coaching loop faster than a broad stat report.
- A thin replay-rendered VOD proof lets the product test premium emotional value without building native/local capture, local logs, or full-game video review.

Trade-off:

- The MVP covers fewer roles and fewer report sections, but the coaching quality bar is higher.

### ADR-012: Raw Inputs, Derived Metrics, Evidence, And Publications Are Separate

Decision:

- Riot match/timeline payloads are stored as immutable raw snapshots while retained.
- Normalized tables store only facts needed for lists, filters, joins, and common heuristics.
- Derived metrics are reproducible artifacts with schema versions and input digests.
- Evidence items are user-facing citation targets that point to raw snapshot paths, derived metrics, report sections, VOD segments, local-log windows, or mistake patterns.
- Reports are generated publication artifacts and are revised by creating new versions, not by overwriting old published reports.

Rationale:

- This separation keeps Layer 1/2 small while preserving auditability and later VOD/chat compatibility.
- It lets reports be regenerated safely when parser, prompt, model, local-log, or VOD inputs change.

Trade-off:

- Adds a few early schema fields and digest calculations, but prevents painful rewrites when evidence sources expand.

### ADR-013: Python, Supabase Postgres, Railway, And Direct OpenAI API For MVP

Decision:

- Build the backend API in Python with FastAPI.
- Build AI/video/background workers in Python.
- Use SQLAlchemy 2.x plus Alembic for Postgres access and migrations.
- Use Pydantic and JSON Schema for API/worker/model-output validation.
- Use Supabase Postgres as the primary database and durable source of truth.
- Use Postgres full-text and `pgvector` for retrieval when chat/memory retrieval begins.
- Use Redis for queues/cache/transient coordination, with durable job state in Postgres.
- Deploy MVP API and workers on Railway where feasible.
- Use Cloudflare R2 or Supabase Storage for `.rofl`, rendered video, clips, frames, and artifacts.
- Use OpenAI Responses API directly for MVP AI analysis and final synthesis; do not use Agents SDK as the core execution engine.

Rationale:

- Python has the strongest practical ecosystem for AI orchestration, FFmpeg/PyAV/OpenCV processing, OCR/vision preprocessing, evaluators, and prompt iteration.
- FastAPI keeps the API simple, typed, and fast enough for this product's expected bottlenecks.
- Supabase Postgres gives mature SQL, transactions, constraints, JSONB, `pgvector`, auth/storage options, and a good local/dev path.
- Railway is a pragmatic MVP host for API services, workers, Redis, and job consumers.
- Direct OpenAI API calls keep the core coaching pipeline deterministic, inspectable, retryable, and cost-controlled.

Trade-off:

- Python is not the highest-throughput backend language, but this product's bottlenecks are video/AI jobs, not raw HTTP throughput.
- Replay rendering may outgrow ordinary Railway workers and move to specialized render infrastructure, so the render-worker contract must stay portable.
- Agents SDK may become useful later for Pro/full-game tool loops, but it would add unnecessary complexity to the first deterministic pipeline.

---

## 16. MVP Build Layers

Layers 0 through 2 are buildable internal milestones, not the full product wedge. The first externally shippable product should include the reviewed-moment loop: focused Riot import, a timeline Coach Card, replay-rendered selected-window VOD confirmation from a downloaded `.rofl` where possible, manual clip/VOD fallback, and one active habit with attempt tracking.

Public paid expansion should wait for Subscription Packaging And Credits. Native/local capture and local logging should wait until replay-rendered VOD demand and capture/upload friction are proven. Server-side replay rendering is part of the first VOD evidence beta.

Shipping gates:

- Internal prototype: Layers 0 through 2 prove the evidence spine and one readable Coach Card.
- First external beta: Layers 0 through 4 prove review window selection, replay-rendered VOD confirmation where possible, Current Habit, and habit attempts.
- Monetized beta: Layer 5 adds entitlements, credits, billing, upgrade copy, and refund/limited-data policy.
- Chat beta: Layer 6 adds controlled reviewed-moment follow-up, not broad generic chat.
- Optional native/local capture beta: only after replay-rendered web VOD demand and local capture/log friction are proven.

### Layer 0: Foundation And Evidence Schema

Goal:

- Set up the web-first repo, local dev, shared schemas, evidence spine, and primary web UI shell.

Deliverables:

- Monorepo scaffold.
- Primary web app shell.
- API service shell.
- Database schema/migrations.
- Local Docker Compose for Postgres and Redis.
- Basic auth placeholder.
- Initial design system.
- Finding, evidence, review window, reviewed moment, report envelope, and quality-check schemas.
- Stub schemas for habit, habit attempt, feedback, credits, VOD, local logs, and chat citations may be documented in `packages/coaching-schema`, but do not require production tables yet.
- `EvidenceItem`, `EvidenceRef`, `CoachingFinding`, `ReportEnvelope`, and `QualityCheck` schemas in `packages/coaching-schema`.
- Migrations for users/accounts/matches/raw snapshots/participants/jobs/review windows/reviewed moments/reports/findings/evidence/finding refs/quality checks.
- First Coach Card quality gate skeleton.
- Basic privacy/export/delete controls for generated reports.
- Riot disclaimer visible in product surfaces used by the MVP.

### Layer 1: Focused Riot Match Import MVP

Goal:

- Import ranked matches and identify ranked ADC review windows.

Deliverables:

- Manual Riot ID lookup preview clearly labeled as unverified.
- PUUID resolution.
- Match list import.
- Match detail/timeline storage.
- Immutable raw match/timeline snapshots stored by hash.
- Normalized match and participant rows.
- Evidence items for deaths, objectives, item completions where available, and derived CS phase metrics.
- Match list UI.
- Basic match detail page.
- Ranked ADC match filter.
- Candidate review-window selector for deaths, objective setup, resets, farm-drop windows, and major swings.
- Prototype limits that prevent manual lookup from creating durable mistake memory, private chat, paid account history, or account-ownership claims.

### Layer 2: Timeline Coach Card

Goal:

- Generate one evidence-backed Coach Card from Riot data that demonstrates coaching style without report bloat.

Deliverables:

- Report schema.
- Reviewed moment schema.
- Review window schema.
- Basic stat/timeline analysis.
- CS/min phase tracker.
- First build/rune/matchup notes only when they directly affect the reviewed moment.
- First short ADC job-to-be-done / win-condition note with confidence label.
- One major improvement.
- Positive feedback section.
- Source/confidence labels on findings.
- Major claims stored as `coaching_findings` rows.
- Evidence citations stored through `evidence_items` and `finding_evidence_refs`.
- Report JSON references finding IDs.
- Quality checks block publication when a major finding lacks primary evidence.
- Quality checks also block or revise generic prose, missing positive behavior, missing next-game habit, unsupported visual/hidden-information claims, live-advice language, and role/rank mismatches.
- One primary next-game habit stored in the report payload.
- Coach Card page UI.

### Layer 2.5: Entitlements And Free Coach Card

Goal:

- Define Free vs Core report depth, provisional review units, and upgrade placeholders early so UX and data schemas do not need to be reworked later.
- Make first-run, locked previews, usage metering, and upgrade copy consistent with the evidence-depth ladder before paid features expand.

Deliverables:

- Free Coach Memo / Coach Card format.
- Core full Coach Card/report format.
- First-run onboarding flow and sample Coach Card state.
- Current Habit page shell that can display the report-embedded primary habit; persistent habit attempts wait until Layer 4.
- Report entitlement snapshot model.
- Locked-section preview components.
- Usage event tracking for free Coach Cards, Core report depth, and provisional review-unit placeholders; real VOD credits and paid enforcement wait until Layer 5.
- Billing/upgrade placeholder UI without full Stripe integration.
- Plain upgrade copy tied to missing evidence, mistake memory, chat, and VOD credits.
- Provisional private-beta review units that can later map cleanly to paid VOD credits.

### Layer 3: Replay-Rendered Reviewed-Moment VOD

Goal:

- Let users provide a downloaded `.rofl` replay or fallback clip/VOD for one selected review window and receive timestamped coaching without manual conversion.

Deliverables:

- `.rofl` replay selection/upload UI with manual clip/full-VOD fallback.
- Replay asset model.
- Replay render job model.
- Server-side replay render job orchestration.
- Render worker pool/environment plan.
- Patch/client compatibility detection.
- Replay-control readiness check inside render workers.
- Server-side `.rofl` launch and selected-window render control.
- WebM/MP4 rendered output upload to private object storage.
- Render failure states for unsupported patch, render capacity unavailable, Replay API unavailable, render failure, user cancel, and low alignment confidence.
- Clip/full-VOD fallback upload UI.
- Signed upload flow.
- Review-window selection.
- Video metadata worker.
- Separate asset/job/segment state machines.
- Deterministic segment keys and segment-level retry behavior.
- Video-time to game-time alignment fields and confidence.
- Segment extraction for selected window only.
- Segment observations stored as `evidence_items`.
- VOD-confirmed finding written into canonical `coaching_findings`.
- Evidence drawer with clip timestamp.
- VOD coaching claims are marked memory-eligible through canonical `coaching_findings`; actual mistake-pattern occurrence writes begin in Layer 4.
- VOD upload consent, retention controls, private-by-default assets, deletion propagation, and redacted sharing flow.

### Layer 4: Mistake Memory And Habit Attempts

Goal:

- Make the product feel like a coach over repeated games by tracking one active habit.

Deliverables:

- Initial ranked ADC mistake categories.
- Mistake pattern normalization.
- Recurring mistake/strength tracking.
- Persistent `practice_habits`, `habit_attempts`, and `user_feedback_on_findings`.
- Promotion of memory-eligible `coaching_findings`, including timeline-only and VOD-confirmed findings, into `mistake_pattern_occurrences` only after evidence thresholds pass.
- Current focus habit.
- Habit attempts across the next three ranked games.
- Report quality gates.
- Focused current-habit dashboard.
- Memory context available to future reports and controlled chat as cited pattern evidence, not as uncited model memory.
- Verified account-linking gate for production saved profiles, or an approved alternative ownership-verification model.
- Mistake memory evidence inspection, archive/reset, export, and source-deletion propagation.

### Layer 5: Subscription Packaging And Credits

Goal:

- Turn the entitlement scaffolding into real subscription tiers, VOD credits, and processing-cost controls before expensive review and chat usage expands publicly.

Deliverables:

- Free Coach Memo limits.
- Core Coach limits.
- VOD Review Pass credit.
- Pro Review Credits plan.
- Usage metering.
- Stripe integration.
- Billing UI.
- Upgrade prompts tied to missing evidence.
- Credit refund path for failed quality gates.
- Riot disclaimer surfaces.
- Billing renewal/cancellation disclosures.
- Privacy controls available to all tiers.
- VOD/chat consent surfaces.

### Layer 6: Controlled Reviewed-Moment Follow-Up

Goal:

- Let users ask a small number of grounded follow-up questions about reviewed moments.

Deliverables:

- "Ask about this moment" action.
- Evidence-scoped retrieval.
- Scope resolver that converts the selected reviewed moment into an explicit allowed evidence/finding set before retrieval.
- Citation verifier before assistant messages are stored.
- Cited answer schema.
- Known-vs-inferred limits.
- Follow-up usage caps.
- Hidden-information refusal policy.
- Active-match lockout.
- Source-deletion-aware retrieval.
- Chat thread export and deletion.

### Layer 7: Role Expansion

Goal:

- Expand from ADC to the next role only after the ADC loop proves quality, retention, and willingness to pay.

Deliverables:

- Jungle reviewed-moment taxonomy.
- Role-specific quality gates.
- Role-specific habit patterns.
- Role/champion-specific analysis beyond ADC.
- Broader matchup, win condition, pathing, build, and rune modules where evidence quality supports them.

### Layer 8: Optional Native Capture And Local Logs

Goal:

- Add optional native/local logging after the web reviewed-moment and server-rendered VOD loops have proven value. This layer must not be required for the initial replay upload and coaching flow.

Deliverables:

- Native/local capture app only if justified by entry criteria.
- Login/device pairing for local logs/capture.
- Local game detection.
- Live Client Data polling.
- Local event log format.
- Upload after match.
- Local-log report enrichment.
- Native post-game state machine.
- Active-match UI restricted to capture/logging status only.
- Native first-run consent and local delete controls.
- No Riot API keys or server secrets in native code or bundles.
- Revocable, scoped, rotated device pairing tokens.
- Signed native app updates.
- Configured-folder-only file access; no broad filesystem scanning.
- Uninstall path that can delete local app data.

Entry criteria:

- Web app can import matches.
- Web app can generate evidence-backed Coach Cards.
- Replay-rendered reviewed-moment VOD has repeat demand.
- Users cite local evidence/capture friction as a major blocker after the web replay-rendering flow exists.
- Mistake memory is useful enough that better local timing would improve it.
- Local logging or capture materially improves top findings.
- Native post-game state machine is implemented and tested.
- Backend rejects coaching/chat/report generation for active or unfinalized sessions.
- Active-match UI has been reviewed for forbidden live UX.

### Layer 9: Full VOD Upload Review

Goal:

- Expand from reviewed-moment VOD into selected-moment bundles and full-game VOD notebooks.

Deliverables:

- VOD upload UI.
- Signed upload flow.
- Video metadata worker.
- Segmenting pipeline.
- Asset/job/segment state machines.
- Segment-level cost tracking and budget policy.
- Backfill windows when quality checks find unsupported decisive claims.
- Timestamped findings UI.
- Role-specific VOD review templates for laners, junglers, supports, and carries.
- Full-depth VOD coaching claims with positive feedback, better-play alternatives, and practice habits.
- Clickable evidence drawer for each major VOD-sourced finding.
- VOD segment observations write to `evidence_items`.
- VOD coaching claims write to canonical `coaching_findings` and, when Layer 4 memory is active, into mistake memory after evidence thresholds pass.

### Layer 10: Full Ask-the-Coach Chat

Goal:

- Let higher-tier users ask grounded follow-up questions about games already reviewed by the system.

Deliverables:

- Chat thread and message models.
- Knowledge chunk generation from `coaching_findings`, `evidence_items`, report sections, VOD observations, local-log summaries, and active mistake patterns.
- Scope resolver before retrieval.
- Retrieval service filtered by user, resolved match scope, source status, quality status, source type, and subscription tier.
- Citation verifier before assistant messages are stored.
- Chat API with cited evidence.
- Match report "Ask about this game" entry point.
- VOD-sourced finding "Ask about this timestamp" entry point.
- Coach Chat page with scope selector and evidence drawer.
- Chat answers include current habit and recurring mistake context when relevant.
- Tier gating for Core scoped follow-up and Pro VOD chat.
- Hidden-information refusal policy.
- Active-match lockout.
- Source-deletion-aware retrieval.
- Chat thread export and deletion.
- Per-answer known/inferred/unknown limits.

### Layer 11: Auto-Capture And Full Replay Automation

Goal:

- Reduce remaining capture friction for Pro/VOD users after selected-window server-side replay rendering and optional native capture exist.

Deliverables:

- Native/local capture settings.
- Full-game replay render automation where cost, storage, patch compatibility, and UX are proven.
- Configured replay-folder detection with explicit consent.
- Segment recording.
- Upload queue.
- Match-to-VOD linking.
- Replay/post-game state feature flag.
- Separate auto-record and auto-upload consent.
- Post-game-only upload/analysis gating.

---

## 17. Initial Implementation Checklist

### Planning

- [x] Create initial `PLAN.md`.
- [x] Decide exact initial backend stack: Python FastAPI, SQLAlchemy, Alembic, Pydantic.
- [x] Decide database stack: Supabase Postgres with Postgres full-text and `pgvector` when retrieval begins.
- [x] Decide MVP deployment target: Railway for API/workers/Redis-compatible services where feasible, with replay rendering kept portable for specialized hosts.
- [x] Decide MVP AI execution model: direct OpenAI Responses API calls with Structured Outputs, not Agents SDK as the core pipeline.
- [ ] Decide auth provider: Supabase Auth preferred if using Supabase heavily, Clerk acceptable if product/auth UX wins.
- [ ] Register Riot Developer Portal app for prototype key.
- [ ] Require login for saved reports, habits, memory, VOD uploads, and private reviewed-game follow-up.
- [ ] Provide a demo/mock Coach Card before account creation.
- [ ] Draft privacy policy and Riot disclaimer.
- [ ] Draft Terms/acceptable use covering no live assistance, no scraping, no impersonation, no harassment through shared clips, and no API bypass.
- [ ] Define data retention matrix.
- [ ] Define consent records and versioning.
- [ ] Define account unlink, export, delete, and source-deletion propagation.
- [ ] Define manual Riot ID prototype limits and production RSO launch gate.
- [ ] Define server-side replay rendering protocol, including `.rofl` input policy, render worker environments, replay controls, render output handling, and failure states.
- [ ] Define post-game-only source state machine for replay/VOD processing and any later native capture/logging.
- [ ] Define VOD upload/share privacy model.
- [ ] Define chat hidden-information refusal policy.
- [ ] Verify current Riot policy requirements against the final shipped feature set before production.

### Scaffold

- [ ] Initialize git repo if needed.
- [ ] Create monorepo structure.
- [ ] Scaffold web app.
- [ ] Scaffold API service.
- [ ] Scaffold worker service.
- [ ] Add SQLAlchemy/Alembic/Pydantic baseline.
- [ ] Add Redis queue baseline with durable Postgres job state.
- [ ] Scaffold replay-renderer service/workspace only when Layer 3 begins.
- [ ] Add local Postgres/Redis Docker Compose.
- [ ] Add local S3-compatible storage or documented R2/Supabase Storage dev flow.
- [ ] Add shared schemas package.
- [ ] Do not scaffold native/local logging until its entry criteria are met. The first `.rofl` review flow must remain web upload plus server-side render workers.

### UX And Entitlements MVP

- [ ] Build first-run "Start your first review" flow.
- [ ] Add manual Riot ID lookup preview disclosure in onboarding.
- [ ] Add compact match picker and empty/sample Coach Card state.
- [ ] Render Coach Card with verdict, habit, top finding, positive behavior, evidence label, and data receipt above optional detail shelves.
- [ ] Build Current Habit page shell with cue, success metric, evidence count placeholder, and last reviewed moment; persistent habit attempts wait until Mistake Memory MVP.
- [ ] Define Free Coach Memo, Core Coach, VOD Review Pass, and Pro Review Credits entitlements.
- [ ] Add `subscription_entitlements`, `usage_events`, and `report_entitlement_snapshots` migrations.
- [ ] Track provisional private-beta review units through usage/report entitlement records until the Layer 5 credit ledger exists.
- [ ] Add locked-section preview components for deeper findings, mistake memory, VOD confirmation, and scoped follow-up.
- [ ] Add upgrade copy that explains missing evidence before the CTA.
- [ ] Add billing/credits placeholder UI before full Stripe integration.

### Riot MVP

- [ ] Add server-only env handling for Riot API key.
- [ ] Build Riot API client.
- [ ] Build manual Riot ID lookup preview with unverified-copy and prototype limits.
- [ ] Resolve Riot ID to PUUID.
- [ ] Import match IDs.
- [ ] Import match detail and timeline.
- [ ] Store immutable raw match/timeline snapshots by hash.
- [ ] Normalize key participant stats.
- [ ] Add durable `analysis_jobs` with idempotency keys for import and report generation.
- [ ] Create first `evidence_items` for deaths, objectives, item completions where available, and CS phase metrics.
- [ ] Add rate limits and abuse monitoring for manual lookups.
- [ ] Keep Riot API key server-side only and add bundle/log secret checks.

### Coaching MVP

- [ ] Define report JSON schema.
- [ ] Define reviewed moment schema.
- [ ] Define review window schema.
- [ ] Define Coach Card payload schema.
- [ ] Define evidence reference schema.
- [ ] Add `EvidenceItem`, `EvidenceRef`, `CoachingFinding`, `ReportEnvelope`, and `QualityCheck` schemas to `packages/coaching-schema`.
- [ ] Add `evidence_items` table and API evidence drawer shape.
- [ ] Add `coaching_findings` table for durable finding rows.
- [ ] Add `finding_evidence_refs` join table.
- [ ] Add report `input_digest`, `generator_version`, `prompt_version`, `model_version`, and `supersedes_report_id`.
- [ ] Create new report revisions for VOD/local-log enrichment or generator changes instead of overwriting published reports.
- [ ] Define finding source labels.
- [ ] Define claim-level source labels, privacy metadata, and source-deletion metadata.
- [ ] Define known/inferred/unknown fields and confidence calibration rules.
- [ ] Define data limitations schema for reports.
- [ ] Implement baseline metrics.
- [ ] Implement CS/min phase tracker.
- [ ] Implement only build/rune/matchup notes that directly affect the reviewed moment.
- [ ] Implement one short ADC job-to-be-done / win-condition note with confidence label.
- [ ] Implement review-window selection for ranked ADC games.
- [ ] Implement death timing heuristics.
- [ ] Implement objective timing heuristics.
- [ ] Implement recall/item timing heuristics.
- [ ] Add one primary next-game habit to every Coach Card.
- [ ] Add positive feedback to every Coach Card.
- [ ] Add first report quality checks.
- [ ] Block publication when a major/critical finding lacks primary evidence.
- [ ] Add quality checks for live advice, active-match coaching, hidden-information claims, uncited match-specific claims, alternate MMR/ELO language, and deleted/unauthorized evidence.
- [ ] Add retry behavior for reports that need revision.
- [ ] Add limited-data rendering for honest but incomplete reports.
- [ ] Generate first Coach Card.
- [ ] Render first Coach Card in web UI.
- [ ] Render citations by resolving `evidence_item_id`, not by trusting free-form text.

### Mistake Memory MVP

- [ ] Define mistake pattern schema.
- [ ] Define practice habit schema.
- [ ] Define habit attempt schema.
- [ ] Define finding feedback schema.
- [ ] Map report findings to normalized pattern keys.
- [ ] Track repeated issues across matches.
- [ ] Track repeated strengths across matches.
- [ ] Add weighted promotion scoring with evidence strength, recency, role/champion fit, and decay.
- [ ] Promote the highest-impact repeated issue into current focus habit.
- [ ] Promote evidenced repeated strengths into positive patterns.
- [ ] Add next-three-games habit attempt tracking.
- [ ] Store user feedback on findings for future calibration.
- [ ] Show recurring mistake memory on the Current Habit page.
- [ ] Add archive/reset/export/delete controls for mistake memory.
- [ ] Remove or recalculate pattern occurrences when source reports/VODs/logs are deleted.

### Reviewed Moment VOD MVP

- [ ] Define selected review-window replay/upload flow.
- [ ] Define replay asset, render job, rendered asset, and fallback upload models.
- [ ] Define server-side render status APIs.
- [ ] Define render worker environment, patch compatibility, and replay-control readiness checks.
- [ ] Define selected-window render protocol from `.rofl` to WebM/MP4.
- [ ] Define render failure, retry, cancellation, and credit/refund semantics.
- [ ] Define VOD consent, retention, redaction, and share-link models.
- [ ] Add signed upload endpoint.
- [ ] Add processing job model.
- [ ] Add separate asset/job/segment states.
- [ ] Add deterministic segment keys and segment-level retries.
- [ ] Add video-time to game-time alignment fields and confidence.
- [ ] Add segment cost tracking and budget policy.
- [ ] Build server-side replay render worker for `.rofl` rendering.
- [ ] Add web `.rofl` upload/selection flow.
- [ ] Add render-worker replay launch and replay-control path.
- [ ] Add rendered WebM/MP4 object-storage output path with checksums.
- [ ] Add FFmpeg metadata probe.
- [ ] Segment only the selected review window.
- [ ] Store segment observations as `evidence_items`.
- [ ] Generate one VOD-confirmed coaching claim.
- [ ] Write VOD coaching claims into canonical `coaching_findings` rows.
- [ ] Attach clip timestamp and source label.
- [ ] Mark VOD-sourced coaching claims as memory-eligible; actual mistake-memory occurrences begin in Layer 4.
- [ ] Restore provisional review unit or paid credit, or mark limited-data, if quality gate fails.
- [ ] Add delete propagation for VODs, generated clips, findings, chunks, embeddings, and share links.

### Controlled Follow-Up MVP

- [ ] Define minimal chat thread/message schema for reviewed-moment follow-up; full standalone chat history expansion waits for Layer 10.
- [ ] Define minimal source-scoped knowledge chunk schema for completed reviewed moments; broad cross-game chunking waits for Layer 10.
- [ ] Generate chunks from completed reports.
- [ ] Generate chunks from `coaching_findings` and `evidence_items`.
- [ ] Generate chunks from VOD segment observations.
- [ ] Implement scope resolver before retrieval.
- [ ] Add retrieval filtered by user, resolved match scope, source status, quality status, source type, and subscription tier.
- [ ] Add retrieval filters for active-match lockout and source deletion status.
- [ ] Add citation verifier before storing assistant messages.
- [ ] Add chat endpoint with cited evidence.
- [ ] Add answer schema with evidence, inference, limits, confidence, and practice habit.
- [ ] Add evaluator checks for missing citations and unsupported hidden-information claims.
- [ ] Add refusal/qualification rules for live tactical help, unsupported hidden information, teammate scoring, and MMR/ELO replacement.
- [ ] Add "Ask about this moment" action on Coach Cards.
- [ ] Add "Ask about this timestamp" action on VOD-sourced findings.
- [ ] Add tier gating for Core scoped follow-up and Pro VOD chat.
- [ ] Add chat thread export and deletion.

---

## 18. Settled Decisions And Open Questions

### Settled Product Decisions

- Initial player segment: Gold to Emerald ranked solo queue ADC / bot carry players who play several ranked games per week and are willing to provide a downloaded `.rofl` replay or fallback clip/VOD after a painful loss.
- First role focus: ADC. Jungle should be the second role after the reviewed-moment loop and evidence quality gates work.
- First VOD shape: replay-rendered reviewed-moment clips from `.rofl` where possible, manual uploaded clips/VODs as fallback, selected-moment bundles second, full-game VOD later.
- First chat shape: scoped reviewed-moment follow-up before broad match or cross-game chat.
- First paid moment: support both Core subscription for habit continuity and a one-off VOD Review Pass for one serious reviewed moment.
- First login posture: saved reports, habits, memory, VOD uploads, and private follow-up require login; users can see a demo/mock Coach Card before account creation.
- VOD-required claim classes: wave state, spacing, target selection, camera/map awareness, cooldown trading, and mechanical execution require VOD before becoming major findings, or must be clearly labeled as missing evidence.

### Remaining Product Open Questions

1. What criteria unlock full-history chat beyond reviewed-moment and match-scoped follow-up?
   - Direction is settled: both single-match and all-reviewed-games chat should exist eventually. The remaining question is what citation coverage, cost, latency, and answer-quality thresholds must be met before full-history chat ships.

2. What private beta threshold proves the reviewed-moment wedge?
   - Recommended: define activation, clip-upload attempt rate, second-review request rate, habit-return rate, and finding usefulness ratings before expanding roles.

3. What threshold proves optional native/local logging is worth building?
   - Recommended: require repeat server-rendered VOD demand plus evidence that local timing/capture evidence, not lack of interest, is blocking better reviews. The initial replay evidence path is settled as web upload plus server-side rendering.

4. How much should finding disputes influence future generation?
   - Direction is settled: users can mark findings as useful, obvious, wrong, too generic, needs video, or not actionable, and disputed findings should not promote durable patterns unless confirmed. The remaining question is how that feedback should recalibrate prompts, heuristics, and future reports.

### Technical

1. Backend language:
   - Settled for MVP: Python FastAPI for API, Python workers for AI/video/background jobs.
   - Use SQLAlchemy 2.x, Alembic, Pydantic, Redis-backed workers, and shared JSON Schema contracts.

2. Auth provider:
   - Direction: Supabase Auth if we lean into Supabase for database/storage; Clerk remains acceptable if its product UX is clearly better.

3. AI provider:
   - Settled for MVP: use OpenAI API directly through Responses API with Structured Outputs.
   - Do not use Agents SDK as the core deterministic pipeline. Keep a provider abstraction so future models/providers can be tested later.

4. Storage:
   - Direction: Cloudflare R2 or Supabase Storage for `.rofl`, rendered WebM/MP4, clips, frames, and artifacts.
   - Postgres stores metadata, checksums, privacy/deletion state, and object keys; object storage stores the large files.

5. Deployment:
   - Settled for MVP: Railway for API, Redis/queue services, AI/video workers, scheduler/queue consumers, and render orchestration where feasible.
   - Replay render workers must stay portable because they may need specialized hosts if Railway cannot support the required client/render environment.

6. Retrieval storage:
   - Settled: start with Postgres full-text plus `pgvector` inside Supabase Postgres. Do not add a separate vector database until query scale or quality proves it is necessary.

7. Replay rendering implementation details:
   - Need choose exact server-side render worker packaging, supported render environments, League client/version management strategy, output format profile, replay-control capability checks, and how much `.rofl` metadata parsing is safe before replay playback.
   - Recommended: render selected windows first, keep manual video upload as fallback, and treat patch-incompatible replays as honest limited/fallback states rather than pretending they can be decoded.

8. Database/runtime platforms:
   - Rejected for MVP core: Convex and SpacetimeDB/Spaceline-style unified database/runtime architectures.
   - Reason: this project needs mature Postgres, SQL joins, constraints, migrations, JSONB, `pgvector`, billing/audit trails, object storage references, durable job state, and long-running worker orchestration.

---

## 19. Quality Bar for "Flawless" Coaching

The app should not pretend to know what it cannot know.

Every finding should have:

- Evidence.
- Confidence.
- Impact level.
- Known facts, inferred interpretation, and unknown evidence gaps.
- A better play or repeatable behavior.
- A practice habit.
- A source label and data limitation note when relevant.

Every Coach Card should additionally have:

- One reviewed moment.
- One coach verdict.
- One positive behavior.
- One primary next-game habit.
- One visible evidence drawer.

The app should distinguish:

- Confirmed mistakes from video.
- Inferred mistakes from stats/timeline.
- Possible issues that need VOD confirmation.
- Passed reports from limited-data reports that are useful but incomplete.
- Replay-rendered evidence from fallback manual video and from timeline-only reports.

The app should avoid:

- Generic advice.
- Overconfident claims from incomplete data.
- Any live-match coaching, report preview, chat answer, model call, or retrieval from active/unfinalized local capture sessions.
- Visual coaching claims when `.rofl` rendering failed and no fallback video exists.
- Judging every death as bad.
- Ignoring good plays.
- Producing huge reports without priority.
- Making the first experience feel like a generic match report instead of a reviewed moment.
- Exposing private VODs, local logs, chat, evidence drawers, or mistake memory without user scope and deletion/export controls.

Dangerous generic AI coach failure modes:

- Unsupported certainty: the report claims intent, wave state, camera awareness, enemy pathing, or comms without evidence. Prevention: require known/inferred/unknown fields and downgrade unsupported claims.
- Stat-card masquerading as coaching: the report lists metrics without explaining why they mattered or what to practice. Prevention: every major finding needs why-it-mattered, better play, and a measurable habit.
- Advice flattening across skill bands: a Silver ADC and Master jungler receive the same coaching shape. Prevention: quality gates check rank band, role, champion, tier, and analysis level.
- Pattern overpromotion: unrelated deaths across roles become one fake recurring mistake. Prevention: weighted promotion scoring, role/champion matching, evidence thresholds, and decay.
- Hollow positivity: the report praises the player without showing the valuable behavior. Prevention: positive findings need evidence, context, and a repeatable cue.
- Finding overload: a paid report buries the one useful habit under too many notes. Prevention: report caps are maximums, and every report must name a primary focus before secondary detail.
- Generic chat answer: Ask-the-Coach answers with League theory instead of the reviewed game. Prevention: retrieve match-specific evidence first and cite it before adding knowledge-based framing.
- Privacy drift: evidence, VOD clips, logs, chat, or mistake-memory occurrences outlive their source data. Prevention: source-deletion propagation, retrieval disabling, export/delete controls, and private-by-default evidence objects.
- Live-boundary drift: optional native capture status grows into live stats, alerts, or soft tactical prompts. Prevention: `CAPTURING_IN_GAME` quarantine, forbidden live UX list, active-match lockout, and server-side rejection of analysis/chat/model calls.

The strongest version of the product will feel like:

- "This coach saw the game."
- "It noticed what mattered."
- "It gave me one habit I can actually practice next game."

---

## 20. Product Value Thesis

This product has significant user value only if it does what existing tools do not do well.

### 20.1 What Existing Tools Already Do Well

The market already has strong products for:

- Build recommendations.
- Rune imports.
- Champion select scouting.
- In-game overlays.
- Match history.
- Basic post-game stats.
- Profile lookup.
- Champion stats and tier lists.
- Generic performance badges.

These features are necessary but not sufficient.

### 20.2 What This Product Must Do Better

The product should separate itself by becoming the player's coaching system of record.

It must:

- Find the one moment worth fixing next.
- Review games with evidence.
- Explain the why behind mistakes.
- Highlight positive behaviors.
- Remember recurring patterns.
- Turn repeated patterns into practice habits.
- Let users ask follow-up questions about reviewed games.
- Use VOD review to validate what stats cannot prove.
- Be honest about uncertainty.
- Feel closer to a coach's notebook than an analytics dashboard.
- Make paid tiers feel like better evidence and continuity, not like withheld basic coaching.
- Keep the first habit visible enough that the user can carry it into the next queue without studying a report.

### 20.3 Do Not Build Traps

Avoid these traps:

- Building a generic stats dashboard as the core product.
- Competing mainly on rune/build import.
- Leading with a live overlay.
- Producing long reports users will not act on.
- Making unsupported AI claims.
- Hiding uncertainty.
- Treating VOD review as a small add-on instead of the premium differentiator.
- Delaying all VOD proof until after optional native capture or broad Core features.
- Expecting users to manually convert `.rofl` replays, record whole games, trim clips, or manage codecs before the product can coach visually.
- Treating chat as generic League Q&A instead of reviewed-game coaching.
- Selling "unlimited VOD" or vague premium access without clear review credits, failure handling, and partial-result policy.
- Making native/local-log benefits look available before their entry criteria are met.

### 20.4 Success Criteria

The product is working if users say:

- "It found the mistake I keep making."
- "It found the exact moment that tilted the game."
- "It showed me the exact clip."
- "It explained why the play lost value."
- "It told me what to do next game."
- "It remembered that I fixed this habit."
- "It feels more specific, faster, and more useful than a stat tracker."

---

## 21. Sources Checked

- Riot League of Legends developer docs: https://developer.riotgames.com/docs/lol
- Riot API reference index: https://developer.riotgames.com/apis/
- Riot general policies: https://developer.riotgames.com/policies/general
- Riot developer portal docs on rate limits/API keys: https://developer.riotgames.com/docs/portal
- OpenAI Responses API docs: https://platform.openai.com/docs/api-reference/responses
- OpenAI vision guide: https://platform.openai.com/docs/guides/images-vision
- OpenAI Structured Outputs guide: https://platform.openai.com/docs/guides/structured-outputs
- Next.js App Router docs: https://nextjs.org/docs/app
- Supabase Postgres/pgvector docs: https://supabase.com/docs/guides/ai/vector-columns
- Supabase Edge Functions docs: https://supabase.com/docs/guides/functions
- Railway deployment/docs: https://docs.railway.com/
- Convex database docs: https://docs.convex.dev/database
- SpacetimeDB docs/FAQ: https://spacetimedb.com/docs/intro/faq
- pgvector repository/docs: https://github.com/pgvector/pgvector

Compliance/privacy note:

- Market analysis is not an authority for Riot compliance, privacy, consent, account-linking, native/local capture behavior, or subscription/legal requirements. Those reviews should rely on the current plan, current Riot policies, and counsel-approved legal/privacy requirements.

---

## 22. Immediate Next Step

Recommended next action:

> Turn this `PLAN.md` into a concrete technical spec for the Reviewed Moment beta path, explicitly split into sequential slices: Layers 0-2 for the web/Riot/timeline Coach Card prototype, Layer 2.5 for entitlement and Current Habit scaffolding, Layer 3 for `.rofl` replay-rendered selected-window VOD confirmation with manual video fallback, Layer 4 for first external beta mistake-memory and habit-attempt persistence, and Layer 5 for monetized paid credits.

Suggested first build target:

> A web app that starts with "Review a Game", imports a ranked ADC match by Riot ID, selects one high-impact review window, generates one evidence-backed Coach Card from match/timeline data, and surfaces the next-three-games habit immediately. Then layer in `.rofl` replay rendering through server-side render workers for VOD confirmation, manual clip upload as fallback, habit-attempt persistence on the Current Habit page, and paid-depth gates through clear entitlements and review credits.