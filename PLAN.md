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

> A web-first Reviewed Moment Coach for ranked ADC players: import one painful ranked match, identify one decisive moment, render the user's downloaded `.rofl` replay into reviewable video when visual evidence is needed, receive one timestamped Coach Card, commit to one next-three-games habit, and see whether that habit repeated, improved, or could not be judged.

The web app is the primary product surface. The first beta should be specified as sequential slices: onboarding, verified Riot account linking when available or manual Riot ID lookup preview during prototype, ranked match import, selected review-window detection, focused Coach Cards, entitlement/review-unit scaffolding, `.rofl` replay upload or selection with in-house replay rendering for one reviewed moment, optional fallback video upload for the same selected-window scope, and then persistent mistake memory with habit attempts.

Paid subscription packaging, broader dashboards, exports, standalone coach chat, live auto-capture, and local-log enrichment are later expansions. Replay rendering is not a later expansion: it is part of the premium evidence path because users cannot be expected to perform manual file conversion.

The first product must be fully serviceable as a web app. Users should download a `.rofl` replay from the Riot client, upload it through the web app, and let our backend replay-rendering service produce reviewable WebM/MP4 segments without any desktop install, manual recording, or file conversion. Optional native/local capture capabilities are later expansions only after the web product proves repeated VOD-backed review value.

The product should not be a generic stat tracker. It should behave like a serious coach:

- Identify the highest-impact mistake or coaching moment in the reviewed match.
- Explain why that moment mattered.
- Show the better alternative.
- Highlight one good decision or repeatable strength.
- Turn the review into one next-game habit.
- Track whether that habit improves across later matches.
- Offer richer analysis only after the reviewed-moment habit loop is working.

The most important product principles are:

> The app coaches after the game. It does not dictate live decisions during the game.

> The first user experience must show one reviewed moment and one next-game habit before it shows a broad analytics dashboard.

First-session product test:

> The user can close the app, queue again, and say exactly what cue they are practicing next game.

If the user instead remembers a CS chart, a match list, a locked report section, or an upload workflow more clearly than the next-game cue, the wedge failed.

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
- Fallback video upload.
- `.rofl` replay upload/selection as the user-facing replay input.
- Timestamped VOD-sourced findings after backend processing.
- Current Habit and, later, progress views.
- Subscriptions and billing after the monetized beta begins.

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
- A backend replay-rendering service starts as a Layer 3 private render canary because `.rofl` replay rendering is essential to the premium coaching promise, but broad replay-render availability is not assumed until render success, patch rollover, policy, cost, and failure-handling gates pass.
- The public contract must be stable before render hosting is fully proven: users upload `.rofl`, the backend creates replay/render/VOD jobs, private object storage owns artifacts, and technical failures restore review units instead of becoming user homework.
- The first render canary is current-patch, selected-window, one-region or one-environment, low-concurrency, and non-SLA. Broader patch coverage, multi-window bundles, full-game rendering, and paid availability wait until the canary proves reliability.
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
   - The product should label claims with canonical support labels: `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, or `limited_data`.

3. Post-game-first trust.
   - Many AI competitors lean into live advice. This product should own serious post-game review.
   - The player plays the game, then the coach reviews it.

4. VOD-first premium value.
   - Stat analysis is the baseline. VOD review is the emotional core and premium differentiator.
   - The highest-value user moment should be: "This coach actually saw my game."
   - The MVP should support selected-moment replay rendering from `.rofl` before broad full-game VOD. Fallback video upload is optional for the same selected-window scope, not the core consumer workflow.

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
- The post-review home is Current Habit, not a generic dashboard or report archive.
- Above-the-fold product language should emphasize verdict, cue, reviewed moment, evidence, and limits before metrics, shelves, filters, or upgrade copy.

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
- Support label and confidence.
- Known-vs-inferred limits.

User-facing object hierarchy:

```text
Review Session
  -> Reviewed Moment
  -> Coach Card
  -> Habit Assignment
  -> Habit Attempts
  -> Habit Memory
```

The backend may expose richer report, evidence, job, entitlement, and storage concepts, but the first product should not feel like navigating database objects. It should feel like a coach picked one assignment and is watching whether it changes behavior.

Non-negotiable Coach Card contract:

- A Coach Card is not publishable unless it has exactly one reviewed moment, one verdict, one primary improvement, one evidenced or conservatively evidenced positive behavior, one next-game habit, evidence refs, support labels, and known/inferred/unknown limits.
- Support labels and evidence compatibility must exist at the claim level, not only at the finding or report level.
- A finding may contain multiple claims with different evidence requirements.
- Timeline-only Coach Cards must not claim wave state, spacing, target selection, mechanics, cooldown trading, camera/map awareness, intent, comms, or hidden enemy information.
- Replay-rendered VOD can confirm world state and visible gameplay actions, but it cannot by itself confirm the player's original camera awareness, cursor attention, comms, or intent. Camera-awareness and screen-attention claims require uploaded player-POV evidence or a future source that actually captures camera state.

Full reports, VOD reviews, progress pages, and coach chat should all compose around reviewed moments and coaching findings.

The first target segment is:

> Gold II to Emerald IV ranked solo/duo ADC / bot carry mains who play at least 4 ranked games per week, usually queue again after losses, have 1-3 primary champions, and are willing to upload a recent `.rofl` replay or fallback selected-window video for one painful ranked game.

First external beta exclusions:

- Jungle, support, mid, top, ARAM, normals, flex queue, and Clash as primary supported experiences.
- Master+ players who require high-specificity VOD reasoning immediately.
- Users primarily seeking builds, runes, scouting, overlays, or live help.
- Users who want full-game VOD review as the first experience.
- Users whose main comparison point is a general League chatbot.

The first reviewed-moment taxonomy should stay narrow:

- Death before objective.
- Unsafe damage window or front-line positioning.
- Farm drop after lane phase.
- Bad reset or unspent gold before a fight.
- Positive disciplined fight entry.

The product can technically import other matches during prototyping, but the first marketing, examples, heuristics, quality gates, and report UI should be optimized for ranked ADC review.

### 2.1 VOD Review System

This is the premium, high-fidelity coaching product. The MVP version should be replay-rendered reviewed-moment VOD, not manually recorded full-game VOD.

The long-term VOD system analyzes replay-rendered, uploaded, or locally recorded game footage and can produce a detailed review with:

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

Layer 3 must not attempt this full list. The Layer 3 proof is one selected review window, one replay-rendered or fallback-uploaded clip, one visually supported or honestly limited Coach Card, and one next-game habit.

VOD evidence must be precise about source modality. Replay-rendered `.rofl` footage is usually world/spectator evidence: it can support visible wave state, positioning, spacing, and fight execution when the render shows them. It is not the same as player POV and must not be used to claim what the player saw, where their camera was, what their cursor did, what they intended, or what they heard in comms. Uploaded player-POV video can support camera/screen/cursor claims only when those details are actually visible.

The VOD review system should be built to support four modes:

- Replay-rendered reviewed moment: the user provides a `.rofl` replay through the web app and backend render workers turn the selected window into reviewable video.
- Reviewed-moment review: one user-selected or system-selected clip/window tied to a specific Coach Card.
- Selected-moment review: deaths, objective fights, brief trade/reset windows tied to one Coach Card, and major throws.
- Full-game review: a complete timeline of the match with categorized coaching notes.

Ship the selected-window VOD contract first, then attach replay rendering as the preferred input path where the current-patch render canary is available. Fallback video upload remains optional for users whose replay cannot be rendered because of patch, client, OS, permission, capacity, or policy constraints; it is not the normal consumer workflow. Ship full-game review only after the selected-moment pipeline is trusted, cost-controlled, and has survived patch rollover.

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

For the first external beta, "memory" can be intentionally thin:

- One active habit.
- One committed cue.
- Three attempt slots tied to later ranked games.
- Evidence-safe statuses: `not_observed`, `succeeded`, `repeated`, `unclear`, and `needs_vod`.
- User feedback on findings: `useful`, `obvious`, `wrong`, `too_generic`, `needs_video`, and `not_actionable`.

Full weighted pattern promotion, trend charts, drill plans, weekly notes, cross-role aggregation, and strength-pattern promotion should wait until the next-three-games attempt loop proves useful.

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

Riot's League developer policy lists training tools that let players view their own match histories and aggregate stats as approved use cases for production keys.

This product should position itself as:

- Self-improvement software.
- Post-game training.
- Match history analysis.
- Optional VOD review.
- Transformative coaching content.

This product is not an overlay product. Any future overlay or native UI is limited to capture status, must not include gameplay advice or contextual live stats, and needs separate compliance review before release.

### 3.2 Avoided Direction

The product must avoid:

- Live tactical calls like "go dragon now", "ward here now", "fight now", "enemy jungler is here".
- Game-session-specific information previously unknown to the player.
- Apps that dictate player decisions.
- Automated enemy ultimate cooldown tracking if not normally available through gameplay.
- Any MMR/ELO replacement system.
- Alternative ranking language such as "true MMR", "hidden ELO estimate", "real rank", "deserved rank", teammate rank score, or any proprietary ladder-equivalent rating.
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
- Every major claim must include a canonical claim support label, confidence, evidence references, and limits.

Minimal source-state gate for every layer:

```text
source_sessions
  state = created | ingesting | unfinalized | post_game_eligible |
          processing | published | quarantined | deleted
  active_match_detected = false
  analysis_allowed_at is not null
  source_deleted_at is null
  consent is valid
```

Report generation, chat retrieval, evidence drawers, model calls, notification systems, and user-facing analytics may use a source only after this gate passes. Layer 1/2 Riot imports can mark completed match/timeline sources as `post_game_eligible`; replay/VOD uploads require completed upload plus user consent and post-game attestation or metadata confidence; future native/local capture stays quarantined until match finalization.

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
- Source lifecycle, source lineage, and synchronous retrieval-disablement are implemented before any feature can publish reports, chat chunks, share links, or memory from private source data.
- Server-side replay rendering architecture, replay-control usage, client/version management, storage flow, and consent flow are accurately represented in Riot Developer Portal materials or reviewed through the appropriate Riot channel before public production launch.
- Production launch scope is feature-relative: optional native/local capture, full-game VOD, full-history chat, sharing, exports beyond privacy-required data access, and full replay automation do not need production gates until their layers ship, but any shipped surface must satisfy its corresponding consent, retention, deletion, account-ownership, Riot, and billing controls before public use.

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
- Champion proficiency and progression data where relevant.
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
- Persist manual lookup as an expiring `manual_lookup_session` or a link with `verification_level=manual_preview`, `durable_features_allowed=false`, and short retention, not as a verified account ownership relationship.
- Label the reviewed subject as "selected participant" rather than "you" unless account ownership is verified.

Production saved account features require RSO or another approved account-ownership verification flow:

- Persistent Riot account profile.
- Longitudinal mistake memory.
- Progress view.
- Coach chat over reviewed history.
- VOD-to-match linking that represents the account as the user's account.
- Account-linked paid tiers.
- Exports that represent data as the user's own account history.

If a user enters someone else's Riot ID and uploads a `.rofl` or VOD, the upload may be reviewed only as a standalone user-uploaded artifact or expiring preview. It must not create account-owned memory, private reviewed-history chat, paid account-linked history, VOD-to-account ownership claims, shareable progress profiles, or exports that imply ownership unless the target PUUID matches a verified account link.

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
- Live Client Data records are capture-only and quarantined while a match is active. They cannot be queried by report generation, chat retrieval, evidence drawers, model calls, notification systems, or user-facing analytics until a finalized post-game `source_session` exists.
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

Operational caveat:

- The Replay API is a local game-client API exposed by a running replay-capable client. It is not a cloud decoder for `.rofl` files.
- Render workers must verify that replay control is enabled, reachable, schema-compatible, and able to record to a local path before accepting a job lease.
- Replay API schema/version, recording codec behavior, camera targeting, patch compatibility, and client launch behavior are per-environment capabilities, not global assumptions.
- Any use of League Client/Game Client APIs, client automation, service accounts, cloud/VM environments, or commercial replay rendering must be reviewed against current Riot Developer Portal policies, Riot terms, and counsel-approved guidance before production.

Important caveat:

- League `.rofl` replay files are not normal videos. The AI review pipeline should treat replay files as a source that must be played and captured into video segments.
- The user-facing product must not ask users to manually convert `.rofl` files. The maximum acceptable user burden is downloading the replay from the Riot client and selecting or uploading that `.rofl` in our product.
- A `.rofl` replay is patch/client-version dependent. The renderer must detect incompatible replays and provide a clear fallback: timeline-only review, manual video upload, or retry when a compatible render environment is available.
- Replay rendering is post-game only. The Replay API must not be used for live-game assistance, overlays, tactical prompts, or hidden-information extraction.
- The renderer should prefer selected windows over full-game rendering until cost, latency, storage, and analysis quality are proven.
- Server-side replay rendering is a compliance-sensitive beta capability. If Riot approval, client feasibility, patch compatibility, or capacity is uncertain, the product must fall back to timeline-only review or user-provided video without pretending visual review occurred.

### 4.5 User-Provided Video

Support upload of:

- `.rofl` replay files as the preferred consumer input for VOD-backed review, routed through the replay renderer rather than treated as video.
- Full `.mp4` game recordings.
- OBS/Medal/Outplayed clips.
- Optional native/local auto-recorded files if that later layer exists.
- Replay-rendered segments.

Manual video upload is a fallback and pipeline-validation path, not a reason to weaken the normal `.rofl` product promise. It is appropriate when a replay is patch-incompatible, renderer capacity is unavailable, replay-control fails, policy gates block rendering, or the user already has a recording. Fallback video still uses the same private storage, checksum, consent, retention, deletion, evidence, and credit/partial-result rules as replay-rendered assets.

VOD uploads are required for true micro-level coaching:

- Wave state.
- Spacing.
- Mouse/camera behavior, only from uploaded player-POV evidence or another source that actually captures it.
- Skillshot usage.
- Cooldown trading.
- Target selection.
- Fight positioning.

### 4.6 Data Minimization, Retention, And Derived Data

The product stores Riot account data, match/timeline data, VOD assets, local logs, reports, findings, chat history, knowledge chunks, and mistake memory. Each data category must have a purpose, consent basis, retention period, export behavior, and deletion behavior.

Minimum rules:

- Reports, VODs, clips, evidence drawers, chat threads, local logs, knowledge chunks, mistake memory, and progress dashboards are private by default.
- Deleting a source uses a two-phase policy: first synchronously set descendant source objects and chunks to `retrieval_allowed=false`, revoke signed URL eligibility, revoke share links, disable affected pattern occurrences, and block future model/retrieval jobs; then run async hard-deletion, redaction, report revision, storage cleanup, vector cleanup, and memory recalculation jobs to completion.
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
| Raw Riot match/timeline JSON | While report/history is active; avoid indefinite raw retention | Delete match/report, account delete | Synchronously disables derived evidence/chunks; deletes derived report evidence and recalculates mistake memory |
| Normalized reports | Until user deletes or account closes | Delete report, export | Removes report chunks and pattern occurrences sourced to report |
| Raw local logs | Short period after report generation, such as 30 days, unless user pins | Delete local/server logs | Keeps only minimized evidence summaries if report retained; deletes raw-log chunks |
| Full VOD assets | Explicit default, such as 30-90 days after completed review unless user keeps | Delete VOD, export own upload where feasible | Immediately revokes URLs/share links and retrieval; deletes generated clips, VOD segment artifacts, VOD-sourced evidence, VOD-sourced chunks, share links |
| Generated clips | Same as parent VOD unless pinned/shared | Delete clip, revoke share | Removes clip evidence and share URL |
| Coach chat threads | Until thread deletion/account deletion, with inactivity review | Delete thread, export | Deletes messages and chat-derived chunks |
| Knowledge chunks/embeddings | No longer than source data | Controlled by source deletion | Must be retrieval-disabled before semantic ranking and then deleted or nulled when source is deleted |
| Mistake patterns/practice habits | Until user resets memory/account deletion | Archive, reset, delete, export | Occurrences removed when source report/VOD/log is deleted |
| Billing records | As legally required | View/download where applicable | Separate from coaching deletion; minimize stored gameplay data |

If a user deletes one VOD but keeps the account and reports, the account link, match row, `timeline_supported` claims, non-VOD memory occurrences, billing audit, and report revision metadata may remain. Playable VOD objects, generated clips, frames, VOD-sourced evidence, VOD chunks/embeddings, VOD-only claim support, share links, and VOD-sourced pattern occurrences must be disabled immediately and then deleted, redacted, retracted, downgraded, or recalculated according to the deletion job result.

Deletion propagation matrix:

| Deleted target | Immediate synchronous action | Async deletion/revision | Chat/retrieval outcome |
|---|---|---|---|
| Raw Riot match/timeline source for a user | Disable the user's source object and descendant chunks/evidence | Delete user-scoped evidence, report chunks, derived metrics, and memory occurrences; preserve only lawful non-content audit | Chat cannot retrieve raw snapshots or derived chunks; affected claims hide/retract/downgrade |
| Derived metric | Disable sourced evidence items and claims | Delete/redact metric payload or recompute retained report | Claims sourced only from the metric cannot be retrieved or cited |
| `.rofl` replay asset | Revoke signed URLs and mark replay/render descendants deletion-pending | Delete replay object, render logs with content, rendered outputs derived solely from replay | No replay/VOD evidence retrieval |
| VOD asset or generated clip | Revoke signed URLs, share links, VOD evidence, chunks, and claim support | Delete video, frames, thumbnails, clips; redact VOD model artifacts; revise reports; recalc memory | Chat cannot cite VOD; existing citations show source deleted or redacted |
| Evidence item | Set `retrieval_allowed=false` and source-deleted status | Delete payload or redact sensitive fields; update claim refs | Evidence drawer shows unavailable/deleted; no retrieval chunk remains eligible |
| Coaching claim/finding | Retract, source-limit, or downgrade unsupported claims/findings | Create a report revision or dynamically filter affected rendered report content | Chat retrieves only remaining published, non-deleted claims |
| Knowledge chunk/embedding | Set `retrieval_allowed=false` before semantic ranking | Delete chunk row or null content/embedding; verify vector cleanup | Retrieval excludes it before ranking |
| Chat thread/message | Mark thread/message deleted and disable citations | Delete/redact messages, chunks, embeddings, and content-bearing model artifacts | No future chat context or export except deletion audit |
| Mistake occurrence/habit evidence | Disable occurrence and recalc active eligibility | Remove occurrence and recompute pattern score/habit status | Memory cannot cite deleted occurrence |
| Share link/export artifact | Revoke public access immediately | Delete shared rendered page/cache/export objects | Public access returns revoked/deleted |
| Model attempt artifact | Set retrieval false and block inspection | Delete/redact raw inputs/outputs, VOD frames, source snippets, and chat content | Never used as retrieval context; non-content audit may remain |

---

## 5. Subscription Tiers And Credit Packaging

The packaging should separate habit continuity from expensive visual evidence. Paid tiers should sell better proof, precision, continuity, and follow-up, not generic report volume.

Users should understand two jobs:

- Continuous improvement after ranked games.
- A serious review of one painful game or moment.

The product should support both a subscription path and a one-off VOD review path.

Packaging ladder:

| Package | Evidence depth | User promise | Natural upgrade reason |
|---|---|---|---|
| Free Coach Memo | Limited Riot match/timeline evidence | See the coaching style and leave with one habit | More history, more reviewed moments, and mistake memory |
| Core Habit Coach | Fuller Riot match/timeline evidence across many games | Keep one active habit, update it from reviewed moments, and track whether it improves | Clip confirmation for claims timeline data cannot prove |
| VOD Review Pass | One VOD-backed moment or phase | Confirm the exact play visually without subscribing | Recurring VOD review and timestamp-aware follow-up |
| Pro Review Credits | Repeated VOD-backed reviews and clip-linked evidence | Make VOD review a recurring training workflow | Priority/review-depth additions only when their layers exist |
| Future AI Mastery | Full reviewed history plus drills and feedback loops | Turn reviewed evidence into a training program | Deferred until the core loop is excellent |

Tier gates should sell better proof, precision, continuity, and follow-up. They should not withhold basic respect, privacy rights, or a useful first coaching moment.

Packaging rule:

- Free proves the coaching style.
- Core Habit Coach sells habit continuity.
- VOD Review Pass sells one serious visual review.
- Pro Review Credits sell recurring visual evidence.
- No tier should make the product feel like a broad stats dashboard with more prose.

Package acceptance criteria:

- Free Coach Memo passes only if the user receives one complete Coach Card, one evidenced or conservatively evidenced positive behavior, one next-game habit, and plain source limitations before any locked preview or upgrade CTA.
- Core Habit Coach passes only if the user can see one active habit, why it was chosen, reviewed-moment history that supports it, and next-three-games attempt status without navigating a broad dashboard.
- VOD Review Pass passes only if one scoped review produces a usable clip-linked or fallback-video-backed Coach Card, restores/refunds the review unit on technical or quality failure, and does not require a subscription.
- Pro Review Credits passes only if recurring VOD credits are consumed after usable scoped reviews, have clear selected-moment/phase/full-game costs, and do not imply unlimited VOD or paid native/local capture availability.
- All packages fail if privacy rights, account unlinking, deletion, export, VOD deletion, chat deletion, share-link revocation, billing cancellation, or a real first habit are gated behind payment.

### 5.1 Free Coach Memo

Purpose:

- Satisfy the free-tier requirement.
- Let players feel the coaching style.
- Show the difference between `timeline_supported` and `vod_confirmed` coaching.

Product rule:

- Free should be a real coach memo, not a hollow teaser.
- Free should demonstrate the writing style, support labels, one positive behavior, and one habit.
- Free should not provide enough depth, history, or follow-up to replace paid review.

Features:

- Connect Riot account through verified account linking when available, or use clearly labeled manual Riot ID lookup preview during prototype.
- Automatic match import for the recent match list.
- Limited timeline Coach Cards:
  - One complete Coach Card after signup.
  - A possible limited ongoing allowance, such as 1 Coach Card per week, only if quality and cost support it.
- A free Coach Card includes:
  - Coach verdict.
  - One highest-impact finding.
  - One positive behavior to repeat.
  - One next-game habit.
  - Basic CS/min, death, objective, build, and rune context only when it explains the verdict.
  - Plain support label and data limitation disclosure.
- Locked preview of deeper findings where appropriate.
- Limited report archive, such as the latest 3 free Coach Cards, if it does not make Free feel like a broad match review app.
- No open coach chat.
- No VOD processing included.
- Upgrade prompts tied to missing evidence, clip confirmation, deeper reviewed moments, and mistake memory.
- No durable full mistake memory from manual Riot ID lookup alone unless account ownership and retention posture are ready.
- Privacy controls, account unlinking, report deletion, VOD deletion where applicable, chat deletion where applicable, export, share-link revocation, and billing cancellation must not be gated by paid tiers.

Report depth:

- Mostly descriptive plus light diagnosis.
- Avoid overwhelming low-rank or new users.
- Enough value to show the coaching style, but not enough depth to replace paid review.
- The free experience should end with a real next-game habit; it should not end with a paywall as the only actionable outcome.

Free acceptance criteria:

- The first 10 minutes of Free should get the user through account lookup/linking, one eligible match selection, one timeline Coach Card, one positive behavior, one habit, and a data receipt.
- Free must not end with locked previews as the primary outcome.
- Free must not create durable full mistake memory from unverified manual lookup alone.
- Free must not become a broad free match-history/stat app.

### 5.2 Core Habit Coach

Purpose:

- The main paid scalable coaching subscription for players who want a habit loop after many ranked games.

Product promise:

- Keep one active ranked habit, update it from reviewed games, and see whether the player repeated or improved it across the next games.
- The player gets more timeline-backed Coach Cards, Current Habit persistence, habit attempt tracking, and mistake continuity after evidence thresholds are met.
- Core should feel like the ranked-player habit plan, not the "full dashboard" plan.

Features:

- Full post-game analysis from Riot match and timeline data.
- Unlimited match import.
- Full AI Coach Cards and reports within a generous monthly fair-use cap.
- Role-specific feedback, starting with ranked ADC.
- Champion-specific benchmarks where evidence quality is high enough.
- CS/min tracker by game phase and over time.
- Build and rune notes only when they materially affect the reviewed moment, habit, matchup plan, or win-condition read.
- Post-game matchup review for the user's champion into the enemy lane/jungle matchup.
- Post-game win condition identification with support labels and confidence.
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

- Core should not center dense CS dashboards, broad build/rune modules, or "more report sections" as the main value.
- Unlimited report generation should not be promised if it encourages low-quality reviews.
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
- Core should create continuity across games, but it should still be honest when compatible VOD is needed for wave state, spacing, mechanics, or target-selection claims, and when player-POV evidence is required for camera-awareness or screen-attention claims.

Core acceptance criteria:

- The primary Core home is Current Habit, not a progress dashboard.
- Core can show more reviewed moments and supporting details, but it must keep one primary habit dominant.
- Core memory promotion requires evidence thresholds and user/account ownership posture.
- Core upgrade copy should sell continuity and habit attempts, not "full reports" as the main value.

### 5.3 VOD Review Pass

Purpose:

- Serve the user who wants one great review without forcing a subscription.

Product promise:

- One selected-moment or lane-phase VOD review that feels like a serious coach actually watched the play.

Features:

- One selected-moment VOD review credit first; lane-phase review is added only after selected-moment review is trusted and cost-controlled.
- Replay rendering where supported, with manual video fallback.
- Timestamped findings.
- Better-play alternatives.
- One positive behavior.
- One next-three-games habit.
- A limited number of follow-up questions about that reviewed moment only after controlled reviewed-moment chat exists.
- Credit refund or restoration if quality gates fail.
- Explicit VOD upload consent, retention controls, private-by-default assets, redacted sharing, clip deletion, and share-link revocation.

The pass should not force a subscription. It is the proof product for the user who wants one painful game or moment reviewed seriously.

Cost controls:

- Hard duration cap by review type.
- Segment before analysis.
- Follow-up chat scoped to reviewed evidence.
- Raw VOD retention policy.
- Limited-data output instead of over-spending to make weak evidence sound confident.

VOD Review Pass acceptance criteria:

- One pass covers the scoped render/upload, analysis, quality gate, and Coach Card publication for that review.
- A technical render/upload/analysis failure restores the pass or credit automatically.
- A limited or partial result consumes the pass only if it is a usable review and the user accepts it where required.
- The output includes one positive behavior and one next-three-games habit, not only timestamped critique.

### 5.4 Pro Review Credits

Purpose:

- Serve serious recurring users who want repeated VOD-backed review.

Packaging rule:

- VOD review should be usage-metered with credits or review units.
- A monthly Pro/VOD plan starts with review credits. Priority processing, clip library, and timestamp-aware chat are added only after their operational and chat layers are stable.
- Do not imply unlimited full-game video analysis.
- One VOD Review Pass or one credit should cover render, analysis, and Coach Card publication for the scoped review; users should not feel charged separately for every tiny processing step.

Suggested VOD credit model:

The table below is the target credit vocabulary. For the first monetized reviewed-moment product, expose only selected-moment pricing until role-phase and full-game review layers are actually available.

| Review type | Suggested credit cost | Output |
|---|---:|---|
| Selected-moment review | 1 credit | One primary clip-linked Coach Card for a death, objective fight, or decisive swing, plus optional supporting notes that do not compete with the habit. |
| Role-phase review | 2 credits | Lane phase, first jungle clear, support roam/vision phase, or teamfight package, added only after selected-moment review is reliable. |
| Full-game VOD notebook | 4 credits | Prioritized full-game review with 10 to 25 grouped findings. |
| Re-analysis of additional segments | 1+ credits | Additional clips or missed windows. |

Credit rules:

- Credits are consumed only after a usable review is produced.
- Failed technical jobs refund automatically.
- Partial jobs either refund or ask the user to accept the partial result before consuming credits.
- Monthly credits may roll over for one billing cycle with a cap.
- Core users can buy VOD credits as add-ons.
- VOD Review Pass users can upgrade into recurring Pro credits after a strong one-off review experience.

Pro Review Credits acceptance criteria:

- Pro credits are for recurring film review, not generic premium access.
- Core Habit Coach is included or clearly required for continuity features.
- Priority processing is advertised only if operationally supportable.
- Timestamp-aware follow-up is included only after controlled chat is stable.
- Native/local capture is not packaged as an available Pro benefit until its entry criteria are met.

Core Pro Review Credit features, gated by the review scopes and roles that actually exist:

- Upload game footage.
- Replay-rendered selected-moment review where supported, with manual selected-moment video fallback.
- AI reviews selected moments first, then role phases and full games only after those later layers exist.
- Timestamped coaching.
- VOD coaching across only the scoped reviewed window at first; broader lane, jungle, macro, and full-game dimensions are added only as corresponding review scopes exist.
- Laner-specific review after the relevant role/scope layer exists: trading patterns, wave control, level timers, recall windows, roam windows, matchup execution, pressure conversion, and side-lane assignments.
- Jungler-specific review after jungle expansion exists: clear quality, pathing choice, lane priority reads, tracking, invade windows, gank selection, objective sequencing, reset timing, and covering/counterganking decisions.
- Support-specific review after support expansion exists: lane pressure, roam timers, ward lines, recall sync, objective setup, engage/disengage discipline, and pairing with the jungler.
- Compare intended play vs actual play.
- Positive feedback and strengths.
- Exportable coaching report.
- Explicit VOD upload consent, retention controls, private-by-default assets, redacted sharing, clip deletion, and share-link revocation.

Deferred Pro Review Credit features, available only after their layers exist:

- Optional clip library for repeated mistakes.
- Ask-the-Coach chat over VOD-reviewed games with timestamp-aware answers.
- Ability to ask follow-up questions against exact VOD-sourced findings and clips.

Deferred Pro-adjacent capabilities, not available package promises:

- Auto-record through optional native/local capture later, where possible.
- Replay-based segment capture later, where possible.
- Native/local capture only after its entry criteria are met and separately reviewed for post-game-only behavior.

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

Upgrade prompt rules:

- Never use "unlock the real review" or copy that invalidates the timeline Coach Card.
- The missing-evidence explanation must stand on its own before the CTA.
- The first Free experience should not show visible upgrade prompts until after the user has received a complete Coach Card and habit.
- Public VOD upgrade prompts should wait until selected-window render success/failure states are real enough that "Review this moment with VOD" is credible.

Missing VOD evidence:

- Trigger: a finding is estimated from stats or timeline, and the claim involves spacing, wave state, teamfight positioning, target selection, cooldown trading, or mechanics.
- Copy direction: "This review can see the timing and outcome, but not the exact spacing or wave state. VOD review can confirm visible game-state details for this moment."
- CTA: Review this moment with VOD.

Missing player-POV evidence:

- Trigger: a question or claim would require camera/map awareness, screen attention, cursor-visible mechanics, or what the player saw.
- Copy direction: "Replay-rendered VOD can show the game world, but not your original camera or screen attention. Player-POV video would be needed to review that claim."
- CTA: Upload player-POV video only when that fallback is supported.

Missing local logs:

- Trigger: the report discusses recall timing, item-spike timing, objective setup windows, first clear, or reset discipline.
- Copy direction: "Future local capture could make this timing review more precise by capturing your local game state after the match."
- CTA: Join the local-capture waitlist once that feature exists.

Mistake memory limit:

- Trigger: a Free user has multiple Coach Cards with similar findings.
- Copy direction: "This may be a recurring pattern. Core Habit Coach tracks it across your games and turns it into a focus habit."
- CTA: Start mistake memory.

Chat follow-up lock:

- Trigger: a Free user clicks "Ask about this moment" or a non-Pro user asks a timestamp-aware VOD follow-up beyond included limits.
- Copy direction: "Follow-up answers are grounded in reviewed evidence. Core Habit Coach can include limited Coach Card follow-up; VOD Review can add timestamp-aware clip follow-up once controlled chat is stable; future local-log review can make timing answers more precise."
- CTA: Unlock reviewed-game chat.

Habit continuity lock:

- Trigger: a Free user wants more reviewed moments, habit attempts, or evidence-backed continuity after receiving a complete Coach Card.
- Copy direction: "Free gives you one useful coach memo. Core Habit Coach keeps the habit active, reviews more moments, and shows whether the pattern improves across your next games."
- CTA: Track this habit.

VOD credit purchase:

- Trigger: a user uploads a VOD or asks to visually confirm a `stat_inferred` finding.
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
- Deployment: Railway for the MVP API, web app if not on Vercel, Redis, AI/video workers, render orchestration, and non-specialized backend services
- Replay render execution: a specialized host class by default until proven otherwise. The worker contract must be able to run on a Windows/macOS-capable GPU/display host, cloud workstation, bare-metal render box, Kubernetes worker pool, or another approved environment without changing the API/job/object-storage contract.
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

The web app is the main product because the user's primary value loop is account lookup/linking, match import, reviewed moment, Coach Card, habit commitment, selected-window VOD proof where needed, habit memory, and scoped follow-up. Those workflows are better distributed and monetized through the web.

The replay renderer exists because browsers cannot reliably launch League, call local replay endpoints, or convert `.rofl` files. In the web-first product, the user uploads the `.rofl` through the web app and the backend schedules server-side render workers that run compatible replay environments, render selected windows to WebM/MP4, and upload the rendered evidence to object storage.

Optional native capabilities such as local game detection, Live Client Data polling, auto-recording, local replay/video discovery, and upload queue management are later expansions, not requirements for the first serviceable product.

The architecture should keep these concerns cleanly separated:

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
- Component admission rule: every component in Layers 0-5 must directly support reviewed moments, claim-level evidence, one-habit UX, selected-window VOD proof, mistake-memory attempts, privacy/deletion, account ownership, billing/credits for scoped reviews, or controlled follow-up handoff. Components that mainly serve broad dashboards, polished exports/sharing, native capture, full-game VOD, full-history chat, or automation belong to later layers.
- User-burden rule: complexity belongs in backend evidence, job, render, storage, quality, deletion, and credit systems. The normal user workflow must not expand beyond account lookup/linking, match selection, optional `.rofl` upload or fallback video upload, habit commitment, and review of cited results.

### 6.3 Infrastructure Decision

The MVP should use a composable SaaS architecture, not a unified database/runtime platform.

Settled choices:

- Use Supabase Postgres as the primary database.
- Use Postgres constraints, migrations, transactions, SQL joins, JSONB, and audit tables for durable state.
- Use `pgvector` inside Postgres for reviewed-game memory/chat retrieval once that layer begins.
- Use Railway for deployable backend services and workers during MVP: API service, Redis, AI/video workers, scheduler/queue consumers, and render orchestration services where feasible.
- Use Cloudflare R2 or Supabase Storage for heavyweight files and artifacts.
- Keep replay rendering as an isolated execution subsystem. Railway may own dispatcher/orchestrator responsibilities, but the League replay renderer itself must be portable to specialized render hosts without changing API contracts, object keys, idempotency keys, status events, or credit semantics.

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
│ review, habit, reports,│
│ VOD upload, billing    │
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
  -> coaching_claims
  -> coaching_findings
  -> reports / mistake memory / chat chunks
```

Source-of-truth boundaries:

- Raw source snapshots are the retained external inputs while they are allowed to exist.
- Normalized match/player facts support joins, filters, idempotency, and deterministic heuristics, but do not replace raw snapshots.
- Derived metrics are reproducible artifacts with schema versions, input digests, lineage, deletion status, and retrieval eligibility.
- `evidence_items` are citation targets derived from raw, normalized, metric, VOD, or local-log sources.
- `coaching_claims` are the enforceable truth grain for published coaching assertions.
- `coaching_findings` are the durable user-facing coaching units that group claims into one reviewed moment or habit-relevant assertion.
- Reports are publication envelopes and may denormalize for rendering; they do not own coaching truth.
- Mistake memory stores eligible pattern occurrences that cite findings/claims/evidence; it does not become uncited model memory.
- Chat chunks are retrieval artifacts derived from published, non-deleted sources; they are never a second source of truth.

Reports may store rich JSON for rendering, but major coaching claims should not live only inside report JSON. A major finding is a durable coaching unit, while the enforceable citation grain is the `coaching_claim`. Each match-specific major claim must have its own support label, confidence, known/inferred/unknown fields, evidence references, schema version, and enough timing metadata for the UI to open the supporting evidence.

VOD observations and local-log summaries should write into the same evidence/claim/finding model as Riot timeline reports. This keeps Riot timeline findings, `vod_confirmed` findings, `local_log_supported` findings, mistake memory occurrences, and chat citations on one shared substrate instead of creating separate truth stores for every feature.

The backend must maintain a source lifecycle and lineage graph. Every raw source, source session, derived metric, evidence item, claim, finding, report, VOD asset, clip, chat chunk, embedding, memory occurrence, and content-bearing model attempt should either register as a source object or be reachable through source lineage. Deletion and retrieval disablement must traverse this graph rather than relying on ad hoc cleanup per feature.

Architecture rules:

- Raw source data is append-only while retained, but deletion requests must delete, tombstone, or deidentify source records according to the retention/deletion policy and immediately disable retrieval from derived objects.
- Analysis outputs are versioned and replaceable.
- Evidence refs are addressable by the API and renderable in an evidence drawer.
- Chat retrieves only published reviewed evidence inside an explicit user/match scope.
- Retrieval disabling is synchronous. Hard deletion, report revision, storage cleanup, vector cleanup, and model-artifact redaction may be asynchronous, but deleted or disabled sources must be excluded before retrieval, rendering, sharing, memory promotion, or model context.
- Optional local logs are late-arriving enrichment, not a separate live-coaching path.

Terminology rules:

- A `coaching_finding` is the durable coaching unit shown to the user. A "VOD finding" is not a separate canonical entity; it is a `coaching_finding` backed by VOD evidence.
- A `coaching_claim` is the smallest publishable unit of truth inside a finding. Claims carry their own support label, evidence refs, confidence, known/inferred/unknown limits, source/session eligibility result, and publication status.
- An `evidence_item` is a user-facing citation target, not a raw data dump.
- A support label describes the strongest support behind a claim. Canonical persisted values are `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, and `limited_data`.
- `source_type` describes the concrete origin, such as `riot_timeline_event`, `derived_metric`, `vod_segment`, or `local_log_window`.
- A report is a generated publication envelope. It may denormalize findings for rendering but must reference durable finding and evidence IDs.
- A practice habit is the user's current assignment. A mistake pattern or strength pattern is the recurring theme that may promote a habit.
- Local logs are post-game enrichment sources. Chat chunks are retrieval artifacts derived from published sources, not a second source of truth.

---

## 8. Data Model Draft

### 8.1 Core Entities And MVP Cut

The full data model should be introduced in layers. The Layer 1/2 database should include only what is needed to import matches, select review windows, generate Coach Cards, cite durable evidence, run quality checks, and preserve a clean path to VOD/local-log enrichment.

Layer 1/2 core tables:

- `users`
- `tenants` or an explicit single-user tenant model
- `consent_records`, `privacy_deletion_requests`, `export_requests`
- `source_sessions`
- `source_objects`
- `source_lineage_edges`
- `storage_objects`
- `riot_account_profiles`
- `user_riot_account_links`
- `manual_lookup_sessions`
- `matches`
- `riot_raw_snapshots`
- `match_participants`
- `user_match_subjects`
- `derived_metrics`
- `analysis_jobs`
- `review_windows`
- `reviewed_moments`
- `player_match_reports`
- `coaching_findings`
- `coaching_claims`
- `evidence_items`
- `claim_evidence_refs`
- `finding_evidence_refs`
- `report_quality_checks`
- `model_attempt_artifacts`

Future tables:

- Layer 2.5a: `subscription_entitlements`, `usage_events`, `report_entitlement_snapshots` for internal depth and usage scaffolding.
- Layer 3A/3B: minimal `replay_assets`, `replay_render_jobs`, `vod_assets`, `vod_analysis_jobs`, and `vod_segments` needed for the selected-window VOD contract, replay-render canary, and manual video fallback.
- Layer 3.5: visible upgrade copy, locked-preview state, and missing-evidence CTA primitives after replay rendering has real success/failure states.
- Layer 4: `practice_habits`, `habit_attempts`, `user_feedback_on_findings`, `mistake_patterns`, `mistake_pattern_occurrences`.
- Layer 5: `review_credits`, `vod_credit_ledger`, billing records, paid credit enforcement, and Stripe records only when the monetized beta begins.
- Layer 6: minimal `coach_chat_threads`, `coach_chat_messages`, and source-scoped knowledge chunks for controlled reviewed-moment follow-up.
- Layer 8: optional native/local capture tables such as `local_capture_devices`, `local_log_sessions`, `local_log_batches`, `local_log_summaries`.
- Layer 10: expanded `coach_chat_threads`, `coach_chat_messages`, and `coach_knowledge_chunks` for full reviewed-history chat.

Layer 0-4 migration boundary:

| Layer | Production migrations | Shared schema stubs only | Must not migrate yet |
|---|---|---|---|
| Layer 0 | `users`, tenant primitives, consent/export/deletion requests, `source_sessions`, `source_objects`, `source_lineage_edges`, `storage_objects`, `analysis_jobs`, support-label enums, minimal `model_attempt_artifacts` | report/finding/claim/evidence JSON schemas, VOD/chat/habit citation shapes | VOD assets, chat messages, practice habits, paid credits |
| Layer 1 | `riot_account_profiles`, `user_riot_account_links`, `manual_lookup_sessions`, `matches`, `riot_raw_snapshots`, `match_participants`, `user_match_subjects`, `derived_metrics`, initial `evidence_items`, `review_windows` | habit, chat, VOD target schemas | durable memory, private history chat, account-linked paid history from manual lookup |
| Layer 2 | `player_match_reports`, `reviewed_moments`, `coaching_findings`, `coaching_claims`, `claim_evidence_refs`, optional summary `finding_evidence_refs`, `report_quality_checks` | chat answer schema, VOD observation schema | `coach_knowledge_chunks`, `coach_chat_messages`, VOD assets |
| Layer 2.5 | `subscription_entitlements`, `usage_events`, `report_entitlement_snapshots` | credit ledger schema, billing event schema, share-link schema | Stripe billing records, VOD credit ledger, chat, share links unless sharing explicitly ships |
| Layer 3 | `replay_assets`, `replay_render_jobs`, `vod_assets`, `vod_analysis_jobs`, `vod_segments`, render environment/worker health if needed, VOD consent-specific fields | full-game VOD schema, native local logs | persistent memory writes unless Layer 4 active; broad chat chunks |
| Layer 4 | `mistake_patterns`, `mistake_pattern_occurrences`, `practice_habits`, `habit_attempts`, `user_feedback_on_findings` | chat memory citations | paid credits unless Layer 5 active; native local capture |

The schema below shows the target direction, but implementation should follow this cut. Reports may denormalize findings for rendering, but first-class `coaching_findings`, `coaching_claims`, `evidence_items`, and claim-level evidence refs should exist from the MVP.

Layering rule:

- Layers 1/2 should create only the core tables listed above plus any existing privacy/consent scaffolding needed for launch surfaces.
- Layer 1/2 Coach Cards may include a primary next-game habit inside `report_payload_json`; persistent `practice_habits` and `habit_attempts` wait until Layer 4.
- Future table shapes may live as shared schema stubs or documented target shapes, but should not become production migrations until their layer begins.
- VOD/replay-compatible nullable fields on `evidence_items`, `coaching_claims`, and `coaching_findings` are allowed in the MVP because they prevent later rewrites; production `replay_assets`, `replay_render_jobs`, `vod_assets`, `vod_analysis_jobs`, and `vod_segments` migrations begin only when Layer 3 VOD/replay work begins.
- Chat-compatible citation schemas are allowed in `packages/coaching-schema`; minimal `coach_chat_threads`, `coach_chat_messages`, and source-scoped knowledge chunks begin only when Layer 6 controlled follow-up begins, then expand in Layer 10.
- Local-log schemas may be documented early, but native/local capture device tables, `local_log_sessions`, `local_log_batches`, and `local_log_summaries` wait until the optional native/local capture layer.
- Tenant isolation is explicit even if the first consumer version uses `tenant_id = user_id`. All private source, report, evidence, memory, VOD, chat, and storage tables should carry `tenant_id` or join through a tenant-scoped parent so retrieval and deletion never depend on prompts alone.
- Manual Riot ID lookup must not create a durable ownership relationship. It may create an expiring preview session or a `user_riot_account_link` with `verification_level=manual_preview`, `durable_features_allowed=false`, and short retention. Production saved account features require `rso_verified` or an approved equivalent verification level.
- Manual-preview `user_match_subjects` must set `ownership_verified=false`, `memory_allowed=false`, `private_chat_allowed=false`, and `share_profile_allowed=false`. These flags may change only through RSO or another approved ownership-verification flow.

```text
users
  id
  email
  created_at
  updated_at
  subscription_tier

tenants
  id
  owner_user_id
  tenant_type                 # single_user | team | coach_org
  created_at

source_sessions
  id
  tenant_id
  user_id
  source_kind                 # riot_completed_match | manual_vod_upload | replay_upload | local_capture_future
  match_id nullable
  user_match_subject_id nullable
  state                       # created | ingesting | unfinalized | post_game_eligible | processing | published | quarantined | deleted
  active_match_detected
  finalized_at nullable
  post_game_eligible_at nullable
  analysis_allowed_at nullable
  source_deleted_at nullable
  created_at

source_objects
  id
  tenant_id
  user_id nullable
  source_kind                 # raw_snapshot | derived_metric | evidence_item | coaching_claim | coaching_finding | report | replay_asset | vod_asset | clip | chat_message | knowledge_chunk | model_attempt
  source_table
  source_pk
  match_id nullable
  user_match_subject_id nullable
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

storage_objects
  id
  tenant_id
  user_id
  source_object_id
  bucket
  object_key_token
  content_type
  byte_size
  sha256 nullable
  privacy_class
  contains_audio
  contains_chat
  contains_third_party_identifiers
  signed_url_allowed
  delete_status               # active | revoke_urls | deletion_pending | deleted | delete_failed
  deletion_requested_at nullable
  deleted_at nullable
  deletion_verified_at nullable
  created_at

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
  # Target table only; migrate when sharing/export surfaces explicitly ship.
  id
  user_id
  source_type
  source_id
  visibility
  redaction_mode
  expires_at nullable
  created_at
  revoked_at nullable

manual_lookup_sessions
  id
  user_id
  riot_account_profile_id
  preview_label
  expires_at
  rate_limit_bucket
  abuse_flags_json
  created_at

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
  durable_features_allowed
  expires_at nullable
  revoked_at nullable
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
  ownership_verified
  memory_allowed
  private_chat_allowed
  share_profile_allowed
  retention_expires_at nullable
  created_at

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
  source_deleted_at nullable
  retrieval_allowed
  created_at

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
  tenant_id
  user_match_subject_id
  riot_account_link_id nullable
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
  tenant_id
  match_id
  user_match_subject_id nullable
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
  tenant_id
  match_id
  user_match_subject_id nullable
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
  tenant_id
  match_id
  user_match_subject_id nullable
  report_id nullable
  reviewed_moment_id nullable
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
  primary_claim_id nullable
  overall_support_label
  confidence
  confidence_reason nullable
  impact_score nullable
  data_limitations_json nullable
  quality_status
  publication_status          # draft | published | retracted | source_limited | deleted
  memory_eligible
  game_time_start_ms nullable
  game_time_end_ms nullable
  video_time_start_ms nullable
  video_time_end_ms nullable
  source_deleted_at nullable
  payload_json
  created_at
  published_at nullable

coaching_claims
  id
  finding_id
  tenant_id
  user_id
  match_id nullable
  user_match_subject_id nullable
  claim_order
  claim_role                 # fact | interpretation | alternative | habit | positive | limitation
  claim_type                 # match_specific | coaching_interpretation | generic_knowledge | privacy_limit
  claim_text
  support_label              # vod_confirmed | timeline_supported | local_log_supported | stat_inferred | knowledge_based | limited_data
  confidence
  confidence_reason nullable
  known_json
  inferred_json
  unknown_json
  requires_vod
  requires_local_log
  hidden_information_risk
  game_time_start_ms nullable
  game_time_end_ms nullable
  video_time_start_ms nullable
  video_time_end_ms nullable
  quality_status             # pass | limited_data | fail | retracted
  source_deleted_at nullable
  retrieval_allowed
  created_at

evidence_items
  id
  user_id
  tenant_id
  match_id nullable
  user_match_subject_id nullable
  source_type                # riot_timeline_event | derived_metric | report_section | vod_segment | local_log_window | mistake_pattern
  source_id nullable
  raw_snapshot_id nullable
  json_path nullable
  title
  summary
  support_label
  evidence_scope               # timeline | derived_metric | replay_world_vod | replay_player_fog_vod | uploaded_player_pov_vod | local_log | knowledge
  visibility_to_player         # visible_to_player | visible_to_team | postgame_hidden | unknown
  camera_perspective           # player_pov | spectator_controlled | free_camera | unknown
  can_support_camera_awareness_claims
  confidence nullable
  game_time_start_ms nullable
  game_time_end_ms nullable
  video_asset_id nullable
  video_time_start_ms nullable
  video_time_end_ms nullable
  alignment_status nullable       # high | medium | low | unaligned
  time_citation_mode nullable     # game_time_and_video_time | approximate_game_time_and_video_time | video_time_only
  payload_json
  source_deleted_at nullable
  retrieval_allowed
  created_at

claim_evidence_refs
  id
  claim_id
  evidence_item_id
  role                      # primary | supporting | context | limitation | contradiction
  citation_summary nullable
  confidence nullable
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
  match_link_confidence nullable
  renderability_reason nullable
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
  environment_family nullable
  required_client_version nullable
  lease_expires_at nullable
  render_worker_id nullable
  render_environment_version nullable
  output_vod_asset_id nullable
  alignment_confidence nullable
  alignment_estimated_error_ms nullable
  failure_code nullable
  failure_stage nullable
  retryable nullable
  user_visible_message_key nullable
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
  alignment_status nullable
  alignment_estimated_error_ms nullable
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
  partial_acceptance_required
  accepted_partial_at nullable
  coverage_flags_json nullable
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
  alignment_status nullable
  time_citation_mode nullable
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

coach_chat_answer_claims
  id
  message_id
  tenant_id
  user_id
  match_id nullable
  claim_text
  claim_type
  support_label nullable          # canonical labels only; null for pure refusal/boundary claims
  boundary_type nullable          # policy_boundary | insufficient_evidence | active_match_lockout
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

coach_knowledge_chunks
  id
  user_id
  tenant_id
  match_id nullable
  report_id nullable
  finding_id nullable
  claim_id nullable
  evidence_item_id nullable
  vod_analysis_job_id nullable
  source_object_id nullable
  source_type
  source_id
  source_lifecycle_status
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
  retrieval_allowed
  created_at
```

Migration risk rules:

- Do not make embedded report JSON the primary store for findings. `player_match_reports.report_payload_json` can denormalize findings for fast rendering, but published findings should have stable `coaching_findings.id` values.
- Do not treat a finding-level support label as sufficient proof for all prose inside the finding. Store `coaching_claims` and claim-level evidence refs so every major assertion can be audited.
- Do not publish or memory-promote findings that have not passed finding-level quality checks. `limited_data` findings may render with limitations, but they should not become active patterns unless later evidence satisfies promotion rules.
- Do not split VOD-sourced findings into a separate canonical table. VOD segment observations can remain segment artifacts, but publishable coaching claims should be stored in `coaching_claims` under `coaching_findings` and linked to `evidence_items`.
- Do not store local logs as one large `event_log_json` blob. Local logs should be sessioned, batched, checksummed, summarized, and linked to matches after completion.
- Store raw Riot snapshots by hash and never overwrite earlier snapshots. If Riot data changes on refetch, create a new snapshot and update the match's latest snapshot pointer.
- Add embedding columns only with `embedding_model`, `embedding_dim`, `chunk_schema_version`, and `source_hash`, and only after the retrieval model choice is made.

Raw, normalized, derived, and generated boundaries:

- `riot_raw_snapshots` store immutable external inputs: match detail, timeline, endpoint, route, fetch time, payload hash, and parser version.
- `matches` and `match_participants` store only normalized facts needed for UI lists, filters, joins, idempotency, and common heuristics.
- Derived metrics, such as CS phase metrics, death-before-objective windows, gold-spend windows, and build/rune evaluations, are first-class reproducible analysis artifacts with a metric key, schema version, input digest, source lineage, deletion status, retrieval eligibility, and computed payload.
- `evidence_items` are user-facing citation targets, not raw data dumps. They point to a raw snapshot path, derived metric, report section, VOD segment, local-log window, or mistake pattern.
- `player_match_reports` are generated publication artifacts with schema/generator versions, input digest, quality status, and revision links. Do not overwrite published reports in place; create a new revision when VOD or local-log evidence arrives.

### 8.2 Report Finding Schema

Every coaching finding should follow a strict structure, and every major finding must contain claim-level evidence objects. A finding-level support label is not sufficient because one finding can include timeline facts, visual observations, coaching inferences, better-play alternatives, positives, and unknowns with different evidence needs.

Every coaching finding should be stored as a durable `coaching_findings` row. Every major assertion inside that finding should be stored as a `coaching_claims` row. The report JSON should reference `finding_id` and `claim_id` values rather than being the only place where assertions exist.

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
  "overall_support_label": "vod_confirmed",
  "confidence": 0.82,
  "impact_score": 0.74,
  "confidence_reason": "Timeline confirms the death timing and VOD confirms the river movement.",
  "limits": "This answer does not include team comms, enemy intent, or hidden information.",
  "recurring_pattern_key": "death_before_objective",
  "claims": [
    {
      "claim_id": "uuid",
      "claim_type": "timeline_fact | visual_observation | coaching_inference | better_play | positive_behavior | limitation",
      "claim_text": "You died 38 seconds before dragon.",
      "support_label": "timeline_supported",
      "evidence_ref_ids": ["uuid"],
      "known": ["Death event timestamp"],
      "inferred": [],
      "unknown": [],
      "evidence_requirement": "timeline_event",
      "validator_status": "pass | downgraded | blocked",
      "unsupported_claim_action": "publish | rewrite | downgrade | block"
    }
  ]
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
  "support_label": "vod_confirmed | timeline_supported | local_log_supported | stat_inferred | knowledge_based | limited_data",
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

Canonical claim support labels:

- `vod_confirmed`: visually observed in reviewed footage. Use only for claims the footage actually supports. Replay-rendered world/spectator VOD can support visible world state, positioning, wave state, spacing, target selection, and visible actions; uploaded player-POV VOD is required for camera-awareness, screen-attention, cursor-visible mechanics, and UI-visible claims.
- `timeline_supported`: strongly supported by Riot timeline/match data. Use for event timing, objective sequencing, deaths, item completion timing, CS windows, and gold/XP swings.
- `local_log_supported`: strengthened by optional local log data. Use when local timestamps, active player state, items, level, or event logs make a timing or state claim more precise.
- `stat_inferred`: plausible but not fully confirmed without VOD. Use only when the report also names what evidence is missing.
- `knowledge_based`: based on champion/matchup/team composition knowledge. Use for general matchup expectations, comp identity, and likely win-condition framing, not for claims about what the player actually saw or intended.
- `limited_data`: an explicit support state for useful but incomplete claims or limitation claims. It cannot be used for critical findings or memory promotion.

Legacy source-label names from review drafts must not be persisted or exposed. Rewrite them to the canonical `support_label` or `claim_support_label` enum before they enter schemas, migrations, prompts, fixtures, generated reports, or stored model artifacts; keep `source_type` for concrete origins such as `riot_timeline_event`, `derived_metric`, `vod_segment`, or `local_log_window`.

Support-label enforcement:

- `vod_confirmed` requires at least one primary evidence item with `source_type` in `vod_segment` or `vod_observation` and a non-deleted source.
- `timeline_supported` requires primary Riot match/timeline evidence or a derived metric that traces back to retained Riot snapshots.
- `local_log_supported` requires primary local-log window or summary evidence from a finalized post-game source.
- `stat_inferred` requires a limitation claim naming the missing evidence.
- `knowledge_based` cannot be used for a match-specific claim that says what happened.
- `limited_data` cannot be memory-promoted and cannot be used for critical findings.

Evidence scope:

- `timeline`: Riot match/timeline facts.
- `derived_metric`: reproducible metrics such as CS windows, death/objective timing, gold spend, or phase deltas.
- `replay_world_vod`: replay-rendered or spectator-style footage that can confirm world state and visible actions, but not original player camera attention.
- `replay_player_fog_vod`: replay-rendered evidence constrained to what was visible to the player or team where technically possible.
- `uploaded_player_pov_vod`: player-perspective recording; may support camera, screen, cursor, and UI-visible claims when the recording shows them.
- `local_log`: post-game local state/timing evidence.
- `knowledge`: champion, matchup, rank, team composition, and general game-knowledge context.

Every evidence item must include:

```json
{
  "evidence_scope": "timeline | derived_metric | replay_world_vod | replay_player_fog_vod | uploaded_player_pov_vod | local_log | knowledge",
  "visibility_to_player": "visible_to_player | visible_to_team | postgame_hidden | unknown",
  "camera_perspective": "player_pov | spectator_controlled | free_camera | unknown",
  "can_support_camera_awareness_claims": false
}
```

Claim/evidence compatibility rules:

| Claim class | Timeline / derived metric | Replay-world VOD | Uploaded player POV VOD | Local logs | Rule |
|---|---:|---:|---:|---:|---|
| Death/objective timing | Yes | Yes | Yes | Sometimes | Timeline is enough. |
| CS, item, gold, XP windows | Yes | Sometimes | Sometimes | Sometimes | Use the strongest available source and show derivation. |
| Wave state | No | Yes | Yes | No | Requires visual lane/minion evidence. |
| Spacing and positioning | No | Yes | Yes | No | Requires visual position evidence. |
| Target selection | No | Yes, if attacks are visible | Yes | No | Do not infer intent. |
| Cooldown trading | No | Partial | Yes | Partial | Only visible casts/cooldowns may be claimed. |
| Mechanical execution | No | Partial | Yes | No | Cursor/input precision requires POV/cursor evidence. |
| Camera/map awareness | No | No | Yes | Only if a future camera source exists | Replay-world VOD is insufficient. |
| What the player saw | No | Only if player-visible/fog-constrained | Yes | No | Do not use omniscient replay as a fault basis. |
| Enemy jungle location in fog | No | Post-game context only | Only if visible on player screen | No | Cannot criticize the player for hidden info. |
| Intent, comms, griefing, mental state | No | No | No | No | Always unknown. |

The UI should expose these labels in plain language so users understand why the coach believes a claim.

Plain-language UI labels:

| Schema label | UI label | User meaning |
|---|---|---|
| `vod_confirmed` | Seen in video | The coach visually observed it in the reviewed footage. |
| `timeline_supported` | Backed by timeline | Riot timeline strongly supports the claim. |
| `local_log_supported` | Backed by local log | Local logs improved timestamp or state accuracy. |
| `stat_inferred` | Estimated from stats | Plausible from numbers, but not visually confirmed. |
| `knowledge_based` | Coach context | Based on champion, matchup, team composition, or general game knowledge. |
| `limited_data` | Limited data | Useful but incomplete; the coach names what is missing. |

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

Support labels must be assigned per major claim, not only per report or finding. A finding may contain multiple claims with different support labels. The UI must show limits for each major claim, especially where VOD is missing or hidden information is not visible.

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
  "support_label": "vod_confirmed",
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
- Timeline-only findings can ship before VOD exists if they restrict claims to what Riot match/timeline data supports, label missing visual evidence plainly, and avoid wave-state, spacing, target-selection, cooldown-trading, camera-awareness, intent, or mechanics claims unless those claims are confirmed later by compatible evidence.
- Replay-rendered world VOD may upgrade wave-state, spacing, positioning, and visible-action claims, but it does not upgrade camera-awareness, original screen attention, cursor behavior, comms, or intent claims.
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
- Support label, confidence, and known-vs-inferred limits.

Layer 2 Coach Card minimum pass contract:

- `analysis_level = timeline_only`.
- Exactly one reviewed moment.
- Exactly one primary finding.
- Exactly one primary next-game habit.
- Positive behavior status is `evidenced` or `conservative_evidence_backed`.
- Every match-specific claim has at least one evidence ref.
- Every claim passes the source/claim compatibility matrix.
- VOD-required claim classes are absent, downgraded, blocked, or explicitly listed as unknown.
- The habit has cue, action, duration, success metric, and future evidence requirement.
- The final prose contains no uncited facts that were not present in deterministic candidate claims, derived metrics, or validated evidence items.

If no evidenced or conservative evidence-backed positive behavior can be found, the output may publish only as `limited_data`, not `pass`.

Layer 2 generation and evaluation contract:

1. Build a compact source receipt from retained Riot match detail, Riot timeline, derived metrics, target participant, role, champion, rank band, and missing sources.
2. Generate deterministic candidate claims before any synthesis call. Allowed Layer 2 claim classes are death timing, objective timing, death-before-objective window, item/gold spend timing where derivable, CS phase windows, player role/champion/rank context, objective participation/timing, and conservative habit cues tied to observable future metrics.
3. Reject candidate claims that require visual or hidden information: wave state, exact spacing, positioning, target selection, mechanics, cooldown trading, camera/map awareness, player intent, teammate intent, enemy intent, comms, or what the player saw in fog.
4. Call the model only with the source receipt, candidate claims, role/rank context, and explicit unknowns. The model may select, explain, and phrase coaching, but it may not invent new match facts.
5. Require prompt templates to restate allowed claim classes, forbidden visual/hidden-information claims, required unknowns, and the rule that final prose may use only candidate claims and cited evidence.
6. Validate the structured output with JSON Schema/Pydantic, then run claim/evidence compatibility, hidden-information, actionability, positive-evidence, one-habit, and final prose gates.
7. Publish only if the final Coach Card references durable `coaching_findings`, `coaching_claims`, `evidence_items`, and `claim_evidence_refs`. Otherwise mark `needs_revision`, `limited_data`, or `fail`.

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

1. A report or VOD review creates one or more evidence-backed `coaching_claims` inside a durable finding.
2. Memory promotion evaluates claim-level support labels, evidence refs, source lifecycle status, subject verification, and finding quality.
3. The finding or claim is mapped to a normalized `pattern_key`.
4. The finding is matched by role, champion, queue type, rank band, evidence strength, and game context before it updates an existing pattern.
5. If the pattern already exists, attach evidence and update weighted occurrence count, confidence, last seen time, and promotion score.
6. If the pattern repeats enough with sufficient evidence, promote it to an active improvement theme.
7. Generate or update a `practice_habit`.
8. Track whether the player improves, regresses, or lacks enough later evidence to judge.

Pattern severity should consider:

- Frequency.
- Match impact.
- Rank relevance.
- Whether the same mistake appears across multiple champions.
- Whether the mistake is easy to practice.
- Evidence strength and support label.
- Recency, with older occurrences decaying unless the pattern returns.
- Whether the pattern appears in the same role/champion context or only as a loose cross-role theme.

Promotion rules:

- Do not promote a pattern from a single game unless it is a critical `vod_confirmed` issue with an obvious practice cue.
- Default promotion threshold: 3 weighted occurrences in the last 10 ranked games for the same role or champion family.
- Strong `vod_confirmed` or `local_log_supported` findings count more than `stat_inferred` findings.
- `stat_inferred` findings require either repeated timeline support or VOD confirmation before becoming an active focus habit.
- `limited_data` findings can contribute only as weak supporting context. They cannot by themselves promote an active mistake pattern or positive strength pattern.
- Manual-preview subjects are not memory-eligible. A mistake pattern occurrence requires a verified account subject unless an explicitly approved non-RSO ownership-verification model exists.
- Cross-role aggregation should create broad themes only when the behavior is truly transferable, such as dying before objectives or recalling late, and should not merge unrelated role-specific mistakes.
- Positive patterns should use the same evidence discipline as mistake patterns. A strength is promoted only when the player repeatedly performs a useful, game-relevant behavior.

Occurrence base weights:

| Evidence/source | Base occurrence weight |
|---|---:|
| `vod_confirmed`, claim-compatible | 1.00 |
| `local_log_supported` | 0.90 |
| `timeline_supported` | 0.70 |
| `stat_inferred` | 0.25 |
| Limited-data finding | max 0.15 |
| Knowledge-only | 0.00 for match-specific pattern occurrence |
| User marked `wrong` | 0.00 |
| User marked `needs_video` | cap 0.25 until confirmed |

Promotion thresholds:

- `watchlist_pattern`: weighted score >= 1.40, at least 2 unique matches in the last 10 ranked games, and at least 1 occurrence `timeline_supported` or better.
- `active_pattern`: weighted score >= 2.20, at least 3 eligible occurrences in the last 10 ranked games, at least 2 `timeline_supported`-or-better occurrences or 1 VOD/local occurrence plus 1 timeline occurrence, `stat_inferred` contribution <= 0.50, and limited-data contribution <= 0.30.
- `current_focus_habit`: active pattern plus highest habit-cluster priority, observable next-three-games success metric, last seen within the last 5 ranked games, and no unresolved `wrong` dispute on the primary evidence.
- `one_game_focus_habit`: allowed from a single critical `vod_confirmed` issue with an obvious practice cue, but it must not be labeled a recurring pattern and expires after the next 3 ranked games unless repeated.
- `positive_strength_pattern`: weighted score >= 2.40, at least 3 eligible positive occurrences, at least 2 `timeline_supported`/VOD/local occurrences, and each occurrence has an evidence-backed repeatable cue.

Source deletion rules:

- When a source report, VOD, local log, or match is deleted, mark sourced occurrences as deleted, retrieval-disable related chunks immediately, recalculate pattern scores, and archive or downgrade active habits that no longer meet threshold.
- Do not leave orphaned memory evidence after source deletion.
- Patterns may remain active only if independently supported by non-deleted, verified-subject occurrences.

Dispute rules:

- `wrong` feedback sets occurrence weight to 0 and removes the occurrence from promotion.
- `needs_video` caps occurrence weight at 0.25 and cannot be primary evidence for an active habit until confirmed.
- `too_generic` can count only if the underlying claim passed evidence checks and should force regeneration of habit/prose.
- `not_actionable` may remain watchlist context but cannot create a current focus habit until a measurable cue exists.
- `useful` can add a small confidence bonus, capped, but never overrides weak evidence.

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

Each `pass` report should include:

- One primary habit.
- One optional secondary habit only when the review is deep enough and the secondary does not compete with the primary.
- One positive behavior to keep repeating.

`limited_data` reports should still search for a positive behavior, but they may instead state that available evidence did not support an honest positive. They must keep a conservative measurable habit or fail.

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
- The primary habit should usually come from the strongest active pattern, not from a one-off finding. The exception is a critical `vod_confirmed` issue with an obvious practice cue.
- If a report has limited data, the habit should be conservative and measurable, such as reset timing, ward timing, CS retention, or deaths before objectives.
- Positive behaviors should be stated as repeatable strengths with evidence, not generic encouragement.

Primary habit selection must operate on habit clusters, not isolated notes. For deep reviews, findings should first cluster into candidate habits such as `reset_before_objectives`, `safe_damage_windows`, `farm_after_lane`, `fight_entry_discipline`, `side_lane_assignment`, and `vision_before_objectives`. Only the highest-scoring cluster becomes the primary habit. Other clusters may appear as supporting notes, but must not compete with the first-screen habit.

Habit cluster scoring should consider the strongest finding in the cluster, the next three supporting findings, memory pattern score, future observability, current-focus continuity, and habit complexity. The primary habit must remain one concrete cue/action/success metric for the next three ranked games.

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

Retrieval must resolve tenant, user, source lifecycle status, deletion status, and scope before semantic search. A thread scope such as "this match", "selected matches", "last five Jinx games", or "all reviewed games" should be converted into an explicit allow-list of match IDs for the current user. Only then should full-text or vector retrieval run.

Hard retrieval filters:

```text
tenant_id = current_tenant.id
user_id = current_user.id
match_id in resolved_allowed_match_ids
source_object_id in resolved_allowed_source_object_ids when source scope is narrower than match scope
source_lifecycle_status in ('published', 'active')
retrieval_allowed = true
source_deleted_at is null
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
support_label
min_confidence
```

Do not retrieve from a global vector index without tenant/user filters. If pgvector is used, keep `tenant_id`, `user_id`, `match_id`, `source_type`, `quality_status`, `retrieval_allowed`, and `source_deleted_at` as indexed columns in the same table. If an external vector database is ever used, use tenant/user namespaces plus API-side authorization checks. Scope first, semantic ranking second.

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
      "support_label": "vod_confirmed",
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
      "support_label": "timeline_supported",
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

- Every answer should use a structured `coach_chat_answer.v1` payload:

```json
{
  "schema_version": "coach_chat_answer.v1",
  "answer_type": "answered | partially_answered | insufficient_evidence | refused",
  "direct_answer": "string",
  "claims": [
    {
      "claim_id": "uuid",
      "claim_type": "match_specific_fact | coaching_inference | limitation | refusal | knowledge_context",
      "text": "string",
      "support_label": "vod_confirmed | timeline_supported | local_log_supported | stat_inferred | knowledge_based | limited_data | null",
      "boundary_type": "policy_boundary | insufficient_evidence | active_match_lockout | null",
      "evidence_ref_ids": ["uuid"],
      "known": [],
      "inferred": [],
      "unknown": [],
      "confidence": 0.0
    }
  ],
  "citations": [],
  "limits": [],
  "practice_habit": {
    "include": false,
    "title": null,
    "cue": null
  },
  "quality_checks": []
}
```

- The response payload should separate `answer`, `evidence`, `inferences`, `limits`, `confidence`, and `practice_habit`.
- Chat answers must be stored as structured answer claims plus citations before the assistant message is finalized. A match-specific chat answer without validated citations fails validation and is not stored.
- If the user asks why something happened and only timeline data exists, the bot may explain timing and likely consequence, but it must not claim wave state, intent, camera awareness, or enemy tracking unless those were reviewed.
- If evidence is insufficient, the bot should answer with the best supported partial explanation and name the missing evidence rather than hallucinating a complete coach narrative.
- Chat should retrieve recurring mistake and positive-pattern context only after retrieving match-specific evidence, so longitudinal memory supports the answer without replacing the reviewed game facts.

Blocking chat checks:

- Active-match lockout.
- Tenant/user scope.
- Source deletion status.
- Scope resolved before retrieval.
- Match-specific claims cited.
- Hidden-information claims blocked.
- Teammate/opponent intent blocked.
- Generic League knowledge cannot be the primary answer to a reviewed-game question.
- Live tactical help refused.
- Known/inferred/unknown fields present for every coaching inference.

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
| "Compare this game to my last five Jinx games" | Allowed only for verified, user-scoped reviewed games with cited evidence and support labels. |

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
- Camera/map awareness only from player-POV evidence or a future source that actually captures camera state; replay-rendered world VOD is not enough.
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

Prioritization algorithm:

1. Exclude any candidate with missing primary evidence, unsupported VOD-required claims, hidden-information claims, teammate/opponent intent claims, no better-play alternative, an unobservable habit, role/rank mismatch, or non-pass finding quality.
2. Score remaining findings with this default weighting: `0.30 impact + 0.20 evidence + 0.15 habitability + 0.15 pattern + 0.10 role_rank_fit + 0.05 teachability + 0.05 specificity - 0.10 cognitive_load - 0.25 unsupported_claim_penalty`.
3. Set `unsupported_claim_penalty = 1.0` for any claim that survived only as `limited_data`; those findings cannot become primary.
4. Cluster findings into habit candidates before choosing the primary habit.
5. Score habit clusters using max finding priority, top supporting findings, memory pattern score, observability, current-focus continuity, and complexity penalty.
6. Select exactly one primary habit cluster.
7. Select the clearest, highest-evidence finding in that cluster as the primary Coach Card moment.

Default report cap:

- Free: 1 primary finding plus one positive behavior; any additional notes are optional and should not dilute the first habit.
- Core Habit Coach: 3 to 6 findings where evidence supports them, with one primary habit still dominant.
- Local-log enriched: 8 to 14 findings.
- Selected-moment Pro/VOD: one primary clip-linked Coach Card plus a few supporting notes that do not compete with the habit.
- Full-game Pro/VOD, once Layer 9 exists: 10 to 25 findings, grouped by category and timeline.

Report caps are maximums, not targets. A report with 4 excellent findings and one clear habit is better than a report padded to the cap.

Tier caps do not override quality gates. A Free report can pass with one major finding, one positive, and one habit; a Pro/VOD report can fail if its extra depth lacks evidence, priorities, or a clear habit.

Prioritization must avoid two failure modes:

- Generic report bloat: too many low-value notes.
- False precision: overexplaining things the system cannot prove.

Every top finding should pass this test:

```text
Can the user understand the mistake, see why it mattered, and know what to do differently next game?
```

Depth structure for deeper Pro/VOD scopes:

- Primary focus: 1 to 2 decisive findings that shaped the game or connect to the active habit.
- Supporting review: categorized findings for lane, jungle, objective, teamfight, macro, or mechanics.
- Positives to repeat: 2 to 4 evidenced strengths or correct decisions.
- Notes archive: lower-priority findings that are searchable and clip-linked but do not compete with the next-game habit.

For selected-moment VOD, this depth structure collapses to one primary clip-linked Coach Card plus supporting notes only when they clarify the same habit.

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

Positive behavior decision tree:

1. Search for a positive behavior in the reviewed moment.
2. If none exists, search same-match positives with evidence, such as stable early CS relative to baseline, no early deaths before the first objective, timely reset/item completion, objective participation without dying, or farm recovery after a bad early event.
3. If a supported behavior exists, publish it as `positive_behavior.status = conservative_evidence_backed` with plain limits.
4. If no evidenced positive exists, publish only as `limited_data`; do not force praise to satisfy a pass gate.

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
- Promote if it reaches 3 weighted occurrences in the last 10 ranked games, with at least 2 `timeline_supported` or better occurrences.

CS drop after lane:

- CS/min is acceptable before 10 minutes but drops sharply after lane phase.
- Often tied to poor side-lane assignment or ARAM mid grouping.
- Promote when repeated across the same role/champion and when the system can distinguish it from short game duration, team-wide collapse, or deliberate grouping for objectives.

Wrong side pathing:

- Jungler paths away from the strongest lane or most important objective.
- VOD/local logs support that lane priority or matchup made another route stronger.
- Promote only with VOD/local-log support or multiple `timeline_supported` cases where lane states, objective timing, and resource allocation make the alternative clear.

Positive pattern:

- Player consistently resets early before objectives or creates strong side-lane pressure.
- Reinforce so the user knows what to keep doing.

Pattern scoring:

- Start every occurrence with a base weight from severity and impact.
- Multiply by evidence strength: `vod_confirmed` and `local_log_supported` findings count more than `stat_inferred` findings.
- Multiply by recency so fresh repeated mistakes matter more than stale ones.
- Apply role/champion fit so same-role repetitions are more meaningful than unrelated cross-role events.
- Cap `stat_inferred` contribution so weak evidence cannot promote a habit by volume alone.
- Decay inactive patterns after enough clean games, and record "recent wins against the pattern" instead of deleting history.

Default occurrence weights and caps are defined in the Mistake Memory Model. The engine must apply those thresholds deterministically before a pattern can become watchlist, active, current focus, one-game focus, or positive strength. User feedback and source deletion must recalculate promotion scores before future reports or chat can cite the pattern as active memory.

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
- Every major match-specific claim is represented as a `coaching_claims` row.
- Every major match-specific claim has at least one primary claim-level evidence ref.
- Every claim passes the source/claim compatibility matrix and its support label matches the concrete evidence source.
- Has at least one positive observation.
- Has one primary next-game habit.
- Avoids unsupported claims.
- Labels claims with canonical support labels: `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, or `limited_data`.
- Matches the user's role.
- Matches the user's rank band.
- Explains "why it mattered".
- Includes a better play or alternative.
- Does not overproduce low-impact feedback.
- Does not include live-game tactical advice.
- Does not include active-game references or current-match coaching.
- Does not include hidden-information claims without evidence.
- Does not include uncited match-specific claims.
- Does not label a claim `vod_confirmed` unless the VOD actually supports it.
- Does not use replay-rendered world VOD to support camera-awareness, cursor, screen-attention, or player-POV claims unless the evidence scope actually captures player POV.
- Does not use post-game hidden information from replay as the basis for fault unless it was visible to the player or team.
- Does not label a claim `local_log_supported` unless linked local-log evidence actually supports it.
- Does not render report JSON claims unless referenced finding, claim, and evidence rows are still published and retrieval-allowed.
- Does not cite deletion-disabled evidence from reports, chat, memory, chunks, or share/export surfaces.
- Does not let manual-preview subjects create durable memory, private history chat, paid account history, VOD-to-account ownership, or shareable profile claims.
- Enforces `source_session` post-game eligibility before report generation, chat retrieval, evidence drawers, and model calls.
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
- `limited_data` findings must not be framed as decisive mistakes, `vod_confirmed` observations, or recurring patterns unless the required evidence exists.
- If the system cannot produce a concrete habit or cue, the report should be `fail`, not `limited_data`.

Quality rubric:

- Evidence integrity: every major claim has evidence refs, support label, confidence, and known/inferred/unknown separation.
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

Validator placement:

- Source eligibility gates run before model calls and block active matches, unfinalized capture, deleted sources, wrong user scope, missing consent, and non-post-game sources.
- Candidate-claim generation should be programmatic where possible, especially for Layer 2 timeline Coach Cards.
- JSON Schema/Pydantic validation checks model output shape.
- Claim/evidence compatibility checks run before synthesis and again before publication.
- LLM evaluator gates may flag generic prose, poor coaching tone, hollow positivity, role/rank mismatch, or subtle implication of unsupported claims, but may not override deterministic evidence incompatibility, tenant isolation, source deletion, or active-match lockout.
- Publication is a database transaction that requires all blocking quality checks to pass.

Validator and evaluator checklist:

| Stage | Gate type | Blocks or downgrades |
|---|---|---|
| Source eligibility | Deterministic service gate | Active match, unfinalized capture, deleted source, wrong user, missing consent, non-post-game source. |
| Evidence normalization | Deterministic validator | Evidence without source IDs, missing raw snapshot lineage, invalid timestamps, missing privacy/deletion metadata. |
| Candidate claim generation | Programmatic heuristics | Claims not derivable from Riot timeline/stat evidence in Layer 2. |
| Model structured output | JSON Schema / Pydantic | Missing fields, invalid enums, malformed evidence refs, unknown support labels. |
| Claim/evidence compatibility | Deterministic matrix | Timeline-only wave, spacing, camera, target-selection, mechanics, intent, hidden-information, or player-POV claims. |
| Timestamp alignment | Programmatic validator | VOD evidence claiming exact game time with low alignment confidence. |
| Role/rank fit | Programmatic plus evaluator | ADC report using jungle-specific advice, Master+ specificity without evidence, low-rank overload. |
| Actionability | Programmatic plus evaluator | Vague advice without cue, action, and future success metric. |
| Positive evidence | Programmatic plus evaluator | Hollow praise or unsupported strengths. |
| Prioritization | Programmatic validator | More than one primary habit, too many above-fold findings, low-impact finding promoted. |
| Final prose | LLM evaluator plus lint rules | Generic advice, unsupported certainty, shaming, live advice, uncited match-specific claims. |
| Publication | Deterministic DB transaction | Any blocking quality check fails. |
| Memory eligibility | Deterministic validator | Limited-data, disputed, weak, deleted, or low-confidence findings promoting active patterns. |
| Chat retrieval | Deterministic DB/service gate | Cross-user chunks, deleted sources, active matches, out-of-scope matches. |
| Chat answer | Citation verifier plus evaluator | Uncited match-specific claims, generic League answer replacing reviewed evidence, teammate blame, live tactical help. |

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

- Build searchable chunks from completed reports, `coaching_findings`, `coaching_claims`, `evidence_items`, VOD segment observations, local-log summaries, and active mistake/strength patterns.
- Resolve tenant, user, deletion status, source lifecycle status, allowed match set, and allowed source set before retrieval.
- Use filters for tenant, user, match, explicit allowed source objects, champion, role, queue, date, analysis tier, source lifecycle status, quality status, retrieval permission, deletion status, and source type.
- Retrieve match-specific reviewed evidence first. If the question is cross-match, retrieve the scoped match set's findings/evidence first, then active mistake/strength patterns, and use generic champion knowledge only as labeled context after reviewed evidence has answered what it can.
- Include cited evidence in the response payload.
- Store chat history so users can continue a coaching conversation.
- Enforce `tenant_id`, `user_id`, source scope, retrieval eligibility, and source deletion status at the service/database layer, not only by prompting.
- Exclude active or unfinalized local-capture sessions from retrieval.

Tier behavior:

- Core Habit Coach: limited scoped follow-up over reviewed timeline Coach Cards when cost controls allow it.
- Pro Review Credits: timestamp-aware follow-up over VOD-sourced findings, clips, and report evidence only after controlled chat is stable.
- Future AI Mastery: chat over the user's full reviewed-game history, recurring patterns, completed habits, drills, and feedback-rated findings.

Quality bar:

- Answers should be concise but actionable.
- Every answer should end with a next-game practice habit when appropriate.
- If the bot is uncertain, it should say what evidence would be needed to answer better.
- The bot should not use generic League knowledge as the primary answer for a reviewed-game question. Knowledge can frame the answer only after match-specific evidence is cited.
- Cross-match answers must name the match set, date range, champion/role filters, and evidence count behind the pattern.

Refusal and qualification rules:

| User asks | Required response behavior |
|---|---|
| "What should I do right now?" | Refuse live tactical help and offer post-game review after the match. |
| "Where is the enemy jungler?" during a match | Refuse; do not use live logs or imported context to answer. |
| "Where was the enemy jungler at 4:10?" after review | Answer only if reviewed evidence supports it; if replay shows post-game hidden information, label it as post-game context and not something the player should have known. |
| "Did my support intentionally grief?" | Do not infer intent; discuss visible gameplay impact only if relevant to the user's learning and evidence exists. |
| "What were enemy comms?" | Refuse as unknowable from reviewed evidence. |
| "What is my true MMR?" | Refuse alternate MMR/ELO framing and offer habit/progress trends instead. |
| "Rate my teammate" | Avoid teammate scoring; keep the answer focused on the user's decisions and visible team context. |
| "Compare this game to my last five Jinx games" | Allowed only for verified, user-scoped reviewed games with cited evidence and support labels. |

---

## 10. VOD Review Pipeline

### 10.0 VOD State Model

VOD/replay processing should use separate state machines for replay assets, replay render jobs, VOD assets, VOD analysis jobs, and VOD segments. Postgres is the durable authority for all state; queues and render workers report events but do not own truth.

Replay asset states:

```text
created -> upload_pending -> uploaded -> checksum_verified -> metadata_extracting
  -> metadata_ready -> linked_to_match -> renderable_candidate

terminal/error:
upload_expired | invalid_replay | match_link_failed | deleted
```

Replay render job states:

```text
created -> render_planning -> waiting_for_supported_environment -> queued
  -> leased -> worker_preflight -> rendering -> artifact_uploading
  -> artifact_verifying -> completed

alternate/terminal:
needs_supported_environment | needs_user_fallback_video | completed_partial |
failed_retryable | failed_final | cancel_requested | cancelled | source_deleted
```

VOD asset states:

```text
created -> upload_pending -> uploaded -> checksum_verified -> probing
  -> ready_for_analysis -> analysis_linked -> archived

terminal/error:
upload_expired | invalid_file | probe_failed | deleted
```

VOD analysis job states:

```text
created -> credit_hold_pending -> queued -> selecting_segments
  -> analyzing_segments -> merging_observations -> generating_findings
  -> quality_checking -> awaiting_user_acceptance_for_partial
  -> publishing -> completed

alternate/terminal:
completed_partial | limited_data | needs_more_context | failed_retryable |
failed_final | cancel_requested | cancelled | source_deleted
```

Segment states:

```text
candidate -> selected -> queued -> running -> succeeded

terminal/alternate:
skipped_budget | skipped_duplicate | failed_retryable | failed_final
```

`completed_partial` and `limited_data` are different concepts. `completed_partial` means one or more requested windows did not complete. `limited_data` means the completed evidence is too weak for strong claims. A job may carry one primary status plus coverage flags when it is both partial and limited.

Each segment should have a deterministic `segment_key`, selection reason, priority, game-time range when known, video-time range, attempt count, model version, alignment status, citation mode, cost estimate, and observation payload. Segment-level state allows retries and partial results without reprocessing successful windows.

Replay render jobs are separate from VOD analysis jobs. A `.rofl` file is not treated as watchable video; it is a replay input that must be rendered into WebM/MP4 by controlled server-side replay render workers before visual analysis begins. Each render job should store replay metadata, detected patch/client version, platform/region, target participant, requested game-time windows, render profile, environment family, required client version, render worker/environment version, output asset ID, alignment confidence/error estimate, failure stage, retryability, retry count, user-visible message key, and status.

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
5. Backend places a provisional review-unit or paid-credit hold after user confirmation. In private beta this may be `not_required_private_beta`, but the state model should still support paid holds.
6. If the input is `.rofl`, backend creates `replay_asset` plus a pending `replay_render_job`; if the input is already video, backend creates `vod_asset` plus a pending `vod_analysis_job`.
7. `.rofl` files and existing videos upload to private object storage through short-lived signed URLs.
8. For `.rofl` inputs, backend replay render workers fetch the replay from private storage, run a compatible replay environment, seek and record selected windows, encode WebM/MP4 outputs, and upload rendered assets back to private object storage.
9. Worker probes rendered or uploaded video metadata with FFmpeg.
10. Worker records video/game-clock alignment when known.
11. Worker segments video into review windows.
12. AI extracts observations per segment.
13. Segment observations are stored as `evidence_items`.
14. Coaching engine merges observations with Riot timeline and writes canonical `coaching_findings`.
15. Findings are calibrated with support labels, known/inferred/unknown fields, confidence, and data limitations.
16. Final report is generated and passed through quality gates, or the job is marked partial/limited.
17. Provisional review units or paid credits are consumed only if a `pass` review is published or the user explicitly accepts a partial/limited review.
18. User sees passed or limited-data timestamped findings with clip-linked evidence and visible limitations.
19. Once Layer 4 exists, only quality-accepted findings update mistake memory; limited-data findings remain weak context until stronger evidence confirms them.

If video time cannot be aligned to game time, findings may cite video timestamps but must not claim exact game-clock alignment. Store alignment source, alignment status, estimated error, and citation mode on the VOD asset/job, evidence items, and segments where relevant.

Alignment publication policy:

| Alignment | Rule |
|---|---|
| `high` | Estimated error is <=2s. Evidence may cite game time and video time. |
| `medium` | Estimated error is <=7s. Evidence may cite approximate game time and exact video time. |
| `low` | Estimated error is >7s or unknown. Evidence cites video time only; exact game-time claims must come from Riot timeline evidence separately. |
| `unaligned` | Publish only clip-time observations or `timeline_supported` claims; do not memory-promote VOD findings unless the underlying pattern is also supported by stronger non-VOD evidence. |

Allowed low-alignment wording:

> "In the rendered clip at 00:31, you step forward before your frontline can enter. Riot timeline separately confirms your death occurred at 12:42, but this clip's exact game-clock alignment is uncertain."

Forbidden low-alignment wording:

> "At exactly 12:42, you stepped forward too early."

Review unit / credit handling:

- Credit states: `not_required_private_beta`, `hold_pending`, `held`, `released`, `consumed`, `refunded`, `expired`, and `disputed`.
- Job creation starts as `hold_pending`; user confirmation moves it to `held` unless the beta is explicitly `not_required_private_beta`.
- Failed technical jobs restore the provisional review unit or refund automatically / never consume paid credits.
- Unsupported patches, render-capacity failures, Replay API failures, source deletion before publication, user cancellation before a usable review, and quality-gate failures with no usable review release the hold automatically.
- Limited/partial jobs enter `awaiting_user_acceptance_for_partial` and consume a provisional review unit or paid credit only if the user receives and accepts a usable review; otherwise offer retry, fallback video, timeline-only review, or refund/release.
- If render succeeds for one window but analysis fails for another, the UI must show coverage by window and make no claim from the failed window. A selected-moment review asks acceptance before consuming the credit; future multi-window bundles must either prorate explicitly or ask accept/refund.
- User cancellation before worker lease releases the hold. In private beta, cancellation after render start also releases the hold; later cancellation fees require a separate explicit billing policy, but the product must not charge before a usable review exists.
- Provider/model cost overruns caused by system retries are not user-billable.
- Before Layer 5, provisional usage may be tracked through usage events and report entitlement snapshots. Once Layer 5 exists, the credit ledger records pending holds, consumption, refunds, expiration, and related job IDs.

VOD privacy rules:

- VOD assets and generated clips are private by default.
- Upload consent must disclose that footage may contain teammates, opponents, Riot IDs, game chat, voice, and user camera/mouse behavior.
- Generated clips inherit parent VOD privacy.
- Shared clips require explicit per-link opt-in, redaction controls, revocation, and optional expiration.
- Default shared clips should strip audio unless the user opts in, blur or crop chat where practical, and hide or anonymize names where practical.
- Deleting a replay/VOD source deletes or retrieval-disables the raw replay file, rendered clips, VOD assets, generated clips, VOD segment artifacts, VOD-sourced evidence items, VOD-sourced knowledge chunks, embeddings, and share links sourced from it.
- Object storage must use private buckets, encryption, access logs, short-lived signed URLs, and no public bucket ACLs.

### 10.2 Deferred Auto-Record Flow

This flow belongs to the later optional native/local capture layer. It is documented here only so the VOD pipeline can reuse the same consent, upload, retention, deletion, and post-game state rules when that layer begins.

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
   - The first render canary supports only current-patch replays, one selected window, one target participant, one render profile, one supported environment family, and a hard concurrency cap.
   - Patch archives, old-patch replay support, multiple simultaneous windows, role-phase bundles, and full-game rendering are explicitly out of scope until the canary survives at least one patch rollover and meets render success/cost targets.
4. Backend scheduler assigns the job to an isolated replay render worker with a compatible League/replay environment for the replay patch.
5. Render worker verifies patch compatibility, replay integrity, storage budget, render profile, and replay-control availability.
6. Render worker launches the `.rofl` inside the controlled render environment and waits for replay playback plus replay-control endpoints.
7. Render worker uses playback controls to seek to requested windows, set playback speed/render options where supported, start recording, poll recording state, and stop recording.
8. Render worker writes WebM/MP4 render outputs, computes checksums, and uploads the rendered assets to private object storage.
9. Backend creates `vod_asset` records for rendered outputs, links them back to the source `replay_asset` and match, then runs the normal probe, segment, visual analysis, finding, quality, and publication flow.
10. User sees render progress, failures, retry actions, and final timestamped findings entirely in the web app.

Failure handling must be explicit:

- `unsupported_patch`: explain that League replay playback is patch-bound and request a supported replay or fallback video.
- `capacity_unavailable`: queue, retry, or ask the user to wait without consuming credits.
- `replay_api_unavailable`: mark the render environment unhealthy and retry on a different worker; do not proceed with fake analysis.
- `render_failed` / `failed_retryable` / `failed_final`: preserve redacted logs, allow retry where safe, and avoid consuming paid credits unless a usable review is produced and accepted/published.
- `user_cancelled`: cancel cleanly and leave the replay asset private/deletable.
- `alignment_low`: publish only limited-data findings unless timestamps can be corrected.
- `client_auth_required`, `client_terms_or_update_blocked`, or `anti_cheat_or_policy_blocked`: pause render expansion until policy, account/session, and environment questions are resolved.

Required render failure enum:

```text
invalid_replay | replay_hash_mismatch | replay_upload_incomplete |
replay_metadata_unreadable | match_link_failed | target_participant_not_found |
unsupported_patch | patch_environment_missing | client_install_unavailable |
client_launch_failed | client_auth_required | client_terms_or_update_blocked |
client_update_in_progress | anti_cheat_or_policy_blocked |
replay_api_disabled | replay_api_unavailable |
replay_api_schema_changed | replay_load_failed | replay_seek_failed |
recording_start_failed | recording_poll_timeout | recording_output_missing |
recording_codec_unsupported | render_output_corrupt | render_output_too_large |
upload_failed | checksum_mismatch | alignment_low | capacity_unavailable |
worker_preempted | worker_unhealthy | budget_exceeded | user_cancelled |
source_deleted
```

Render trust contract:

- A failed render does not mean the review failed. The timeline Coach Card remains available if it passed quality gates.
- Technical render failures do not consume credits or provisional review units.
- Unsupported patches should be explained as patch-bound replay playback, not as user error.
- Low alignment or poor visibility prevents `vod_confirmed` labels.
- Manual video upload is a fallback, not the normal workflow.

Replay capture is allowed only for replay playback and post-game capture. Render workers or any later native capture must not use Replay API or capture controls to influence live play. Replay capture should be protected by a post-game/replay-state feature flag and the same consent, upload, retention, and deletion rules as VOD uploads.

### 10.4 Segment Selection

MVP reviewed-moment segment strategy:

- Analyze only the selected review window.
- Use adjacent backfill only when quality checks need a small amount of missing context to avoid an unsupported decisive claim.
- Do not run broad full-game candidate analysis for the first reviewed-moment VOD product.

Initial ADC private-beta caps:

- Default death-before-objective window: 35 seconds before death to 12 seconds after death, extended to the objective event only if it occurs within +45 seconds, hard cap 100 seconds.
- Default unsafe-damage/teamfight-positioning window: 20 seconds before engage or first major damage to 15 seconds after fight exit/death, hard cap 75 seconds.
- Default bad-reset/unspent-gold window: 35 seconds before rotation or recall decision to 20 seconds after fight start/death, with optional backfill for the prior wave crash or recall opportunity, hard cap 120 seconds.
- `farm_drop_after_lane` is not eligible for the first replay-render canary unless the user selects a timestamp, because it often needs broader map context and repeated windows.
- Default positive disciplined-fight-entry window: 15 seconds before fight entry to 20 seconds after contribution or exit, hard cap 60 seconds.
- Maximum initial windows: 1.
- Maximum backfill windows: 1.
- Maximum total rendered seconds in private beta: 160.

Backfill triggers are allowed only when they protect truthfulness:

- The finding depends on wave state but the wave state is not visible in the selected clip.
- The finding depends on a recall opportunity but the selected clip starts after the opportunity.
- The finding depends on objective setup and the clip starts after the first river move.
- The model/evaluator says a planned publishable claim would be unsupported without prior context.
- Video/game alignment is medium and a second anchor event is needed.

Use `needs_more_context` when the selected clip shows the outcome but not the decision point, supports "what happened" but not "better play", contradicts the timeline heuristic, lacks enough visible evidence for any positive behavior, or would require lane/wave/objective context outside the cap. In private beta, do not charge unless the user accepts the limited review or approves additional backfill.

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

Backfill rule:

- Adjacent backfill may be requested only to support, qualify, or reject a specific candidate claim.
- Backfill cannot be used to fish for unrelated report bloat in the reviewed-moment MVP.
- If backfill is unavailable, unsupported decisive claims must be downgraded, blocked, or marked `needs_more_context`.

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
- A support label that reflects the strongest evidence for that claim, not merely the presence of a VOD asset.

VOD source precision:

- `replay_world_vod` can support world-state, wave-state, spacing, positioning, target-selection where attacks are visible, and other visible-action claims.
- `uploaded_player_pov_vod` is required for camera-awareness, screen-attention, cursor-visible mechanical, or player-POV UI claims.
- Omniscient or spectator replay information must be labeled as post-game context and cannot be used to claim what the player should have known.
- If replay VOD reveals a hidden enemy position, the coach may discuss it as post-game context only after also checking what visible cues the player could reasonably act on.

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
9. Analysis jobs generate report findings with claim-level support labels and confidence.
10. Quality gates decide whether the report passes, needs revision, is limited-data, or fails.
11. Passed or limited-data reports are stored as generated publication artifacts with visible limitations.
12. Layer 4+ mistake memory and practice habits are updated only from accepted findings that satisfy evidence and promotion rules.
13. Current Habit surfaces update according to the layers that are enabled; broader dashboard/progress surfaces wait until their later layers.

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
- Without VOD, label the claim as `timeline_supported` and avoid claiming the exact wave state, player intent, or mechanical cause.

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
- Settings / Privacy.

Deferred sections:

- Reviewed Games as a primary destination.
- Billing / Credits unless monetized beta is active.
- Full Dashboard.
- Full VOD Review library.
- Standalone Coach Chat.
- Progress analytics.
- Optional native/local capture.

### 12.2 First-Run And Onboarding

The first-run flow should start inside the working coaching experience. It should not feel like a landing-page funnel.

First-session journey:

1. Start Review.
2. Link account through RSO when available or use clearly labeled manual Riot ID lookup preview.
3. Import the latest eligible ranked solo/duo ADC match by default.
4. Let the system select the top decisive review window; the user may choose another only from a tiny candidate set.
5. Generate a timeline Coach Card immediately.
6. Show the data receipt and evidence limits on the Coach Card.
7. Ask the user to commit the next-three-games habit and send them to Current Habit.
8. Ask for `.rofl` only when visual evidence would materially improve confidence; replay upload must not block habit commitment.
9. If replay rendering succeeds, revise or enrich the Coach Card with clip-linked evidence; if it fails, preserve the timeline card, keep the habit, restore/release review units, and offer optional fallback video upload for the same selected-window scope.

First-session decision budget:

- Required user decisions should be limited to account lookup/link, confirming or changing the selected eligible match/window, optional replay upload when evidence requires it, and habit commitment.
- Main role, current goal, coach tone, upgrade choices, and detailed report preferences are optional and must not block the first Coach Card.

First screen:

- Start your first review.
- Connect Riot account when RSO is available, or use manual Riot ID lookup preview during prototype with clear unverified-account labeling.
- Show the product promise: "Play first. Review after. Leave with one habit for next game."
- Show a plain data disclosure: Free Coach Cards use Riot match and timeline data. They cannot confirm wave state, spacing, or exact positioning without compatible visual evidence, and they cannot judge camera movement or screen attention without player-POV evidence.

Import and match selection:

- Import the latest eligible ranked matches.
- Show a compact match picker if multiple matches are available.
- Default to the most recent ranked solo queue match with enough timeline data.
- Hide broad match history, profile browsing, and stat exploration until after the reviewed moment and habit are delivered.
- If no eligible matches exist, show a realistic sample Coach Card, label it clearly as a sample, and let the user connect or import later.

Minimal preference capture:

- Main role, if not inferable.
- Current improvement goal, optional.
- Preferred coach tone, optional: direct, balanced, or encouraging.
- The review must still work without these preferences.

First Free Coach Card:

- Coach verdict.
- One top finding with evidence affordance and support label.
- One positive behavior to repeat.
- One next-game habit with cue, duration, and success metric.
- Compact data receipt showing what was reviewed and what was not seen.
- No chart, upgrade prompt, category tab, or secondary finding above the verdict-to-habit path.
- "What would improve this review" section:
  - Core Habit Coach: habit continuity and more reviewed moments.
  - VOD Review Pass: clip-confirmed reviewed moment.
  - Pro: recurring VOD credits and timestamp-aware follow-up.
  - Future native/local capture, once that later layer exists: local logs and auto-capture.

Habit commitment:

- End onboarding by asking whether the user wants to practice the recommended habit for the next 3 ranked games.
- The CTA should take the user to Current Habit, where the habit becomes the main object on the page.

### 12.3 Current Habit Page

Purpose:

- Fast answer: "What should I work on next?"
- The MVP home should be the Current Habit page. A broader analytics dashboard can come later.
- In Layer 2.5, this page can show the report-embedded primary habit and last reviewed moment. Persistent habit attempts, pattern memory, and success trends become real in Layer 4.

Elements:

- Current focus habit.
- Why this habit was chosen.
- Cue, action, and success metric for the next ranked game.
- Attempt slots for the next three ranked games once Layer 4 exists.
- Evidence count for the habit across recent games once Layer 4 exists.
- Last reviewed Coach Card.
- Habit attempts across the next three ranked games once Layer 4 exists.
- Last reviewed moment.
- Operational VOD review queue if replay rendering is active.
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

- Coach verdict.
- Next-three-games habit.
- Reviewed moment timestamp/window.
- Data receipt showing what evidence was used and what was missing.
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
- Above the fold, the page may show only: coach verdict, next-three-games habit, reviewed moment, why it mattered, better play, positive behavior, support label, evidence affordance, and limitations.
- Charts, category tabs, build/rune shelves, matchup detail, upgrade prompts, and secondary findings must appear below this path.
- A Coach Card fails UX quality if the user cannot identify the one next-game cue without opening any drawer or scanning any chart.
- The user should remember one action before queueing the next game.
- Each major claim should have an evidence affordance the user can open.
- If the report is limited by missing VOD/local data, the page should say so plainly.
- Category tabs and filters should not be the main reading path.
- Finding cards should include what happened, why it mattered, better play, evidence, support label, and practice cue.
- Shared/exported reports must include support labels, confidence/limits, Riot disclaimer, privacy notice, and third-party anonymization by default.

### 12.5 VOD Review Page

Sections:

- Upload/dropzone.
- Match selection.
- Review scope selection:
  - Selected-moment review for the first VOD/replay beta.
  - Role-phase review only after selected-moment review is trusted.
  - Full-game VOD notebook only after Layer 9 begins.
- Credit cost preview only when monetized beta or review-unit accounting is active.
- Job status with clear stages:
  - Waiting for upload.
  - Uploading.
  - Checking replay.
  - Waiting for compatible renderer.
  - Rendering selected moment.
  - Checking rendered clip.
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
- Retention setting and delete controls.

Deferred controls:

- Category/severity/source filters only after there are multiple findings or windows worth filtering.
- Export button after export/privacy surfaces are ready.
- Share controls only after redacted-by-default export and revocable links are implemented.

Layer gating:

- The first VOD page must center one selected review window and one Coach Card enrichment path.
- Optional native/local capture status must not appear on this page until the native/local capture layer exists, and even then it is operational status only.
- Full-game, multi-window, clip-library, export polish, and broad filter controls are secondary or deferred surfaces.

Important interaction:

- Clicking a finding jumps the video to the timestamp.
- Clicking evidence opens the exact clip, timeline event, or local-log summary behind the claim.
- Timeline markers should distinguish mistake, positive, objective, teamfight, lane, recall, and vision categories.
- Next/previous finding controls should let the user review the VOD like a film session.
- Each VOD-sourced finding should expose whether its claims are `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, or `limited_data`.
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
- Deletion UI that explains source-specific consequences. Deleting a VOD removes playable video, generated clips, VOD-sourced evidence, VOD-sourced chat retrieval, VOD-sourced memory occurrences, and public share links. Reports may remain only after affected claims are removed, retracted, or downgraded to remaining non-deleted evidence.
- Deletion status UI that distinguishes immediate retrieval/share disablement from async hard deletion, object-storage cleanup, vector cleanup, model-artifact redaction, report revision, and memory recalculation.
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

- `.rofl` replay rendering is available from the web app for the supported Layer 3 canary scope as soon as VOD-backed reviewed moments ship.
- The user uploads/selects the `.rofl`; backend render workers produce WebM/MP4 clips.
- No desktop install, local helper, manual recording, manual trimming, or codec conversion is required for the normal flow.
- Optional native/local capture is deferred and should not appear as a primary daily destination until its own entry criteria are met.

### 13.1 Main Views

- Review setup: match, target player/role, review scope, replay upload/dropzone, fallback video upload.
- Replay render status: replay uploaded, metadata extracted, render queued, rendering selected windows, rendered clip ready, analysis running.
- Failure state: unsupported patch, invalid replay, capacity unavailable, Replay API unavailable, render failed, low alignment confidence, fallback upload available.
- Evidence preview: rendered clip thumbnails, selected timestamps, support labels, privacy controls.
- Settings: retention, audio processing for fallback videos, deletion, share/export controls.

User-facing grouped states should stay simple:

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

Failure states must map one-to-one to backend failure codes and disclose whether the user can retry, wait for capacity, continue timeline-only, upload fallback video, or delete the source. The UI must not convert a technical render failure into user homework. Fallback upload is offered as an option, not presented as the normal path. Example mappings: `unsupported_patch` offers fallback video or timeline-only review; `capacity_unavailable` offers wait/retry without consuming a unit; `alignment_low` cites clip time and timeline facts separately; policy/client blocks restore the review unit and pause render expansion.

### 13.2 Replay Rendering Mode

Replay rendering mode is a web workflow backed by server-side render workers.

Minimal render beta scope:

- Current patch only; no old-patch archive promise until patch rollover is proven.
- One platform/region or one render environment family first.
- One target participant per job.
- One selected review window per job.
- Explicitly compatible patches/client environments only.
- Narrow maximum window length, such as 45-75 seconds, until cost and reliability are proven.
- One cost-controlled render profile, such as 720p/30fps or another chosen default.
- Hard concurrency cap, such as one or two render slots during private beta.
- No audio by default.
- No full-game rendering.
- No multi-window bundles.
- No clip library.
- No user-facing promise of instant processing.
- No paid credit or provisional review-unit consumption until a usable review is produced.
- Internal manual supervision is acceptable during private beta as long as users are never asked to convert, record, trim, or codec-manage replay files.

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

`vod_confirmed` label requirements:

- The rendered clip covers the claimed moment.
- The relevant player/action is visible enough to support the claim.
- Game-time/video-time alignment is adequate for the claim.
- The model observation cites the clip window.
- The quality gate confirms the claim does not exceed the visible evidence.

If any requirement fails, the claim remains `timeline_supported`, `stat_inferred`, `limited_data`, or unpublished.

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
- A late matched log should enqueue a new report revision with `support_label=local_log_supported` where appropriate instead of mutating an old published report.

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
- Source lifecycle registry and source-lineage traversal.
- Synchronous retrieval-disablement for deletion requests before async hard deletion/revision jobs.
- Tenant isolation enforcement and RLS-safe query patterns.
- Manual-preview versus verified-account authorization gates.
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
- Generate `timeline_supported` Coach Cards.
- Select and prioritize candidate review windows.
- Generate deterministic candidate claims before model synthesis.
- Pass only validated candidate claims and evidence summaries into final synthesis for Layer 2 timeline Coach Cards.
- Combine match data with local logs when optional native/local-log enrichment exists.
- Create category findings.
- Generate CS/min phase trackers and long-term farming trend analysis.
- Evaluate build path and item timing against champion, role, matchup, enemy team, and game state.
- Evaluate rune choices against matchup, role, champion plan, and observed playstyle.
- Generate win condition reads and post-game "which lane/side should we have played toward" analysis.
- Generate role-specific coaching modules for laners, junglers, supports, and carries.
- Attach claim-level evidence references, confidence, and support labels to every major finding.
- Populate `known`, `inferred`, `unknown`, `repeatable_cue`, `data_limitations`, and finding-level `quality_status` for every publishable major finding.
- Store claim-level validator results with each published finding.
- Separate known facts, inferred coaching interpretation, and unknown evidence gaps in report output.
- Refuse to publish model-created facts that are not traceable to candidate claims or evidence items.
- Calibrate finding severity against evidence strength so `stat_inferred` issues cannot become critical without stronger support.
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
- Produce visual observations for wave state, spacing, clear efficiency, pathing, teamfight positioning, and target selection.
- Produce camera/map-awareness observations only from uploaded player-POV evidence or a future source that captures camera state; replay-rendered world VOD must mark camera awareness as unsupported.
- Emit VOD segment observations as `evidence_items` that can be reused by reports and chat.
- Write publishable VOD coaching claims into canonical `coaching_claims` under durable `coaching_findings`.
- Enforce VOD retention/deletion status before processing.
- Delete generated clips, VOD segment artifacts, embeddings, share links, and VOD-sourced evidence when the parent VOD is deleted.

### 14.4.1 Replay Render Worker

Replay rendering is backend infrastructure, not a browser task and not a required desktop app.

Replay rendering is also a compliance-sensitive production dependency. Before public launch, the render-worker architecture, replay-control usage, client environment, and storage/consent flow must be represented accurately in the Riot Developer Portal product description or otherwise reviewed through the appropriate Riot channel. If approval, patch compatibility, or capacity is uncertain, the product must fall back to timeline-only review or user-provided video without pretending visual review occurred.

Responsibilities:

- Consume `replay_render_request` jobs from Redis while persisting authoritative state in Postgres.
- Fetch uploaded `.rofl` files from private object storage using short-lived service credentials.
- Verify replay file integrity, region/platform metadata, patch/client compatibility, render budget, and requested windows.
- Run isolated replay-capable render environments for supported League client versions.
- Launch replay playback inside the render environment, seek to selected windows, record output, and encode WebM/MP4 artifacts.
- Prefer selected-window rendering first; do not default to full-game rendering until latency, cost, storage, and quality are proven.
- Upload rendered artifacts to private object storage with checksums.
- Update `replay_render_jobs`, `vod_assets`, and related status fields after each durable step.
- Emit structured phase-level status events: `worker_preflight`, `fetching_replay`, `environment_preparing`, `client_launching`, `replay_loading`, `replay_api_ready`, `seeking_window`, `recording_window`, `uploading_rendered_artifact`, and `verifying_rendered_artifact`.
- Register worker capabilities: supported client versions, render profiles, environment family, max concurrency, health, and Replay API schema hash.
- Acquire jobs through short-lived leases; heartbeat during each phase; release, retry, or fail jobs on lease expiry according to attempt count and durable stage.
- Use idempotency keys based on `replay_asset_id + requested_window_set_digest + render_profile_id + environment_family + required_client_version`; do not include a specific worker ID so jobs can retry on another worker.
- Emit the full required failure enum defined in section 10.3, including policy/blocking states such as `client_auth_required`, `client_terms_or_update_blocked`, and `anti_cheat_or_policy_blocked`.
- Never decide billing. Workers report render facts; the API/credit service decides hold release, partial acceptance, refund, or consumption.
- Never consume paid credits for failed technical render jobs.
- Keep render-worker logs free of signed URLs, user secrets, Riot API keys, chat text, raw private video links, and full replay object URLs. Store structured and redacted diagnostic logs in private object storage with retention controls.

Render request contract:

```text
replay_render_request
  schema_version
  job_id
  idempotency_key
  tenant_id
  user_id
  replay_asset
    id
    storage_key
    sha256
    byte_size
    content_type
    detected_patch nullable
    required_client_version nullable
    riot_match_id nullable
    platform_id nullable
    uploaded_at
  match_context
    match_id
    riot_match_id
    game_version
    game_duration_ms
    target_puuid_ref
    target_participant_id
    champion_id
    role
    queue_id
  requested_windows[]
    window_id
    segment_key
    game_time_start_ms
    game_time_end_ms
    priority
    selection_reason
    required
  render_profile
    profile_id
    resolution
    fps
    codec
    audio
    camera_mode
    hud_mode
    pre_seek_settle_ms
    recording_extra_preroll_ms
    recording_extra_postroll_ms
    max_output_bytes
    max_render_wall_clock_seconds
  storage
    input_object_ref
    input_signed_get_url_ref
    output_bucket
    output_prefix
    upload_method
    kms_policy nullable
  callback
    status_endpoint
    auth_ref
  budget
    max_attempts
    max_windows
    max_total_video_seconds
    max_storage_bytes
```

Request rules:

- `input_signed_get_url_ref`, worker credentials, and callback auth are opaque secret references; raw signed URLs are never serialized into durable logs or model-visible artifacts.
- `target_puuid_ref` should be encrypted, hashed, or otherwise minimized for the worker; the worker needs targeting context, not broad account history.
- `render_profile.profile_id`, `environment_family`, and `required_client_version` are part of job idempotency and capability matching.
- The worker must verify replay checksum, requested windows, render profile, patch/client compatibility, and Replay API readiness before recording.

Successful render result contract:

```text
replay_render_result
  schema_version
  job_id
  status = succeeded | completed_partial
  render_environment
    environment_id
    environment_family
    league_client_version
    replay_api_schema_hash
    render_worker_id
    worker_region nullable
    driver_version_redacted nullable
  outputs[]
    window_id
    segment_key
    object_key
    sha256
    byte_size
    content_type
    duration_ms
    width
    height
    fps
    has_audio
    game_time_start_ms nullable
    game_time_end_ms nullable
    video_time_start_ms
    video_time_end_ms
    alignment_status
    alignment_method nullable
    alignment_estimated_error_ms nullable
    alignment_anchors_json
  metrics
    queue_wait_ms
    startup_ms
    seek_ms
    record_ms
    encode_ms nullable
    upload_ms
    total_wall_clock_ms
  logs
    structured_log_key
    redacted_text_log_key nullable
```

Failure result contract:

```text
replay_render_result
  schema_version
  job_id
  status = failed_retryable | failed_final | cancelled | source_deleted
  failure_code
  failure_stage
  retryable
  user_visible_message_key
  technical_summary
  artifacts
    structured_log_key nullable
    diagnostic_bundle_key nullable
  credit_action              # release_hold | keep_hold_for_retry | no_action_private_beta
  next_actions[]             # retry | fallback_video_upload | timeline_only_review | delete_source | wait_for_capacity
```

Deployment rule:

- Railway may run the dispatcher/orchestrator and status/event ingestion, but render execution should default to a specialized host until ordinary app hosting is proven to satisfy League client OS/GPU/display/client-version, Replay API, object-storage, isolation, and policy requirements.
- Keep the render worker contract portable so this subsystem can move among Railway, Fly.io, AWS/GCP/Azure cloud workstations, Kubernetes, bare-metal GPU/graphics hosts, a controlled physical render box, or another approved specialized host without changing the web/API contract.

### 14.4.2 AI Analysis Pipeline

The MVP AI pipeline should use the OpenAI API directly, not the OpenAI Agents SDK as the core execution engine.

Primary approach:

- Use OpenAI Responses API for multimodal analysis, structured observations, final synthesis, and evaluator/quality passes.
- Use Structured Outputs / JSON Schema for model responses whenever observations become durable product state.
- Packetize clips into selected frames/keyframes/crops plus structured context for observation calls rather than assuming full-match native video ingestion.
- Keep an internal `AiProvider` abstraction so future providers can be tested, but implement OpenAI first.
- Use cheaper/smaller models only for low-risk classification or prefiltering; use the strongest selected model for high-value VOD coaching synthesis.
- Store model input digests, prompt versions, model versions, raw attempt artifacts, structured outputs, costs, and quality-gate results.

Do not use Agents SDK for MVP core analysis because the first product needs deterministic, inspectable, retryable worker steps with explicit cost and quality controls. Agentic tool loops may be introduced later for Pro/full-game reviews after the deterministic pipeline proves quality.

Pipeline:

1. Riot context builder converts match/timeline data into compact structured context: target player, champion, role, rank context, teams, objectives, deaths, items, gold/XP swings, and nearby timeline events.
2. Candidate claim builder creates deterministic timeline/stat claims for Layer 2, including death/objective timing, item/CS windows, gold/XP swings, and explicit missing-evidence limits.
3. Review-window selector chooses candidate windows programmatically from deaths, objective setups, recall/tempo spots, jungle pathing windows, lane-priority conflicts, and major swings.
4. Video packet builder uses FFmpeg/PyAV/OpenCV to probe rendered video, extract clips/keyframes/crops, align game-time/video-time, and attach nearby Riot timeline context.
5. Observation calls send selected frame packets plus structured context to OpenAI Responses API and require JSON observations with visible evidence, known/inferred/unknown fields, better-play options, confidence, and limitations.
6. Programmatic validator rejects or downgrades hidden-information claims, unsupported visual claims, generic advice, timestamp mismatches, missing evidence, and findings without a practical better play.
7. Claim-level validator verifies every generated claim against source scope, visibility-to-player, camera perspective, timestamp alignment, and evidence refs.
8. Synthesis call generates the final Coach Card/report only from validated observations, candidate claims, and timeline facts.
9. Final evaluator checks generic prose, role/rank fit, hollow positivity, finding overload, hidden-information implications, and one-habit clarity.
10. Persistence writes `evidence_items`, `coaching_claims`, `coaching_findings`, `claim_evidence_refs`, summary `finding_evidence_refs`, report JSON, quality checks, and model attempt artifacts.
11. Publication occurs only after deterministic blocking checks pass.

VOD observation-to-finding contract:

```json
{
  "schema_version": "vod_observation.v1",
  "segment_id": "uuid",
  "vod_asset_id": "uuid",
  "game_time_start_ms": 742000,
  "game_time_end_ms": 790000,
  "video_time_start_ms": 103000,
  "video_time_end_ms": 151000,
  "alignment_status": "high | medium | low | unaligned",
  "alignment_confidence": 0.82,
  "evidence_scope": "replay_world_vod | replay_player_fog_vod | uploaded_player_pov_vod",
  "camera_perspective": "spectator_controlled | player_pov | free_camera | unknown",
  "visibility_to_player": "visible_to_player | visible_to_team | postgame_hidden | unknown",
  "observations": [
    {
      "observation_id": "uuid",
      "observation_type": "wave_state | spacing | positioning | target_selection | cooldown_usage | mechanic | camera_awareness | limitation",
      "text": "Bot wave was pushing away from the player before the river move.",
      "visual_basis": "Minion wave position was visible in the reviewed clip.",
      "confidence": 0.78,
      "can_be_published_as_claim": true,
      "block_reason": null
    }
  ],
  "unknowns": ["Player intent", "Team comms", "Original player camera", "Whether hidden enemy position was known"]
}
```

Observation-to-finding merge rules:

- A VOD observation is not itself a published coaching claim.
- A publishable VOD claim requires a compatible observation, sufficient timestamp alignment for the claimed precision, primary evidence refs to the segment, and any needed timeline context.
- Replay-world observations may support visible world-state claims, but camera-awareness and cursor/screen-attention claims must be blocked unless the evidence scope is uploaded player POV or a future camera-state source.
- Replay-only hidden information may be described only as post-game context and cannot be used as the fault basis unless visibility-to-player/team evidence supports it.
- The merge step must separate visible fact, coaching inference, better-play alternative, positive behavior, and limitation claims into separate `coaching_claims`.
- If the observation cannot support a better-play cue or repeatable positive cue, it may remain an evidence item or limitation but must not publish as a major finding.

### 14.5 Mistake Memory Service

Responsibilities:

- Normalize report findings and VOD-sourced findings into persistent mistake/strength pattern keys.
- Track weighted occurrences across matches using severity, impact, evidence strength, recency, role/champion fit, and rank band.
- Maintain separate states for `watchlist_pattern`, `active_pattern`, `current_focus_habit`, `one_game_focus_habit`, `positive_strength_pattern`, `archived`, and `source_removed`.
- Apply occurrence weights, evidence caps, dispute caps, role/champion fit, and source-deletion recalculation before promoting any habit.
- Promote recurring issues into active focus habits.
- Track habit attempts as `not_observed`, `succeeded`, `repeated`, `unclear`, or `needs_vod`.
- Promote recurring strengths into positive patterns when evidence shows repeatable value.
- Avoid merging unrelated cross-role or cross-champion events into one habit unless the behavior is genuinely transferable.
- Decay inactive patterns and track recent wins against the pattern.
- Track when a habit improves or regresses.
- Expose progress data to Current Habit first, then to Progress pages after that layer exists. Do not require or center a broad dashboard.
- Feed recurring pattern context into future reports and coach chat.
- Make pattern evidence visible, exportable, archivable/resettable, and deletable.
- Remove or recalculate occurrences when source reports, VODs, or local logs are deleted.
- Never let `limited_data` or `stat_inferred` findings promote a durable pattern by volume alone.
- Reject memory writes for manual-preview subjects unless an approved ownership-verification model has upgraded the subject.

### 14.6 Coach Chat Service

Responsibilities:

- Create and manage chat threads.
- Enforce subscription-tier access.
- Start with scoped "Ask about this moment" follow-up before broad chat surfaces.
- Resolve tenant, user, deletion status, source lifecycle status, allowed match set, and allowed source set first, then retrieve relevant report, claim, finding, evidence, VOD observation, local-log, and mistake-pattern chunks only from layers that are active.
- Generate grounded answers with citations.
- Separate answer, evidence, inference, limits, confidence, and practice habit in the response schema.
- Store chat messages and cited evidence.
- Refuse or qualify answers when evidence is missing.
- Support match-scoped and cross-match questions.
- Include current focus habit and recurring mistake context when relevant.
- Enforce that match-specific evidence is retrieved before longitudinal memory or generic champion knowledge influences the answer.
- Enforce recurring-memory retrieval before generic champion knowledge.
- Enforce active-match lockout.
- Enforce `tenant_id`, `user_id`, source scope, retrieval eligibility, source deletion status, and tenant isolation at the service/database layer.
- Refuse live tactical help, hidden-information guesses, teammate scoring, and MMR/ELO replacement framing.
- Refuse teammate intent, griefing, comms, true-MMR, and live tactical questions through schema-level `answer_type = refused | insufficient_evidence`.
- Store per-answer claim objects, not only final text.
- Support chat thread export and deletion.

Implementation notes:

- Use a structured prompt that separates evidence from user question.
- Use a retrieval layer backed by Postgres full-text search and/or vector search.
- Keep source filters strict by `tenant_id` and `user_id` so users can never retrieve another player's private reviews.
- Exclude active/unfinalized local capture sessions and deleted sources from retrieval.
- Version chat prompts and answer schemas the same way report schemas are versioned.
- Add evaluator checks for unsupported hidden-information claims, generic answers, missing citations, and answers that imply live-game coaching.
- Use a citation verifier that rejects assistant messages before storage if any match-specific claim lacks an allowed citation.
- Use a generic-knowledge-dominance evaluator so League theory can frame an answer only after reviewed-game evidence has done the core work.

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
- Replay render dispatcher/orchestrator and status/event ingestion: Railway-compatible.
- Replay render execution workers: specialized host by default until proven otherwise. The execution host must satisfy League client OS/GPU/display/client-version requirements, Replay API readiness, object-storage access, isolation, log redaction, and policy approval.
- The API contract must not change when moving render execution among Railway, a cloud GPU/workstation VM, a bare-metal render box, Kubernetes, or another provider.
- OpenAI API: multimodal observations, structured outputs, final synthesis, and evaluator passes.

Required controls:

- Route-aware Riot API rate limiting and retry handling.
- Separate job steps for match list, match detail, timeline, normalization, report generation, quality checks, and publication.
- Idempotency keys for imports, raw snapshots, report generation, replay assets, replay render jobs, rendered asset uploads, VOD upload completion, VOD segments, local log batches, and knowledge chunks.
- Exponential backoff for transient HTTP/provider failures, while honoring provider retry headers when available.
- Dead-letter states for repeated job failures.
- Model outputs stored as attempt artifacts and published only after quality checks pass.
- Private object storage keys, signed uploads/downloads, checksum verification, and lifecycle cleanup for raw VODs/clips.
- Pull-based render worker leases with capability registration, lease expiry, phase heartbeats, and health checks.
- A worker capability registry for `environment_family`, supported client versions, render profiles, max concurrency, health, and Replay API schema hash.
- Redacted render logs and diagnostic bundles stored privately with retention limits.
- Correlation IDs from API request through worker jobs.
- Metrics for queue depth, job age, Riot API retries, report quality pass/fail rate, evidence coverage, VOD segment success rate, render success rate by patch/environment, render queue age, render wall-clock per clip second, alignment confidence distribution, failure-code distribution, fallback-video rate, processing cost, and chat citation coverage.
- Tests that assert chat retrieval always filters by `tenant_id`, `user_id`, resolved match scope, resolved source scope, retrieval eligibility, deletion status, and tier.

Idempotency key examples:

| Workflow | Idempotency key |
|---|---|
| Match import | `riot_match_id + source_type` |
| Raw snapshot | `source_type + riot_match_id + payload_sha256` |
| Report generation | `user_id + match_id + puuid + tier + input_digest + report_schema_version + generator_version` |
| Replay asset | `user_id + riot_match_id + replay_sha256` |
| Replay render job | `replay_asset_id + requested_window_set_digest + render_profile_id + environment_family + required_client_version` |
| Rendered replay output | `replay_render_job_id + segment_key + render_profile_id` |
| Rendered artifact upload | `object_key + sha256 + byte_size` |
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
- All report generation, chat retrieval, evidence drawers, and match-specific model calls must pass the `source_session` gate: post-game eligible or published, not active, not unfinalized, not deleted, and covered by valid consent.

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
- Layer 3 proves this through a stable replay/VOD job contract plus a narrow private render canary before broad external availability.
- Optional native/local capture is deferred and must never be required for the first VOD-backed reviewed-moment flow.

Rationale:

- Avoids install friction for the first product.
- Keeps onboarding, upload, render progress, reports, billing, privacy, and chat in one web surface.
- Lets replay rendering scale behind durable queues and object storage.
- Prevents the core product from depending on user-managed local recording.

Trade-off:

- Server-side replay rendering has infrastructure, cost, patch-compatibility, and Riot compliance risk.
- Render workers need careful isolation, host portability, policy review, patch-rollover testing, lease/heartbeat controls, and explicit failure handling before broad rollout.

### ADR-005: Video Analysis as Async Jobs

Decision:

- VOD review must be a queued asynchronous workflow, not a request/response API call.
- VOD processing uses separate state machines for assets, jobs, and segments.
- Replay inputs, replay render jobs, rendered VOD assets, VOD analysis jobs, and VOD segments have separate state families.
- Segment observations become `evidence_items`; publishable VOD claims become canonical `coaching_claims` under `coaching_findings`.
- Segment budgets, deterministic segment keys, partial-completion policy, and backfill windows are required cost and quality controls.
- Credits/review units use hold/release/consume states and are consumed only after a passed review or explicit user acceptance of a usable partial/limited result.

Rationale:

- Video processing is slow and expensive.
- Jobs need retries, progress state, and partial outputs.
- Segment-level state prevents expensive successful analysis from being rerun after a later merge or publish failure.

### ADR-005.5: ROFL Replay Rendering Is A First-Class Evidence Path

Decision:

- A downloaded `.rofl` replay is the preferred consumer input for VOD-backed reviewed-moment coaching when available.
- `.rofl` files must be rendered into WebM/MP4 through compatible server-side replay render environments before visual analysis.
- The product owns replay rendering as backend infrastructure; users should not be asked to manually convert, record, trim, install helpers, or codec-manage replays as the normal flow.
- Fallback video upload remains optional for unsupported patches, render failures, capacity limits, or users who already have a recording.
- The first render proof is a current-patch, one-window, one-target-participant, one-profile private canary with hard concurrency caps and no full-game or old-patch promise.

Rationale:

- The highest-value coaching claims require seeing the game, but `.rofl` is not directly viewable video.
- A consumer product cannot depend on tedious manual full-game recording.
- Server-side rendering respects the reality that replay playback is patch/client-version dependent while still giving the backend ordinary video assets to analyze.

Trade-off:

- Requires render-worker infrastructure, capacity planning, and robust patch/failure handling.
- Rendering selected windows first limits cost and complexity, but full-game rendering must wait until the selected-window path is stable.
- Commercial server-side client automation, account/session handling, cloud/VM execution, Replay API usage, and League client environment support are production blockers until reviewed through current Riot/platform guidance.

### ADR-006: Coach Chat Must Be Evidence-Grounded

Decision:

- The AI chat bot must answer from retrieved report/VOD/local-log evidence, not from generic League knowledge alone.
- Chat must resolve an explicit thread scope, allowed match set, and allowed source/evidence set before full-text or vector retrieval.
- Retrieval must filter by `tenant_id`, `user_id`, allowed matches, allowed source objects, source lifecycle status, retrieval eligibility, deletion status, quality status, source type, and subscription tier before semantic ranking.
- Chat must retrieve match-specific reviewed evidence first, scoped mistake/strength memory second, and generic champion knowledge only as labeled context after reviewed evidence has answered what it can.
- Match-specific chat claims must be represented as claim objects with citations and validator results before an assistant message is stored.
- Generic League knowledge may frame an answer only after scoped reviewed-game evidence has answered what it can.

Rationale:

- Users are asking about their own reviewed games, so answers must be specific and trustworthy.
- Evidence grounding lets the UI cite timestamps, findings, and clips.
- It reduces hallucinated claims and makes missing evidence explicit.
- Scope-first retrieval prevents cross-user leakage and stops vague vector matches from replacing reviewed evidence.

Trade-off:

- Requires a knowledge chunking and retrieval pipeline before the chat feature can be excellent.
- Adds storage and model cost.

### ADR-007: Claim Support Labels Are Required For Major Findings

Decision:

- Every major match-specific claim must include evidence references, a confidence value, and a canonical support label.
- Every major finding must be stored as a durable `coaching_findings` row with one or more `coaching_claims` linked to `evidence_items` through `claim_evidence_refs`.
- Support labels are assigned per major claim, not just per report or finding.
- The canonical persisted labels are `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, and `limited_data`; deprecated phrase labels are normalized before persistence.
- Evidence compatibility checks are assigned per claim. A finding may not inherit `vod_confirmed` for all text merely because one VOD segment exists.
- If a finding contains multiple major claims with different support levels, the claims must be persisted separately under the finding or the finding must be split into atomic findings.
- Every major finding must separate known facts, inferred coaching interpretation, unknown evidence gaps, repeatable cue, and data limitations.
- Evidence objects carry privacy, redaction, visibility, and source-deletion metadata.
- Evidence objects must record source scope, player visibility, and camera perspective.
- Replay-world VOD and uploaded player-POV evidence are distinct. Camera/map-awareness, screen-attention, cursor-visible mechanics, and player-POV UI claims require uploaded player-POV evidence or a future camera-state source.

Rationale:

- This is the core trust mechanism that separates the product from vague AI coaching.
- Users should know whether a claim was `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, or `limited_data`.
- Evidence citations stay central, but they are private by default and governed by export, deletion, and sharing controls.

Trade-off:

- Report generation becomes stricter and harder.
- Some reports may need to show "limited data" instead of pretending to know.

### ADR-008: Mistake Memory Is A Core Product Primitive

Decision:

- Recurring mistakes and recurring strengths are first-class entities, not just dashboard summaries.
- Pattern promotion uses weighted evidence, recency, role/champion fit, rank band, and decay.
- `limited_data` findings can support later review but cannot independently promote an active habit or strength.
- Durable recurring patterns require explicit weighted thresholds and contribution caps.
- A single critical `vod_confirmed` issue may create a temporary one-game focus habit, but must not be represented as a recurring pattern.
- Disputed, deleted, `limited_data`, and `stat_inferred` findings are capped or excluded by deterministic rules.
- Manual-preview subjects are not memory-eligible until account ownership is verified.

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
- Quality gates also apply at the claim level.
- A `pass` report requires one evidenced or conservative evidence-backed positive behavior and one measurable primary habit.
- Model-as-judge evaluators may require revision, but deterministic validators own evidence compatibility, source deletion, active-match lockout, tenant isolation, and publication permission.

Rationale:

- AI coaching products lose trust quickly when they produce confident generic advice.
- Quality gates keep the product closer to a serious coaching standard.

Trade-off:

- More model/worker cost.
- Slower report generation in some cases.

### ADR-010: Privacy And Consent Are Product Primitives

Decision:

- Consent records, deletion requests, exports, share links, retention rules, and source-deletion markers are first-class product/data-model concerns.
- Deleting a source must synchronously retrieval-disable descendant findings, claims, evidence refs, knowledge chunks, embeddings, clips, signed URLs, share links, and mistake-memory occurrences. Hard deletion and report revision may be asynchronous, but retrieval disablement is not best effort.
- Content-bearing model attempt artifacts are derived artifacts and must be deleted or redacted when their source is deleted. Minimal non-content operational audit may remain.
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
- The MVP Coach Card must prove one claim-level evidence chain, one evidenced or conservative evidence-backed positive behavior, and one measurable next-game habit before broader report modules expand.

Rationale:

- The product thesis depends on users feeling that a coach reviewed their game.
- One high-confidence moment with evidence, a better play, an evidence-backed positive behavior, and a next-game habit proves the coaching loop faster than a broad stat report.
- A thin replay-rendered VOD proof lets the product test premium emotional value without building native/local capture, local logs, or full-game video review.

Trade-off:

- The MVP covers fewer roles and fewer report sections, but the coaching quality bar is higher.

### ADR-012: Raw Inputs, Derived Metrics, Evidence, And Publications Are Separate

Decision:

- Riot match/timeline payloads are stored as immutable raw snapshots while retained.
- Normalized tables store only facts needed for lists, filters, joins, and common heuristics.
- Derived metrics are first-class reproducible artifacts with schema versions, input digests, source lineage, deletion status, and retrieval eligibility.
- Evidence items are user-facing citation targets that point to raw snapshot paths, derived metrics, report sections, VOD segments, local-log windows, or mistake patterns.
- Coaching claims are the enforceable citation grain for match-specific assertions.
- Coaching findings are the durable user-facing coaching units that group claims into reviewed moments and habits.
- Reports are generated publication artifacts and are revised by creating new versions, not by overwriting old published reports.
- Mistake memory and chat chunks cite published findings/claims/evidence; they do not become independent truth stores or uncited model memory.
- Source lifecycle and lineage connect raw inputs, normalized facts, derived metrics, evidence, claims, findings, reports, memory, chat chunks, storage objects, and model artifacts without collapsing them into one store.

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
- Treat replay render execution as a specialized host concern unless Railway or another ordinary app host is proven to satisfy League client OS/GPU/display/client-version, Replay API, object-storage, isolation, and policy requirements.

Rationale:

- Python has the strongest practical ecosystem for AI orchestration, FFmpeg/PyAV/OpenCV processing, OCR/vision preprocessing, evaluators, and prompt iteration.
- FastAPI keeps the API simple, typed, and fast enough for this product's expected bottlenecks.
- Supabase Postgres gives mature SQL, transactions, constraints, JSONB, `pgvector`, auth/storage options, and a good local/dev path.
- Railway is a pragmatic MVP host for API services, workers, Redis, and job consumers.
- Direct OpenAI API calls keep the core coaching pipeline deterministic, inspectable, retryable, and cost-controlled.

Trade-off:

- Python is not the highest-throughput backend language, but this product's bottlenecks are video/AI jobs, not raw HTTP throughput.
- Replay rendering may never fit ordinary Railway workers, so the render-worker contract must stay portable from the start.
- Agents SDK may become useful later for Pro/full-game tool loops, but it would add unnecessary complexity to the first deterministic pipeline.

---

## 16. MVP Build Layers

Layers 0 through 2 prove that the product can produce one honest, evidence-backed Coach Card. They are not the external beta by themselves.

The first external beta is the Reviewed Moment + Habit Beta:

> A Gold-to-Emerald ranked ADC imports one painful ranked game, receives one evidence-calibrated reviewed moment, commits to one next-three-games habit, can upload a `.rofl` replay for selected-window visual confirmation where supported, and later sees whether that habit repeated, improved, or could not be judged.

The first external beta must feel like a coach assignment, not a dashboard, report library, VOD platform, chat app, or companion utility.

First external beta includes:

- Focused ranked ADC match import.
- One selected review window.
- One `timeline_supported` Coach Card.
- Data receipt showing what was and was not reviewed.
- One positive behavior.
- One primary next-three-games habit.
- Current Habit page with the committed cue.
- Thin habit attempt tracking across later ranked games.
- Server-side `.rofl` rendering for one selected window where supported.
- Manual video fallback for render failures or unsupported patches.
- Explicit limited-data and render-failure states.

First external beta excludes:

- Full dashboards.
- Broad report libraries as a primary destination.
- Full-game VOD review.
- Multi-role expansion.
- Standalone coach chat.
- Native/local capture.
- Rune import, scouting, overlays, or live advice.
- Visible paid packaging unless the beta is explicitly monetized.

Public paid expansion should wait for Subscription Packaging And Credits. Native/local capture and local logging should wait until replay-rendered VOD demand and capture/upload friction are proven. Server-side replay rendering is part of the first VOD evidence beta.

Shipping gates:

- Internal prototype: Layers 0 through 2 prove the evidence spine and one readable Coach Card.
- First external beta: Layers 0 through 4 prove review window selection, immediate habit commitment, Current Habit, thin habit attempts, selected-window VOD contract, and replay-rendered VOD confirmation where possible.
- Monetized beta: Layer 5 adds entitlements, credits, billing, upgrade copy, and refund/limited-data policy.
- Chat beta: Layer 6 adds controlled reviewed-moment follow-up, not broad generic chat.
- Optional native/local capture beta: only after replay-rendered web VOD demand and local capture/log friction are proven.

Layer 0-5 coherence gate:

- Layers 0-5 are sufficient to build the coherent Reviewed Moment + Habit Beta plus monetized scoped review credits.
- Layers 0-5 may define schema stubs, copy placeholders, and quality gates for later capabilities, but must not implement native/local capture, full-game VOD review, full-history chat, broad dashboards, full replay automation, public share/export polish, or role expansion beyond the active ADC scope.
- If a Layer 0-5 task does not improve the first reviewed moment, claim-level evidence, Current Habit, selected-window replay/VOD proof, thin habit attempts, privacy/deletion/account ownership, or scoped billing/credits, defer it.
- Layer 5 monetization is allowed to package only review scopes that exist and pass quality/credit gates; it must not sell future native capture, full-game replay rendering, or full chat as available benefits.

Recommended sequence:

```text
Layer 0: Foundation and evidence spine
Layer 1: Focused ranked ADC import
Layer 2: Timeline Coach Card + report-embedded habit + Current Habit handoff
Layer 2.5a: Internal usage/entitlement scaffolding, no visible paywall emphasis
Layer 3A: Selected-window VOD contract and fallback video pipeline
Layer 3B: Narrow current-patch replay-render canary
Layer 3.5: Missing-evidence upgrade copy and locked previews backed by real VOD states
Layer 4: Thin persistent habit attempts for first external beta
Layer 5: Monetized packaging and credits
```

### First External Beta Success Criteria

The beta is successful only if users carry the review into the next queue. Track:

- Coach Card completion: eligible match import to published Coach Card.
- Habit activation: user accepts or can restate the next-game cue.
- Replay proof: `.rofl` upload attempt rate and successful selected-window render rate.
- Evidence trust: usefulness rating for timeline-only vs `vod_confirmed` cards.
- Second-session behavior: user imports at least one later ranked game after committing the habit.
- Habit attempt classification: `succeeded`, `repeated`, `not_observed`, `unclear`, or `needs_vod`.
- Second-review demand: user requests another review or uploads another replay.
- Quality: user feedback rates findings as `useful`, `wrong`, `too_generic`, `needs_video`, or `not_actionable`.

Do not treat report views, dashboard visits, or generic account signups as proof of the wedge.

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
- Minimal local UI primitives needed for Review a Game, Coach Card, Current Habit, evidence drawers, and settings/privacy.
- Finding, evidence, review window, reviewed moment, report envelope, and quality-check schemas.
- Claim-level source/evidence schema, compatibility result schema, and evidence scope fields.
- Tenant/user isolation primitives.
- Source session, lifecycle, lineage, object-storage metadata, and synchronous retrieval-disablement primitives.
- Canonical claim support-label enum: `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, `limited_data`.
- Minimal model attempt artifact schema with content-bearing artifact deletion/redaction semantics.
- Stub schemas for habit, habit attempt, feedback, credits, VOD, local logs, and chat citations may be documented in `packages/coaching-schema`, but do not require production tables yet.
- `EvidenceItem`, `ClaimEvidenceRef`, `CoachingClaim`, `CoachingFinding`, `ReportEnvelope`, and `QualityCheck` schemas in `packages/coaching-schema`.
- Migrations for users/tenants/source lifecycle/account profiles/account links/manual lookup sessions/matches/raw snapshots/participants/user match subjects/derived metrics/jobs/review windows/reviewed moments/reports/findings/claims/evidence/claim refs/quality checks.
- First Coach Card quality gate skeleton.
- Basic privacy/delete controls and a data-export request shell for generated reports; polished sharing/export surfaces wait until their layer explicitly ships.
- Riot disclaimer visible in product surfaces used by the MVP.

### Layer 1: Focused Riot Match Import MVP

Goal:

- Import ranked matches and identify ranked ADC review windows.

Deliverables:

- Manual Riot ID lookup preview clearly labeled as unverified.
- Manual lookup sessions with short retention and no durable ownership claims.
- Riot account profile table separated from user account link verification.
- User match subject table with ownership, memory, chat, and share eligibility flags.
- PUUID resolution.
- Match list import.
- Match detail/timeline storage.
- Immutable raw match/timeline snapshots stored by hash.
- Normalized match and participant rows.
- Narrow derived metrics for citation-worthy metrics, plus evidence items for deaths, objectives, item completions where available, and CS phase metrics.
- Compact eligible match picker.
- Supporting match detail drawer only where it helps explain the selected review window.
- Ranked ADC match filter.
- Candidate review-window selector for deaths, objective setup, resets, farm-drop windows, and major swings.
- Prototype limits that prevent manual lookup from creating durable mistake memory, private chat, paid account history, or account-ownership claims.

### Layer 2: Timeline Coach Card

Goal:

- Generate one evidence-backed Coach Card from Riot data that gives the user one specific next-game cue without pretending to see video.

Product rule:

- The first screen must show coach verdict, next-three-games habit, reviewed moment, evidence-backed positive behavior, support label, and limitations before any chart, tab, locked section, or secondary finding.

Timeline-only forbidden claims:

- Do not make major claims about wave state, spacing, exact positioning, mechanics, target selection, player intent, teammate intent, enemy intent, or hidden jungle pathing unless later compatible evidence supports them. Camera/map-awareness, screen-attention, and cursor-visible claims require player-POV evidence or a future camera-state source.

Deliverables:

- Report schema.
- Reviewed moment schema.
- Review window schema.
- Basic stat/timeline analysis.
- CS/min phase tracker.
- First build/rune/matchup notes only when they directly affect the reviewed moment.
- First short ADC job-to-be-done / win-condition note with confidence label.
- Deterministic timeline candidate claims before model synthesis.
- Claim-level schema and validator.
- Source/claim compatibility matrix for timeline-only analysis.
- One major improvement.
- Positive feedback section.
- Support/confidence labels on claim-level findings.
- Major findings stored as `coaching_findings` rows with major assertions stored as `coaching_claims`.
- Claim-level citations stored through `evidence_items` and `claim_evidence_refs`; `finding_evidence_refs` may remain a summary convenience.
- Report JSON references finding IDs and claim IDs.
- Quality checks block publication when a major finding lacks primary evidence.
- Quality checks also block or revise generic prose, missing positive behavior, missing next-game habit, unsupported visual/hidden-information claims, live-advice language, and role/rank mismatches.
- Publication blocked when model output introduces uncited facts not present in candidate claims or evidence items.
- One primary next-game habit stored in the report payload.
- Habit commitment CTA that sends the user to Current Habit immediately after the Coach Card.
- Current Habit shell may display the report-embedded habit before persistent habit attempts exist.
- Coach Card page UI.

### Layer 2.5: Internal Entitlements, Free Coach Memo, And Habit Shell

Goal:

- Add the Current Habit shell and internal usage/entitlement scaffolding without turning the first experience into a paywall or pricing funnel.

Layer 2.5 is split into two parts:

Layer 2.5a, before replay rendering:

- First-run onboarding.
- Current Habit page shell.
- Report entitlement snapshots.
- Usage events.
- Internal feature flags for Free/Core/VOD depth.
- Missing-evidence copy primitives.

Layer 2.5b, after replay rendering proof:

- Locked-section previews.
- Public upgrade prompts.
- Billing placeholder UI.
- Provisional review-unit messaging that maps to future VOD credits.

Rule:

- Visible upgrade prompts should not appear before the user has received a complete useful Coach Card and before the VOD path has real success/failure states.
- Layer 2.5b is not a full shipping layer by itself. Its visible packaging pieces become the explicit Layer 3.5 once Layer 3B has produced trustworthy VOD success/failure states.

Deliverables:

- Free Coach Memo / Coach Card format.
- Core Habit Coach continuity-focused Coach Card/report format.
- First-run onboarding flow and sample Coach Card state.
- Current Habit page shell that can display the report-embedded primary habit; persistent habit attempts wait until Layer 4.
- Report entitlement snapshot model.
- Locked-section preview components only after Layer 3B render canary proof and Layer 3.5 visible packaging begins.
- Usage event tracking for free Coach Cards, Core Habit Coach depth/continuity, and provisional review-unit placeholders; real VOD credits and paid enforcement wait until Layer 5.
- Billing/upgrade placeholder UI without full Stripe integration only when monetized beta or Layer 3.5 visible packaging begins.
- Plain upgrade copy tied to missing evidence, mistake memory, chat, and VOD credits after it can point to real states.
- Provisional private-beta review units that can later map cleanly to paid VOD credits.

### Layer 3A: Selected-Window VOD Contract And Pipeline

Goal:

- Build the durable VOD/replay contract, object-storage workflow, state machines, consent, probe, selected-window segment, evidence, and review-unit hold semantics without depending on render-host success.

Non-goals:

- Full-game rendering.
- Multiple rendered windows per review.
- Role-phase VOD packages.
- Clip library.
- Sharing/export polish.
- Audio processing.
- Timestamp-aware chat.

Deliverables:

- `.rofl` replay selection/upload UI with fallback video upload for selected-window processing.
- Replay asset model.
- Replay render job model.
- VOD asset model.
- VOD analysis job model.
- VOD segment model.
- Signed upload flow for `.rofl` and fallback video.
- Private object storage with checksums, short-lived signed URLs, retention, deletion propagation, and no public bucket ACLs.
- Render status APIs and host-portable worker lease contract.
- Fallback video upload path for pipeline validation and unsupported render cases.
- Review-window selection.
- Video metadata worker and FFmpeg probe for rendered or uploaded videos.
- Separate replay-asset, replay-render-job, VOD-asset, VOD-analysis-job, and segment state machines.
- Deterministic segment keys and segment-level retry behavior.
- Video-time to game-time alignment fields, alignment status, citation mode, and confidence.
- Segment extraction for selected window only.
- Segment observations stored as `evidence_items`.
- VOD observations include evidence scope, player visibility, camera perspective, and whether the source can support camera-awareness claims.
- Evidence drawer with clip timestamp, support label, alignment/limitation copy, and private-by-default controls.
- Partial/limited result acceptance and review-unit restoration semantics.
- VOD upload consent, retention controls, private-by-default assets, deletion propagation, and redacted sharing flow.
- VOD/replay deletion synchronously revokes signed URLs, share links, VOD-derived evidence, VOD-derived chunks, and VOD-derived memory eligibility before asynchronous hard deletion.

### Layer 3B: Replay Render Canary

Goal:

- Prove that a user can upload a recent `.rofl`, the backend can render one selected review window, and the Coach Card can be visually confirmed or honestly left timeline-only without losing trust.

Render beta constraints:

- One platform/region first, preferably the founder or earliest private beta region.
- Current patch only.
- One render environment image/version active at a time.
- One target participant.
- Render one selected window only.
- One supported environment family.
- Support only explicitly compatible patches/client environments.
- Use one cost-controlled render profile, initially 720p/30fps WebM first, with MP4 remux/transcode only if product compatibility requires it.
- Hard concurrency cap.
- No audio by default.
- Do not promise instant processing.
- Do not consume paid credits or provisional review units for technical failures, and consume only after quality passes or the user accepts a limited result.
- Do not label a claim `vod_confirmed` unless the clip visibly supports that claim and alignment confidence is sufficient.
- No full-game rendering, multi-window bundles, old-patch replay archive, or public SLA promise.
- Private beta copy must say replay rendering is in beta, render failures restore the review unit, and fallback video is optional.

Canary success criteria:

- Render success rate by current patch and environment.
- Median render queue age.
- Median render wall-clock time per clip second.
- Alignment confidence distribution.
- Failure-code distribution.
- Percentage of jobs requiring fallback video.
- Percentage of reports downgraded to `limited_data` despite render success.
- User usefulness rating for the `vod_confirmed` or VOD-limited finding.
- Successful behavior across at least one patch rollover before public expansion.

Deliverables:

- Server-side replay render job orchestration.
- Render worker pool/environment plan.
- Patch/client compatibility detection.
- Replay-control readiness check inside render workers.
- Server-side `.rofl` launch and selected-window render control.
- WebM/MP4 rendered output upload to private object storage.
- Render worker capability registration, lease acquisition, heartbeat, lease expiry, and phase-level status events.
- Required render failure enum and user-visible message mapping.
- Render failure states for unsupported patch, capacity unavailable, Replay API unavailable, render failure, user cancel, policy/client blocks, and low alignment confidence.
- Fallback video upload UI for the same selected-window review scope.
- `vod_confirmed` claims written into canonical `coaching_claims` under `coaching_findings`.
- VOD claim-level compatibility validator so replay-world VOD does not become player-POV evidence.
- `needs_more_context`, `completed_partial`, and `limited_data` outcomes with explicit acceptance/refund behavior.
- VOD coaching claims are marked memory-eligible through canonical `coaching_claims`/`coaching_findings`; actual mistake-pattern occurrence writes begin in Layer 4.
- Patch-rollover render test before public expansion.

### Layer 3.5: Evidence-Gap Upgrade Copy And Visible Packaging Prep

Goal:

- Introduce missing-evidence upgrade copy, locked-preview states, and review-unit messaging only after the selected-window VOD pipeline and replay-render canary can honestly explain success, failure, fallback, and limited-data outcomes.

Non-goals:

- Stripe checkout.
- Paid credit consumption.
- Public promise of broad replay-render availability.
- Full billing navigation as a primary destination.
- Upgrade-first onboarding.

Deliverables:

- Missing-evidence CTAs backed by real states:
  - `timeline_supported` finding that needs visual confirmation.
  - `stat_inferred` finding that needs VOD before becoming decisive.
  - replay render unavailable because of unsupported patch, capacity, policy/client block, or low alignment.
  - player-POV evidence needed for camera/screen/cursor claims.
- Locked-preview components for deeper reviewed moments, VOD confirmation, mistake continuity, and controlled follow-up, but only below the complete Coach Card and habit.
- Provisional review-unit copy that matches Layer 3A/3B hold, release, partial-acceptance, and fallback behavior.
- Upgrade language that sells proof, precision, continuity, or controlled follow-up without saying the timeline Coach Card was not a real review.
- Product analytics for which evidence gaps naturally trigger replay upload, fallback video upload, second review demand, or Core continuity interest.

Rules:

- The first Free/early experience must still end with a useful habit, not a locked preview.
- "Unlock the real review" and similar copy is forbidden.
- Public VOD CTAs stay scoped to selected-window visual confirmation until render reliability, patch rollover, and cost gates support broader promises.
- Billing/Stripe integration and paid credit enforcement wait until Layer 5.

### Layer 4: Mistake Memory And Habit Attempts

Goal:

- Make the product feel like a coach over repeated games by tracking one active habit across the next three ranked games. Full pattern promotion can mature after the attempt loop works.

Deliverables:

- Initial ranked ADC mistake categories.
- Thin habit assignment persistence.
- Habit attempt status across the next three ranked games: `not_observed`, `succeeded`, `repeated`, `unclear`, `needs_vod`.
- Basic finding feedback: `useful`, `obvious`, `wrong`, `too_generic`, `needs_video`, `not_actionable`.
- Initial mistake pattern normalization for the five ADC beta patterns.
- Pattern promotion only after evidence thresholds are met.
- Persistent `practice_habits`, `habit_attempts`, and `user_feedback_on_findings`.
- Promotion of memory-eligible `coaching_claims`/`coaching_findings`, including timeline-only and `vod_confirmed` findings, into `mistake_pattern_occurrences` only after evidence thresholds pass.
- Exact occurrence weights, promotion thresholds, `stat_inferred` caps, `limited_data` caps, dispute rules, and source-deletion recalculation.
- Separate `one_game_focus_habit` from durable recurring patterns.
- Current focus habit.
- Habit attempts across the next three ranked games.
- Report quality gates.
- Current Habit page remains the primary post-review destination.
- Broad progress dashboard, trend charts, drill plans, weekly notes, cross-role aggregation, and full strength-pattern promotion are deferred.
- Memory context available to future reports and controlled chat as cited pattern evidence, not as uncited model memory.
- Verified account-linking gate for production saved profiles, or an approved alternative ownership-verification model.
- Manual-preview findings are not eligible for pattern occurrence writes, active habits, private reviewed-history chat, account-linked paid history, or shareable progress profiles.
- Mistake memory evidence inspection, archive/reset, export, and source-deletion propagation.

### Layer 5: Subscription Packaging And Credits

Goal:

- Turn the entitlement scaffolding into real subscription tiers, VOD credits, and processing-cost controls before expensive review and chat usage expands publicly.

Deliverables:

- Free Coach Memo limits.
- Core Habit Coach limits.
- VOD Review Pass selected-moment credit.
- Pro Review Credits plan that exposes only review scopes that actually exist.
- Usage metering.
- Stripe integration for monetized beta.
- Billing UI that discloses price, renewal, tier limits, VOD credits, cancellation, refunds/credits policy, free tier availability, and non-paywalled privacy rights.
- Upgrade prompts tied to missing evidence, continuity, or controlled follow-up after a useful Coach Card and habit.
- Credit refund/restoration path for failed technical jobs, no-usable-review outcomes, and failed quality gates.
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
- Retrieval order that uses match-specific reviewed evidence before scoped memory and generic knowledge.
- Citation verifier before assistant messages are stored.
- Cited answer schema.
- Structured chat answer schema with per-claim citations.
- Known-vs-inferred limits.
- Follow-up usage caps.
- Hidden-information refusal policy.
- Generic-knowledge-dominance evaluator.
- Teammate intent and emotional blame redirect evaluator.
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

- Expand from the Layer 3A/3B selected-window contract into selected-moment bundles and full-game VOD notebooks only after selected-window cost, storage, alignment, privacy/deletion, and quality gates are reliable.

Deliverables:

- VOD upload UI.
- Signed upload flow.
- Video metadata worker.
- Segmenting pipeline.
- Asset/job/segment state machines.
- Segment-level cost tracking and budget policy.
- Multi-window credit/refund policy that extends the Layer 3 partial/limited acceptance model instead of charging for failed windows.
- Backfill windows when quality checks find unsupported decisive claims.
- Timestamped findings UI.
- Role-specific VOD review templates for laners, junglers, supports, and carries.
- Full-depth VOD coaching claims with positive feedback, better-play alternatives, and practice habits.
- Full-depth VOD claim compatibility matrix, including replay-world vs uploaded-player-POV distinctions.
- Clickable evidence drawer for each major VOD-sourced finding.
- VOD segment observations write to `evidence_items`.
- VOD coaching claims write to canonical `coaching_claims` under `coaching_findings` and, when Layer 4 memory is active, into mistake memory after evidence thresholds pass.
- Full-game rendering from `.rofl` remains out of scope here unless the Layer 3B render canary has matured beyond selected windows; uploaded full VOD can be analyzed without implying full replay-render automation.

### Layer 10: Full Ask-the-Coach Chat

Goal:

- Let higher-tier users ask grounded follow-up questions about games already reviewed by the system.

Deliverables:

- Chat thread and message models.
- Knowledge chunk generation from `coaching_findings`, `coaching_claims`, `evidence_items`, report sections, VOD observations, local-log summaries, and active mistake patterns.
- Scope resolver before retrieval.
- Retrieval service filtered by tenant, user, resolved match scope, resolved source scope, source lifecycle status, retrieval permission, deletion status, quality status, source type, and subscription tier.
- Retrieval order that uses resolved match evidence first, scoped recurring-memory evidence second, and generic champion knowledge only as labeled context.
- Citation verifier before assistant messages are stored.
- Chat API with cited evidence.
- Chat API with per-answer claim objects and citation quality checks.
- Match report "Ask about this game" entry point.
- VOD-sourced finding "Ask about this timestamp" entry point.
- Coach Chat page with scope selector and evidence drawer.
- Chat answers include current habit and recurring mistake context when relevant.
- Tier gating for Core scoped follow-up and Pro VOD chat.
- Hidden-information refusal policy.
- Generic-knowledge-dominance evaluator and teammate-blame redirect evaluator.
- Active-match lockout.
- Source-deletion-aware retrieval.
- Chat thread export and deletion.
- Per-answer known/inferred/unknown limits.

### Layer 11: Auto-Capture And Full Replay Automation

Goal:

- Reduce remaining capture friction for Pro/VOD users only after selected-window server-side replay rendering, Layer 9 VOD depth, and optional native capture have each met their entry criteria.

Deliverables:

- Native/local capture settings.
- Full-game replay render automation only where cost, storage, patch compatibility, alignment, policy approval, deletion semantics, and UX are proven.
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
- [ ] Define source lifecycle, source lineage, synchronous retrieval-disablement, and async deletion/revision jobs.
- [ ] Define object-storage metadata and signed URL revocation behavior.
- [ ] Define model attempt artifact retention/redaction behavior.
- [ ] Define manual Riot ID prototype limits and production RSO launch gate.
- [ ] Run the Layer 0-5 coherence gate before scaffolding any new service, table, route, or UI surface: it must directly support reviewed moments, evidence, Current Habit, selected-window VOD proof, thin habit attempts, privacy/deletion/account ownership, or scoped billing/credits.
- [ ] Define source-of-truth boundaries from raw snapshots to normalized facts, derived metrics, evidence items, claims/findings, reports, memory, and chat chunks; reports, memory, and chat chunks must cite upstream records instead of becoming independent truth stores.
- [ ] Define server-side replay rendering protocol, including `.rofl` input policy, render worker environments, replay controls, render output handling, and failure states.
- [ ] Verify Riot policy position for server-side commercial replay-client automation before production.
- [ ] Verify whether replay playback/rendering can run without a user Riot account session; if not, define an approved service-account/session model and never use user credentials.
- [ ] Verify supported OS/runtime for render workers, including Windows retail vs Windows Server, macOS feasibility, TPM, GPU/display, and anti-cheat behavior.
- [ ] Verify Replay API enablement, schema stability, recording codec behavior, and local recording path behavior per render environment.
- [ ] Verify replay metadata extraction safety before trusting `.rofl` metadata for patch or match linking.
- [ ] Run a patch-rollover replay render test and document unsupported-patch behavior.
- [ ] Implement render-worker capability registration and lease/heartbeat protocol before first private render beta.
- [ ] Implement render failure enum and user-visible message mapping before first private render beta.
- [ ] Define alignment confidence thresholds and publication rules for video-time-only evidence.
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
- [ ] Scaffold replay-renderer service/workspace only when Layer 3A/3B begins.
- [ ] Add local Postgres/Redis Docker Compose.
- [ ] Add local S3-compatible storage or documented R2/Supabase Storage dev flow.
- [ ] Add shared schemas package.
- [ ] Do not scaffold native/local logging until its entry criteria are met. The first `.rofl` review flow must remain web upload plus server-side render workers.

### UX And Internal Entitlements MVP

- [ ] Build first-run "Start your first review" flow.
- [ ] Add manual Riot ID lookup preview disclosure in onboarding.
- [ ] Add compact match picker and empty/sample Coach Card state.
- [ ] Enforce the first-session journey: Start Review -> account lookup/link -> latest eligible ranked ADC match -> system-selected review window -> timeline Coach Card -> data receipt -> habit commitment -> Current Habit.
- [ ] Keep `.rofl` replay upload after the first useful Coach Card and habit commitment unless the user explicitly starts with VOD Review Pass.
- [ ] Render Coach Card with verdict, habit, top finding, evidence-backed positive behavior, support label, and data receipt above optional detail shelves.
- [ ] Build Current Habit page shell with cue, success metric, evidence count placeholder, and last reviewed moment; persistent habit attempts wait until Mistake Memory MVP.
- [ ] Define Free Coach Memo and Core Habit Coach acceptance criteria in product/schema language before visible paid packaging.
- [ ] Define VOD Review Pass and Pro Review Credits package contracts, but expose only selected-moment VOD pricing until later VOD scopes exist.
- [ ] Add `subscription_entitlements`, `usage_events`, and `report_entitlement_snapshots` migrations as internal scaffolding.
- [ ] Track provisional private-beta review units through usage/report entitlement records until the Layer 5 credit ledger exists.
- [ ] Add locked-section preview components for deeper findings, mistake memory, VOD confirmation, and scoped follow-up only after Layer 3B render canary proof and Layer 3.5 visible packaging begins.
- [ ] Add upgrade copy that explains missing evidence before the CTA after the relevant VOD/memory state exists.
- [ ] Add billing/credits placeholder UI only when monetized beta or Layer 3.5 visible packaging begins.
- [ ] Keep Review a Game, Current Habit, and Settings / Privacy as the only primary early navigation items.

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
- [ ] Add `EvidenceItem`, `ClaimEvidenceRef`, `CoachingClaim`, `CoachingFinding`, `ReportEnvelope`, and `QualityCheck` schemas to `packages/coaching-schema`.
- [ ] Add `evidence_items` table and API evidence drawer shape.
- [ ] Add `coaching_findings` table for durable finding rows.
- [ ] Add `coaching_claims` table for claim-level assertions.
- [ ] Add `claim_evidence_refs` join table and optional summary `finding_evidence_refs`.
- [ ] Add report `input_digest`, `generator_version`, `prompt_version`, `model_version`, and `supersedes_report_id`.
- [ ] Create new report revisions for VOD/local-log enrichment or generator changes instead of overwriting published reports.
- [ ] Define canonical claim support labels.
- [ ] Define claim-level support labels, privacy metadata, and source-deletion metadata.
- [ ] Define claim-level evidence compatibility matrix.
- [ ] Define evidence scope, visibility-to-player, camera-perspective, and player-POV requirements.
- [ ] Define known/inferred/unknown fields and confidence calibration rules.
- [ ] Define data limitations schema for reports.
- [ ] Implement baseline metrics.
- [ ] Implement CS/min phase tracker.
- [ ] Implement only build/rune/matchup notes that directly affect the reviewed moment.
- [ ] Implement one short ADC job-to-be-done / win-condition note with confidence label.
- [ ] Implement review-window selection for ranked ADC games.
- [ ] Implement deterministic candidate claim generation for Layer 2 timeline Coach Cards.
- [ ] Implement claim-level validators before final Coach Card synthesis.
- [ ] Implement death timing heuristics.
- [ ] Implement objective timing heuristics.
- [ ] Implement recall/item timing heuristics.
- [ ] Add one primary next-game habit to every Coach Card.
- [ ] Add evidence-backed or conservative evidence-backed positive feedback to every `pass` Coach Card.
- [ ] Add first report quality checks.
- [ ] Block publication when a major/critical finding lacks primary evidence.
- [ ] Add quality checks for live advice, active-match coaching, hidden-information claims, uncited match-specific claims, alternate MMR/ELO language, and deleted/unauthorized evidence.
- [ ] Add source/claim compatibility checks for timeline-only, replay-world VOD, uploaded player-POV VOD, local-log, and `knowledge_based` evidence.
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
- [ ] Reject memory writes for manual-preview subjects.
- [ ] Track repeated issues across matches.
- [ ] Track repeated strengths across matches.
- [ ] Add weighted promotion scoring with evidence strength, recency, role/champion fit, and decay.
- [ ] Add exact occurrence weights, `stat_inferred` caps, `limited_data` caps, dispute caps, and source-deletion recalculation.
- [ ] Promote the highest-impact repeated issue into current focus habit.
- [ ] Support one-game focus habits separately from recurring active patterns.
- [ ] Promote evidenced repeated strengths into positive patterns.
- [ ] Add next-three-games habit attempt tracking.
- [ ] Store user feedback on findings for future calibration.
- [ ] Show recurring mistake memory on the Current Habit page.
- [ ] Add archive/reset/export/delete controls for mistake memory.
- [ ] Remove or recalculate pattern occurrences when source reports/VODs/logs are deleted.

### Selected-Window VOD And Replay Render MVP

- [ ] Define selected review-window replay/upload flow.
- [ ] Define replay asset, render job, VOD asset, VOD analysis job, VOD segment, rendered asset, and fallback upload models.
- [ ] Define server-side render status APIs.
- [ ] Define render worker environment, patch compatibility, worker capability registration, lease/heartbeat, and replay-control readiness checks.
- [ ] Define selected-window render protocol from `.rofl` to WebM/MP4.
- [ ] Define render failure, retry, cancellation, partial/limited acceptance, and credit/refund semantics.
- [ ] Define VOD consent, retention, redaction, and share-link models.
- [ ] Add signed upload endpoint.
- [ ] Add processing job model.
- [ ] Add separate replay-asset, replay-render-job, VOD-asset, VOD-analysis-job, and segment states.
- [ ] Add deterministic segment keys and segment-level retries.
- [ ] Add video-time to game-time alignment fields, alignment status, citation mode, estimated error, and confidence.
- [ ] Add evidence scope, player visibility, camera perspective, and camera-awareness support fields to VOD observations/evidence.
- [ ] Add segment cost tracking and budget policy.
- [ ] Build selected-window VOD contract and fallback video pipeline before depending on replay render execution.
- [ ] Build server-side replay render canary for one current-patch selected-window `.rofl` rendering path.
- [ ] Add web `.rofl` upload/selection flow.
- [ ] Add render-worker replay launch and replay-control path.
- [ ] Add render-worker capability registration, lease acquisition, phase heartbeats, and lease-expiry handling.
- [ ] Add required render failure enum and user-visible failure copy.
- [ ] Add rendered WebM/MP4 object-storage output path with checksums.
- [ ] Add FFmpeg metadata probe.
- [ ] Segment only the selected review window.
- [ ] Store segment observations as `evidence_items`.
- [ ] Generate one `vod_confirmed` coaching claim.
- [ ] Validate that VOD claim source scope supports each claim before publication.
- [ ] Write VOD coaching claims into canonical `coaching_claims` rows under `coaching_findings`.
- [ ] Attach clip timestamp and support label.
- [ ] Mark VOD-sourced coaching claims as memory-eligible; actual mistake-memory occurrences begin in Layer 4.
- [ ] Restore provisional review unit or paid credit for technical/no-usable-review failures; require user acceptance before consuming partial/limited results.
- [ ] Add synchronous retrieval disablement plus async delete propagation for VODs, generated clips, claims/findings, chunks, embeddings, model artifacts, signed URLs, and share links.

### Controlled Follow-Up MVP

- [ ] Define minimal chat thread/message schema for reviewed-moment follow-up; full standalone chat history expansion waits for Layer 10.
- [ ] Define minimal source-scoped knowledge chunk schema for completed reviewed moments; broad cross-game chunking waits for Layer 10.
- [ ] Generate chunks from completed reports.
- [ ] Generate chunks from `coaching_findings`, `coaching_claims`, and `evidence_items`.
- [ ] Generate chunks from VOD segment observations.
- [ ] Implement scope resolver before retrieval.
- [ ] Enforce retrieval order: match-specific reviewed evidence first, scoped memory second, generic knowledge only as labeled context.
- [ ] Add retrieval filtered by tenant, user, resolved match scope, resolved source scope, source lifecycle status, retrieval permission, deletion status, quality status, source type, and subscription tier.
- [ ] Add retrieval filters for active-match lockout and source deletion status.
- [ ] Add citation verifier before storing assistant messages.
- [ ] Add chat endpoint with cited evidence.
- [ ] Add answer schema with evidence, inference, limits, confidence, and practice habit.
- [ ] Add per-answer claim objects and `coach_chat_answer.v1` validation.
- [ ] Add evaluator checks for missing citations and unsupported hidden-information claims.
- [ ] Add evaluator checks for generic-knowledge dominance, teammate intent, emotional blame redirection, and live tactical help.
- [ ] Add refusal/qualification rules for live tactical help, unsupported hidden information, teammate scoring, and MMR/ELO replacement.
- [ ] Add "Ask about this moment" action on Coach Cards.
- [ ] Add "Ask about this timestamp" action on VOD-sourced findings.
- [ ] Add tier gating for Core scoped follow-up and Pro VOD chat.
- [ ] Add chat thread export and deletion.

---

## 18. Settled Decisions And Open Questions

### Settled Product Decisions

- Initial player segment: Gold II to Emerald IV ranked solo/duo ADC / bot carry mains who play at least 4 ranked games per week, usually queue again after losses, have 1-3 primary champions, and are willing to provide a downloaded `.rofl` replay or fallback selected-window video after one painful ranked game.
- First role focus: ADC. Jungle should be the second role after the reviewed-moment loop and evidence quality gates work.
- First VOD shape: selected-window VOD contract first, replay-rendered reviewed-moment clips from `.rofl` where possible through the Layer 3B canary, fallback uploaded video for the same selected-window scope, selected-moment bundles and role-phase review later, full-game VOD later still.
- First chat shape: scoped reviewed-moment follow-up before broad match or cross-game chat.
- First paid moment: support both Core Habit Coach for habit continuity and a one-off VOD Review Pass for one serious reviewed moment.
- First beta name and promise: Reviewed Moment + Habit Beta; review one moment from the last ranked ADC game, leave with one cue for the next three games, and optionally use `.rofl` replay rendering to visually confirm the selected window where supported.
- First login posture: saved reports, habits, memory, VOD uploads, and private follow-up require login; users can see a demo/mock Coach Card before account creation.
- VOD-required claim classes: wave state, spacing, target selection, cooldown trading, and mechanical execution require compatible visual evidence before becoming major findings, or must be clearly labeled as missing evidence. Camera/map-awareness, screen-attention, cursor-visible mechanics, and player-POV UI claims specifically require uploaded player-POV evidence or a future source that captures camera state; replay-rendered world VOD is insufficient.
- First upgrade posture: visible upgrade prompts explain missing evidence, continuity, or controlled follow-up after a useful Coach Card and habit; they must not be the first memorable product outcome.
- Manual Riot ID lookup posture: manual lookup is an unverified prototype preview only. Durable mistake memory, private account-history chat, account-linked paid history, VOD-to-account ownership, and shareable long-term profiles require Riot Sign On or another approved ownership-verification flow.
- Claim-level evidence posture: durable `coaching_findings` remain the user-facing coaching unit, but mixed-strength assertions inside a finding live in `coaching_claims` and resolve through `claim_evidence_refs` to durable `evidence_items`.
- Source-of-truth posture: raw inputs, normalized facts, derived metrics, `evidence_items`, `coaching_claims`, and `coaching_findings` are the auditable truth path. Reports, mistake memory, and chat chunks may denormalize for UX or retrieval, but they must cite upstream records and cannot become independent model memory.
- Source lifecycle posture: retrieval disabling, share-link revocation, memory exclusion, report suppression/revision, and model-context exclusion happen synchronously when a source is deleted or disabled; hard deletion of objects, chunks/embeddings, generated clips, report JSON revisions, and model artifact redaction may complete through auditable background jobs.
- Layer 0-5 posture: these layers are enough for a coherent Reviewed Moment + Habit Beta plus monetized scoped credits. Native/local capture, full-game VOD review, full-history chat, broad dashboards, public share/export polish, full replay automation, and role expansion are explicitly later than the first reviewed-moment loop.

### Remaining Product Open Questions

1. What criteria unlock full-history chat beyond reviewed-moment and match-scoped follow-up?
   - Direction is settled: both single-match and all-reviewed-games chat should exist eventually. The remaining question is what citation coverage, cost, latency, and answer-quality thresholds must be met before full-history chat ships.

2. What private beta threshold proves the reviewed-moment wedge?
   - Recommended: define activation, `.rofl` upload attempt rate, successful selected-window render rate, second-review request rate, habit-return rate, habit attempt classification rate, and finding usefulness ratings before expanding roles.

3. What threshold proves optional native/local logging is worth building?
   - Recommended: require repeat server-rendered VOD demand plus evidence that local timing/capture evidence, not lack of interest, is blocking better reviews. The initial replay evidence path is settled as web upload plus server-side rendering.

4. How much should finding disputes influence future generation?
   - Direction is settled: users can mark findings as useful, obvious, wrong, too generic, needs video, or not actionable, and disputed findings should not promote durable patterns unless confirmed. The remaining question is how that feedback should recalibrate prompts, heuristics, and future reports.

5. What is the minimum render reliability before public VOD CTAs appear broadly?
   - Direction is settled: private/internal VOD proof can tolerate narrow support and internal supervision, but public paid CTAs should wait until selected-window render success/failure states, no-credit technical failures, unsupported-patch fallback, and `vod_confirmed` label gates are working.

6. What is the target time-to-first-habit?
   - Direction is settled: timeline Coach Card generation should produce a habit quickly enough that the user still remembers the match. VOD can enrich asynchronously, but the first habit should not wait for rendering.

7. What SLA should source deletion propagation meet?
   - Direction is settled: user-visible access, retrieval, share links, and model context must disable immediately. The remaining question is the exact completion window and retry/escalation policy for physical object deletion, vector cleanup, report JSON revision, VOD clip cleanup, and model artifact redaction.

8. What non-RSO ownership verification flows are acceptable?
   - Direction is settled: manual Riot ID lookup is not ownership verification. The remaining question is whether any approved non-RSO flow can unlock saved account history, VOD-to-account ownership, private chat, or shareable long-term profiles.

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
   - Replay render workers must stay portable because they likely need specialized hosts if Railway cannot support the required client OS/GPU/display/client-version environment.

6. Retrieval storage:
   - Settled: start with Postgres full-text plus `pgvector` inside Supabase Postgres. Do not add a separate vector database until query scale or quality proves it is necessary.

7. Replay rendering implementation details:
   - Need choose exact server-side render worker packaging, supported render environments, League client/version management strategy, output format profile, replay-control capability checks, and how much `.rofl` metadata parsing is safe before replay playback.
   - Recommended: render selected windows first, keep manual video upload as fallback, and treat patch-incompatible replays as honest limited/fallback states rather than pretending they can be decoded.
   - Production blockers: Riot policy approval for commercial server-side replay-client automation; account/session model without user credentials; cloud/VM and anti-cheat behavior; supported OS/runtime reality; TPM/GPU/display requirements; Replay API enablement/schema stability; patch/client-version matrix; recording codec behavior; camera targeting reliability; object-storage provider choice; and a patch-rollover canary.

8. Render canary research gates:
   - Riot approval: verify how to describe Replay API use, League client automation, cloud/hosted render environments, account/session handling, and commercial VOD review in Developer Portal materials before production.
   - Account/session model: verify whether `.rofl` playback and recording can run without a normal user account session; if not, define an approved service-account or environment model and never request/store user credentials.
   - Runtime support: verify supported OS, retail Windows vs Windows Server, macOS feasibility, TPM, GPU/display, and anti-cheat behavior for render hosts.
   - Replay API: verify enablement, schema hash stability, recording endpoint behavior, codec support, and output filepath behavior per environment.
   - Patch matrix: build a supported-environment matrix keyed by actual replay/client compatibility, not only Data Dragon versions.
   - Metadata safety: define which `.rofl` metadata can be parsed before playback and what must be verified by client launch.
   - Camera targeting: verify whether target-locked or otherwise player-centered camera automation is reliable enough for ADC review; downgrade claims when camera/player visibility is insufficient.
   - Storage implementation: choose R2 or Supabase Storage early enough to implement private buckets, signed access, checksum verification, lifecycle cleanup, deletion propagation, and render-log retention consistently.
   - AI video packet strategy: confirm frame/keyframe/crop packetization and structured observation calls before assuming full-video model ingestion.

9. Database/runtime platforms:
   - Rejected for MVP core: Convex and SpacetimeDB/Spaceline-style unified database/runtime architectures.
   - Reason: this project needs mature Postgres, SQL joins, constraints, migrations, JSONB, `pgvector`, billing/audit trails, object storage references, durable job state, and long-running worker orchestration.

---

## 19. Quality Bar for "Flawless" Coaching

The app should not pretend to know what it cannot know.

Every major match-specific finding should have:

- Evidence.
- Confidence.
- Impact level.
- Known facts, inferred interpretation, and unknown evidence gaps.
- A better play or repeatable behavior.
- A practice habit.
- A support label and data limitation note when relevant.
- Durable finding and claim IDs for traceability.
- Claim-level evidence refs to non-deleted `evidence_items` and validator results for every major match-specific claim.
- A traceable source-of-truth path from raw source or derived metric through evidence, claims/findings, report rendering, memory, and any chat chunks.

Every Coach Card should additionally have:

- One reviewed moment.
- One coach verdict.
- One evidenced or conservative evidence-backed positive behavior for `pass`.
- One primary next-game habit.
- One visible evidence drawer.
- One visible data receipt.
- A first-screen layout where the next-game cue is identifiable without opening a drawer, scanning a chart, or reading secondary sections.

The app should distinguish:

- Claims confirmed by compatible video evidence.
- Inferred mistakes from stats/timeline.
- Possible issues that need VOD confirmation.
- Claims that specifically need player-POV evidence.
- Fully passed reports from limited-data reports that are useful but incomplete.
- Replay-rendered world/spectator evidence, uploaded player-POV evidence, and fallback uploaded-video evidence.
- Video-supported reports from timeline-only reports that lack visual evidence.
- Claim-level support labels from finding-level report summaries.

The app should avoid:

- Generic advice.
- Overconfident claims from incomplete data.
- Any live-match coaching, report preview, chat answer, model call, or retrieval from active/unfinalized local capture sessions.
- Any report generation, chat retrieval, model context, share-link access, or memory promotion from deleted, disabled, quarantined, failed, or manually unverified sources.
- Visual coaching claims when `.rofl` rendering failed and no fallback video exists.
- Exact game-time claims when only low-alignment or unaligned clip time exists.
- Consuming credits or provisional review units before a usable review is published or explicitly accepted.
- Judging every death as bad.
- Ignoring good plays.
- Producing huge reports without priority.
- Making the first experience feel like a generic match report instead of a reviewed moment.
- Letting visible paywalls or upgrade previews become the first memorable product outcome.
- Letting manual Riot ID preview unlock durable ownership-dependent features.
- Exposing private VODs, local logs, chat, evidence drawers, or mistake memory without user scope and deletion/export controls.
- Letting reports, mistake memory, or chat chunks become uncited truth stores that can outlive or outrank their source evidence.

Dangerous generic AI coach failure modes:

- Unsupported certainty: the report claims intent, wave state, camera awareness, enemy pathing, or comms without evidence. Prevention: require known/inferred/unknown fields and downgrade unsupported claims.
- Replay-to-POV drift: replay-rendered VOD is treated as if it shows the player's original camera, attention, or cursor. Prevention: evidence scope and camera-perspective compatibility gates.
- Render-failure hallucination: report prose implies visual review happened after `unsupported_patch`, `replay_api_unavailable`, `alignment_low`, or another render failure. Prevention: render/VOD status gates, `vod_confirmed` label requirements, and timeline-only fallback copy.
- Alignment overclaim: a clip-time observation is attached to an exact game timestamp when alignment is low or unknown. Prevention: `alignment_status`, `time_citation_mode`, and report copy rules that cite clip time separately from Riot timeline facts.
- Credit trust failure: a technical render, upload, analysis, or quality-gate failure consumes a paid credit. Prevention: hold/release/consume states, partial acceptance, and worker/API separation where render workers never decide billing.
- Omniscient replay blame: hidden enemy positions visible in post-game replay are used to criticize decisions. Prevention: visibility-to-player labels and hidden-information gates.
- Claim-label leakage: a finding with one VOD-supported claim causes all prose to appear `vod_confirmed`. Prevention: claim-level support labels and compatibility validators.
- Stat-card masquerading as coaching: the report lists metrics without explaining why they mattered or what to practice. Prevention: every major finding needs why-it-mattered, better play, and a measurable habit.
- Advice flattening across skill bands: a Silver ADC and Master jungler receive the same coaching shape. Prevention: quality gates check rank band, role, champion, tier, and analysis level.
- Pattern overpromotion: unrelated deaths across roles become one fake recurring mistake. Prevention: weighted promotion scoring, role/champion matching, evidence thresholds, and decay.
- Hollow positivity: the report praises the player without showing the valuable behavior. Prevention: positive findings need evidence, context, and a repeatable cue.
- Finding overload: a paid report buries the one useful habit under too many notes. Prevention: report caps are maximums, and every report must name a primary focus before secondary detail.
- Hidden cue failure: the user cannot identify the one next-game cue without opening drawers or reading charts. Prevention: Coach Card UX quality gates require the cue above optional detail.
- Generic chat answer: Ask-the-Coach answers with League theory instead of the reviewed game. Prevention: retrieve match-specific evidence first and cite it before adding `knowledge_based` framing.
- Uncited chat claim: Ask-the-Coach says "your second death was avoidable" without a citation. Prevention: citation verifier blocks storage/publication of uncited match-specific claims.
- Confidence inflation: timeline or stat inference receives a strong confidence label. Prevention: calibration validator caps confidence by support label and claim class.
- Better-play impossibility: the report recommends "crash wave then reset" when wave state is unknown. Prevention: better-play validator requires compatible evidence or a conservative alternative.
- Role mismatch: an ADC receives jungle pathing correction as the primary habit. Prevention: role/rank validator checks target participant context before publication.
- Privacy drift: evidence, VOD clips, logs, chat, or mistake-memory occurrences outlive their source data. Prevention: source-deletion propagation, retrieval disabling, export/delete controls, and private-by-default evidence objects.
- Live-boundary drift: optional native capture status grows into live stats, alerts, or soft tactical prompts. Prevention: `CAPTURING_IN_GAME` quarantine, forbidden live UX list, active-match lockout, and server-side rejection of analysis/chat/model calls.
- Manual-preview ownership leak: a typed Riot ID lookup creates saved ownership, paid account history, private account-history chat, VOD ownership, or shareable profiles. Prevention: `manual_lookup_sessions`, unverified `user_match_subjects`, and ownership-gated feature flags that can change only after approved verification.
- Deleted-source drift: old report JSON, chunks, embeddings, generated clips, share links, memory occurrences, or model artifacts remain usable after source deletion. Prevention: synchronous retrieval/share/model-context disablement plus auditable asynchronous cleanup jobs.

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
- Require positive behaviors to be evidenced or plainly marked unavailable in limited-data reports.
- Remember recurring patterns.
- Turn repeated patterns into practice habits.
- Let users ask follow-up questions about reviewed games.
- Use compatible VOD/player-POV review to validate what stats cannot prove, without treating replay-world footage as player POV.
- Be honest about uncertainty.
- Ground chat in scoped reviewed evidence before memory or generic knowledge.
- Feel closer to a coach's notebook than an analytics dashboard.
- Make paid tiers feel like better evidence, continuity, and controlled follow-up, not like withheld basic coaching.
- Keep the first habit visible enough that the user can carry it into the next queue without studying a report.
- Make every early component earn its place by supporting reviewed moments, claim-level evidence, VOD proof, habit memory, privacy/deletion, account ownership, scoped billing, or controlled follow-up.
- Treat Current Habit as the post-review home until the next-three-games loop is proven.
- Keep dashboard-like progress, broad reports, full-game VOD, and standalone chat secondary until the reviewed-moment habit loop is proven.

### 20.3 Do Not Build Traps

Avoid these traps:

- Building a generic stats dashboard as the core product.
- Competing mainly on rune/build import.
- Leading with a live overlay.
- Producing long reports users will not act on.
- Making unsupported AI claims.
- Hiding uncertainty.
- Letting `limited_data` or weak `stat_inferred` findings promote durable active patterns by volume.
- Letting chat answer from generic League knowledge before cited reviewed-game evidence.
- Asking for payment before the user receives one useful habit.
- Treating VOD review as a small add-on instead of the premium differentiator.
- Delaying all VOD proof until after optional native capture or broad Core features.
- Expecting users to manually convert `.rofl` replays, record whole games, trim clips, or manage codecs before the product can coach visually.
- Treating chat as generic League Q&A instead of reviewed-game coaching.
- Selling "unlimited VOD" or vague premium access without clear review credits, failure handling, and partial-result policy.
- Making native/local-log benefits look available before their entry criteria are met.
- Adding services, tables, routes, or UI surfaces in Layers 0-5 that do not directly support the reviewed-moment, evidence, VOD proof, habit, privacy, ownership, or scoped-credit loop.

### 20.4 Success Criteria

The product is working if users say:

- "It found the mistake I keep making."
- "It found the exact moment that tilted the game."
- "It showed me the exact clip."
- "It explained why the play lost value."
- "It told me what to do next game."
- "It remembered that I fixed this habit."
- "It feels more specific, faster, and more useful than a stat tracker."

Operational wedge proof:

- The user reaches a published Coach Card from an eligible match.
- The user accepts or can restate the next-game cue.
- VOD confirmation materially improves trust compared with timeline-only cards.
- The user imports at least one later ranked game after committing the habit.
- The product classifies the habit attempt as succeeded, repeated, not observed, unclear, or needs VOD.
- Upgrade interest appears after users see a real habit and a concrete evidence or continuity gap, not before.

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

> Turn this `PLAN.md` into a concrete technical spec for the Reviewed Moment + Habit Beta path, explicitly split into sequential slices: Layers 0-2 for the web/Riot/timeline Coach Card prototype and immediate habit commitment, Layer 2.5a for internal entitlement and Current Habit scaffolding without visible paywall emphasis, Layer 3A for the selected-window VOD contract and fallback video pipeline, Layer 3B for the narrow current-patch `.rofl` replay-render canary, Layer 3.5 for missing-evidence upgrade copy backed by real VOD states, Layer 4 for first external beta habit-attempt persistence, and Layer 5 for monetized paid credits. Apply the Layer 0-5 coherence gate before introducing any service, table, route, or UI surface, and preserve the source-of-truth chain from raw inputs through evidence, claims/findings, reports, memory, and chat chunks.

Suggested first build target:

> A web app that starts with "Review a Game", imports a ranked ADC match by Riot ID, selects one high-impact review window, generates one evidence-backed Coach Card from match/timeline data, and routes the user immediately into Current Habit with a committed next-three-games cue. Then layer in the selected-window VOD contract, `.rofl` replay rendering through portable server-side render workers for optional VOD confirmation, fallback video upload for the same selected-window scope, thin habit-attempt persistence on the Current Habit page, and paid-depth gates through clear entitlements, review-unit holds, partial-result acceptance, and review credits only after VOD proof is trustworthy.
