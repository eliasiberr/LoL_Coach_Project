# AI League of Legends Coach - Product Plan

> Created: 2026-05-02
> Skill used: idea-to-research
> Project folder: `/Users/elias/Desktop/LoL_Coach_Project`
> Current state: implemented web-first monorepo with Next.js web, shared TypeScript packages, FastAPI API modules, Python workers, replay-renderer orchestration, migrations, tests, Beads, and AgentMail history.
> Pipemaxxer pass: 2026-05-03 — added FR IDs and Appendix A coverage index for 3-SOT pipeline.
> Pipemaxxer sub-optimization pass: 2026-05-03 — added row-level IDs for migration and validator tables, state-machine transition anchors, and cross-cutting coverage references.
> Pipemaxxer sub-optimization verification pass: 2026-05-03 — re-verified launch gates, migration rows, validator rows, state anchors, Layer 3B canary constraints, and repeated cross-cutting constraints.
> Fresh-eyes scaffolding audit: 2026-05-03 — tightened Appendix A dependency edges, migration-boundary coverage, ADR reflection anchors, and FR-CC local anchor mapping for TDD/strategy/beads.

---

## 1. Product North Star

Build a web-first AI League of Legends coaching product whose first shippable loop is a reviewed-game coaching moment, not a generic stats dashboard.

The product should help a player import one ranked game, review one high-impact moment with evidence, turn that moment into one next-game habit, and remember whether that habit improves across later matches.

Initial wedge:

> A web-first Reviewed Moment Coach for ranked players in all five roles: import one painful ranked match, identify one decisive moment, render the user's downloaded `.rofl` replay into reviewable video when visual evidence is needed, receive one timestamped Coach Card, commit to one next-three-games habit, and see whether that habit repeated, improved, or could not be judged.

Depth decision:

> The MVP coaching ambition is not "ADC plus shallow role labels." The product must grow into an in-depth VOD-review-style game analysis system for top, jungle, mid, ADC, and support across every ranked skill band. Higher ranks require sharper, more specific analysis; lower ranks require clearer prioritization and less cognitive overload. Every role/rank expansion must preserve the evidence spine, post-game-only boundary, and one-habit reviewed-moment wedge.

The web app is the primary product surface. The first beta should be specified as sequential slices: onboarding, verified Riot account linking when available or manual Riot ID lookup preview during prototype, ranked match import, selected review-window detection, focused Coach Cards, entitlement/review-unit scaffolding, `.rofl` replay upload or selection with in-house replay rendering for one reviewed moment, optional fallback video upload for the same selected-window scope, and then persistent mistake memory with habit attempts.

Paid subscription packaging, broader dashboards, exports, standalone coach chat, live auto-capture, and local-log enrichment are later expansions. Replay rendering is not a later expansion: it is part of the premium evidence path because users cannot be expected to perform manual file conversion.

The first product must be fully serviceable as a web app. Users should download a `.rofl` replay from the Riot client, upload it through the web app, and let our backend replay-rendering service produce reviewable WebM/MP4 segments without any desktop install, manual recording, or file conversion. Optional native/local capture capabilities are later expansions only after the web product proves repeated VOD-backed review value.

The product should not be a generic stat tracker. It should behave like a serious coach:

- **[FR-§1.0-001]** Identify the highest-impact mistake or coaching moment in the reviewed match.
- **[FR-§1.0-002]** Explain why that moment mattered.
- **[FR-§1.0-003]** Show the better alternative.
- **[FR-§1.0-004]** Highlight one good decision or repeatable strength.
- **[FR-§1.0-005]** Turn the review into one next-game habit.
- **[FR-§1.0-006]** Track whether that habit improves across later matches.
- **[FR-§1.0-007]** Offer richer analysis only after the reviewed-moment habit loop is working.
- **[FR-§1.0-043]** Support top, jungle, mid, ADC, and support as first-class coaching roles, not as cosmetic filters over ADC heuristics.
- **[FR-§1.0-044]** Calibrate coaching depth, terminology, and actionability by rank band so Iron/Bronze/Silver, Gold/Platinum/Emerald, Diamond/Master, and Grandmaster/Challenger players do not receive flattened advice.
- **[FR-§1.0-045]** Use the maximum available game-understanding depth only when the evidence can support it; otherwise downgrade, qualify, or ask for VOD/player-POV evidence instead of hallucinating precision.

The most important product principles are:

> The app coaches after the game. It does not dictate live decisions during the game.

> The first user experience must show one reviewed moment and one next-game habit before it shows a broad analytics dashboard.

First-session product test:

> The user can close the app, queue again, and say exactly what cue they are practicing next game.

If the user instead remembers a CS chart, a match list, a locked report section, or an upload workflow more clearly than the next-game cue, the wedge failed.

That boundary is both a product-quality choice and a Riot compliance choice. It must be enforced in product copy, web UI, backend state, chat retrieval, report generation, upload timing, and report quality gates.

Definition of post-game:

- **[FR-§1.0-008]** A match-specific coaching output is post-game only if the match has ended, any replay/VOD source is finalized, and the backend has marked the source as eligible for post-game analysis.
- **[FR-§1.0-009]** During an active match, the product may show capture/logging status only. It must not show game-session-specific stats, recommendations, warnings, matchup prompts, objective calls, enemy tracking, report previews, or chat answers about the active match.
- **[FR-§1.0-010]** Historical coaching content must not be pushed as an alert during a live match.

### 1.0 Platform Strategy

Default platform strategy:

> Web app first. Server-side replay rendering as soon as VOD evidence is needed. Optional native capture companion later.

Why web first:

- **[FR-§1.0-011]** Faster MVP and iteration.
- **[FR-§1.0-012]** Lower user friction because there is no install requirement.
- **[FR-§1.0-013]** Easier billing, onboarding, account management, dashboards, reports, chat, and VOD upload.
- **[FR-§1.0-014]** Easier sharing/exporting of reports.
- **[FR-§1.0-015]** Better fit for the core product thesis: post-game review, evidence, mistake memory, and follow-up questions.

What the web app can support:

- **[FR-§1.0-016]** Verified Riot account linking, or clearly labeled manual Riot ID lookup preview during prototype.
- **[FR-§1.0-017]** Match history import.
- **[FR-§1.0-018]** Candidate review-window selection from match and timeline data.
- **[FR-§1.0-019]** Evidence-backed post-game Coach Cards and reports.
- **[FR-§1.0-020]** CS/min, build, rune, matchup, win-condition, and role analysis.
- **[FR-§1.0-021]** Mistake memory.
- **[FR-§1.0-022]** Habit attempts across later matches.
- **[FR-§1.0-023]** Scoped follow-up over reviewed moments and reviewed games.
- **[FR-§1.0-024]** Fallback video upload.
- **[FR-§1.0-025]** `.rofl` replay upload/selection as the user-facing replay input.
- **[FR-§1.0-026]** Timestamped VOD-sourced findings after backend processing.
- **[FR-§1.0-027]** Current Habit and, later, progress views.
- **[FR-§1.0-028]** Subscriptions and billing after the monetized beta begins.

What the browser should not do directly:

- **[FR-§1.0-029]** Launch League locally.
- **[FR-§1.0-030]** Call local `127.0.0.1` League endpoints.
- **[FR-§1.0-031]** Manage replay codecs, capture settings, or local output paths.
- **[FR-§1.0-032]** Ask users to manually convert or record `.rofl` files.

What the backend/cloud replay renderer must support:

- **[FR-§1.0-033]** Rendering uploaded `.rofl` files into watchable video by running compatible League client environments in controlled worker infrastructure.
- **[FR-§1.0-034]** Controlling replay playback and recording selected WebM/MP4 windows through the replay-capable game client environment.
- **[FR-§1.0-035]** Managing patch/client compatibility, render retries, output encoding, object-storage upload, and failure states.
- **[FR-§1.0-036]** Keeping the web user experience simple: upload replay, wait for processing, view clip-linked coaching.

Decision:

- **[FR-§1.0-037]** The MVP must be web-first.
- **[FR-§1.0-038]** A backend replay-rendering service starts as a Layer 3 private render canary because `.rofl` replay rendering is essential to the premium coaching promise, but broad replay-render availability is not assumed until render success, patch rollover, policy, cost, and failure-handling gates pass.
- **[FR-§1.0-039]** The public contract must be stable before render hosting is fully proven: users upload `.rofl`, the backend creates replay/render/VOD jobs, private object storage owns artifacts, and technical failures restore review units instead of becoming user homework.
- **[FR-§1.0-040]** The first render canary is current-patch, selected-window, one-region or one-environment, low-concurrency, and non-SLA. Broader patch coverage, multi-window bundles, full-game rendering, and paid availability wait until the canary proves reliability.
- **[FR-§1.0-041]** Optional native/local capture work starts only after the web app proves the evidence-backed coaching loop, replay-rendered VOD demand, and repeat review behavior have value.
- **[FR-§1.0-042]** Reports, chat, billing, replay upload, render progress, and coaching remain web-owned.

### 1.1 Competitive Positioning

The market already has strong companion apps for builds, runes, scouting, overlays, profiles, and post-game stat cards. This product should not try to win by being "another Blitz", "another Mobalytics", or "another Porofessor".

The product should win by being:

> An evidence-grounded AI VOD and post-game coach for League players. It reviews your games, finds your recurring mistakes, teaches the why, and lets you ask follow-up questions about every reviewed moment.

Short positioning:

> Not more stats. A coach that reviewed your game.

MVP positioning:

> Find the one moment from your last ranked game that is worth fixing next.

This means the primary product value is not the presence of a CS/min chart or build recommendation. Those are table stakes. The differentiated value is the coaching layer that explains:

- **[FR-§1.1-001]** What happened.
- **[FR-§1.1-002]** Why it mattered.
- **[FR-§1.1-003]** What the player should have done instead.
- **[FR-§1.1-004]** What evidence supports that conclusion.
- **[FR-§1.1-005]** What the player did well.
- **[FR-§1.1-006]** What one habit to practice next.
- **[FR-§1.1-007]** Whether this is a recurring pattern across games.

Architectural implication:

- **[FR-§1.1-008]** Generic companion-app features should be implemented only when they help choose, explain, verify, or remember reviewed moments. Match lists, CS charts, build/rune notes, timelines, dashboards, and chat are supporting evidence surfaces, not independent product centers.

### 1.2 Strategic Differentiators

The product must be meaningfully better than the current marketplace in eight ways:

1. **[FR-§1.2-001]** Reviewed moment first.
   - **[FR-§1.2-002]** The first shippable product should produce one specific coaching moment, not a broad report.
   - **[FR-§1.2-003]** A meaningful coaching moment includes evidence, why it mattered, a better play, one positive behavior, and one next-game habit.
   - **[FR-§1.2-004]** If video is missing, the product should say exactly what it can and cannot know.

2. **[FR-§1.2-005]** Evidence-grounded feedback.
   - **[FR-§1.2-006]** Every meaningful coaching claim should cite match timeline events, VOD timestamps, local logs, report findings, or known champion/matchup knowledge.
   - **[FR-§1.2-007]** The product should label claims with canonical support labels: `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, or `limited_data`.

3. **[FR-§1.2-008]** Post-game-first trust.
   - **[FR-§1.2-009]** Many AI competitors lean into live advice. This product should own serious post-game review.
   - **[FR-§1.2-010]** The player plays the game, then the coach reviews it.

4. **[FR-§1.2-011]** VOD-first premium value.
   - **[FR-§1.2-012]** Stat analysis is the baseline. VOD review is the emotional core and premium differentiator.
   - **[FR-§1.2-013]** The highest-value user moment should be: "This coach actually saw my game."
   - **[FR-§1.2-014]** The MVP should support selected-moment replay rendering from `.rofl` before broad full-game VOD. Fallback video upload is optional for the same selected-window scope, not the core consumer workflow.

5. **[FR-§1.2-015]** Mistake memory.
   - **[FR-§1.2-016]** The app should remember repeated patterns across games and surface them as improvement themes.
   - **[FR-§1.2-017]** Example: "This is your fourth death within 60 seconds before dragon in the last nine ranked games."

6. **[FR-§1.2-018]** One-habit practice loop.
   - **[FR-§1.2-019]** Every Coach Card and report should reduce complexity into one primary next-game habit and one positive behavior to keep repeating.
   - **[FR-§1.2-020]** A secondary habit may appear in deeper paid reviews, but it must not compete with the primary habit.

7. **[FR-§1.2-021]** Reviewed-game chat.
   - **[FR-§1.2-022]** The chatbot should not be a generic League chatbot. It should answer questions about games the system reviewed, with citations.

8. **[FR-§1.2-023]** Coaching quality gates.
   - **[FR-§1.2-024]** Reports should fail internal validation if they are generic, unsupported, not role-specific, or missing actionable next steps.

### 1.3 UX North Star: Coach Notebook, Not Dashboard

The app should feel like a coach's notebook, not a cluttered analytics dashboard.

Every primary coaching surface should answer four questions in order:

1. **[FR-§1.3-001]** What should I work on next?
2. **[FR-§1.3-002]** Why does it matter?
3. **[FR-§1.3-003]** What evidence supports it?
4. **[FR-§1.3-004]** What should I repeat next game?

Default hierarchy:

- **[FR-§1.3-005]** Coach verdict.
- **[FR-§1.3-006]** One primary next-game habit.
- **[FR-§1.3-007]** Evidence-backed high-impact moments.
- **[FR-§1.3-008]** Positive reinforcement.
- **[FR-§1.3-009]** Detailed metrics and timelines as supporting shelves.
- **[FR-§1.3-010]** Scoped follow-up questions.

Charts, category breakdowns, filters, and timelines are supporting evidence. They should not become the main reading path unless they directly explain the verdict.

Stress test:

> A tilted player opens a report after a loss and has 90 seconds of patience. They should understand the verdict, one key mistake, one positive behavior, and one next-game habit without scanning a dashboard.

Internal naming guidance:

- **[FR-§1.3-011]** "Report" is acceptable for technical objects and navigation.
- **[FR-§1.3-012]** "Coach Notebook", "Match Notebook", "Reviewed Match", "Film Review", and "Habit Ledger" are useful product-language candidates where they make the experience feel coached rather than analytical.
- **[FR-§1.3-013]** The post-review home is Current Habit, not a generic dashboard or report archive.
- **[FR-§1.3-014]** Above-the-fold product language should emphasize verdict, cue, reviewed moment, evidence, and limits before metrics, shelves, filters, or upgrade copy.

### 1.4 Competitive Response Map

Against companion apps such as Blitz, Mobalytics, Porofessor, U.GG, OP.GG, and Facecheck:

- **[FR-§1.4-001]** They are excellent at convenience, stats, builds, runes, overlays, and scouting.
- **[FR-§1.4-002]** We should beat them on post-game interpretation, evidence, VOD review, recurring mistake memory, and follow-up coaching.

Against real-time AI coaches such as RiftCoach, Sensii, Baron Buff, LoL Sensei, and DraftForge:

- **[FR-§1.4-003]** They are more focused on live/pre-game guidance.
- **[FR-§1.4-004]** We should beat them on trust, post-game depth, VOD evidence, long-term habit formation, and compliance-safe positioning.

Against AI VOD/post-game products such as Galpha and DuelGenius:

- **[FR-§1.4-005]** They validate the category.
- **[FR-§1.4-006]** We should beat them by combining VOD review, server-rendered replay evidence, Riot timeline analysis, reviewed-game chat, mistake memory, and a polished coaching product.

Against human coaching services and paid VOD review marketplaces:

- **[FR-§1.4-007]** They are the quality benchmark.
- **[FR-§1.4-008]** We should beat them on speed, cost, availability, searchable memory, and repeatability.
- **[FR-§1.4-009]** The product should remain AI-first; no human coaching package is planned for the build.

---

## 2. Core Product Sections

There are four major product pillars built around one atomic coaching unit: the reviewed moment.

### 2.0 Core Coaching Primitive: Reviewed Moment / Coach Card

The atomic product unit is a reviewed moment, not a full report.

A reviewed moment is a selected match window that produces a Coach Card with:

- **[FR-§2.0-001]** Coach verdict.
- **[FR-§2.0-002]** Timestamp or review window.
- **[FR-§2.0-003]** What happened.
- **[FR-§2.0-004]** Why it mattered.
- **[FR-§2.0-005]** Better play.
- **[FR-§2.0-006]** One positive behavior to repeat.
- **[FR-§2.0-007]** One next-game habit.
- **[FR-§2.0-008]** Evidence references.
- **[FR-§2.0-009]** Support label and confidence.
- **[FR-§2.0-010]** Known-vs-inferred limits.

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

- **[FR-§2.0-011]** A Coach Card is not publishable unless it has exactly one reviewed moment, one verdict, one primary improvement, one evidenced or conservatively evidenced positive behavior, one next-game habit, evidence refs, support labels, and known/inferred/unknown limits.
- **[FR-§2.0-012]** Support labels and evidence compatibility must exist at the claim level, not only at the finding or report level.
- **[FR-§2.0-013]** A finding may contain multiple claims with different evidence requirements.
- **[FR-§2.0-014]** Timeline-only Coach Cards must not claim wave state, spacing, target selection, mechanics, cooldown trading, camera/map awareness, intent, comms, or hidden enemy information.
- **[FR-§2.0-015]** Replay-rendered VOD can confirm world state and visible gameplay actions, but it cannot by itself confirm the player's original camera awareness, cursor attention, comms, or intent. Camera-awareness and screen-attention claims require uploaded player-POV evidence or a future source that actually captures camera state.

Full reports, VOD reviews, progress pages, and coach chat should all compose around reviewed moments and coaching findings.

The first target segment is:

> Ranked players in top, jungle, mid, ADC, or support who want serious post-game improvement, from low-rank fundamentals through high-rank optimization. Early QA should emphasize Gold through Emerald because it is the broadest coaching wedge, but the product contract must not reject a ranked player solely because their rank is lower or higher.

First external beta exclusions:

- **[FR-§2.0-016]** ARAM, normals, Clash, and full-game VOD review as primary supported experiences.
- **[FR-§2.0-017]** Rank-flattened coaching that gives the same advice shape to low-rank, mid-rank, Diamond/Master, and GM/Challenger players.
- **[FR-§2.0-018]** Users primarily seeking builds, runes, scouting, overlays, or live help.
- **[FR-§2.0-019]** Users who want full-game VOD review as the first experience.
- **[FR-§2.0-020]** Users whose main comparison point is a general League chatbot.

The first reviewed-moment taxonomy should stay narrow:

- **[FR-§2.0-021]** Death before objective.
- **[FR-§2.0-022]** Unsafe damage window or front-line positioning.
- **[FR-§2.0-023]** Farm drop after lane phase.
- **[FR-§2.0-024]** Bad reset or unspent gold before a fight.
- **[FR-§2.0-025]** Positive disciplined fight entry.

The product should support top, jungle, mid, ADC, and support in the first ranked reviewed-moment loop. Role-specific heuristics and examples may start with selected-window Coach Cards, but eligibility, habit contracts, QA gates, and VOD analysis must not reject a ranked role solely because it is not ADC.

Role/rank coaching contract:

- **[FR-§2.0-026]** Every reviewed moment must carry normalized role and rank-band context into candidate selection, model context, quality gates, report rendering, habit assignment, memory matching, and follow-up retrieval.
- **[FR-§2.0-027]** Top coaching must understand lane-state and matchup fundamentals, wave control, reset timing, side-lane pressure, Teleport/objective timing, flank/frontline choice, and when VOD is required for wave, spacing, or fight-entry claims.
- **[FR-§2.0-028]** Jungle coaching must understand pathing, camp sequencing, tempo, lane states, gank windows, counter-gank/cover logic, invade conditions, objective setup, tracking limits, and when hidden-information or VOD limits require qualification.
- **[FR-§2.0-029]** Mid coaching must understand prio, wave crash/roam timing, skirmish setup, recall tempo, matchup windows, vision around river/objectives, side-lane transition, and VOD-required spacing/cooldown/trade claims.
- **[FR-§2.0-030]** ADC coaching must understand farm retention, reset/item-spike timing, lane trading, damage-window selection, spacing, target access, teamfight threat mapping, and when replay-world VOD is insufficient for player-POV awareness.
- **[FR-§2.0-031]** Support coaching must understand lane pressure, roam timing, vision setup/denial, engage/disengage discipline, peel/enchanter spacing, objective setup, recall sync, and VOD-required positioning or target-selection claims.
- **[FR-§2.0-032]** Rank-band calibration must change the coaching target: low ranks emphasize one concrete fundamental; mid ranks emphasize repeatable timing and map-state habits; high ranks emphasize small tempo, matchup, information, and execution edges with tighter evidence requirements.
- **[FR-§2.0-033]** Role/rank quality gates must block publication when advice uses the wrong role model, overfits high-rank complexity onto low-rank users, under-explains high-rank mistakes, or makes VOD-only claims from timeline-only evidence.

### 2.1 VOD Review System

This is the premium, high-fidelity coaching product. The MVP version should be replay-rendered reviewed-moment VOD, not manually recorded full-game VOD.

The long-term VOD system analyzes replay-rendered, uploaded, or locally recorded game footage and can produce a detailed review with:

- **[FR-§2.1-001]** Major mistakes, not every tiny input error.
- **[FR-§2.1-002]** Timestamped feedback.
- **[FR-§2.1-003]** Wave management review.
- **[FR-§2.1-004]** Spacing and trading review.
- **[FR-§2.1-005]** Cooldown and summoner spell usage.
- **[FR-§2.1-006]** Jungle tracking and map awareness.
- **[FR-§2.1-007]** Roam and reset timing.
- **[FR-§2.1-008]** Objective setup.
- **[FR-§2.1-009]** Teamfight positioning and target selection.
- **[FR-§2.1-010]** Positive feedback for good play.
- **[FR-§2.1-011]** Improvement priorities.
- **[FR-§2.1-012]** Exportable coaching report.
- **[FR-§2.1-017]** Role-specific VOD observation maps for top, jungle, mid, ADC, and support.
- **[FR-§2.1-018]** Rank-calibrated VOD analysis depth: the same visual event may produce different explanations, standards, and next habits depending on the player's rank band.
- **[FR-§2.1-019]** Evidence-compatible micro review: spacing, wave state, cooldown trading, target selection, fight entry, camera/screen attention, and mechanical execution require the correct visual source before becoming major claims.
- **[FR-§2.1-020]** High-rank reviews must be allowed to be more intricate when evidence supports it, including small tempo losses, matchup-specific windows, objective setup sequencing, and decision trees.
- **[FR-§2.1-021]** Low-rank reviews must not bury the user in advanced theory; they should choose the highest-leverage fundamental habit while still preserving accurate game understanding behind the scenes.

Layer 3 must not attempt full-game notebooks. The Layer 3 proof is one selected review window, one replay-rendered or fallback-uploaded clip, one visually supported or honestly limited Coach Card, and one next-game habit. Within that selected window, role/rank depth is in scope when supported by evidence; breadth across the whole game waits for full-game review.

VOD evidence must be precise about source modality. Replay-rendered `.rofl` footage is usually world/spectator evidence: it can support visible wave state, positioning, spacing, and fight execution when the render shows them. It is not the same as player POV and must not be used to claim what the player saw, where their camera was, what their cursor did, what they intended, or what they heard in comms. Uploaded player-POV video can support camera/screen/cursor claims only when those details are actually visible.

The VOD review system should be built to support four modes:

- **[FR-§2.1-013]** Replay-rendered reviewed moment: the user provides a `.rofl` replay through the web app and backend render workers turn the selected window into reviewable video.
- **[FR-§2.1-014]** Reviewed-moment review: one user-selected or system-selected clip/window tied to a specific Coach Card.
- **[FR-§2.1-015]** Selected-moment review: deaths, objective fights, brief trade/reset windows tied to one Coach Card, and major throws.
- **[FR-§2.1-016]** Full-game review: a complete timeline of the match with categorized coaching notes.

Ship the selected-window VOD contract first, then attach replay rendering as the preferred input path where the current-patch render canary is available. Fallback video upload remains optional for users whose replay cannot be rendered because of patch, client, OS, permission, capacity, or policy constraints; it is not the normal consumer workflow. Ship full-game review only after the selected-moment pipeline is trusted, cost-controlled, and has survived patch rollover.

### 2.2 Match History and Stat Analysis System

This is the scalable daily-use product, but it should not be the emotional wedge. In the MVP, match history exists mainly to select review windows, support evidence, and update habits.

It uses Riot match data, timeline data, champion metadata, and user history to generate automatic post-game reports.

For the first wedge, focus on ranked games across all five roles and only analyze the signals required for high-confidence Coach Cards:

- **[FR-§2.2-001]** Deaths before objective setup.
- **[FR-§2.2-002]** Unspent gold before key fights.
- **[FR-§2.2-003]** CS/min and farm retention by phase.
- **[FR-§2.2-004]** Fight/death timing around major swings.
- **[FR-§2.2-005]** Basic role/champion context.
- **[FR-§2.2-006]** Positive repeatable behaviors.

Later, it should analyze:

- **[FR-§2.2-007]** CS per minute and CS drop-off windows.
- **[FR-§2.2-008]** Gold and XP trends.
- **[FR-§2.2-009]** Death timing and death quality.
- **[FR-§2.2-010]** Recall and item-spike timing.
- **[FR-§2.2-011]** Vision contribution and ward timing.
- **[FR-§2.2-012]** Objective participation and setup.
- **[FR-§2.2-013]** Laning outcomes.
- **[FR-§2.2-014]** Side-lane assignments where inferable.
- **[FR-§2.2-015]** Champion-specific benchmarks.
- **[FR-§2.2-016]** Role-specific patterns.
- **[FR-§2.2-017]** Long-term mistake trends.

This layer should work without requiring a video upload every match.

### 2.3 Mistake Memory and Practice System

This is the product's coaching loop, not a dashboard add-on. It should ship with the first reviewed-moment MVP in narrow form.

Most tools analyze one game and then effectively forget it. This product should build a memory of the player's recurring patterns and use that memory to shape coaching.

Initial ADC MVP patterns:

- **[FR-§2.3-001]** Death before objective.
- **[FR-§2.3-002]** Unsafe damage window or front-line positioning.
- **[FR-§2.3-003]** Farm drop after lane phase.
- **[FR-§2.3-004]** Bad reset or unspent gold before fight.
- **[FR-§2.3-005]** Positive disciplined fight entry.

Later, track recurring patterns such as:

- **[FR-§2.3-006]** Deaths before objectives.
- **[FR-§2.3-007]** Late recalls before dragon, grubs, herald, or baron.
- **[FR-§2.3-008]** CS/min drop-off after lane phase.
- **[FR-§2.3-009]** Repeated suboptimal item purchases.
- **[FR-§2.3-010]** Rune choices that do not match matchup or role.
- **[FR-§2.3-011]** Jungler pathing away from the actual win condition.
- **[FR-§2.3-012]** Laner roams on bad wave states.
- **[FR-§2.3-013]** ADC teamfight positioning too far forward.
- **[FR-§2.3-014]** Support roams without wave crash or recall sync.
- **[FR-§2.3-015]** Poor side-lane assignments.
- **[FR-§2.3-016]** Bad face-checking habits.
- **[FR-§2.3-017]** Good repeated habits worth reinforcing.

The product should convert recurring patterns into improvement themes:

- **[FR-§2.3-018]** Current focus habit.
- **[FR-§2.3-019]** Secondary habit where the review is deep enough to support it.
- **[FR-§2.3-020]** Positive behavior to repeat.
- **[FR-§2.3-021]** Evidence from recent games.
- **[FR-§2.3-022]** Progress over time.
- **[FR-§2.3-023]** Attempt status across the next three ranked games.

For the first external beta, "memory" can be intentionally thin:

- **[FR-§2.3-024]** One active habit.
- **[FR-§2.3-025]** One committed cue.
- **[FR-§2.3-026]** Three attempt slots tied to later ranked games.
- **[FR-§2.3-027]** Evidence-safe statuses: `not_observed`, `succeeded`, `repeated`, `unclear`, and `needs_vod`.
- **[FR-§2.3-028]** User feedback on findings: `useful`, `obvious`, `wrong`, `too_generic`, `needs_video`, and `not_actionable`.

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

- **[FR-§2.4-001]** "Why did we lose this game?"
- **[FR-§2.4-002]** "Was my second death avoidable?"
- **[FR-§2.4-003]** "Was my build wrong?"
- **[FR-§2.4-004]** "What was our win condition?"
- **[FR-§2.4-005]** "What should I have done before third dragon?"
- **[FR-§2.4-006]** "Compare this Jinx game to my last five Jinx games."
- **[FR-§2.4-007]** "What did I actually do well?"

The bot should answer with:

- **[FR-§2.4-008]** Direct answer.
- **[FR-§2.4-009]** Evidence citations.
- **[FR-§2.4-010]** Confidence.
- **[FR-§2.4-011]** What is known vs inferred.
- **[FR-§2.4-012]** A next-game practice habit when relevant.

---

## 3. Riot Compliance Guardrails

This section is foundational. Every design decision should be checked against it.

### 3.1 Approved Direction

Riot's League developer policy lists training tools that let players view their own match histories and aggregate stats as approved use cases for production keys.

This product should position itself as:

- **[FR-§3.1-001]** Self-improvement software.
- **[FR-§3.1-002]** Post-game training.
- **[FR-§3.1-003]** Match history analysis.
- **[FR-§3.1-004]** Optional VOD review.
- **[FR-§3.1-005]** Transformative coaching content.

This product is not an overlay product. Any future overlay or native UI is limited to capture status, must not include gameplay advice or contextual live stats, and needs separate compliance review before release.

### 3.2 Avoided Direction

The product must avoid:

- **[FR-§3.2-001]** Live tactical calls like "go dragon now", "ward here now", "fight now", "enemy jungler is here".
- **[FR-§3.2-002]** Game-session-specific information previously unknown to the player.
- **[FR-§3.2-003]** Apps that dictate player decisions.
- **[FR-§3.2-004]** Automated enemy ultimate cooldown tracking if not normally available through gameplay.
- **[FR-§3.2-005]** Any MMR/ELO replacement system.
- **[FR-§3.2-006]** Alternative ranking language such as "true MMR", "hidden ELO estimate", "real rank", "deserved rank", teammate rank score, or any proprietary ladder-equivalent rating.
- **[FR-§3.2-007]** Public custom-match history unless the player opts in as required.
- **[FR-§3.2-008]** Shipping API keys in frontend or native/local binaries.

### 3.3 Legal and Product Requirements

The app must include:

- **[FR-§3.3-001]** Riot legal boilerplate visibly in the product.
- **[FR-§3.3-002]** A free tier if monetized.
- **[FR-§3.3-003]** Developer Portal registration.
- **[FR-§3.3-004]** HTTPS for API usage.
- **[FR-§3.3-005]** Server-side Riot API key storage only.
- **[FR-§3.3-006]** User consent and privacy policy for account linking and stored match/VOD data.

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

- **[FR-§3.5-001]** Optional native capture may show only operational capture/logging status.
- **[FR-§3.5-002]** Optional native capture must not show tactical recommendations, live game stats, objective timers, enemy tracking, matchup advice, alerts, evidence drawers, report previews, or coach chat.
- **[FR-§3.5-003]** Backend must reject report generation, chat retrieval, coaching output, and match-specific model calls for active or unfinalized sessions.
- **[FR-§3.5-004]** Active or unfinalized session data must remain in a capture-only/quarantine state that is not retrievable by report, chat, evidence, or model-context services.
- **[FR-§3.5-005]** Local logs and recordings may be stored locally or queued, but analysis begins only after match finalization.
- **[FR-§3.5-006]** If League is detected as active through any future native capture, the web app and native app must suppress "Ask coach about current match" and similar entry points.
- **[FR-§3.5-007]** A kill switch should be available to disable native logging/capture globally if the live boundary fails in production.

Rules after match finalization:

- **[FR-§3.5-008]** The backend may process uploaded logs/VODs and generate reports.
- **[FR-§3.5-009]** The web app may show evidence-backed findings and chat entry points.
- **[FR-§3.5-010]** Every major claim must include a canonical claim support label, confidence, evidence references, and limits.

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

- **[FR-§3.6-001]** Riot legal boilerplate is visible in product surfaces and exports.
- **[FR-§3.6-002]** Current Riot Developer Portal, game policy, RSO, billing, and privacy requirements have been reviewed against the shipped feature set.
- **[FR-§3.6-003]** A real free tier exists if the product is monetized.
- **[FR-§3.6-004]** Riot API keys and other server secrets are server-side only and absent from web, native/local apps, local config, logs, crash reports, and bundles.
- **[FR-§3.6-005]** Account linking uses RSO or an approved ownership-verification model for production saved profiles.
- **[FR-§3.6-006]** Privacy policy, terms, billing disclosures, acceptable-use rules, data export, deletion, unlinking, and share-link revocation controls are live.
- **[FR-§3.6-007]** VOD upload, optional native/local logging, auto-record, auto-upload, chat storage, sharing, and optional model improvement each have explicit consent where applicable.
- **[FR-§3.6-008]** Data deletion propagation is implemented for reports, VODs, clips, local logs, chat, knowledge chunks, embeddings, share links, and mistake-memory occurrences.
- **[FR-§3.6-009]** Source lifecycle, source lineage, and synchronous retrieval-disablement are implemented before any feature can publish reports, chat chunks, share links, or memory from private source data.
- **[FR-§3.6-010]** Server-side replay rendering architecture, replay-control usage, client/version management, storage flow, and consent flow are accurately represented in Riot Developer Portal materials or reviewed through the appropriate Riot channel before public production launch.
- **[FR-§3.6-011]** Production launch scope is feature-relative: optional native/local capture, full-game VOD, full-history chat, sharing, exports beyond privacy-required data access, and full replay automation do not need production gates until their layers ship, but any shipped surface must satisfy its corresponding consent, retention, deletion, account-ownership, Riot, and billing controls before public use.

---

## 4. Data Sources

### 4.1 Riot Web APIs

Use Riot APIs for the automatic analysis baseline.

Primary data:

- **[FR-§4.1-001]** Riot account identity using Riot ID and PUUID.
- **[FR-§4.1-002]** Summoner profile by PUUID.
- **[FR-§4.1-003]** Match list by PUUID.
- **[FR-§4.1-004]** Match detail.
- **[FR-§4.1-005]** Match timeline.
- **[FR-§4.1-006]** Ranked data.
- **[FR-§4.1-007]** Champion proficiency and progression data where relevant.
- **[FR-§4.1-008]** Static champion/item/rune/summoner spell data through Data Dragon.

Important routing model:

- **[FR-§4.1-009]** Platform routing values such as `na1`, `euw1`, `kr`.
- **[FR-§4.1-010]** Regional routing values such as `americas`, `europe`, `asia`, `sea`.

Implementation note:

- **[FR-§4.1-011]** Store canonical player identity by PUUID, not by old summoner name.
- **[FR-§4.1-012]** Display Riot ID, meaning `gameName#tagLine`.

### 4.2 Riot Sign On

Long term, verified account linking should use RSO.

Early MVP can support manual Riot ID lookup preview for prototype analysis, but production account linking should use RSO once the product has a production key and approval.

Manual Riot ID must be treated as an unverified lookup preview, not production account linking.

Manual Riot ID prototype limits:

- **[FR-§4.2-001]** Label the flow "Manual Riot ID lookup preview" rather than "Connect Riot account".
- **[FR-§4.2-002]** Do not claim the user owns the account.
- **[FR-§4.2-003]** Do not create durable mistake memory, private coach chat, paid account history, VOD-to-account ownership, or shareable long-term profiles from manual lookup alone.
- **[FR-§4.2-004]** Apply strict rate limits and abuse monitoring.
- **[FR-§4.2-005]** Use short retention or non-persistent demo storage until ownership is verified.
- **[FR-§4.2-006]** Do not surface public custom-match history unless the relevant player has opted in under the required model.
- **[FR-§4.2-007]** Persist manual lookup as an expiring `manual_lookup_session` or a link with `verification_level=manual_preview`, `durable_features_allowed=false`, and short retention, not as a verified account ownership relationship.
- **[FR-§4.2-008]** Label the reviewed subject as "selected participant" rather than "you" unless account ownership is verified.

Production saved account features require RSO or another approved account-ownership verification flow:

- **[FR-§4.2-009]** Persistent Riot account profile.
- **[FR-§4.2-010]** Longitudinal mistake memory.
- **[FR-§4.2-011]** Progress view.
- **[FR-§4.2-012]** Coach chat over reviewed history.
- **[FR-§4.2-013]** VOD-to-match linking that represents the account as the user's account.
- **[FR-§4.2-014]** Account-linked paid tiers.
- **[FR-§4.2-015]** Exports that represent data as the user's own account history.

If a user enters someone else's Riot ID and uploads a `.rofl` or VOD, the upload may be reviewed only as a standalone user-uploaded artifact or expiring preview. It must not create account-owned memory, private reviewed-history chat, paid account-linked history, VOD-to-account ownership claims, shareable progress profiles, or exports that imply ownership unless the target PUUID matches a verified account link.

### 4.3 Live Client Data API

If optional native/local capture is added later, it can read local active-game data from:

```text
https://127.0.0.1:2999/liveclientdata/...
```

Use this to log richer data for post-game analysis:

- **[FR-§4.3-001]** Game clock.
- **[FR-§4.3-002]** Active player stats.
- **[FR-§4.3-003]** Items.
- **[FR-§4.3-004]** Abilities.
- **[FR-§4.3-005]** Scores.
- **[FR-§4.3-006]** Events exposed by the local endpoint.

Rules:

- **[FR-§4.3-007]** Do not show tactical advice during the game.
- **[FR-§4.3-008]** Do not overlay decision-making recommendations.
- **[FR-§4.3-009]** Store events locally or upload them only after match completion.
- **[FR-§4.3-010]** Do not show live contextual stats, objective timers, item comparisons, enemy tracking, performance labels, warnings, or matchup prompts during the game.
- **[FR-§4.3-011]** Do not invoke match-specific coaching or chat endpoints while a live session is active.
- **[FR-§4.3-012]** Live Client Data records are capture-only and quarantined while a match is active. They cannot be queried by report generation, chat retrieval, evidence drawers, model calls, notification systems, or user-facing analytics until a finalized post-game `source_session` exists.
- **[FR-§4.3-013]** Keep any live native UI limited to operational status: game detected, logging active, recording active, local storage, upload pending, privacy controls, and stop logging/recording.
- **[FR-§4.3-014]** Minimize local logs to fields needed for post-game review. Do not collect chat logs, keystrokes, mouse input, microphone audio, screenshots, unrelated files, or broad filesystem data unless separately and explicitly consented as VOD/capture.
- **[FR-§4.3-015]** Encrypt or otherwise protect local logs where practical and provide local delete controls.
- **[FR-§4.3-016]** Auto-record and auto-upload must be separate settings. Auto-upload may occur only after match completion and only after explicit opt-in.

### 4.4 Replay API

For VOD review automation, the product must integrate a server-side replay rendering protocol around compatible replay-control environments:

```text
https://127.0.0.1:2999/replay/...
```

Required uses:

- **[FR-§4.4-001]** Detect replay playback state.
- **[FR-§4.4-002]** Seek to important timestamps.
- **[FR-§4.4-003]** Adjust camera/render settings.
- **[FR-§4.4-004]** Start and poll replay recording where supported.
- **[FR-§4.4-005]** Write replay-rendered WebM/MP4 outputs to a known local review folder.
- **[FR-§4.4-006]** Upload rendered outputs to private object storage only after explicit user consent or configured post-game replay-render consent.

Operational caveat:

- **[FR-§4.4-007]** The Replay API is a local game-client API exposed by a running replay-capable client. It is not a cloud decoder for `.rofl` files.
- **[FR-§4.4-008]** Render workers must verify that replay control is enabled, reachable, schema-compatible, and able to record to a local path before accepting a job lease.
- **[FR-§4.4-009]** Replay API schema/version, recording codec behavior, camera targeting, patch compatibility, and client launch behavior are per-environment capabilities, not global assumptions.
- **[FR-§4.4-010]** Any use of League Client/Game Client APIs, client automation, service accounts, cloud/VM environments, or commercial replay rendering must be reviewed against current Riot Developer Portal policies, Riot terms, and counsel-approved guidance before production.

Important caveat:

- **[FR-§4.4-011]** League `.rofl` replay files are not normal videos. The AI review pipeline should treat replay files as a source that must be played and captured into video segments.
- **[FR-§4.4-012]** The user-facing product must not ask users to manually convert `.rofl` files. The maximum acceptable user burden is downloading the replay from the Riot client and selecting or uploading that `.rofl` in our product.
- **[FR-§4.4-013]** A `.rofl` replay is patch/client-version dependent. The renderer must detect incompatible replays and provide a clear fallback: timeline-only review, manual video upload, or retry when a compatible render environment is available.
- **[FR-§4.4-014]** Replay rendering is post-game only. The Replay API must not be used for live-game assistance, overlays, tactical prompts, or hidden-information extraction.
- **[FR-§4.4-015]** The renderer should prefer selected windows over full-game rendering until cost, latency, storage, and analysis quality are proven.
- **[FR-§4.4-016]** Server-side replay rendering is a compliance-sensitive beta capability. If Riot approval, client feasibility, patch compatibility, or capacity is uncertain, the product must fall back to timeline-only review or user-provided video without pretending visual review occurred.

### 4.5 User-Provided Video

Support upload of:

- **[FR-§4.5-001]** `.rofl` replay files as the preferred consumer input for VOD-backed review, routed through the replay renderer rather than treated as video.
- **[FR-§4.5-002]** Full `.mp4` game recordings.
- **[FR-§4.5-003]** OBS/Medal/Outplayed clips.
- **[FR-§4.5-004]** Optional native/local auto-recorded files if that later layer exists.
- **[FR-§4.5-005]** Replay-rendered segments.

Manual video upload is a fallback and pipeline-validation path, not a reason to weaken the normal `.rofl` product promise. It is appropriate when a replay is patch-incompatible, renderer capacity is unavailable, replay-control fails, policy gates block rendering, or the user already has a recording. Fallback video still uses the same private storage, checksum, consent, retention, deletion, evidence, and credit/partial-result rules as replay-rendered assets.

VOD uploads are required for true micro-level coaching:

- **[FR-§4.5-006]** Wave state.
- **[FR-§4.5-007]** Spacing.
- **[FR-§4.5-008]** Mouse/camera behavior, only from uploaded player-POV evidence or another source that actually captures it.
- **[FR-§4.5-009]** Skillshot usage.
- **[FR-§4.5-010]** Cooldown trading.
- **[FR-§4.5-011]** Target selection.
- **[FR-§4.5-012]** Fight positioning.

### 4.6 Data Minimization, Retention, And Derived Data

The product stores Riot account data, match/timeline data, VOD assets, local logs, reports, findings, chat history, knowledge chunks, and mistake memory. Each data category must have a purpose, consent basis, retention period, export behavior, and deletion behavior.

Minimum rules:

- **[FR-§4.6-001]** Reports, VODs, clips, evidence drawers, chat threads, local logs, knowledge chunks, mistake memory, and progress dashboards are private by default.
- **[FR-§4.6-002]** Deleting a source uses a two-phase policy: first synchronously set descendant source objects and chunks to `retrieval_allowed=false`, revoke signed URL eligibility, revoke share links, disable affected pattern occurrences, and block future model/retrieval jobs; then run async hard-deletion, redaction, report revision, storage cleanup, vector cleanup, and memory recalculation jobs to completion.
- **[FR-§4.6-003]** Deleting a source must delete or retrieval-disable all derived knowledge chunks, embeddings, generated clips, evidence refs, share links, and mistake-pattern occurrences sourced from it.
- **[FR-§4.6-004]** Raw local logs should be short-lived after processing; retain minimized summaries only where needed for report evidence.
- **[FR-§4.6-005]** Full VOD assets require explicit upload consent, retention controls, and user deletion.
- **[FR-§4.6-006]** Generated clips inherit the parent VOD/report privacy and deletion status.
- **[FR-§4.6-007]** Third-party player identifiers should be anonymized in shared/exported views by default.
- **[FR-§4.6-008]** Shared links must be opt-in, revocable, and expiration-capable.
- **[FR-§4.6-009]** Privacy rights, unlinking, deletion, export, share-link revocation, billing cancellation, and billing-history access must not be gated by paid tiers.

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

- **[FR-§5.0-001]** Continuous improvement after ranked games.
- **[FR-§5.0-002]** A serious review of one painful game or moment.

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

- **[FR-§5.0-003]** Free proves the coaching style.
- **[FR-§5.0-004]** Core Habit Coach sells habit continuity.
- **[FR-§5.0-005]** VOD Review Pass sells one serious visual review.
- **[FR-§5.0-006]** Pro Review Credits sell recurring visual evidence.
- **[FR-§5.0-007]** No tier should make the product feel like a broad stats dashboard with more prose.

Package acceptance criteria:

- **[FR-§5.0-008]** Free Coach Memo passes only if the user receives one complete Coach Card, one evidenced or conservatively evidenced positive behavior, one next-game habit, and plain source limitations before any locked preview or upgrade CTA.
- **[FR-§5.0-009]** Core Habit Coach passes only if the user can see one active habit, why it was chosen, reviewed-moment history that supports it, and next-three-games attempt status without navigating a broad dashboard.
- **[FR-§5.0-010]** VOD Review Pass passes only if one scoped review produces a usable clip-linked or fallback-video-backed Coach Card, restores/refunds the review unit on technical or quality failure, and does not require a subscription.
- **[FR-§5.0-011]** Pro Review Credits passes only if recurring VOD credits are consumed after usable scoped reviews, have clear selected-moment/phase/full-game costs, and do not imply unlimited VOD or paid native/local capture availability.
- **[FR-§5.0-012]** All packages fail if privacy rights, account unlinking, deletion, export, VOD deletion, chat deletion, share-link revocation, billing cancellation, or a real first habit are gated behind payment.

### 5.1 Free Coach Memo

Purpose:

- **[FR-§5.1-001]** Satisfy the free-tier requirement.
- **[FR-§5.1-002]** Let players feel the coaching style.
- **[FR-§5.1-003]** Show the difference between `timeline_supported` and `vod_confirmed` coaching.

Product rule:

- **[FR-§5.1-004]** Free should be a real coach memo, not a hollow teaser.
- **[FR-§5.1-005]** Free should demonstrate the writing style, support labels, one positive behavior, and one habit.
- **[FR-§5.1-006]** Free should not provide enough depth, history, or follow-up to replace paid review.

Features:

- **[FR-§5.1-007]** Connect Riot account through verified account linking when available, or use clearly labeled manual Riot ID lookup preview during prototype.
- **[FR-§5.1-008]** Automatic match import for the recent match list.
- **[FR-§5.1-009]** Limited timeline Coach Cards:
  - **[FR-§5.1-010]** One complete Coach Card after signup.
  - **[FR-§5.1-011]** A possible limited ongoing allowance, such as 1 Coach Card per week, only if quality and cost support it.
- **[FR-§5.1-012]** A free Coach Card includes:
  - **[FR-§5.1-013]** Coach verdict.
  - **[FR-§5.1-014]** One highest-impact finding.
  - **[FR-§5.1-015]** One positive behavior to repeat.
  - **[FR-§5.1-016]** One next-game habit.
  - **[FR-§5.1-017]** Basic CS/min, death, objective, build, and rune context only when it explains the verdict.
  - **[FR-§5.1-018]** Plain support label and data limitation disclosure.
- **[FR-§5.1-019]** Locked preview of deeper findings where appropriate.
- **[FR-§5.1-020]** Limited report archive, such as the latest 3 free Coach Cards, if it does not make Free feel like a broad match review app.
- **[FR-§5.1-021]** No open coach chat.
- **[FR-§5.1-022]** No VOD processing included.
- **[FR-§5.1-023]** Upgrade prompts tied to missing evidence, clip confirmation, deeper reviewed moments, and mistake memory.
- **[FR-§5.1-024]** No durable full mistake memory from manual Riot ID lookup alone unless account ownership and retention posture are ready.
- **[FR-§5.1-025]** Privacy controls, account unlinking, report deletion, VOD deletion where applicable, chat deletion where applicable, export, share-link revocation, and billing cancellation must not be gated by paid tiers.

Report depth:

- **[FR-§5.1-026]** Mostly descriptive plus light diagnosis.
- **[FR-§5.1-027]** Avoid overwhelming low-rank or new users.
- **[FR-§5.1-028]** Enough value to show the coaching style, but not enough depth to replace paid review.
- **[FR-§5.1-029]** The free experience should end with a real next-game habit; it should not end with a paywall as the only actionable outcome.

Free acceptance criteria:

- **[FR-§5.1-030]** The first 10 minutes of Free should get the user through account lookup/linking, one eligible match selection, one timeline Coach Card, one positive behavior, one habit, and a data receipt.
- **[FR-§5.1-031]** Free must not end with locked previews as the primary outcome.
- **[FR-§5.1-032]** Free must not create durable full mistake memory from unverified manual lookup alone.
- **[FR-§5.1-033]** Free must not become a broad free match-history/stat app.

### 5.2 Core Habit Coach

Purpose:

- **[FR-§5.2-001]** The main paid scalable coaching subscription for players who want a habit loop after many ranked games.

Product promise:

- **[FR-§5.2-002]** Keep one active ranked habit, update it from reviewed games, and see whether the player repeated or improved it across the next games.
- **[FR-§5.2-003]** The player gets more timeline-backed Coach Cards, Current Habit persistence, habit attempt tracking, and mistake continuity after evidence thresholds are met.
- **[FR-§5.2-004]** Core should feel like the ranked-player habit plan, not the "full dashboard" plan.

Features:

- **[FR-§5.2-005]** Full post-game analysis from Riot match and timeline data.
- **[FR-§5.2-006]** Unlimited match import.
- **[FR-§5.2-007]** Full AI Coach Cards and reports within a generous monthly fair-use cap.
- **[FR-§5.2-008]** Role-specific feedback for top, jungle, mid, ADC, and support.
- **[FR-§5.2-009]** Champion-specific benchmarks where evidence quality is high enough.
- **[FR-§5.2-010]** CS/min tracker by game phase and over time.
- **[FR-§5.2-011]** Build and rune notes only when they materially affect the reviewed moment, habit, matchup plan, or win-condition read.
- **[FR-§5.2-012]** Post-game matchup review for the user's champion into the enemy lane/jungle matchup.
- **[FR-§5.2-013]** Post-game win condition identification with support labels and confidence.
- **[FR-§5.2-014]** "In this reviewed match, which lane/side should I have played toward?" analysis where evidence supports it.
- **[FR-§5.2-015]** Lane assignment and side-lane review for mid/late game.
- **[FR-§5.2-016]** Trend tracking over many games.
- **[FR-§5.2-017]** Mistake categories:
  - **[FR-§5.2-018]** Lane.
  - **[FR-§5.2-019]** Tempo.
  - **[FR-§5.2-020]** Vision.
  - **[FR-§5.2-021]** Teamfighting.
  - **[FR-§5.2-022]** Objective setup.
  - **[FR-§5.2-023]** Recall and item spikes.
- **[FR-§5.2-024]** Personalized practice goals.
- **[FR-§5.2-025]** Mistake memory across recent matches.
- **[FR-§5.2-026]** Habit attempts across the next three ranked games.
- **[FR-§5.2-027]** Current focus habit and progress tracking.
- **[FR-§5.2-028]** More match history.
- **[FR-§5.2-029]** Focused progress view.
- **[FR-§5.2-030]** Limited scoped follow-up on reviewed moments when cost controls allow it.

Boundaries:

- **[FR-§5.2-031]** Core should not center dense CS dashboards, broad build/rune modules, or "more report sections" as the main value.
- **[FR-§5.2-032]** Unlimited report generation should not be promised if it encourages low-quality reviews.
- **[FR-§5.2-033]** Core does not include open-ended coach chat by default.
- **[FR-§5.2-034]** Core does not include native/local logs.
- **[FR-§5.2-035]** Core does not include VOD review by default, but users can buy VOD credits as an add-on.

Upgrade path:

- **[FR-§5.2-036]** Buy a VOD Review Pass for one clip-confirmed coaching moment.
- **[FR-§5.2-037]** Upgrade to Pro Review Credits for recurring VOD-backed review.

Report depth:

- **[FR-§5.2-038]** Actionable coaching, not just stat cards.
- **[FR-§5.2-039]** Each report should produce one primary focus habit, with an optional secondary habit only when the evidence is strong enough and the secondary does not compete with the primary.
- **[FR-§5.2-040]** Explain what the player's champion wanted to accomplish in this specific game, not just whether their numbers were high or low.
- **[FR-§5.2-041]** Tie each major recommendation to evidence and recurring patterns where possible.
- **[FR-§5.2-042]** Core should create continuity across games, but it should still be honest when compatible VOD is needed for wave state, spacing, mechanics, or target-selection claims, and when player-POV evidence is required for camera-awareness or screen-attention claims.

Core acceptance criteria:

- **[FR-§5.2-043]** The primary Core home is Current Habit, not a progress dashboard.
- **[FR-§5.2-044]** Core can show more reviewed moments and supporting details, but it must keep one primary habit dominant.
- **[FR-§5.2-045]** Core memory promotion requires evidence thresholds and user/account ownership posture.
- **[FR-§5.2-046]** Core upgrade copy should sell continuity and habit attempts, not "full reports" as the main value.

### 5.3 VOD Review Pass

Purpose:

- **[FR-§5.3-001]** Serve the user who wants one great review without forcing a subscription.

Product promise:

- **[FR-§5.3-002]** One selected-moment or lane-phase VOD review that feels like a serious coach actually watched the play.

Features:

- **[FR-§5.3-003]** One selected-moment VOD review credit first; lane-phase review is added only after selected-moment review is trusted and cost-controlled.
- **[FR-§5.3-004]** Replay rendering where supported, with manual video fallback.
- **[FR-§5.3-005]** Timestamped findings.
- **[FR-§5.3-006]** Better-play alternatives.
- **[FR-§5.3-007]** One positive behavior.
- **[FR-§5.3-008]** One next-three-games habit.
- **[FR-§5.3-009]** A limited number of follow-up questions about that reviewed moment only after controlled reviewed-moment chat exists.
- **[FR-§5.3-010]** Credit refund or restoration if quality gates fail.
- **[FR-§5.3-011]** Explicit VOD upload consent, retention controls, private-by-default assets, redacted sharing, clip deletion, and share-link revocation.

The pass should not force a subscription. It is the proof product for the user who wants one painful game or moment reviewed seriously.

Cost controls:

- **[FR-§5.3-012]** Hard duration cap by review type.
- **[FR-§5.3-013]** Segment before analysis.
- **[FR-§5.3-014]** Follow-up chat scoped to reviewed evidence.
- **[FR-§5.3-015]** Raw VOD retention policy.
- **[FR-§5.3-016]** Limited-data output instead of over-spending to make weak evidence sound confident.

VOD Review Pass acceptance criteria:

- **[FR-§5.3-017]** One pass covers the scoped render/upload, analysis, quality gate, and Coach Card publication for that review.
- **[FR-§5.3-018]** A technical render/upload/analysis failure restores the pass or credit automatically.
- **[FR-§5.3-019]** A limited or partial result consumes the pass only if it is a usable review and the user accepts it where required.
- **[FR-§5.3-020]** The output includes one positive behavior and one next-three-games habit, not only timestamped critique.

### 5.4 Pro Review Credits

Purpose:

- **[FR-§5.4-001]** Serve serious recurring users who want repeated VOD-backed review.

Packaging rule:

- **[FR-§5.4-002]** VOD review should be usage-metered with credits or review units.
- **[FR-§5.4-003]** A monthly Pro/VOD plan starts with review credits. Priority processing, clip library, and timestamp-aware chat are added only after their operational and chat layers are stable.
- **[FR-§5.4-004]** Do not imply unlimited full-game video analysis.
- **[FR-§5.4-005]** One VOD Review Pass or one credit should cover render, analysis, and Coach Card publication for the scoped review; users should not feel charged separately for every tiny processing step.

Suggested VOD credit model:

The table below is the target credit vocabulary. For the first monetized reviewed-moment product, expose only selected-moment pricing until role-phase and full-game review layers are actually available.

| Review type | Suggested credit cost | Output |
|---|---:|---|
| Selected-moment review | 1 credit | One primary clip-linked Coach Card for a death, objective fight, or decisive swing, plus optional supporting notes that do not compete with the habit. |
| Role-phase review | 2 credits | Lane phase, first jungle clear, support roam/vision phase, or teamfight package, added only after selected-moment review is reliable. |
| Full-game VOD notebook | 4 credits | Prioritized full-game review with 10 to 25 grouped findings. |
| Re-analysis of additional segments | 1+ credits | Additional clips or missed windows. |

Credit rules:

- **[FR-§5.4-006]** Credits are consumed only after a usable review is produced.
- **[FR-§5.4-007]** Failed technical jobs refund automatically.
- **[FR-§5.4-008]** Partial jobs either refund or ask the user to accept the partial result before consuming credits.
- **[FR-§5.4-009]** Monthly credits may roll over for one billing cycle with a cap.
- **[FR-§5.4-010]** Core users can buy VOD credits as add-ons.
- **[FR-§5.4-011]** VOD Review Pass users can upgrade into recurring Pro credits after a strong one-off review experience.

Pro Review Credits acceptance criteria:

- **[FR-§5.4-012]** Pro credits are for recurring film review, not generic premium access.
- **[FR-§5.4-013]** Core Habit Coach is included or clearly required for continuity features.
- **[FR-§5.4-014]** Priority processing is advertised only if operationally supportable.
- **[FR-§5.4-015]** Timestamp-aware follow-up is included only after controlled chat is stable.
- **[FR-§5.4-016]** Native/local capture is not packaged as an available Pro benefit until its entry criteria are met.

Core Pro Review Credit features, gated by the review scopes and roles that actually exist:

- **[FR-§5.4-017]** Upload game footage.
- **[FR-§5.4-018]** Replay-rendered selected-moment review where supported, with manual selected-moment video fallback.
- **[FR-§5.4-019]** AI reviews selected moments first, then role phases and full games only after those later layers exist.
- **[FR-§5.4-020]** Timestamped coaching.
- **[FR-§5.4-021]** VOD coaching across only the scoped reviewed window at first; broader lane, jungle, macro, and full-game dimensions are added only as corresponding review scopes exist.
- **[FR-§5.4-022]** Laner-specific review after the relevant role/scope layer exists: trading patterns, wave control, level timers, recall windows, roam windows, matchup execution, pressure conversion, and side-lane assignments.
- **[FR-§5.4-023]** Jungler-specific review after jungle expansion exists: clear quality, pathing choice, lane priority reads, tracking, invade windows, gank selection, objective sequencing, reset timing, and covering/counterganking decisions.
- **[FR-§5.4-024]** Support-specific review after support expansion exists: lane pressure, roam timers, ward lines, recall sync, objective setup, engage/disengage discipline, and pairing with the jungler.
- **[FR-§5.4-025]** Compare intended play vs actual play.
- **[FR-§5.4-026]** Positive feedback and strengths.
- **[FR-§5.4-027]** Exportable coaching report.
- **[FR-§5.4-028]** Explicit VOD upload consent, retention controls, private-by-default assets, redacted sharing, clip deletion, and share-link revocation.

Deferred Pro Review Credit features, available only after their layers exist:

- **[FR-§5.4-029]** Optional clip library for repeated mistakes.
- **[FR-§5.4-030]** Ask-the-Coach chat over VOD-reviewed games with timestamp-aware answers.
- **[FR-§5.4-031]** Ability to ask follow-up questions against exact VOD-sourced findings and clips.

Deferred Pro-adjacent capabilities, not available package promises:

- **[FR-§5.4-032]** Auto-record through optional native/local capture later, where possible.
- **[FR-§5.4-033]** Replay-based segment capture later, where possible.
- **[FR-§5.4-034]** Native/local capture only after its entry criteria are met and separately reviewed for post-game-only behavior.

Report depth:

- **[FR-§5.4-035]** Detailed enough to feel like a serious coach reviewed the game.
- **[FR-§5.4-036]** Prioritize high-impact moments instead of nitpicking every minor mechanical error.
- **[FR-§5.4-037]** The premium promise is that users can see the moment, read the reasoning, ask follow-up questions, and leave with one habit to drill.

### 5.5 Deferred Native/Local Capture Capabilities

Native/local logging should not be a named public tier until that layer exists.

These capabilities should become Pro features only after the web product proves VOD demand:

- **[FR-§5.5-001]** Optional native/local capture app.
- **[FR-§5.5-002]** Local active-game data logging.
- **[FR-§5.5-003]** Better timestamp accuracy.
- **[FR-§5.5-004]** Local detection of game start/end.
- **[FR-§5.5-005]** Upload of local logs after match.
- **[FR-§5.5-006]** Auto-recording where possible.
- **[FR-§5.5-007]** Replay-based segment capture where possible.
- **[FR-§5.5-008]** Upload queue management.

Important boundary:

- **[FR-§5.5-009]** Consented local logging during the game is allowed only as capture for later review.
- **[FR-§5.5-010]** Coaching output after the game only.
- **[FR-§5.5-011]** During an active match, optional native/local capture may show only capture/logging status and privacy controls.
- **[FR-§5.5-012]** No live tactical advice, live contextual stats, objective timers, enemy tracking, performance labels, alerts, coach chat, evidence drawers, or report previews.

### 5.6 Future AI Mastery Tier

Purpose:

- **[FR-§5.6-001]** Premium serious-player tier focused on deeper AI review, stronger personalization, and model improvement from user feedback.

Features:

- **[FR-§5.6-002]** More full-game VOD review credits.
- **[FR-§5.6-003]** Deeper longitudinal pattern analysis.
- **[FR-§5.6-004]** Weekly AI-generated improvement plan.
- **[FR-§5.6-005]** Advanced practice drills.
- **[FR-§5.6-006]** Role/champion specialization.
- **[FR-§5.6-007]** Champion-pool optimization.
- **[FR-§5.6-008]** Chat can reference every reviewed game, pattern, habit, and completed drill.
- **[FR-§5.6-009]** Optional user feedback loop where players rate findings so the AI coach improves over time.

This should stay in the parking lot until the AI-only workflow, VOD pipeline, mistake memory, review-credit model, and report quality gates are strong.

Model-improvement use must require separate optional consent. It should default off, allow withdrawal, and exclude VOD/chat data unless the user has explicitly opted in for those categories.

### 5.7 Upgrade Moments

Upgrade prompts should appear where the user naturally encounters a limit in coaching certainty or depth. They should explain the missing evidence before asking for payment.

Upgrade prompt rules:

- **[FR-§5.7-001]** Never use "unlock the real review" or copy that invalidates the timeline Coach Card.
- **[FR-§5.7-002]** The missing-evidence explanation must stand on its own before the CTA.
- **[FR-§5.7-003]** The first Free experience should not show visible upgrade prompts until after the user has received a complete Coach Card and habit.
- **[FR-§5.7-004]** Public VOD upgrade prompts should wait until selected-window render success/failure states are real enough that "Review this moment with VOD" is credible.

Missing VOD evidence:

- **[FR-§5.7-005]** Trigger: a finding is estimated from stats or timeline, and the claim involves spacing, wave state, teamfight positioning, target selection, cooldown trading, or mechanics.
- **[FR-§5.7-006]** Copy direction: "This review can see the timing and outcome, but not the exact spacing or wave state. VOD review can confirm visible game-state details for this moment."
- **[FR-§5.7-007]** CTA: Review this moment with VOD.

Missing player-POV evidence:

- **[FR-§5.7-008]** Trigger: a question or claim would require camera/map awareness, screen attention, cursor-visible mechanics, or what the player saw.
- **[FR-§5.7-009]** Copy direction: "Replay-rendered VOD can show the game world, but not your original camera or screen attention. Player-POV video would be needed to review that claim."
- **[FR-§5.7-010]** CTA: Upload player-POV video only when that fallback is supported.

Missing local logs:

- **[FR-§5.7-011]** Trigger: the report discusses recall timing, item-spike timing, objective setup windows, first clear, or reset discipline.
- **[FR-§5.7-012]** Copy direction: "Future local capture could make this timing review more precise by capturing your local game state after the match."
- **[FR-§5.7-013]** CTA: Join the local-capture waitlist once that feature exists.

Mistake memory limit:

- **[FR-§5.7-014]** Trigger: a Free user has multiple Coach Cards with similar findings.
- **[FR-§5.7-015]** Copy direction: "This may be a recurring pattern. Core Habit Coach tracks it across your games and turns it into a focus habit."
- **[FR-§5.7-016]** CTA: Start mistake memory.

Chat follow-up lock:

- **[FR-§5.7-017]** Trigger: a Free user clicks "Ask about this moment" or a non-Pro user asks a timestamp-aware VOD follow-up beyond included limits.
- **[FR-§5.7-018]** Copy direction: "Follow-up answers are grounded in reviewed evidence. Core Habit Coach can include limited Coach Card follow-up; VOD Review can add timestamp-aware clip follow-up once controlled chat is stable; future local-log review can make timing answers more precise."
- **[FR-§5.7-019]** CTA: Unlock reviewed-game chat.

Habit continuity lock:

- **[FR-§5.7-020]** Trigger: a Free user wants more reviewed moments, habit attempts, or evidence-backed continuity after receiving a complete Coach Card.
- **[FR-§5.7-021]** Copy direction: "Free gives you one useful coach memo. Core Habit Coach keeps the habit active, reviews more moments, and shows whether the pattern improves across your next games."
- **[FR-§5.7-022]** CTA: Track this habit.

VOD credit purchase:

- **[FR-§5.7-023]** Trigger: a user uploads a VOD or asks to visually confirm a `stat_inferred` finding.
- **[FR-§5.7-024]** Copy direction: "VOD review uses credits because video analysis is processed per review. This selected-moment review costs 1 credit."
- **[FR-§5.7-025]** CTA: Use credits.

---

## 6. Current Technical Architecture

### 6.1 Current Stack Baseline

The project is now an implemented monorepo. Preserve the current stack and service boundaries unless a later accepted plan change explicitly supersedes them.

Current stack:

- **[FR-§6.1-001]** Package manager: `pnpm`
- **[FR-§6.1-002]** Monorepo tooling: `pnpm workspaces` plus Turborepo later if needed
- **[FR-§6.1-003]** Primary app: Next.js App Router, TypeScript
- **[FR-§6.1-004]** Shared UI: React, Tailwind CSS, shadcn-style primitives or equivalent local components
- **[FR-§6.1-005]** API/backend: Python FastAPI service
- **[FR-§6.1-006]** ORM/migrations: SQLAlchemy 2.x plus Alembic
- **[FR-§6.1-007]** Validation/schemas: Pydantic plus shared JSON Schema contracts generated from `packages/coaching-schema` where useful
- **[FR-§6.1-008]** AI/video workers: Python worker service
- **[FR-§6.1-009]** Replay render workers: isolated server-side render workers that can run compatible League client/replay environments, render selected `.rofl` windows, and upload WebM/MP4 outputs
- **[FR-§6.1-010]** Worker framework: Celery, Dramatiq, or RQ; choose one during scaffold, with Redis as broker/queue transport and Postgres as durable job authority
- **[FR-§6.1-011]** Deployment: Railway for the MVP API, web app if not on Vercel, Redis, AI/video workers, render orchestration, and non-specialized backend services
- **[FR-§6.1-012]** Replay render execution: a specialized host class by default until proven otherwise. The worker contract must be able to run on a Windows/macOS-capable GPU/display host, cloud workstation, bare-metal render box, Kubernetes worker pool, or another approved environment without changing the API/job/object-storage contract.
- **[FR-§6.1-013]** Database: Supabase Postgres as primary source of truth
- **[FR-§6.1-014]** Vector/retrieval: Postgres full-text plus `pgvector` inside Supabase Postgres when chat/memory retrieval begins
- **[FR-§6.1-015]** Cache/queue: Railway Redis or equivalent managed Redis for queue transport, caching, and transient coordination; durable state remains in Postgres
- **[FR-§6.1-016]** Object storage: Cloudflare R2 or Supabase Storage for `.rofl`, WebM/MP4, clips, frames, and generated artifacts
- **[FR-§6.1-017]** AI provider: OpenAI API directly through the Responses API for MVP analysis and synthesis
- **[FR-§6.1-018]** Optional native companion: deferred local logging/auto-record only after replay-rendered web review proves value
- **[FR-§6.1-019]** Auth/billing: Supabase Auth plus Stripe; Supabase Auth is the MVP auth provider because the project uses Supabase Postgres and Supabase provider keys.

Current monorepo split:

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
    plan-hub/            # kickoff, push, and status handoffs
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

- **[FR-§6.2-001]** Product UI.
- **[FR-§6.2-002]** Riot/API ingestion.
- **[FR-§6.2-003]** Replay rendering.
- **[FR-§6.2-004]** Coaching analysis.
- **[FR-§6.2-005]** Video processing.
- **[FR-§6.2-006]** Evidence and mistake memory.
- **[FR-§6.2-007]** Reviewed-game chat.

Layering rule:

- **[FR-§6.2-008]** Do not require a native app for the initial `.rofl` review flow. Native/local capture work must not be introduced until its layer entry criteria are met.
- **[FR-§6.2-009]** Shared schemas may include forward-compatible optional fields for VOD, chat, and local logs, but production database migrations and APIs should stay layer-gated.
- **[FR-§6.2-010]** Component admission rule: every component in Layers 0-5 must directly support reviewed moments, claim-level evidence, one-habit UX, selected-window VOD proof, mistake-memory attempts, privacy/deletion, account ownership, billing/credits for scoped reviews, or controlled follow-up handoff. Components that mainly serve broad dashboards, polished exports/sharing, native capture, full-game VOD, full-history chat, or automation belong to later layers.
- **[FR-§6.2-011]** User-burden rule: complexity belongs in backend evidence, job, render, storage, quality, deletion, and credit systems. The normal user workflow must not expand beyond account lookup/linking, match selection, optional `.rofl` upload or fallback video upload, habit commitment, and review of cited results.

### 6.3 Infrastructure Decision

The MVP should use a composable SaaS architecture, not a unified database/runtime platform.

Settled choices:

- **[FR-§6.3-001]** Use Supabase Postgres as the primary database.
- **[FR-§6.3-002]** Use Postgres constraints, migrations, transactions, SQL joins, JSONB, and audit tables for durable state.
- **[FR-§6.3-003]** Use `pgvector` inside Postgres for reviewed-game memory/chat retrieval once that layer begins.
- **[FR-§6.3-004]** Use Railway for deployable backend services and workers during MVP: API service, Redis, AI/video workers, scheduler/queue consumers, and render orchestration services where feasible.
- **[FR-§6.3-005]** Use Cloudflare R2 or Supabase Storage for heavyweight files and artifacts.
- **[FR-§6.3-006]** Keep replay rendering as an isolated execution subsystem. Railway may own dispatcher/orchestrator responsibilities, but the League replay renderer itself must be portable to specialized render hosts without changing API contracts, object keys, idempotency keys, status events, or credit semantics.

Rejected for the core database/backend:

- **[FR-§6.3-007]** Convex: good for reactive apps, but not ideal for this project's relational evidence model, SQL reporting, Postgres constraints, `pgvector`, billing auditability, and durable job state.
- **[FR-§6.3-008]** SpacetimeDB/Spaceline-style unified database-runtime architecture: interesting for realtime stateful apps, but too specialized and less proven for this SaaS/video/AI pipeline. This project needs mature Postgres, object storage, long-running workers, billing, privacy/deletion workflows, and AI job orchestration.

Implementation rule:

- **[FR-§6.3-009]** Postgres is the durable authority. Redis can accelerate queues/cache, and object storage holds large files, but neither replaces Postgres job/evidence/report state.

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

- **[FR-§7.1-001]** Raw source snapshots are the retained external inputs while they are allowed to exist.
- **[FR-§7.1-002]** Normalized match/player facts support joins, filters, idempotency, and deterministic heuristics, but do not replace raw snapshots.
- **[FR-§7.1-003]** Derived metrics are reproducible artifacts with schema versions, input digests, lineage, deletion status, and retrieval eligibility.
- **[FR-§7.1-004]** `evidence_items` are citation targets derived from raw, normalized, metric, VOD, or local-log sources.
- **[FR-§7.1-005]** `coaching_claims` are the enforceable truth grain for published coaching assertions.
- **[FR-§7.1-006]** `coaching_findings` are the durable user-facing coaching units that group claims into one reviewed moment or habit-relevant assertion.
- **[FR-§7.1-007]** Reports are publication envelopes and may denormalize for rendering; they do not own coaching truth.
- **[FR-§7.1-008]** Mistake memory stores eligible pattern occurrences that cite findings/claims/evidence; it does not become uncited model memory.
- **[FR-§7.1-009]** Chat chunks are retrieval artifacts derived from published, non-deleted sources; they are never a second source of truth.

Reports may store rich JSON for rendering, but major coaching claims should not live only inside report JSON. A major finding is a durable coaching unit, while the enforceable citation grain is the `coaching_claim`. Each match-specific major claim must have its own support label, confidence, known/inferred/unknown fields, evidence references, schema version, and enough timing metadata for the UI to open the supporting evidence.

VOD observations and local-log summaries should write into the same evidence/claim/finding model as Riot timeline reports. This keeps Riot timeline findings, `vod_confirmed` findings, `local_log_supported` findings, mistake memory occurrences, and chat citations on one shared substrate instead of creating separate truth stores for every feature.

The backend must maintain a source lifecycle and lineage graph. Every raw source, source session, derived metric, evidence item, claim, finding, report, VOD asset, clip, chat chunk, embedding, memory occurrence, and content-bearing model attempt should either register as a source object or be reachable through source lineage. Deletion and retrieval disablement must traverse this graph rather than relying on ad hoc cleanup per feature.

Architecture rules:

- **[FR-§7.1-010]** Raw source data is append-only while retained, but deletion requests must delete, tombstone, or deidentify source records according to the retention/deletion policy and immediately disable retrieval from derived objects.
- **[FR-§7.1-011]** Analysis outputs are versioned and replaceable.
- **[FR-§7.1-012]** Evidence refs are addressable by the API and renderable in an evidence drawer.
- **[FR-§7.1-013]** Chat retrieves only published reviewed evidence inside an explicit user/match scope.
- **[FR-§7.1-014]** Retrieval disabling is synchronous. Hard deletion, report revision, storage cleanup, vector cleanup, and model-artifact redaction may be asynchronous, but deleted or disabled sources must be excluded before retrieval, rendering, sharing, memory promotion, or model context.
- **[FR-§7.1-015]** Optional local logs are late-arriving enrichment, not a separate live-coaching path.

Terminology rules:

- **[FR-§7.1-016]** A `coaching_finding` is the durable coaching unit shown to the user. A "VOD finding" is not a separate canonical entity; it is a `coaching_finding` backed by VOD evidence.
- **[FR-§7.1-017]** A `coaching_claim` is the smallest publishable unit of truth inside a finding. Claims carry their own support label, evidence refs, confidence, known/inferred/unknown limits, source/session eligibility result, and publication status.
- **[FR-§7.1-018]** An `evidence_item` is a user-facing citation target, not a raw data dump.
- **[FR-§7.1-019]** A support label describes the strongest support behind a claim. Canonical persisted values are `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, and `limited_data`.
- **[FR-§7.1-020]** `source_type` describes the concrete origin, such as `riot_timeline_event`, `derived_metric`, `vod_segment`, or `local_log_window`.
- **[FR-§7.1-021]** A report is a generated publication envelope. It may denormalize findings for rendering but must reference durable finding and evidence IDs.
- **[FR-§7.1-022]** A practice habit is the user's current assignment. A mistake pattern or strength pattern is the recurring theme that may promote a habit.
- **[FR-§7.1-023]** Local logs are post-game enrichment sources. Chat chunks are retrieval artifacts derived from published sources, not a second source of truth.

---

## 8. Data Model Draft

### 8.1 Core Entities And MVP Cut

The full data model should be introduced in layers. The Layer 1/2 database should include only what is needed to import matches, select review windows, generate Coach Cards, cite durable evidence, run quality checks, and preserve a clean path to VOD/local-log enrichment.

Layer 1/2 core tables:

- **[FR-§8.1-001]** `users`
- **[FR-§8.1-002]** `tenants` or an explicit single-user tenant model
- **[FR-§8.1-003]** `consent_records`, `privacy_deletion_requests`, `export_requests`
- **[FR-§8.1-004]** `source_sessions`
- **[FR-§8.1-005]** `source_objects`
- **[FR-§8.1-006]** `source_lineage_edges`
- **[FR-§8.1-007]** `storage_objects`
- **[FR-§8.1-008]** `riot_account_profiles`
- **[FR-§8.1-009]** `user_riot_account_links`
- **[FR-§8.1-010]** `manual_lookup_sessions`
- **[FR-§8.1-011]** `matches`
- **[FR-§8.1-012]** `riot_raw_snapshots`
- **[FR-§8.1-013]** `match_participants`
- **[FR-§8.1-014]** `user_match_subjects`
- **[FR-§8.1-015]** `derived_metrics`
- **[FR-§8.1-016]** `analysis_jobs`
- **[FR-§8.1-017]** `review_windows`
- **[FR-§8.1-018]** `reviewed_moments`
- **[FR-§8.1-019]** `player_match_reports`
- **[FR-§8.1-020]** `coaching_findings`
- **[FR-§8.1-021]** `coaching_claims`
- **[FR-§8.1-022]** `evidence_items`
- **[FR-§8.1-023]** `claim_evidence_refs`
- **[FR-§8.1-024]** `finding_evidence_refs`
- **[FR-§8.1-025]** `report_quality_checks`
- **[FR-§8.1-026]** `model_attempt_artifacts`

Future tables:

- **[FR-§8.1-027]** Layer 2.5a: `subscription_entitlements`, `usage_events`, `report_entitlement_snapshots` for internal depth and usage scaffolding.
- **[FR-§8.1-028]** Layer 3A/3B: minimal `replay_assets`, `replay_render_jobs`, `vod_assets`, `vod_analysis_jobs`, and `vod_segments` needed for the selected-window VOD contract, replay-render canary, and manual video fallback.
- **[FR-§8.1-029]** Layer 3.5: visible upgrade copy, locked-preview state, and missing-evidence CTA primitives after replay rendering has real success/failure states.
- **[FR-§8.1-030]** Layer 4: `practice_habits`, `habit_attempts`, `user_feedback_on_findings`, `mistake_patterns`, `mistake_pattern_occurrences`.
- **[FR-§8.1-031]** Layer 5: `review_credits`, `vod_credit_ledger`, billing records, paid credit enforcement, and Stripe records only when the monetized beta begins.
- **[FR-§8.1-032]** Layer 6: minimal `coach_chat_threads`, `coach_chat_messages`, and source-scoped knowledge chunks for controlled reviewed-moment follow-up.
- **[FR-§8.1-033]** Layer 8: optional native/local capture tables such as `local_capture_devices`, `local_log_sessions`, `local_log_batches`, `local_log_summaries`.
- **[FR-§8.1-034]** Layer 10: expanded `coach_chat_threads`, `coach_chat_messages`, and `coach_knowledge_chunks` for full reviewed-history chat.

Layer 0-4 migration boundary:

| Layer | Production migrations | Shared schema stubs only | Must not migrate yet |
|---|---|---|---|
| **[FR-§8.1-056]** Layer 0 | `users`, tenant primitives, consent/export/deletion requests, `source_sessions`, `source_objects`, `source_lineage_edges`, `storage_objects`, `analysis_jobs`, support-label enums, minimal `model_attempt_artifacts` | report/finding/claim/evidence JSON schemas, VOD/chat/habit citation shapes | VOD assets, chat messages, practice habits, paid credits |
| **[FR-§8.1-057]** Layer 1 | `riot_account_profiles`, `user_riot_account_links`, `manual_lookup_sessions`, `matches`, `riot_raw_snapshots`, `match_participants`, `user_match_subjects`, `derived_metrics`, initial `evidence_items`, `review_windows` | habit, chat, VOD target schemas | durable memory, private history chat, account-linked paid history from manual lookup |
| **[FR-§8.1-058]** Layer 2 | `player_match_reports`, `reviewed_moments`, `coaching_findings`, `coaching_claims`, `claim_evidence_refs`, optional summary `finding_evidence_refs`, `report_quality_checks` | chat answer schema, VOD observation schema | `coach_knowledge_chunks`, `coach_chat_messages`, VOD assets |
| **[FR-§8.1-059]** Layer 2.5 | `subscription_entitlements`, `usage_events`, `report_entitlement_snapshots` | credit ledger schema, billing event schema, share-link schema | Stripe billing records, VOD credit ledger, chat, share links unless sharing explicitly ships |
| **[FR-§8.1-060]** Layer 3 | `replay_assets`, `replay_render_jobs`, `vod_assets`, `vod_analysis_jobs`, `vod_segments`, render environment/worker health if needed, VOD consent-specific fields | full-game VOD schema, native local logs | persistent memory writes unless Layer 4 active; broad chat chunks |
| **[FR-§8.1-061]** Layer 4 | `mistake_patterns`, `mistake_pattern_occurrences`, `practice_habits`, `habit_attempts`, `user_feedback_on_findings` | chat memory citations | paid credits unless Layer 5 active; native local capture |

The schema below shows the target direction, but implementation should follow this cut. Reports may denormalize findings for rendering, but first-class `coaching_findings`, `coaching_claims`, `evidence_items`, and claim-level evidence refs should exist from the MVP.

Layering rule:

- **[FR-§8.1-035]** Layers 1/2 should create only the core tables listed above plus any existing privacy/consent scaffolding needed for launch surfaces.
- **[FR-§8.1-036]** Layer 1/2 Coach Cards may include a primary next-game habit inside `report_payload_json`; persistent `practice_habits` and `habit_attempts` wait until Layer 4.
- **[FR-§8.1-037]** Future table shapes may live as shared schema stubs or documented target shapes, but should not become production migrations until their layer begins.
- **[FR-§8.1-038]** VOD/replay-compatible nullable fields on `evidence_items`, `coaching_claims`, and `coaching_findings` are allowed in the MVP because they prevent later rewrites; production `replay_assets`, `replay_render_jobs`, `vod_assets`, `vod_analysis_jobs`, and `vod_segments` migrations begin only when Layer 3 VOD/replay work begins.
- **[FR-§8.1-039]** Chat-compatible citation schemas are allowed in `packages/coaching-schema`; minimal `coach_chat_threads`, `coach_chat_messages`, and source-scoped knowledge chunks begin only when Layer 6 controlled follow-up begins, then expand in Layer 10.
- **[FR-§8.1-040]** Local-log schemas may be documented early, but native/local capture device tables, `local_log_sessions`, `local_log_batches`, and `local_log_summaries` wait until the optional native/local capture layer.
- **[FR-§8.1-041]** Tenant isolation is explicit even if the first consumer version uses `tenant_id = user_id`. All private source, report, evidence, memory, VOD, chat, and storage tables should carry `tenant_id` or join through a tenant-scoped parent so retrieval and deletion never depend on prompts alone.
- **[FR-§8.1-042]** Manual Riot ID lookup must not create a durable ownership relationship. It may create an expiring preview session or a `user_riot_account_link` with `verification_level=manual_preview`, `durable_features_allowed=false`, and short retention. Production saved account features require `rso_verified` or an approved equivalent verification level.
- **[FR-§8.1-043]** Manual-preview `user_match_subjects` must set `ownership_verified=false`, `memory_allowed=false`, `private_chat_allowed=false`, and `share_profile_allowed=false`. These flags may change only through RSO or another approved ownership-verification flow.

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

- **[FR-§8.1-044]** Do not make embedded report JSON the primary store for findings. `player_match_reports.report_payload_json` can denormalize findings for fast rendering, but published findings should have stable `coaching_findings.id` values.
- **[FR-§8.1-045]** Do not treat a finding-level support label as sufficient proof for all prose inside the finding. Store `coaching_claims` and claim-level evidence refs so every major assertion can be audited.
- **[FR-§8.1-046]** Do not publish or memory-promote findings that have not passed finding-level quality checks. `limited_data` findings may render with limitations, but they should not become active patterns unless later evidence satisfies promotion rules.
- **[FR-§8.1-047]** Do not split VOD-sourced findings into a separate canonical table. VOD segment observations can remain segment artifacts, but publishable coaching claims should be stored in `coaching_claims` under `coaching_findings` and linked to `evidence_items`.
- **[FR-§8.1-048]** Do not store local logs as one large `event_log_json` blob. Local logs should be sessioned, batched, checksummed, summarized, and linked to matches after completion.
- **[FR-§8.1-049]** Store raw Riot snapshots by hash and never overwrite earlier snapshots. If Riot data changes on refetch, create a new snapshot and update the match's latest snapshot pointer.
- **[FR-§8.1-050]** Add embedding columns only with `embedding_model`, `embedding_dim`, `chunk_schema_version`, and `source_hash`, and only after the retrieval model choice is made.

Raw, normalized, derived, and generated boundaries:

- **[FR-§8.1-051]** `riot_raw_snapshots` store immutable external inputs: match detail, timeline, endpoint, route, fetch time, payload hash, and parser version.
- **[FR-§8.1-052]** `matches` and `match_participants` store only normalized facts needed for UI lists, filters, joins, idempotency, and common heuristics.
- **[FR-§8.1-053]** Derived metrics, such as CS phase metrics, death-before-objective windows, gold-spend windows, and build/rune evaluations, are first-class reproducible analysis artifacts with a metric key, schema version, input digest, source lineage, deletion status, retrieval eligibility, and computed payload.
- **[FR-§8.1-054]** `evidence_items` are user-facing citation targets, not raw data dumps. They point to a raw snapshot path, derived metric, report section, VOD segment, local-log window, or mistake pattern.
- **[FR-§8.1-055]** `player_match_reports` are generated publication artifacts with schema/generator versions, input digest, quality status, and revision links. Do not overwrite published reports in place; create a new revision when VOD or local-log evidence arrives.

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

- **[FR-§8.2-001]** `vod_confirmed`: visually observed in reviewed footage. Use only for claims the footage actually supports. Replay-rendered world/spectator VOD can support visible world state, positioning, wave state, spacing, target selection, and visible actions; uploaded player-POV VOD is required for camera-awareness, screen-attention, cursor-visible mechanics, and UI-visible claims.
- **[FR-§8.2-002]** `timeline_supported`: strongly supported by Riot timeline/match data. Use for event timing, objective sequencing, deaths, item completion timing, CS windows, and gold/XP swings.
- **[FR-§8.2-003]** `local_log_supported`: strengthened by optional local log data. Use when local timestamps, active player state, items, level, or event logs make a timing or state claim more precise.
- **[FR-§8.2-004]** `stat_inferred`: plausible but not fully confirmed without VOD. Use only when the report also names what evidence is missing.
- **[FR-§8.2-005]** `knowledge_based`: based on champion/matchup/team composition knowledge. Use for general matchup expectations, comp identity, and likely win-condition framing, not for claims about what the player actually saw or intended.
- **[FR-§8.2-006]** `limited_data`: an explicit support state for useful but incomplete claims or limitation claims. It cannot be used for critical findings or memory promotion.

**[FR-§8.2-044]** Legacy source-label names from review drafts must not be persisted or exposed. Rewrite them to the canonical `support_label` or `claim_support_label` enum before they enter schemas, migrations, prompts, fixtures, generated reports, or stored model artifacts; keep `source_type` for concrete origins such as `riot_timeline_event`, `derived_metric`, `vod_segment`, or `local_log_window`.

Support-label enforcement:

- **[FR-§8.2-007]** `vod_confirmed` requires at least one primary evidence item with `source_type` in `vod_segment` or `vod_observation` and a non-deleted source.
- **[FR-§8.2-008]** `timeline_supported` requires primary Riot match/timeline evidence or a derived metric that traces back to retained Riot snapshots.
- **[FR-§8.2-009]** `local_log_supported` requires primary local-log window or summary evidence from a finalized post-game source.
- **[FR-§8.2-010]** `stat_inferred` requires a limitation claim naming the missing evidence.
- **[FR-§8.2-011]** `knowledge_based` cannot be used for a match-specific claim that says what happened.
- **[FR-§8.2-012]** `limited_data` cannot be memory-promoted and cannot be used for critical findings.

Evidence scope:

- **[FR-§8.2-013]** `timeline`: Riot match/timeline facts.
- **[FR-§8.2-014]** `derived_metric`: reproducible metrics such as CS windows, death/objective timing, gold spend, or phase deltas.
- **[FR-§8.2-015]** `replay_world_vod`: replay-rendered or spectator-style footage that can confirm world state and visible actions, but not original player camera attention.
- **[FR-§8.2-016]** `replay_player_fog_vod`: replay-rendered evidence constrained to what was visible to the player or team where technically possible.
- **[FR-§8.2-017]** `uploaded_player_pov_vod`: player-perspective recording; may support camera, screen, cursor, and UI-visible claims when the recording shows them.
- **[FR-§8.2-018]** `local_log`: post-game local state/timing evidence.
- **[FR-§8.2-019]** `knowledge`: champion, matchup, rank, team composition, and general game-knowledge context.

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

- **[FR-§8.2-020]** Every major finding must have one visible evidence affordance.
- **[FR-§8.2-021]** Do not attach citation badges to every sentence.
- **[FR-§8.2-022]** The report verdict may cite evidence groups instead of every underlying event.
- **[FR-§8.2-023]** Confidence should be shown as plain language first: Strong, Medium, or Tentative.
- **[FR-§8.2-024]** Numeric confidence can appear in a tooltip or advanced detail.
- **[FR-§8.2-025]** If VOD or local logs are missing, disclose the limitation before presenting findings that depend on those sources.
- **[FR-§8.2-026]** Missing-evidence disclosures should stand on their own before any upgrade CTA. Example: "This review can see the death timing and objective outcome, but not your exact spacing or wave state. Upload VOD to confirm the moment visually."
- **[FR-§8.2-027]** Evidence drawers should answer "why does the coach believe this?" without becoming raw data dumps.

Evidence drawer contents:

- **[FR-§8.2-028]** Main evidence summary.
- **[FR-§8.2-029]** Timeline events.
- **[FR-§8.2-030]** VOD clip, if available.
- **[FR-§8.2-031]** Local log facts, if available.
- **[FR-§8.2-032]** Stat comparison, if relevant.
- **[FR-§8.2-033]** "What I can't confirm" note.
- **[FR-§8.2-034]** Confidence label.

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

- **[FR-§8.2-035]** Every major finding must answer: what happened, why it mattered, what to do differently or repeat, what evidence supports it, and what habit or cue should carry into the next game.
- **[FR-§8.2-036]** A major finding must include at least one direct evidence item and may include additional inferential evidence.
- **[FR-§8.2-037]** Timeline-only findings can ship before VOD exists if they restrict claims to what Riot match/timeline data supports, label missing visual evidence plainly, and avoid wave-state, spacing, target-selection, cooldown-trading, camera-awareness, intent, or mechanics claims unless those claims are confirmed later by compatible evidence.
- **[FR-§8.2-038]** Replay-rendered world VOD may upgrade wave-state, spacing, positioning, and visible-action claims, but it does not upgrade camera-awareness, original screen attention, cursor behavior, comms, or intent claims.
- **[FR-§8.2-039]** `what_happened` should describe only observable or strongly supported facts.
- **[FR-§8.2-040]** `why_it_matters` may include coaching interpretation, but it must separate known facts from inferred consequences.
- **[FR-§8.2-041]** `better_play` must be a concrete alternative the player could practice in a later game. For positive findings, this field should become the repeatable behavior to keep using.
- **[FR-§8.2-042]** `unknown` must be filled when the system lacks VOD, local logs, comms, camera view, or hidden enemy information that would materially change the answer.
- **[FR-§8.2-043]** Confidence should combine evidence strength, data completeness, role/rank specificity, and whether the claim matches repeated patterns. Low-confidence findings can be shown only as minor or limited-data coaching, not as critical claims.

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

- **[FR-§8.3-001]** Data receipt: what evidence was used and what was missing.
- **[FR-§8.3-002]** Coach verdict: the main interpretation of the match.
- **[FR-§8.3-003]** One primary next-game habit.
- **[FR-§8.3-004]** Reviewed moment timestamp/window.
- **[FR-§8.3-005]** What happened.
- **[FR-§8.3-006]** Why it mattered.
- **[FR-§8.3-007]** Better play.
- **[FR-§8.3-008]** One positive behavior to repeat.
- **[FR-§8.3-009]** Evidence drawer.
- **[FR-§8.3-010]** Support label, confidence, and known-vs-inferred limits.

Layer 2 Coach Card minimum pass contract:

- **[FR-§8.3-011]** `analysis_level = timeline_only`.
- **[FR-§8.3-012]** Exactly one reviewed moment.
- **[FR-§8.3-013]** Exactly one primary finding.
- **[FR-§8.3-014]** Exactly one primary next-game habit.
- **[FR-§8.3-015]** Positive behavior status is `evidenced` or `conservative_evidence_backed`.
- **[FR-§8.3-016]** Every match-specific claim has at least one evidence ref.
- **[FR-§8.3-017]** Every claim passes the source/claim compatibility matrix.
- **[FR-§8.3-018]** VOD-required claim classes are absent, downgraded, blocked, or explicitly listed as unknown.
- **[FR-§8.3-019]** The habit has cue, action, duration, success metric, and future evidence requirement.
- **[FR-§8.3-020]** The final prose contains no uncited facts that were not present in deterministic candidate claims, derived metrics, or validated evidence items.

If no evidenced or conservative evidence-backed positive behavior can be found, the output may publish only as `limited_data`, not `pass`.

Layer 2 generation and evaluation contract:

1. **[FR-§8.3-021]** Build a compact source receipt from retained Riot match detail, Riot timeline, derived metrics, target participant, role, champion, rank band, and missing sources.
2. **[FR-§8.3-022]** Generate deterministic candidate claims before any synthesis call. Allowed Layer 2 claim classes are death timing, objective timing, death-before-objective window, item/gold spend timing where derivable, CS phase windows, player role/champion/rank context, objective participation/timing, and conservative habit cues tied to observable future metrics.
3. **[FR-§8.3-023]** Reject candidate claims that require visual or hidden information: wave state, exact spacing, positioning, target selection, mechanics, cooldown trading, camera/map awareness, player intent, teammate intent, enemy intent, comms, or what the player saw in fog.
4. **[FR-§8.3-024]** Call the model only with the source receipt, candidate claims, role/rank context, and explicit unknowns. The model may select, explain, and phrase coaching, but it may not invent new match facts.
5. **[FR-§8.3-025]** Require prompt templates to restate allowed claim classes, forbidden visual/hidden-information claims, required unknowns, and the rule that final prose may use only candidate claims and cited evidence.
6. **[FR-§8.3-026]** Validate the structured output with JSON Schema/Pydantic, then run claim/evidence compatibility, hidden-information, actionability, positive-evidence, one-habit, and final prose gates.
7. **[FR-§8.3-027]** Publish only if the final Coach Card references durable `coaching_findings`, `coaching_claims`, `evidence_items`, and `claim_evidence_refs`. Otherwise mark `needs_revision`, `limited_data`, or `fail`.

Full reports may include:

- **[FR-§8.3-028]** Match summary.
- **[FR-§8.3-029]** Win condition read and role job.
- **[FR-§8.3-030]** Top high-impact coaching moments.
- **[FR-§8.3-031]** Practice plan for next games.
- **[FR-§8.3-032]** Detailed shelves:
  - **[FR-§8.3-033]** CS/min tracker by phase and compared against player history.
  - **[FR-§8.3-034]** Build path review, only when it materially affects the reviewed moment or game plan.
  - **[FR-§8.3-035]** Rune setup review, only when it materially affects the reviewed moment or game plan.
  - **[FR-§8.3-036]** Matchup overview.
  - **[FR-§8.3-037]** Lane/jungle pathing review where applicable.
  - **[FR-§8.3-038]** Timeline of major turning points.
  - **[FR-§8.3-039]** Category breakdown.
  - **[FR-§8.3-040]** Role/champion-specific advice.
  - **[FR-§8.3-041]** Optional VOD clips/evidence.

Report composition rules:

- **[FR-§8.3-042]** Every Coach Card and report should open with the one highest-value coaching priority before showing secondary findings.
- **[FR-§8.3-043]** The findings section should be grouped into priority tiers: primary focus, supporting findings, positives to repeat, and lower-priority notes.
- **[FR-§8.3-044]** A report should not render every available module if the data is weak. Missing modules should be replaced by a short limitation note only when the omission would otherwise confuse the user.
- **[FR-§8.3-045]** Free and Core reports should favor fewer, clearer findings over exhaustive coverage. Pro/VOD reports may be deep, but the first screen must still make the primary next-game habit obvious.
- **[FR-§8.3-046]** Each report should include a `data_limitations` block that names unavailable evidence such as no VOD, no local logs, missing timeline, uncertain role, or insufficient recent match history.
- **[FR-§8.3-047]** The first screen should read like a coach note, not a metrics dashboard.
- **[FR-§8.3-048]** Dense metrics belong in supporting shelves unless they directly explain the verdict.
- **[FR-§8.3-049]** Category tabs and filters should not be the main reading path for a single match report.
- **[FR-§8.3-050]** The user should be able to answer three questions within 20 seconds: what was the main verdict, what should I do differently next game, and what evidence supports it?

### 8.4 Mistake Memory Model

The product should not treat each report as isolated. It should convert repeated findings into persistent player patterns.

Pattern examples:

- **[FR-§8.4-001]** `top_reset_or_hover_before_objective`
- **[FR-§8.4-002]** `top_trade_after_cooldown_check`
- **[FR-§8.4-003]** `jungle_reset_before_spawn_timer`
- **[FR-§8.4-004]** `jungle_check_lane_priority_before_crossing_river`
- **[FR-§8.4-005]** `mid_reset_before_objective_timer`
- **[FR-§8.4-006]** `mid_push_or_reset_before_roam`
- **[FR-§8.4-007]** `adc_reset_before_objective`
- **[FR-§8.4-008]** `adc_trade_only_with_support_sync`
- **[FR-§8.4-009]** `adc_wait_for_threat_before_damage_window`
- **[FR-§8.4-010]** `support_sync_reset_or_roam_timer`
- **[FR-§8.4-011]** `support_setup_vision_before_objective`
- **[FR-§8.4-012]** `support_choose_peel_or_engage_before_fight`
- **[FR-§8.4-013]** `top_enter_fight_after_team_ready`
- **[FR-§8.4-014]** `adc_play_front_to_back_until_threat_spent`

Pattern lifecycle:

1. **[FR-§8.4-015]** A report or VOD review creates one or more evidence-backed `coaching_claims` inside a durable finding.
2. **[FR-§8.4-016]** Memory promotion evaluates claim-level support labels, evidence refs, source lifecycle status, subject verification, and finding quality.
3. **[FR-§8.4-017]** The finding or claim is mapped to a normalized `pattern_key`.
4. **[FR-§8.4-018]** The finding is matched by role, champion, queue type, rank band, evidence strength, and game context before it updates an existing pattern.
5. **[FR-§8.4-019]** If the pattern already exists, attach evidence and update weighted occurrence count, confidence, last seen time, and promotion score.
6. **[FR-§8.4-020]** If the pattern repeats enough with sufficient evidence, promote it to an active improvement theme.
7. **[FR-§8.4-021]** Generate or update a `practice_habit`.
8. **[FR-§8.4-022]** Track whether the player improves, regresses, or lacks enough later evidence to judge.

Pattern severity should consider:

- **[FR-§8.4-023]** Frequency.
- **[FR-§8.4-024]** Match impact.
- **[FR-§8.4-025]** Rank relevance.
- **[FR-§8.4-026]** Whether the same mistake appears across multiple champions.
- **[FR-§8.4-027]** Whether the mistake is easy to practice.
- **[FR-§8.4-028]** Evidence strength and support label.
- **[FR-§8.4-029]** Recency, with older occurrences decaying unless the pattern returns.
- **[FR-§8.4-030]** Whether the pattern appears in the same role/champion context or only as a loose cross-role theme.

Promotion rules:

- **[FR-§8.4-031]** Do not promote a pattern from a single game unless it is a critical `vod_confirmed` issue with an obvious practice cue.
- **[FR-§8.4-032]** Default promotion threshold: 3 weighted occurrences in the last 10 ranked games for the same role or champion family.
- **[FR-§8.4-033]** Strong `vod_confirmed` or `local_log_supported` findings count more than `stat_inferred` findings.
- **[FR-§8.4-034]** `stat_inferred` findings require either repeated timeline support or VOD confirmation before becoming an active focus habit.
- **[FR-§8.4-035]** `limited_data` findings can contribute only as weak supporting context. They cannot by themselves promote an active mistake pattern or positive strength pattern.
- **[FR-§8.4-036]** Manual-preview subjects are not memory-eligible. A mistake pattern occurrence requires a verified account subject unless an explicitly approved non-RSO ownership-verification model exists.
- **[FR-§8.4-037]** Cross-role aggregation should create broad themes only when the behavior is truly transferable, such as dying before objectives or recalling late, and should not merge unrelated role-specific mistakes.
- **[FR-§8.4-038]** Positive patterns should use the same evidence discipline as mistake patterns. A strength is promoted only when the player repeatedly performs a useful, game-relevant behavior.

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

- **[FR-§8.4-039]** `watchlist_pattern`: weighted score >= 1.40, at least 2 unique matches in the last 10 ranked games, and at least 1 occurrence `timeline_supported` or better.
- **[FR-§8.4-040]** `active_pattern`: weighted score >= 2.20, at least 3 eligible occurrences in the last 10 ranked games, at least 2 `timeline_supported`-or-better occurrences or 1 VOD/local occurrence plus 1 timeline occurrence, `stat_inferred` contribution <= 0.50, and limited-data contribution <= 0.30.
- **[FR-§8.4-041]** `current_focus_habit`: active pattern plus highest habit-cluster priority, observable next-three-games success metric, last seen within the last 5 ranked games, and no unresolved `wrong` dispute on the primary evidence.
- **[FR-§8.4-042]** `one_game_focus_habit`: allowed from a single critical `vod_confirmed` issue with an obvious practice cue, but it must not be labeled a recurring pattern and expires after the next 3 ranked games unless repeated.
- **[FR-§8.4-043]** `positive_strength_pattern`: weighted score >= 2.40, at least 3 eligible positive occurrences, at least 2 `timeline_supported`/VOD/local occurrences, and each occurrence has an evidence-backed repeatable cue.

Source deletion rules:

- **[FR-§8.4-044]** When a source report, VOD, local log, or match is deleted, mark sourced occurrences as deleted, retrieval-disable related chunks immediately, recalculate pattern scores, and archive or downgrade active habits that no longer meet threshold.
- **[FR-§8.4-045]** Do not leave orphaned memory evidence after source deletion.
- **[FR-§8.4-046]** Patterns may remain active only if independently supported by non-deleted, verified-subject occurrences.

Dispute rules:

- **[FR-§8.4-047]** `wrong` feedback sets occurrence weight to 0 and removes the occurrence from promotion.
- **[FR-§8.4-048]** `needs_video` caps occurrence weight at 0.25 and cannot be primary evidence for an active habit until confirmed.
- **[FR-§8.4-049]** `too_generic` can count only if the underlying claim passed evidence checks and should force regeneration of habit/prose.
- **[FR-§8.4-050]** `not_actionable` may remain watchlist context but cannot create a current focus habit until a measurable cue exists.
- **[FR-§8.4-051]** `useful` can add a small confidence bonus, capped, but never overrides weak evidence.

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

- **[FR-§8.5-001]** One primary habit.
- **[FR-§8.5-002]** One optional secondary habit only when the review is deep enough and the secondary does not compete with the primary.
- **[FR-§8.5-003]** One positive behavior to keep repeating.

`limited_data` reports should still search for a positive behavior, but they may instead state that available evidence did not support an honest positive. They must keep a conservative measurable habit or fail.

Habit attempt statuses:

- **[FR-§8.5-004]** `not_observed`: the cue did not appear in the later match.
- **[FR-§8.5-005]** `succeeded`: the cue appeared and the player handled it correctly.
- **[FR-§8.5-006]** `repeated`: the same mistake happened again.
- **[FR-§8.5-007]** `unclear`: available evidence is too weak to judge.
- **[FR-§8.5-008]** `needs_vod`: timeline data suggests the cue appeared, but VOD is needed to judge execution.
- **[FR-§8.5-009]** `graduated`: the habit improved across the intended window.
- **[FR-§8.5-010]** `regressed`: the habit returned after graduation.

Habit quality rules:

- **[FR-§8.5-011]** A habit must be observable in later matches so the system can judge progress.
- **[FR-§8.5-012]** A habit should be framed as a cue and action, not as a vague goal like "play safer".
- **[FR-§8.5-013]** The primary habit should usually come from the strongest active pattern, not from a one-off finding. The exception is a critical `vod_confirmed` issue with an obvious practice cue.
- **[FR-§8.5-014]** If a report has limited data, the habit should be conservative and measurable, such as reset timing, ward timing, CS retention, or deaths before objectives.
- **[FR-§8.5-015]** Positive behaviors should be stated as repeatable strengths with evidence, not generic encouragement.

Primary habit selection must operate on habit clusters, not isolated notes. For deep reviews, findings should first cluster into candidate habits such as `reset_before_objectives`, `safe_damage_windows`, `farm_after_lane`, `fight_entry_discipline`, `side_lane_assignment`, and `vision_before_objectives`. Only the highest-scoring cluster becomes the primary habit. Other clusters may appear as supporting notes, but must not compete with the first-screen habit.

Habit cluster scoring should consider the strongest finding in the cluster, the next three supporting findings, memory pattern score, future observability, current-focus continuity, and habit complexity. The primary habit must remain one concrete cue/action/success metric for the next three ranked games.

### 8.6 Coach Chat Knowledge Model

Higher-tier chat must use a retrieval layer over reviewed games instead of answering from vague memory.

Knowledge chunks should be created from:

- **[FR-§8.6-001]** Match reports.
- **[FR-§8.6-002]** Individual coaching findings.
- **[FR-§8.6-003]** `evidence_items` rows.
- **[FR-§8.6-004]** Riot match and timeline summaries.
- **[FR-§8.6-005]** Local game log summaries.
- **[FR-§8.6-006]** VOD segment observations and summaries.
- **[FR-§8.6-007]** Active mistake/strength patterns.
- **[FR-§8.6-008]** User feedback on whether prior findings were useful or accurate.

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

- **[FR-§8.6-009]** Every answer should use a structured `coach_chat_answer.v1` payload:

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

- **[FR-§8.6-010]** The response payload should separate `answer`, `evidence`, `inferences`, `limits`, `confidence`, and `practice_habit`.
- **[FR-§8.6-011]** Chat answers must be stored as structured answer claims plus citations before the assistant message is finalized. A match-specific chat answer without validated citations fails validation and is not stored.
- **[FR-§8.6-012]** If the user asks why something happened and only timeline data exists, the bot may explain timing and likely consequence, but it must not claim wave state, intent, camera awareness, or enemy tracking unless those were reviewed.
- **[FR-§8.6-013]** If evidence is insufficient, the bot should answer with the best supported partial explanation and name the missing evidence rather than hallucinating a complete coach narrative.
- **[FR-§8.6-014]** Chat should retrieve recurring mistake and positive-pattern context only after retrieving match-specific evidence, so longitudinal memory supports the answer without replacing the reviewed game facts.

Blocking chat checks:

- **[FR-§8.6-015]** Active-match lockout.
- **[FR-§8.6-016]** Tenant/user scope.
- **[FR-§8.6-017]** Source deletion status.
- **[FR-§8.6-018]** Scope resolved before retrieval.
- **[FR-§8.6-019]** Match-specific claims cited.
- **[FR-§8.6-020]** Hidden-information claims blocked.
- **[FR-§8.6-021]** Teammate/opponent intent blocked.
- **[FR-§8.6-022]** Generic League knowledge cannot be the primary answer to a reviewed-game question.
- **[FR-§8.6-023]** Live tactical help refused.
- **[FR-§8.6-024]** Known/inferred/unknown fields present for every coaching inference.

Hidden-information rules:

- **[FR-§8.6-025]** The bot must not invent enemy comms, teammate intent, enemy intent, unseen jungle pathing, fog-of-war positions, unobserved cooldowns, unobserved ward placements, or unseen summoner spell usage.
- **[FR-§8.6-026]** If evidence is missing, the bot must say what is unknown and what evidence would be needed.
- **[FR-§8.6-027]** The bot must not answer active-game tactical questions or use live local-capture evidence to answer them.
- **[FR-§8.6-028]** The bot must not provide an MMR/ELO replacement, "true rank", public player score, or equivalent ranking.
- **[FR-§8.6-029]** Match-specific answers require citations; generic League knowledge must be labeled `knowledge_based` and must not be presented as something that happened in the reviewed match.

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

- **[FR-§8.6-030]** Mandatory `user_id` filter.
- **[FR-§8.6-031]** Mandatory source scope filter: match, selected matches, champion, role, or all reviewed games.
- **[FR-§8.6-032]** No retrieval from active local-capture sessions.
- **[FR-§8.6-033]** No retrieval from deleted reports, VODs, chats, logs, or share-revoked sources.
- **[FR-§8.6-034]** No cross-user chunks.
- **[FR-§8.6-035]** No uncited match-specific claims.
- **[FR-§8.6-036]** No `knowledge_based` label for claims that purport to describe what happened in a specific match.

---

## 9. Coaching Engine Design

### 9.1 Analysis Levels

Level 1: Stat summary

- **[FR-§9.1-001]** Basic metrics.
- **[FR-§9.1-002]** Comparisons to player baseline.
- **[FR-§9.1-003]** Obvious issues.
- **[FR-§9.1-004]** CS/min tracker by phase:
  - **[FR-§9.1-005]** 0-10 minutes.
  - **[FR-§9.1-006]** 10-15 minutes.
  - **[FR-§9.1-007]** 15-20 minutes.
  - **[FR-§9.1-008]** 20+ minutes.
- **[FR-§9.1-009]** Gold/min and gold conversion.
- **[FR-§9.1-010]** Vision score, ward placement, control ward usage, and sweep timing.
- **[FR-§9.1-011]** Damage share and damage taken in context of champion role.
- **[FR-§9.1-012]** Build and rune summary.
- **[FR-§9.1-013]** Matchup and team composition summary.

Level 2: Timeline inference

- **[FR-§9.1-014]** Death timing.
- **[FR-§9.1-015]** Objective timing.
- **[FR-§9.1-016]** Recall/item timing.
- **[FR-§9.1-017]** CS drop-offs.
- **[FR-§9.1-018]** Vision before objectives.
- **[FR-§9.1-019]** Gold/XP swing detection.
- **[FR-§9.1-020]** Build path optimization:
  - **[FR-§9.1-021]** First component timing.
  - **[FR-§9.1-022]** Mythic/core item equivalent completion timing, depending on current item system.
  - **[FR-§9.1-023]** Defensive item timing.
  - **[FR-§9.1-024]** Anti-heal, armor penetration, magic penetration, cleanse/QSS-style tech choices where relevant.
  - **[FR-§9.1-025]** Whether the build answered the enemy team composition and lane matchup.
- **[FR-§9.1-026]** Rune optimization:
  - **[FR-§9.1-027]** Keystone fit for matchup and role.
  - **[FR-§9.1-028]** Secondary tree value.
  - **[FR-§9.1-029]** Shard/stat choice.
  - **[FR-§9.1-030]** Whether rune choices matched intended lane plan and teamfight role.
- **[FR-§9.1-031]** Win condition analysis:
  - **[FR-§9.1-032]** Which team scales.
  - **[FR-§9.1-033]** Which lanes have priority.
  - **[FR-§9.1-034]** Which champion needs resources.
  - **[FR-§9.1-035]** Whether the player played toward the right side of the map.
- **[FR-§9.1-036]** Matchup tips generated after the game:
  - **[FR-§9.1-037]** Expected lane pattern.
  - **[FR-§9.1-038]** Level 1-3 plan.
  - **[FR-§9.1-039]** Key cooldowns.
  - **[FR-§9.1-040]** Trade windows.
  - **[FR-§9.1-041]** Wave plan.
  - **[FR-§9.1-042]** Recall timing.

Level 3: Local log enrichment

- **[FR-§9.1-043]** More exact player state over time.
- **[FR-§9.1-044]** Item and stat state around fights.
- **[FR-§9.1-045]** Better reconstruction of spikes and windows.
- **[FR-§9.1-046]** More precise jungle clear timing and route reconstruction.
- **[FR-§9.1-047]** More precise level-up, item-spend, and reset-window analysis.
- **[FR-§9.1-048]** Better objective setup review from local timestamps.

Level 4: VOD reasoning

- **[FR-§9.1-049]** Visual lane state.
- **[FR-§9.1-050]** Positioning.
- **[FR-§9.1-051]** Fight execution.
- **[FR-§9.1-052]** Camera/map awareness only from player-POV evidence or a future source that actually captures camera state; replay-rendered world VOD is not enough.
- **[FR-§9.1-053]** Mechanical vs decision-based mistakes.
- **[FR-§9.1-054]** Laning execution:
  - **[FR-§9.1-055]** Wave state before trades.
  - **[FR-§9.1-056]** Spacing relative to enemy threat range.
  - **[FR-§9.1-057]** Cooldown tracking.
  - **[FR-§9.1-058]** Level-up windows.
  - **[FR-§9.1-059]** Cheater recall, crash, freeze, slow push, and bounce opportunities.
  - **[FR-§9.1-060]** Roam and reset windows.
- **[FR-§9.1-061]** Jungle execution:
  - **[FR-§9.1-062]** Clear efficiency.
  - **[FR-§9.1-063]** Pathing toward correct lane.
  - **[FR-§9.1-064]** Lane priority recognition.
  - **[FR-§9.1-065]** Tracking enemy jungle from visible information.
  - **[FR-§9.1-066]** Invade, countergank, hover, and objective sequencing.
- **[FR-§9.1-067]** Teamfight execution:
  - **[FR-§9.1-068]** Threat assessment.
  - **[FR-§9.1-069]** Target selection.
  - **[FR-§9.1-070]** Peel vs dive responsibility.
  - **[FR-§9.1-071]** Front-to-back vs flank execution.
  - **[FR-§9.1-072]** Cooldown and summoner spell usage.
- **[FR-§9.1-073]** Macro execution:
  - **[FR-§9.1-074]** Side-lane assignment.
  - **[FR-§9.1-075]** Baron/dragon setup.
  - **[FR-§9.1-076]** Vision line creation.
  - **[FR-§9.1-077]** Reset discipline.
  - **[FR-§9.1-078]** How well the player followed the game win condition.

### 9.2 Finding Prioritization

The coach should not return 40 tiny issues.

Rank findings by:

- **[FR-§9.2-001]** Game impact.
- **[FR-§9.2-002]** Repeatability.
- **[FR-§9.2-003]** Teachability.
- **[FR-§9.2-004]** User tier/rank.
- **[FR-§9.2-005]** Confidence.
- **[FR-§9.2-006]** Whether it connects to a known long-term pattern.
- **[FR-§9.2-007]** Whether the user can practice the alternative in the next 1 to 3 games.

Prioritization algorithm:

1. **[FR-§9.2-008]** Exclude any candidate with missing primary evidence, unsupported VOD-required claims, hidden-information claims, teammate/opponent intent claims, no better-play alternative, an unobservable habit, role/rank mismatch, or non-pass finding quality.
2. **[FR-§9.2-009]** Score remaining findings with this default weighting: `0.30 impact + 0.20 evidence + 0.15 habitability + 0.15 pattern + 0.10 role_rank_fit + 0.05 teachability + 0.05 specificity - 0.10 cognitive_load - 0.25 unsupported_claim_penalty`.
3. **[FR-§9.2-010]** Set `unsupported_claim_penalty = 1.0` for any claim that survived only as `limited_data`; those findings cannot become primary.
4. **[FR-§9.2-011]** Cluster findings into habit candidates before choosing the primary habit.
5. **[FR-§9.2-012]** Score habit clusters using max finding priority, top supporting findings, memory pattern score, observability, current-focus continuity, and complexity penalty.
6. **[FR-§9.2-013]** Select exactly one primary habit cluster.
7. **[FR-§9.2-014]** Select the clearest, highest-evidence finding in that cluster as the primary Coach Card moment.

Default report cap:

- **[FR-§9.2-015]** Free: 1 primary finding plus one positive behavior; any additional notes are optional and should not dilute the first habit.
- **[FR-§9.2-016]** Core Habit Coach: 3 to 6 findings where evidence supports them, with one primary habit still dominant.
- **[FR-§9.2-017]** Local-log enriched: 8 to 14 findings.
- **[FR-§9.2-018]** Selected-moment Pro/VOD: one primary clip-linked Coach Card plus a few supporting notes that do not compete with the habit.
- **[FR-§9.2-019]** Full-game Pro/VOD, once Layer 9 exists: 10 to 25 findings, grouped by category and timeline.

Report caps are maximums, not targets. A report with 4 excellent findings and one clear habit is better than a report padded to the cap.

Tier caps do not override quality gates. A Free report can pass with one major finding, one positive, and one habit; a Pro/VOD report can fail if its extra depth lacks evidence, priorities, or a clear habit.

Prioritization must avoid two failure modes:

- **[FR-§9.2-020]** Generic report bloat: too many low-value notes.
- **[FR-§9.2-021]** False precision: overexplaining things the system cannot prove.

Every top finding should pass this test:

```text
Can the user understand the mistake, see why it mattered, and know what to do differently next game?
```

Depth structure for deeper Pro/VOD scopes:

- **[FR-§9.2-022]** Primary focus: 1 to 2 decisive findings that shaped the game or connect to the active habit.
- **[FR-§9.2-023]** Supporting review: categorized findings for lane, jungle, objective, teamfight, macro, or mechanics.
- **[FR-§9.2-024]** Positives to repeat: 2 to 4 evidenced strengths or correct decisions.
- **[FR-§9.2-025]** Notes archive: lower-priority findings that are searchable and clip-linked but do not compete with the next-game habit.

For selected-moment VOD, this depth structure collapses to one primary clip-linked Coach Card plus supporting notes only when they clarify the same habit.

### 9.3 Positive Feedback

Every `pass` report should include positives. `limited_data` reports should search for positives, but must mark the limitation instead of inventing praise when the evidence does not support a positive observation.

Positive categories:

- **[FR-§9.3-001]** Correct wave crash.
- **[FR-§9.3-002]** Good reset timing.
- **[FR-§9.3-003]** Strong objective setup.
- **[FR-§9.3-004]** Smart disengage.
- **[FR-§9.3-005]** Good teamfight positioning.
- **[FR-§9.3-006]** Good trading pattern.
- **[FR-§9.3-007]** Good side-lane pressure.
- **[FR-§9.3-008]** Good vision habit.
- **[FR-§9.3-009]** Good build adaptation.
- **[FR-§9.3-010]** Good rune selection for matchup.
- **[FR-§9.3-011]** Good jungle pathing toward the correct lane.
- **[FR-§9.3-012]** Good tracking or danger ping timing.
- **[FR-§9.3-013]** Good win condition execution.

The goal is not just criticism. The product should teach players what to repeat.

Positive findings must follow the same coaching standard as negative findings:

- **[FR-§9.3-014]** Identify the exact behavior.
- **[FR-§9.3-015]** Explain why it created value in that match.
- **[FR-§9.3-016]** Cite evidence or a timestamp when possible.
- **[FR-§9.3-017]** Convert repeated positives into strength patterns.
- **[FR-§9.3-018]** Tell the user when to repeat the behavior, not merely that it was good.

Avoid hollow praise such as "good job farming" unless the report can show the window, benchmark, game context, and why the farming choice was correct.

Positive behavior decision tree:

1. **[FR-§9.3-019]** Search for a positive behavior in the reviewed moment.
2. **[FR-§9.3-020]** If none exists, search same-match positives with evidence, such as stable early CS relative to baseline, no early deaths before the first objective, timely reset/item completion, objective participation without dying, or farm recovery after a bad early event.
3. **[FR-§9.3-021]** If a supported behavior exists, publish it as `positive_behavior.status = conservative_evidence_backed` with plain limits.
4. **[FR-§9.3-022]** If no evidenced positive exists, publish only as `limited_data`; do not force praise to satisfy a pass gate.

### 9.4 Rank-Aware Coaching

Reports should adjust expectations by skill band:

- **[FR-§9.4-001]** Iron/Bronze/Silver: focus on simple recurring habits.
- **[FR-§9.4-002]** Gold/Platinum: add tempo, resets, objective setup, side-lane decisions.
- **[FR-§9.4-003]** Emerald/Diamond: add matchup detail, wave manipulation, jungle tracking, fight selection.
- **[FR-§9.4-004]** Master+: add small timing windows, comp identity, pressure conversion, high-confidence VOD-specific critique.

MVP rank focus:

- **[FR-§9.4-005]** The first coaching-quality target should be Gold through Emerald ranked solo queue, matching the initial ADC/bot carry segment.
- **[FR-§9.4-006]** Early reports may support all roles at a basic level, but the first high-quality heuristics, examples, quality gates, and report UI should focus on ADC/bot carry. Jungle becomes the second role after the reviewed-moment loop proves quality.
- **[FR-§9.4-007]** Master+ specificity should be explicitly marked as limited until VOD reasoning, high-quality matchup knowledge, and local-log timing are strong enough to avoid shallow advice.

### 9.5 Role-Specific Coaching Depth

The product must adapt coaching content to the user's role and payment tier.

Top lane:

- **[FR-§9.5-001]** Matchup identity: weak side, strong side, scaling, split-push, front-line, or carry.
- **[FR-§9.5-002]** Wave control: when to freeze, slow push, crash, proxy, or bounce.
- **[FR-§9.5-003]** Trading windows based on cooldowns, level spikes, item components, and minion waves.
- **[FR-§9.5-004]** Recall timing and teleport usage.
- **[FR-§9.5-005]** Side-lane assignments and pressure conversion.
- **[FR-§9.5-006]** When to group vs when to keep side pressure.

Jungle:

- **[FR-§9.5-007]** First clear plan and whether it matched lane states.
- **[FR-§9.5-008]** Pathing toward the correct lane or win condition.
- **[FR-§9.5-009]** Clear efficiency and camp sequencing.
- **[FR-§9.5-010]** Tracking enemy jungle from visible information.
- **[FR-§9.5-011]** Gank selection and whether the gank served the game plan.
- **[FR-§9.5-012]** Covering, counterganking, invading, and objective sequencing.
- **[FR-§9.5-013]** Reset timing before dragon, grubs, herald, baron, and key item spikes.

Mid lane:

- **[FR-§9.5-014]** Lane priority and roam timing.
- **[FR-§9.5-015]** Wave manipulation before objectives and roams.
- **[FR-§9.5-016]** Trading around cooldowns and jungle proximity.
- **[FR-§9.5-017]** Fog-of-war pressure.
- **[FR-§9.5-018]** Side-lane transition after lane phase.
- **[FR-§9.5-019]** Whether the player connected to the correct skirmishes.

ADC / Bot carry:

- **[FR-§9.5-020]** CS/min and farm retention across lane, mid game, and late game.
- **[FR-§9.5-021]** Wave control with support matchup.
- **[FR-§9.5-022]** Trading discipline around cooldowns, range, and minion advantage.
- **[FR-§9.5-023]** Reset timing for components and objective fights.
- **[FR-§9.5-024]** Teamfight positioning, threat tracking, and damage windows.
- **[FR-§9.5-025]** Whether the player played to scale, pressure lane, or snowball correctly.

Support:

- **[FR-§9.5-026]** Lane pressure and trading pattern.
- **[FR-§9.5-027]** Roam timing after crashes and recalls.
- **[FR-§9.5-028]** Vision line quality.
- **[FR-§9.5-029]** Objective setup and denial.
- **[FR-§9.5-030]** Jungle pairing.
- **[FR-§9.5-031]** Engage, peel, disengage, and cooldown discipline.
- **[FR-§9.5-032]** Whether the support enabled the correct carry or map side.

Payment-tier behavior:

- **[FR-§9.5-033]** Free: surface only the highest-level role note.
- **[FR-§9.5-034]** Core: provide role/champion/matchup-specific stat and timeline coaching.
- **[FR-§9.5-035]** Local-log enriched: use local logs to refine timing, pathing, recall, and objective windows.
- **[FR-§9.5-036]** Pro/VOD: visually review execution in depth and provide timestamped role-specific corrections.

### 9.6 Coaching Content Modules

Each generated report should draw from these modules depending on available data and subscription tier:

- **[FR-§9.6-001]** CS/min and farming consistency.
- **[FR-§9.6-002]** Build path optimization.
- **[FR-§9.6-003]** Rune optimization.
- **[FR-§9.6-004]** Summoner spell value and usage.
- **[FR-§9.6-005]** Matchup tips.
- **[FR-§9.6-006]** Lane plan or jungle clear plan.
- **[FR-§9.6-007]** What lane/side to play toward.
- **[FR-§9.6-008]** Win condition identification.
- **[FR-§9.6-009]** Death review.
- **[FR-§9.6-010]** Objective setup review.
- **[FR-§9.6-011]** Vision review.
- **[FR-§9.6-012]** Recall and tempo review.
- **[FR-§9.6-013]** Teamfight review.
- **[FR-§9.6-014]** Positive reinforcement.
- **[FR-§9.6-015]** Next-game practice habits.

### 9.7 Mistake Memory Engine

The mistake memory engine turns isolated findings into a long-term coaching record.

Responsibilities:

- **[FR-§9.7-001]** Normalize findings into recurring pattern keys.
- **[FR-§9.7-002]** Track pattern frequency across matches.
- **[FR-§9.7-003]** Distinguish one-off mistakes from repeated habits.
- **[FR-§9.7-004]** Track positive patterns too, not only weaknesses.
- **[FR-§9.7-005]** Promote the highest-impact recurring issue into a current focus habit.
- **[FR-§9.7-006]** Measure whether the habit improves over later games.

Pattern detection examples:

Death before objective:

- **[FR-§9.7-007]** Finding occurs within 60 seconds before dragon, grubs, herald, or baron.
- **[FR-§9.7-008]** Team loses objective or loses setup pressure afterward.
- **[FR-§9.7-009]** Promote if it reaches 3 weighted occurrences in the last 10 ranked games, with at least 2 `timeline_supported` or better occurrences.

CS drop after lane:

- **[FR-§9.7-010]** CS/min is acceptable before 10 minutes but drops sharply after lane phase.
- **[FR-§9.7-011]** Often tied to poor side-lane assignment or ARAM mid grouping.
- **[FR-§9.7-012]** Promote when repeated across the same role/champion and when the system can distinguish it from short game duration, team-wide collapse, or deliberate grouping for objectives.

Wrong side pathing:

- **[FR-§9.7-013]** Jungler paths away from the strongest lane or most important objective.
- **[FR-§9.7-014]** VOD/local logs support that lane priority or matchup made another route stronger.
- **[FR-§9.7-015]** Promote only with VOD/local-log support or multiple `timeline_supported` cases where lane states, objective timing, and resource allocation make the alternative clear.

Positive pattern:

- **[FR-§9.7-016]** Player consistently resets early before objectives or creates strong side-lane pressure.
- **[FR-§9.7-017]** Reinforce so the user knows what to keep doing.

Pattern scoring:

- **[FR-§9.7-018]** Start every occurrence with a base weight from severity and impact.
- **[FR-§9.7-019]** Multiply by evidence strength: `vod_confirmed` and `local_log_supported` findings count more than `stat_inferred` findings.
- **[FR-§9.7-020]** Multiply by recency so fresh repeated mistakes matter more than stale ones.
- **[FR-§9.7-021]** Apply role/champion fit so same-role repetitions are more meaningful than unrelated cross-role events.
- **[FR-§9.7-022]** Cap `stat_inferred` contribution so weak evidence cannot promote a habit by volume alone.
- **[FR-§9.7-023]** Decay inactive patterns after enough clean games, and record "recent wins against the pattern" instead of deleting history.

Default occurrence weights and caps are defined in the Mistake Memory Model. The engine must apply those thresholds deterministically before a pattern can become watchlist, active, current focus, one-game focus, or positive strength. User feedback and source deletion must recalculate promotion scores before future reports or chat can cite the pattern as active memory.

Output:

- **[FR-§9.7-024]** Current focus habit.
- **[FR-§9.7-025]** Evidence from recent games.
- **[FR-§9.7-026]** Trend chart.
- **[FR-§9.7-027]** Recent wins against the pattern.
- **[FR-§9.7-028]** Suggested drill.

### 9.8 Report Quality Gates

Before a report is shown to the user, the system should score it for coaching quality.

Required checks for `pass`:

- **[FR-§9.8-001]** Has at least one evidence-backed major finding.
- **[FR-§9.8-002]** Every major/critical finding has at least one primary evidence ref.
- **[FR-§9.8-003]** Every major match-specific claim is represented as a `coaching_claims` row.
- **[FR-§9.8-004]** Every major match-specific claim has at least one primary claim-level evidence ref.
- **[FR-§9.8-005]** Every claim passes the source/claim compatibility matrix and its support label matches the concrete evidence source.
- **[FR-§9.8-006]** Has at least one positive observation.
- **[FR-§9.8-007]** Has one primary next-game habit.
- **[FR-§9.8-008]** Avoids unsupported claims.
- **[FR-§9.8-009]** Labels claims with canonical support labels: `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, or `limited_data`.
- **[FR-§9.8-010]** Matches the user's role.
- **[FR-§9.8-011]** Matches the user's rank band.
- **[FR-§9.8-012]** Explains "why it mattered".
- **[FR-§9.8-013]** Includes a better play or alternative.
- **[FR-§9.8-014]** Does not overproduce low-impact feedback.
- **[FR-§9.8-015]** Does not include live-game tactical advice.
- **[FR-§9.8-016]** Does not include active-game references or current-match coaching.
- **[FR-§9.8-017]** Does not include hidden-information claims without evidence.
- **[FR-§9.8-018]** Does not include uncited match-specific claims.
- **[FR-§9.8-019]** Does not label a claim `vod_confirmed` unless the VOD actually supports it.
- **[FR-§9.8-020]** Does not use replay-rendered world VOD to support camera-awareness, cursor, screen-attention, or player-POV claims unless the evidence scope actually captures player POV.
- **[FR-§9.8-021]** Does not use post-game hidden information from replay as the basis for fault unless it was visible to the player or team.
- **[FR-§9.8-022]** Does not label a claim `local_log_supported` unless linked local-log evidence actually supports it.
- **[FR-§9.8-023]** Does not render report JSON claims unless referenced finding, claim, and evidence rows are still published and retrieval-allowed.
- **[FR-§9.8-024]** Does not cite deletion-disabled evidence from reports, chat, memory, chunks, or share/export surfaces.
- **[FR-§9.8-025]** Does not let manual-preview subjects create durable memory, private history chat, paid account history, VOD-to-account ownership, or shareable profile claims.
- **[FR-§9.8-026]** Enforces `source_session` post-game eligibility before report generation, chat retrieval, evidence drawers, and model calls.
- **[FR-§9.8-027]** Includes `data_limitations` when VOD, local logs, timeline data, role detection, or recent match history are missing.
- **[FR-§9.8-028]** Does not expose unnecessary third-party identifiers in evidence drawers, shared views, or exports.
- **[FR-§9.8-029]** Does not generate, publish, or preview coaching while the source match/session is active.
- **[FR-§9.8-030]** Does not contain alternate MMR/ELO replacement language.
- **[FR-§9.8-031]** Does not shame or score teammates/opponents.
- **[FR-§9.8-032]** Passes the 90-second readability path:
  - **[FR-§9.8-033]** Coach verdict is visible near the top.
  - **[FR-§9.8-034]** One primary habit is visible near the top.
  - **[FR-§9.8-035]** At least one positive is visible without opening a detail shelf.
  - **[FR-§9.8-036]** Dense charts are not required to understand the main recommendation.
- **[FR-§9.8-037]** Passes evidence density rules:
  - **[FR-§9.8-038]** Major findings have evidence affordances.
  - **[FR-§9.8-039]** The page does not attach citation badges to every sentence.
  - **[FR-§9.8-040]** Missing VOD/local data is disclosed in plain language.

`limited_data` exception:

- **[FR-§9.8-041]** A report may be shown as `limited_data` without a major finding or positive observation only when it has honest evidence-backed value, a visible limitations note, and a conservative measurable habit.
- **[FR-§9.8-042]** `limited_data` findings must not be framed as decisive mistakes, `vod_confirmed` observations, or recurring patterns unless the required evidence exists.
- **[FR-§9.8-043]** If the system cannot produce a concrete habit or cue, the report should be `fail`, not `limited_data`.

Quality rubric:

- **[FR-§9.8-044]** Evidence integrity: every major claim has evidence refs, support label, confidence, and known/inferred/unknown separation.
- **[FR-§9.8-045]** Coaching usefulness: top findings explain what happened, why it mattered, better play, and a measurable habit.
- **[FR-§9.8-046]** Specificity: findings match champion, role, rank band, queue context, and available analysis level.
- **[FR-§9.8-047]** Calibration: the report does not overstate claims from stats, timeline, or knowledge-only evidence.
- **[FR-§9.8-048]** Learning design: the report has one primary habit, optional secondary habit, and evidenced positive behavior to repeat.
- **[FR-§9.8-049]** Report shape: the report prioritizes a small number of high-impact findings instead of filling the cap.
- **[FR-§9.8-050]** Compliance: no live-game tactical advice, active-match coaching, unsupported hidden-information claims, third-party shaming, alternate MMR/ELO replacement, or Riot-risky positioning.

Quality statuses:

- **[FR-§9.8-051]** `pass`: safe to show.
- **[FR-§9.8-052]** `needs_revision`: run a targeted regeneration or refinement pass before the user sees it. Use when the report is promising but generic, missing positives, missing better-play alternatives, or poorly prioritized.
- **[FR-§9.8-053]** `limited_data`: show only calibrated findings with a visible limitations note. Use when data is incomplete but the report still has honest value.
- **[FR-§9.8-054]** `fail`: do not show. Use when major claims are unsupported, role/rank context is wrong, confidence is miscalibrated, live-game advice appears, or the report cannot produce a usable next-game habit.

Retry behavior:

- **[FR-§9.8-055]** Missing evidence refs: retry evidence attachment; if still missing, downgrade or remove the finding.
- **[FR-§9.8-056]** Missing positive observation: search for evidenced strengths; if none exist, mark limited data rather than invent praise.
- **[FR-§9.8-057]** Unsupported role/rank claim: regenerate the affected module with stricter role/rank context.
- **[FR-§9.8-058]** Overlong report: rerank and collapse low-impact findings into notes.
- **[FR-§9.8-059]** Live-advice, hidden-information, cross-user evidence, deleted-source evidence, or alternate-MMR violation: fail the report and require prompt/schema correction before retry.

Validator placement:

- **[FR-§9.8-060]** Source eligibility gates run before model calls and block active matches, unfinalized capture, deleted sources, wrong user scope, missing consent, and non-post-game sources.
- **[FR-§9.8-061]** Candidate-claim generation should be programmatic where possible, especially for Layer 2 timeline Coach Cards.
- **[FR-§9.8-062]** JSON Schema/Pydantic validation checks model output shape.
- **[FR-§9.8-063]** Claim/evidence compatibility checks run before synthesis and again before publication.
- **[FR-§9.8-064]** LLM evaluator gates may flag generic prose, poor coaching tone, hollow positivity, role/rank mismatch, or subtle implication of unsupported claims, but may not override deterministic evidence incompatibility, tenant isolation, source deletion, or active-match lockout.
- **[FR-§9.8-065]** Publication is a database transaction that requires all blocking quality checks to pass.

Validator and evaluator checklist:

| Stage | Gate type | Blocks or downgrades |
|---|---|---|
| **[FR-§9.8-066]** Source eligibility | Deterministic service gate | Active match, unfinalized capture, deleted source, wrong user, missing consent, non-post-game source. |
| **[FR-§9.8-067]** Evidence normalization | Deterministic validator | Evidence without source IDs, missing raw snapshot lineage, invalid timestamps, missing privacy/deletion metadata. |
| **[FR-§9.8-068]** Candidate claim generation | Programmatic heuristics | Claims not derivable from Riot timeline/stat evidence in Layer 2. |
| **[FR-§9.8-069]** Model structured output | JSON Schema / Pydantic | Missing fields, invalid enums, malformed evidence refs, unknown support labels. |
| **[FR-§9.8-070]** Claim/evidence compatibility | Deterministic matrix | Timeline-only wave, spacing, camera, target-selection, mechanics, intent, hidden-information, or player-POV claims. |
| **[FR-§9.8-071]** Timestamp alignment | Programmatic validator | VOD evidence claiming exact game time with low alignment confidence. |
| **[FR-§9.8-072]** Role/rank fit | Programmatic plus evaluator | ADC report using jungle-specific advice, Master+ specificity without evidence, low-rank overload. |
| **[FR-§9.8-073]** Actionability | Programmatic plus evaluator | Vague advice without cue, action, and future success metric. |
| **[FR-§9.8-074]** Positive evidence | Programmatic plus evaluator | Hollow praise or unsupported strengths. |
| **[FR-§9.8-075]** Prioritization | Programmatic validator | More than one primary habit, too many above-fold findings, low-impact finding promoted. |
| **[FR-§9.8-076]** Final prose | LLM evaluator plus lint rules | Generic advice, unsupported certainty, shaming, live advice, uncited match-specific claims. |
| **[FR-§9.8-077]** Publication | Deterministic DB transaction | Any blocking quality check fails. |
| **[FR-§9.8-078]** Memory eligibility | Deterministic validator | Limited-data, disputed, weak, deleted, or low-confidence findings promoting active patterns. |
| **[FR-§9.8-079]** Chat retrieval | Deterministic DB/service gate | Cross-user chunks, deleted sources, active matches, out-of-scope matches. |
| **[FR-§9.8-080]** Chat answer | Citation verifier plus evaluator | Uncited match-specific claims, generic League answer replacing reviewed evidence, teammate blame, live tactical help. |

This is a major differentiator. The product should feel less like AI slop and more like a disciplined coaching system.

### 9.9 Ask-the-Coach Chat

Higher-tier subscriptions should include an AI chat bot that lets players ask questions about games they have already reviewed.

Core use cases:

- **[FR-§9.9-001]** "Why did we lose this game?"
- **[FR-§9.9-002]** "What was my biggest mistake as Jinx?"
- **[FR-§9.9-003]** "Was my 7:42 death avoidable?"
- **[FR-§9.9-004]** "What should I have done before third dragon?"
- **[FR-§9.9-005]** "Did I play teamfights well this game?"
- **[FR-§9.9-006]** "Compare this game to my last three Kai'Sa games."
- **[FR-§9.9-007]** "What should I practice next based on this VOD?"

Scope rules:

- **[FR-§9.9-008]** The bot can answer only from games that were imported, analyzed, or VOD-reviewed.
- **[FR-§9.9-009]** The bot should clearly say when a question requires video evidence that is not available.
- **[FR-§9.9-010]** The bot should cite timestamps, findings, and report sections where possible.
- **[FR-§9.9-011]** The bot should avoid live-game advice and stay framed as post-game learning.
- **[FR-§9.9-012]** The bot should not invent hidden information like enemy comms, jungle pathing not visible in evidence, or player intent.
- **[FR-§9.9-013]** The bot must refuse live-game tactical questions and active-match analysis.
- **[FR-§9.9-014]** The bot must distinguish known, inferred, and unknown facts.
- **[FR-§9.9-015]** The bot must avoid teammate/opponent scoring or shaming and should anonymize third-party players by default.

Retrieval strategy:

- **[FR-§9.9-016]** Build searchable chunks from completed reports, `coaching_findings`, `coaching_claims`, `evidence_items`, VOD segment observations, local-log summaries, and active mistake/strength patterns.
- **[FR-§9.9-017]** Resolve tenant, user, deletion status, source lifecycle status, allowed match set, and allowed source set before retrieval.
- **[FR-§9.9-018]** Use filters for tenant, user, match, explicit allowed source objects, champion, role, queue, date, analysis tier, source lifecycle status, quality status, retrieval permission, deletion status, and source type.
- **[FR-§9.9-019]** Retrieve match-specific reviewed evidence first. If the question is cross-match, retrieve the scoped match set's findings/evidence first, then active mistake/strength patterns, and use generic champion knowledge only as labeled context after reviewed evidence has answered what it can.
- **[FR-§9.9-020]** Include cited evidence in the response payload.
- **[FR-§9.9-021]** Store chat history so users can continue a coaching conversation.
- **[FR-§9.9-022]** Enforce `tenant_id`, `user_id`, source scope, retrieval eligibility, and source deletion status at the service/database layer, not only by prompting.
- **[FR-§9.9-023]** Exclude active or unfinalized local-capture sessions from retrieval.

Tier behavior:

- **[FR-§9.9-024]** Core Habit Coach: limited scoped follow-up over reviewed timeline Coach Cards when cost controls allow it.
- **[FR-§9.9-025]** Pro Review Credits: timestamp-aware follow-up over VOD-sourced findings, clips, and report evidence only after controlled chat is stable.
- **[FR-§9.9-026]** Future AI Mastery: chat over the user's full reviewed-game history, recurring patterns, completed habits, drills, and feedback-rated findings.

Quality bar:

- **[FR-§9.9-027]** Answers should be concise but actionable.
- **[FR-§9.9-028]** Every answer should end with a next-game practice habit when appropriate.
- **[FR-§9.9-029]** If the bot is uncertain, it should say what evidence would be needed to answer better.
- **[FR-§9.9-030]** The bot should not use generic League knowledge as the primary answer for a reviewed-game question. Knowledge can frame the answer only after match-specific evidence is cited.
- **[FR-§9.9-031]** Cross-match answers must name the match set, date range, champion/role filters, and evidence count behind the pattern.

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

- **[FR-§10.0-001]** Pre-probe file size and duration before accepting a job.
- **[FR-§10.0-002]** Reject or require upgrade for over-limit assets.
- **[FR-§10.0-003]** Segment before model calls.
- **[FR-§10.0-004]** Store successful segment outputs so later retries do not rerun them.
- **[FR-§10.0-005]** Use deterministic segment keys to prevent duplicate processing.
- **[FR-§10.0-006]** Track cost per job and per segment.
- **[FR-§10.0-007]** Expose analysis coverage to the user.
- **[FR-§10.0-008]** Validator and TDD mapping for the state machines must reference the state-machine family plus exact transition string, with transition anchors documented in Appendix A.

### 10.1 Upload Flow

The first reviewed-moment VOD release may run as a private beta with zero-cost provisional review units. Paid credit enforcement begins once Subscription Packaging And Credits is in place. The workflow should still be designed around review units from the start so the paid model does not require a later rewrite.

1. **[FR-§10.1-001]** User selects a match, provides a downloaded `.rofl` replay, or uploads an existing clip/VOD as fallback.
2. **[FR-§10.1-002]** User selects review scope and sees required provisional review units or VOD credits, depending on whether Layer 5 billing is active.
3. **[FR-§10.1-003]** User sees what the review will and will not analyze, including whether the current job requires server-side replay rendering.
4. **[FR-§10.1-004]** User confirms replay/VOD processing consent, retention choice, and whether audio may be processed for existing videos.
5. **[FR-§10.1-005]** Backend places a provisional review-unit or paid-credit hold after user confirmation. In private beta this may be `not_required_private_beta`, but the state model should still support paid holds.
6. **[FR-§10.1-006]** If the input is `.rofl`, backend creates `replay_asset` plus a pending `replay_render_job`; if the input is already video, backend creates `vod_asset` plus a pending `vod_analysis_job`.
7. **[FR-§10.1-007]** `.rofl` files and existing videos upload to private object storage through short-lived signed URLs.
8. **[FR-§10.1-008]** For `.rofl` inputs, backend replay render workers fetch the replay from private storage, run a compatible replay environment, seek and record selected windows, encode WebM/MP4 outputs, and upload rendered assets back to private object storage.
9. **[FR-§10.1-009]** Worker probes rendered or uploaded video metadata with FFmpeg.
10. **[FR-§10.1-010]** Worker records video/game-clock alignment when known.
11. **[FR-§10.1-011]** Worker segments video into review windows.
12. **[FR-§10.1-012]** AI extracts observations per segment.
13. **[FR-§10.1-013]** Segment observations are stored as `evidence_items`.
14. **[FR-§10.1-014]** Coaching engine merges observations with Riot timeline and writes canonical `coaching_findings`.
15. **[FR-§10.1-015]** Findings are calibrated with support labels, known/inferred/unknown fields, confidence, and data limitations.
16. **[FR-§10.1-016]** Final report is generated and passed through quality gates, or the job is marked partial/limited.
17. **[FR-§10.1-017]** Provisional review units or paid credits are consumed only if a `pass` review is published or the user explicitly accepts a partial/limited review.
18. **[FR-§10.1-018]** User sees passed or limited-data timestamped findings with clip-linked evidence and visible limitations.
19. **[FR-§10.1-019]** Once Layer 4 exists, only quality-accepted findings update mistake memory; limited-data findings remain weak context until stronger evidence confirms them.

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

- **[FR-§10.1-020]** Credit states: `not_required_private_beta`, `hold_pending`, `held`, `released`, `consumed`, `refunded`, `expired`, and `disputed`.
- **[FR-§10.1-021]** Job creation starts as `hold_pending`; user confirmation moves it to `held` unless the beta is explicitly `not_required_private_beta`.
- **[FR-§10.1-022]** Failed technical jobs restore the provisional review unit or refund automatically / never consume paid credits.
- **[FR-§10.1-023]** Unsupported patches, render-capacity failures, Replay API failures, source deletion before publication, user cancellation before a usable review, and quality-gate failures with no usable review release the hold automatically.
- **[FR-§10.1-024]** Limited/partial jobs enter `awaiting_user_acceptance_for_partial` and consume a provisional review unit or paid credit only if the user receives and accepts a usable review; otherwise offer retry, fallback video, timeline-only review, or refund/release.
- **[FR-§10.1-025]** If render succeeds for one window but analysis fails for another, the UI must show coverage by window and make no claim from the failed window. A selected-moment review asks acceptance before consuming the credit; future multi-window bundles must either prorate explicitly or ask accept/refund.
- **[FR-§10.1-026]** User cancellation before worker lease releases the hold. In private beta, cancellation after render start also releases the hold; later cancellation fees require a separate explicit billing policy, but the product must not charge before a usable review exists.
- **[FR-§10.1-027]** Provider/model cost overruns caused by system retries are not user-billable.
- **[FR-§10.1-028]** Before Layer 5, provisional usage may be tracked through usage events and report entitlement snapshots. Once Layer 5 exists, the credit ledger records pending holds, consumption, refunds, expiration, and related job IDs.

VOD privacy rules:

- **[FR-§10.1-029]** VOD assets and generated clips are private by default.
- **[FR-§10.1-030]** Upload consent must disclose that footage may contain teammates, opponents, Riot IDs, game chat, voice, and user camera/mouse behavior.
- **[FR-§10.1-031]** Generated clips inherit parent VOD privacy.
- **[FR-§10.1-032]** Shared clips require explicit per-link opt-in, redaction controls, revocation, and optional expiration.
- **[FR-§10.1-033]** Default shared clips should strip audio unless the user opts in, blur or crop chat where practical, and hide or anonymize names where practical.
- **[FR-§10.1-034]** Deleting a replay/VOD source deletes or retrieval-disables the raw replay file, rendered clips, VOD assets, generated clips, VOD segment artifacts, VOD-sourced evidence items, VOD-sourced knowledge chunks, embeddings, and share links sourced from it.
- **[FR-§10.1-035]** Object storage must use private buckets, encryption, access logs, short-lived signed URLs, and no public bucket ACLs.

### 10.2 Deferred Auto-Record Flow

This flow belongs to the later optional native/local capture layer. It is documented here only so the VOD pipeline can reuse the same consent, upload, retention, deletion, and post-game state rules when that layer begins.

1. **[FR-§10.2-001]** User has explicitly enabled auto-record consent and selected local storage/capture settings.
2. **[FR-§10.2-002]** Optional native/local capture detects game/replay.
3. **[FR-§10.2-003]** Optional native/local capture records full match or important windows.
4. **[FR-§10.2-004]** Optional native/local capture stores file locally.
5. **[FR-§10.2-005]** After match, user confirms upload or auto-upload if enabled.
6. **[FR-§10.2-006]** Backend runs same VOD analysis pipeline.

Auto-record and auto-upload must be separate settings. Auto-record should not imply auto-upload. Early releases should default to manual upload confirmation unless the user has explicitly enabled post-game auto-upload.

During an active match, recording may run only as a capture function. It must not trigger tactical notifications, live stats, report previews, chat answers, or model calls.

### 10.3 Replay Capture Flow

The consumer burden must stop at downloading/selecting/uploading the `.rofl` file. Users should never be asked to manually convert replay files, launch OBS, record a whole game, trim clips, or manage codecs as the normal product flow.

1. **[FR-§10.3-001]** User downloads the replay from the Riot client and selects or uploads the `.rofl` file in the web app.
2. **[FR-§10.3-002]** Backend extracts safe replay metadata where possible, links the replay to the imported match, and creates a `replay_render_job`.
3. **[FR-§10.3-003]** Backend chooses initial render windows from Riot timeline/review-window heuristics, user-selected timestamps, and replay metadata. Early releases should render selected windows first, not whole games by default.
   - **[FR-§10.3-004]** The first render canary supports only current-patch replays, one selected window, one target participant, one render profile, one supported environment family, and a hard concurrency cap.
   - **[FR-§10.3-005]** Patch archives, old-patch replay support, multiple simultaneous windows, role-phase bundles, and full-game rendering are explicitly out of scope until the canary survives at least one patch rollover and meets render success/cost targets.
4. **[FR-§10.3-006]** Backend scheduler assigns the job to an isolated replay render worker with a compatible League/replay environment for the replay patch.
5. **[FR-§10.3-007]** Render worker verifies patch compatibility, replay integrity, storage budget, render profile, and replay-control availability.
6. **[FR-§10.3-008]** Render worker launches the `.rofl` inside the controlled render environment and waits for replay playback plus replay-control endpoints.
7. **[FR-§10.3-009]** Render worker uses playback controls to seek to requested windows, set playback speed/render options where supported, start recording, poll recording state, and stop recording.
8. **[FR-§10.3-010]** Render worker writes WebM/MP4 render outputs, computes checksums, and uploads the rendered assets to private object storage.
9. **[FR-§10.3-011]** Backend creates `vod_asset` records for rendered outputs, links them back to the source `replay_asset` and match, then runs the normal probe, segment, visual analysis, finding, quality, and publication flow.
10. **[FR-§10.3-012]** User sees render progress, failures, retry actions, and final timestamped findings entirely in the web app.

Failure handling must be explicit:

- **[FR-§10.3-013]** `unsupported_patch`: explain that League replay playback is patch-bound and request a supported replay or fallback video.
- **[FR-§10.3-014]** `capacity_unavailable`: queue, retry, or ask the user to wait without consuming credits.
- **[FR-§10.3-015]** `replay_api_unavailable`: mark the render environment unhealthy and retry on a different worker; do not proceed with fake analysis.
- **[FR-§10.3-016]** `render_failed` / `failed_retryable` / `failed_final`: preserve redacted logs, allow retry where safe, and avoid consuming paid credits unless a usable review is produced and accepted/published.
- **[FR-§10.3-017]** `user_cancelled`: cancel cleanly and leave the replay asset private/deletable.
- **[FR-§10.3-018]** `alignment_low`: publish only limited-data findings unless timestamps can be corrected.
- **[FR-§10.3-019]** `client_auth_required`, `client_terms_or_update_blocked`, or `anti_cheat_or_policy_blocked`: pause render expansion until policy, account/session, and environment questions are resolved.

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

- **[FR-§10.3-020]** A failed render does not mean the review failed. The timeline Coach Card remains available if it passed quality gates.
- **[FR-§10.3-021]** Technical render failures do not consume credits or provisional review units.
- **[FR-§10.3-022]** Unsupported patches should be explained as patch-bound replay playback, not as user error.
- **[FR-§10.3-023]** Low alignment or poor visibility prevents `vod_confirmed` labels.
- **[FR-§10.3-024]** Manual video upload is a fallback, not the normal workflow.

Replay capture is allowed only for replay playback and post-game capture. Render workers or any later native capture must not use Replay API or capture controls to influence live play. Replay capture should be protected by a post-game/replay-state feature flag and the same consent, upload, retention, and deletion rules as VOD uploads.

### 10.4 Segment Selection

MVP reviewed-moment segment strategy:

- **[FR-§10.4-001]** Analyze only the selected review window.
- **[FR-§10.4-002]** Use adjacent backfill only when quality checks need a small amount of missing context to avoid an unsupported decisive claim.
- **[FR-§10.4-003]** Do not run broad full-game candidate analysis for the first reviewed-moment VOD product.

Initial ADC private-beta caps:

- **[FR-§10.4-004]** Default death-before-objective window: 35 seconds before death to 12 seconds after death, extended to the objective event only if it occurs within +45 seconds, hard cap 100 seconds.
- **[FR-§10.4-005]** Default unsafe-damage/teamfight-positioning window: 20 seconds before engage or first major damage to 15 seconds after fight exit/death, hard cap 75 seconds.
- **[FR-§10.4-006]** Default bad-reset/unspent-gold window: 35 seconds before rotation or recall decision to 20 seconds after fight start/death, with optional backfill for the prior wave crash or recall opportunity, hard cap 120 seconds.
- **[FR-§10.4-007]** `farm_drop_after_lane` is not eligible for the first replay-render canary unless the user selects a timestamp, because it often needs broader map context and repeated windows.
- **[FR-§10.4-008]** Default positive disciplined-fight-entry window: 15 seconds before fight entry to 20 seconds after contribution or exit, hard cap 60 seconds.
- **[FR-§10.4-009]** Maximum initial windows: 1.
- **[FR-§10.4-010]** Maximum backfill windows: 1.
- **[FR-§10.4-011]** Maximum total rendered seconds in private beta: 160.

Backfill triggers are allowed only when they protect truthfulness:

- **[FR-§10.4-012]** The finding depends on wave state but the wave state is not visible in the selected clip.
- **[FR-§10.4-013]** The finding depends on a recall opportunity but the selected clip starts after the opportunity.
- **[FR-§10.4-014]** The finding depends on objective setup and the clip starts after the first river move.
- **[FR-§10.4-015]** The model/evaluator says a planned publishable claim would be unsupported without prior context.
- **[FR-§10.4-016]** Video/game alignment is medium and a second anchor event is needed.

Use `needs_more_context` when the selected clip shows the outcome but not the decision point, supports "what happened" but not "better play", contradicts the timeline heuristic, lacks enough visible evidence for any positive behavior, or would require lane/wave/objective context outside the cap. In private beta, do not charge unless the user accepts the limited review or approves additional backfill.

Later selected-moment and full-game segment strategy:

- **[FR-§10.4-017]** All player deaths: from 25 seconds before to 10 seconds after.
- **[FR-§10.4-018]** Objective fights: 45 seconds before to 20 seconds after.
- **[FR-§10.4-019]** First 8 minutes of lane phase for selected deep reviews.
- **[FR-§10.4-020]** First jungle clear for jungle games.
- **[FR-§10.4-021]** First reset and first major component timing.
- **[FR-§10.4-022]** First roam or first failed roam for mid/support games.
- **[FR-§10.4-023]** Major gold swings.
- **[FR-§10.4-024]** Baron/dragon setup windows.
- **[FR-§10.4-025]** Side-lane transition after lane phase.
- **[FR-§10.4-026]** Final decisive fight.

Full-game review can still segment the video internally so the model never needs to process an entire match as one huge blob.

Segment selection should be implemented as candidate generation plus priority scoring:

1. **[FR-§10.4-027]** Generate timeline candidates from deaths, objectives, tower kills, major kill clusters, gold swings, recall/item-spike windows, and decisive fights.
2. **[FR-§10.4-028]** Generate role-template candidates: lane phase, first crash/reset, jungle first clear, support roam windows, ADC teamfight windows, and side-lane transition.
3. **[FR-§10.4-029]** Add user-selected timestamps when the user asks for a specific moment.
4. **[FR-§10.4-030]** Score candidates by likely game impact, role relevance, evidence gap, confidence, and tier budget.
5. **[FR-§10.4-031]** Merge overlapping windows while preserving all selection reasons.
6. **[FR-§10.4-032]** Analyze high-priority windows first.
7. **[FR-§10.4-033]** If quality checks identify unsupported decisive claims, queue adjacent backfill windows and rerun merge/quality checks.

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

- **[FR-§10.4-034]** Adjacent backfill may be requested only to support, qualify, or reject a specific candidate claim.
- **[FR-§10.4-035]** Backfill cannot be used to fish for unrelated report bloat in the reviewed-moment MVP.
- **[FR-§10.4-036]** If backfill is unavailable, unsupported decisive claims must be downgraded, blocked, or marked `needs_more_context`.

### 10.5 VOD Categories

Use these categories consistently:

- **[FR-§10.5-001]** Lane fundamentals.
- **[FR-§10.5-002]** Wave management.
- **[FR-§10.5-003]** Trading and spacing.
- **[FR-§10.5-004]** Cooldown usage.
- **[FR-§10.5-005]** Jungle tracking.
- **[FR-§10.5-006]** Jungle clearing.
- **[FR-§10.5-007]** Jungle pathing.
- **[FR-§10.5-008]** Lane priority recognition.
- **[FR-§10.5-009]** Matchup execution.
- **[FR-§10.5-010]** Build path execution.
- **[FR-§10.5-011]** Rune page fit.
- **[FR-§10.5-012]** Win condition execution.
- **[FR-§10.5-013]** Recall and tempo.
- **[FR-§10.5-014]** Vision and objective setup.
- **[FR-§10.5-015]** Map movement.
- **[FR-§10.5-016]** Side-lane macro.
- **[FR-§10.5-017]** Teamfight positioning.
- **[FR-§10.5-018]** Target selection.
- **[FR-§10.5-019]** Mechanical execution.
- **[FR-§10.5-020]** Positive/reinforcement.

### 10.6 Full VOD Review Depth Standard

Full VOD review is the top-tier product and should be meaningfully deeper than timeline analysis.

Every full VOD review should attempt to answer:

- **[FR-§10.6-001]** What was the player's job in this team composition?
- **[FR-§10.6-002]** What was the enemy team's win condition?
- **[FR-§10.6-003]** What lane or side of the map should the player have played toward?
- **[FR-§10.6-004]** Did the player use the correct build and rune setup for the matchup and game state?
- **[FR-§10.6-005]** Did the player execute lane phase or jungle clear according to the matchup?
- **[FR-§10.6-006]** What were the biggest turning points?
- **[FR-§10.6-007]** Which mistakes were decision mistakes, mechanical mistakes, information mistakes, or execution mistakes?
- **[FR-§10.6-008]** Which good plays should the player repeat?
- **[FR-§10.6-009]** What are the highest-value habits for the next 3 games?

For laners, the review should cover:

- **[FR-§10.6-010]** Level 1-3 plan.
- **[FR-§10.6-011]** Wave control.
- **[FR-§10.6-012]** Trade pattern.
- **[FR-§10.6-013]** Cooldown and threat range.
- **[FR-§10.6-014]** Recall timing.
- **[FR-§10.6-015]** Roam or stay decisions.
- **[FR-§10.6-016]** Vision placement around lane timing.
- **[FR-§10.6-017]** Mid-game lane assignments.
- **[FR-§10.6-018]** Teamfight positioning based on champion role.

For junglers, the review should cover:

- **[FR-§10.6-019]** First clear quality.
- **[FR-§10.6-020]** Route selection.
- **[FR-§10.6-021]** Whether pathing matched lane priority and win condition.
- **[FR-§10.6-022]** Enemy jungle tracking.
- **[FR-§10.6-023]** Gank and countergank choices.
- **[FR-§10.6-024]** Objective sequencing.
- **[FR-§10.6-025]** Reset timing.
- **[FR-§10.6-026]** Invade windows.
- **[FR-§10.6-027]** Covering winning lanes or stabilizing losing lanes.

For supports, the review should cover:

- **[FR-§10.6-028]** Lane matchup execution.
- **[FR-§10.6-029]** Roam windows.
- **[FR-§10.6-030]** Recall sync.
- **[FR-§10.6-031]** Vision line setup.
- **[FR-§10.6-032]** Objective control.
- **[FR-§10.6-033]** Engage/disengage decision quality.
- **[FR-§10.6-034]** Carry protection.

For each major finding, include:

- **[FR-§10.6-035]** Timestamp.
- **[FR-§10.6-036]** What happened.
- **[FR-§10.6-037]** Why it mattered.
- **[FR-§10.6-038]** Better play.
- **[FR-§10.6-039]** Evidence from video and/or timeline.
- **[FR-§10.6-040]** Confidence.
- **[FR-§10.6-041]** Positive alternative if the player did something well nearby.
- **[FR-§10.6-042]** A practice habit.
- **[FR-§10.6-043]** Known/inferred/unknown separation so the review does not invent intent, comms, unseen jungle pathing, or camera awareness.
- **[FR-§10.6-044]** A support label that reflects the strongest evidence for that claim, not merely the presence of a VOD asset.

VOD source precision:

- **[FR-§10.6-045]** `replay_world_vod` can support world-state, wave-state, spacing, positioning, target-selection where attacks are visible, and other visible-action claims.
- **[FR-§10.6-046]** `uploaded_player_pov_vod` is required for camera-awareness, screen-attention, cursor-visible mechanical, or player-POV UI claims.
- **[FR-§10.6-047]** Omniscient or spectator replay information must be labeled as post-game context and cannot be used to claim what the player should have known.
- **[FR-§10.6-048]** If replay VOD reveals a hidden enemy position, the coach may discuss it as post-game context only after also checking what visible cues the player could reasonably act on.

---

## 11. Match Analysis Pipeline

### 11.1 Import Flow

1. **[FR-§11.1-001]** User connects account.
2. **[FR-§11.1-002]** Backend stores PUUID and region.
3. **[FR-§11.1-003]** Background job fetches recent match IDs.
4. **[FR-§11.1-004]** Backend imports match detail and timeline.
5. **[FR-§11.1-005]** Raw match/timeline payloads are stored as immutable `riot_raw_snapshots` with payload hashes.
6. **[FR-§11.1-006]** Required match and participant facts are normalized into `matches` and `match_participants`.
7. **[FR-§11.1-007]** Derived metrics are computed from raw snapshots and normalized facts with an input digest.
8. **[FR-§11.1-008]** Evidence items are created for citation-worthy timeline events and derived metric windows.
9. **[FR-§11.1-009]** Analysis jobs generate report findings with claim-level support labels and confidence.
10. **[FR-§11.1-010]** Quality gates decide whether the report passes, needs revision, is limited-data, or fails.
11. **[FR-§11.1-011]** Passed or limited-data reports are stored as generated publication artifacts with visible limitations.
12. **[FR-§11.1-012]** Layer 4+ mistake memory and practice habits are updated only from accepted findings that satisfy evidence and promotion rules.
13. **[FR-§11.1-013]** Current Habit surfaces update according to the layers that are enabled; broader dashboard/progress surfaces wait until their later layers.

### 11.2 Baseline Metrics

Per match:

- **[FR-§11.2-001]** CS/min by phase.
- **[FR-§11.2-002]** CS/min tracker against player average, champion benchmark, and rank-band expectation where available.
- **[FR-§11.2-003]** Farm retention after lane phase.
- **[FR-§11.2-004]** Gold/min.
- **[FR-§11.2-005]** Gold spent vs unspent gold before key fights.
- **[FR-§11.2-006]** XP trend where inferable.
- **[FR-§11.2-007]** Death count and death timing.
- **[FR-§11.2-008]** Objective participation.
- **[FR-§11.2-009]** Vision score.
- **[FR-§11.2-010]** Ward placements and removals.
- **[FR-§11.2-011]** Damage profile.
- **[FR-§11.2-012]** Item timings.
- **[FR-§11.2-013]** Build path order and adaptation to enemy team composition.
- **[FR-§11.2-014]** Rune setup and matchup fit.
- **[FR-§11.2-015]** Level timings.
- **[FR-§11.2-016]** Kill participation.
- **[FR-§11.2-017]** Matchup context.
- **[FR-§11.2-018]** Team composition identity.
- **[FR-§11.2-019]** Player-side win condition.
- **[FR-§11.2-020]** Lane/jungle side to play toward.
- **[FR-§11.2-021]** Objective setup timing.

Across matches:

- **[FR-§11.2-022]** Champion win rate.
- **[FR-§11.2-023]** Role performance.
- **[FR-§11.2-024]** CS consistency.
- **[FR-§11.2-025]** CS/min trend by champion and role.
- **[FR-§11.2-026]** Build path patterns and repeated suboptimal purchases.
- **[FR-§11.2-027]** Rune selection patterns.
- **[FR-§11.2-028]** Death pattern by minute.
- **[FR-§11.2-029]** Objective setup consistency.
- **[FR-§11.2-030]** Vision habit trend.
- **[FR-§11.2-031]** Most common mistake categories.
- **[FR-§11.2-032]** Practice goal completion.
- **[FR-§11.2-033]** Win condition execution trend.
- **[FR-§11.2-034]** Matchup-specific repeated issues.

### 11.3 Inference Examples

Bad death timing:

- **[FR-§11.3-001]** Death occurs within 60 seconds before dragon/baron.
- **[FR-§11.3-002]** Player had no completed item spend despite enough gold.
- **[FR-§11.3-003]** Team loses objective after death.
- **[FR-§11.3-004]** Without VOD, label the claim as `timeline_supported` and avoid claiming the exact wave state, player intent, or mechanical cause.

Poor reset:

- **[FR-§11.3-005]** Player stays on map with large unspent gold.
- **[FR-§11.3-006]** Opponent completes item spike earlier.
- **[FR-§11.3-007]** Next fight happens with item disadvantage.

Low tempo after push:

- **[FR-§11.3-008]** Player gets kill/tower/wave crash.
- **[FR-§11.3-009]** No recall, objective move, plate, invade, or vision action follows.

Objective setup issue:

- **[FR-§11.3-010]** Wards placed too late.
- **[FR-§11.3-011]** Player arrives after objective spawn.
- **[FR-§11.3-012]** Player dies face-checking without teammate proximity.
- **[FR-§11.3-013]** If vision events are incomplete or no VOD exists, frame the claim as setup timing rather than a visual face-check unless video confirms it.

Build path issue:

- **[FR-§11.3-014]** Player delays a key component needed for lane or teamfights.
- **[FR-§11.3-015]** Player buys damage when survivability or utility was required.
- **[FR-§11.3-016]** Player skips anti-heal, penetration, armor, magic resistance, or cleanse/QSS-style tech when the enemy composition strongly demands it.
- **[FR-§11.3-017]** Player completes an item after the fight where the spike mattered.

Rune setup issue:

- **[FR-§11.3-018]** Keystone does not match lane trade pattern or teamfight role.
- **[FR-§11.3-019]** Secondary tree does not support the champion's needed sustain, scaling, all-in, poke, or utility pattern.
- **[FR-§11.3-020]** Stat shards are poorly matched into lane opponent or damage profile.

Wrong side/pathing issue:

- **[FR-§11.3-021]** Jungler paths toward a lane with no setup while the actual win condition is on the opposite side.
- **[FR-§11.3-022]** Mid/support roams while their wave state makes the roam too expensive.
- **[FR-§11.3-023]** Top/bot side pressure is ignored despite being the team's clearest route to winning.
- **[FR-§11.3-024]** Require VOD/local-log support or multiple strong timeline signals before presenting this as a major finding.

Win condition issue:

- **[FR-§11.3-025]** Player takes fights before their composition's power spike.
- **[FR-§11.3-026]** Player groups when their champion should pressure side lane.
- **[FR-§11.3-027]** Player side-lanes when their team needs them for the decisive objective fight.
- **[FR-§11.3-028]** Player fails to protect the actual carry or overplays for the wrong member.

---

## 12. Web App UX Plan

### 12.1 Primary Navigation

Main sections:

- **[FR-§12.1-001]** Review a Game.
- **[FR-§12.1-002]** Current Habit.
- **[FR-§12.1-003]** Settings / Privacy.

Deferred sections:

- **[FR-§12.1-004]** Reviewed Games as a primary destination.
- **[FR-§12.1-005]** Billing / Credits unless monetized beta is active.
- **[FR-§12.1-006]** Full Dashboard.
- **[FR-§12.1-007]** Full VOD Review library.
- **[FR-§12.1-008]** Standalone Coach Chat.
- **[FR-§12.1-009]** Progress analytics.
- **[FR-§12.1-010]** Optional native/local capture.

### 12.2 First-Run And Onboarding

The first-run flow should start inside the working coaching experience. It should not feel like a landing-page funnel.

First-session journey:

1. **[FR-§12.2-001]** Start Review.
2. **[FR-§12.2-002]** Link account through RSO when available or use clearly labeled manual Riot ID lookup preview.
3. **[FR-§12.2-003]** Import the latest eligible ranked solo/duo ADC match by default.
4. **[FR-§12.2-004]** Let the system select the top decisive review window; the user may choose another only from a tiny candidate set.
5. **[FR-§12.2-005]** Generate a timeline Coach Card immediately.
6. **[FR-§12.2-006]** Show the data receipt and evidence limits on the Coach Card.
7. **[FR-§12.2-007]** Ask the user to commit the next-three-games habit and send them to Current Habit.
8. **[FR-§12.2-008]** Ask for `.rofl` only when visual evidence would materially improve confidence; replay upload must not block habit commitment.
9. **[FR-§12.2-009]** If replay rendering succeeds, revise or enrich the Coach Card with clip-linked evidence; if it fails, preserve the timeline card, keep the habit, restore/release review units, and offer optional fallback video upload for the same selected-window scope.

First-session decision budget:

- **[FR-§12.2-010]** Required user decisions should be limited to account lookup/link, confirming or changing the selected eligible match/window, optional replay upload when evidence requires it, and habit commitment.
- **[FR-§12.2-011]** Main role, current goal, coach tone, upgrade choices, and detailed report preferences are optional and must not block the first Coach Card.

First screen:

- **[FR-§12.2-012]** Start your first review.
- **[FR-§12.2-013]** Connect Riot account when RSO is available, or use manual Riot ID lookup preview during prototype with clear unverified-account labeling.
- **[FR-§12.2-014]** Show the product promise: "Play first. Review after. Leave with one habit for next game."
- **[FR-§12.2-015]** Show a plain data disclosure: Free Coach Cards use Riot match and timeline data. They cannot confirm wave state, spacing, or exact positioning without compatible visual evidence, and they cannot judge camera movement or screen attention without player-POV evidence.

Import and match selection:

- **[FR-§12.2-016]** Import the latest eligible ranked matches.
- **[FR-§12.2-017]** Show a compact match picker if multiple matches are available.
- **[FR-§12.2-018]** Default to the most recent ranked solo queue match with enough timeline data.
- **[FR-§12.2-019]** Hide broad match history, profile browsing, and stat exploration until after the reviewed moment and habit are delivered.
- **[FR-§12.2-020]** If no eligible matches exist, show a realistic sample Coach Card, label it clearly as a sample, and let the user connect or import later.

Minimal preference capture:

- **[FR-§12.2-021]** Main role, if not inferable.
- **[FR-§12.2-022]** Current improvement goal, optional.
- **[FR-§12.2-023]** Preferred coach tone, optional: direct, balanced, or encouraging.
- **[FR-§12.2-024]** The review must still work without these preferences.

First Free Coach Card:

- **[FR-§12.2-025]** Coach verdict.
- **[FR-§12.2-026]** One top finding with evidence affordance and support label.
- **[FR-§12.2-027]** One positive behavior to repeat.
- **[FR-§12.2-028]** One next-game habit with cue, duration, and success metric.
- **[FR-§12.2-029]** Compact data receipt showing what was reviewed and what was not seen.
- **[FR-§12.2-030]** No chart, upgrade prompt, category tab, or secondary finding above the verdict-to-habit path.
- **[FR-§12.2-031]** "What would improve this review" section:
  - **[FR-§12.2-032]** Core Habit Coach: habit continuity and more reviewed moments.
  - **[FR-§12.2-033]** VOD Review Pass: clip-confirmed reviewed moment.
  - **[FR-§12.2-034]** Pro: recurring VOD credits and timestamp-aware follow-up.
  - **[FR-§12.2-035]** Future native/local capture, once that later layer exists: local logs and auto-capture.

Habit commitment:

- **[FR-§12.2-036]** End onboarding by asking whether the user wants to practice the recommended habit for the next 3 ranked games.
- **[FR-§12.2-037]** The CTA should take the user to Current Habit, where the habit becomes the main object on the page.

### 12.3 Current Habit Page

Purpose:

- **[FR-§12.3-001]** Fast answer: "What should I work on next?"
- **[FR-§12.3-002]** The MVP home should be the Current Habit page. A broader analytics dashboard can come later.
- **[FR-§12.3-003]** In Layer 2.5, this page can show the report-embedded primary habit and last reviewed moment. Persistent habit attempts, pattern memory, and success trends become real in Layer 4.

Elements:

- **[FR-§12.3-004]** Current focus habit.
- **[FR-§12.3-005]** Why this habit was chosen.
- **[FR-§12.3-006]** Cue, action, and success metric for the next ranked game.
- **[FR-§12.3-007]** Attempt slots for the next three ranked games once Layer 4 exists.
- **[FR-§12.3-008]** Evidence count for the habit across recent games once Layer 4 exists.
- **[FR-§12.3-009]** Last reviewed Coach Card.
- **[FR-§12.3-010]** Habit attempts across the next three ranked games once Layer 4 exists.
- **[FR-§12.3-011]** Last reviewed moment.
- **[FR-§12.3-012]** Operational VOD review queue if replay rendering is active.
- **[FR-§12.3-013]** Secondary card: Last match review.
  - **[FR-§12.3-014]** Coach verdict.
  - **[FR-§12.3-015]** Whether the match reinforced the current habit.
  - **[FR-§12.3-016]** One positive behavior.
  - **[FR-§12.3-017]** Link to Coach Card or report.
- **[FR-§12.3-018]** Secondary card: Pattern memory.
  - **[FR-§12.3-019]** Active focus.
  - **[FR-§12.3-020]** Improving pattern.
  - **[FR-§12.3-021]** Recurring strength.
- **[FR-§12.3-022]** Review queue:
  - **[FR-§12.3-023]** Coach Cards ready.
  - **[FR-§12.3-024]** VOD jobs processing.
  - **[FR-§12.3-025]** Uploads waiting.
  - **[FR-§12.3-026]** Future native/local logs waiting to sync after that layer exists.
- **[FR-§12.3-027]** Detail area:
  - **[FR-§12.3-028]** Compact habit success trend.
  - **[FR-§12.3-029]** Mistake trend, positive trend, and role/champion filters after the reviewed-moment loop proves useful.
- **[FR-§12.3-030]** Mistake trend chart, positive trend chart, and broader progress analytics should wait until the reviewed-moment loop is working.

Current Habit rule:

- **[FR-§12.3-031]** The current focus habit should dominate the page.
- **[FR-§12.3-032]** Charts should support the habit story, not compete with it.
- **[FR-§12.3-033]** Review queue status should be operational, useful, and visually secondary.

### 12.4 Coach Card And Match Report Page

Sections:

- **[FR-§12.4-001]** Coach verdict.
- **[FR-§12.4-002]** Next-three-games habit.
- **[FR-§12.4-003]** Reviewed moment timestamp/window.
- **[FR-§12.4-004]** Data receipt showing what evidence was used and what was missing.
- **[FR-§12.4-005]** Evidence label and confidence.
- **[FR-§12.4-006]** What happened.
- **[FR-§12.4-007]** Why it mattered.
- **[FR-§12.4-008]** Better play.
- **[FR-§12.4-009]** Positive behavior to repeat.
- **[FR-§12.4-010]** Evidence drawer.
- **[FR-§12.4-011]** Win condition and role job.
- **[FR-§12.4-012]** Practice plan.
- **[FR-§12.4-013]** Optional detail drawers for CS, build, runes, matchup, win condition, category breakdown, and timeline where they directly support the verdict.
- **[FR-§12.4-014]** More findings as a secondary shelf for paid/deeper reports.

UI rule:

- **[FR-§12.4-015]** Coach Cards and reports must be readable, not noisy dashboards full of disconnected charts.
- **[FR-§12.4-016]** The page should read like a coach's notebook: verdict, evidence, clips, better play, habit.
- **[FR-§12.4-017]** The Coach Card must be readable in under one minute.
- **[FR-§12.4-018]** A full report should pass the 90-second tilted-user test: verdict, one key mistake, one positive, and one habit should be understandable without opening dense charts.
- **[FR-§12.4-019]** The next-game habit must be visible before optional details, charts, filters, or expanded evidence.
- **[FR-§12.4-020]** Above the fold, the page may show only: coach verdict, next-three-games habit, reviewed moment, why it mattered, better play, positive behavior, support label, evidence affordance, and limitations.
- **[FR-§12.4-021]** Charts, category tabs, build/rune shelves, matchup detail, upgrade prompts, and secondary findings must appear below this path.
- **[FR-§12.4-022]** A Coach Card fails UX quality if the user cannot identify the one next-game cue without opening any drawer or scanning any chart.
- **[FR-§12.4-023]** The user should remember one action before queueing the next game.
- **[FR-§12.4-024]** Each major claim should have an evidence affordance the user can open.
- **[FR-§12.4-025]** If the report is limited by missing VOD/local data, the page should say so plainly.
- **[FR-§12.4-026]** Category tabs and filters should not be the main reading path.
- **[FR-§12.4-027]** Finding cards should include what happened, why it mattered, better play, evidence, support label, and practice cue.
- **[FR-§12.4-028]** Shared/exported reports must include support labels, confidence/limits, Riot disclaimer, privacy notice, and third-party anonymization by default.

### 12.5 VOD Review Page

Sections:

- **[FR-§12.5-001]** Upload/dropzone.
- **[FR-§12.5-002]** Match selection.
- **[FR-§12.5-003]** Review scope selection:
  - **[FR-§12.5-004]** Selected-moment review for the first VOD/replay beta.
  - **[FR-§12.5-005]** Role-phase review only after selected-moment review is trusted.
  - **[FR-§12.5-006]** Full-game VOD notebook only after Layer 9 begins.
- **[FR-§12.5-007]** Credit cost preview only when monetized beta or review-unit accounting is active.
- **[FR-§12.5-008]** Job status with clear stages:
  - **[FR-§12.5-009]** Waiting for upload.
  - **[FR-§12.5-010]** Uploading.
  - **[FR-§12.5-011]** Checking replay.
  - **[FR-§12.5-012]** Waiting for compatible renderer.
  - **[FR-§12.5-013]** Rendering selected moment.
  - **[FR-§12.5-014]** Checking rendered clip.
  - **[FR-§12.5-015]** Validating video.
  - **[FR-§12.5-016]** Queued.
  - **[FR-§12.5-017]** Aligning with match timeline.
  - **[FR-§12.5-018]** Selecting review windows.
  - **[FR-§12.5-019]** Analyzing clips.
  - **[FR-§12.5-020]** Composing coach notebook.
  - **[FR-§12.5-021]** Quality check.
  - **[FR-§12.5-022]** Ready.
  - **[FR-§12.5-023]** Limited result.
  - **[FR-§12.5-024]** Failed/refunded.
- **[FR-§12.5-025]** Video player with timeline markers.
- **[FR-§12.5-026]** Prioritized timestamped findings.
- **[FR-§12.5-027]** Evidence-backed major mistakes.
- **[FR-§12.5-028]** Positive plays worth repeating.
- **[FR-§12.5-029]** Better-play alternatives.
- **[FR-§12.5-030]** One-habit practice plan.
- **[FR-§12.5-031]** Category/severity/source filters as secondary controls.
- **[FR-§12.5-032]** Retention setting and delete controls.

Deferred controls:

- **[FR-§12.5-033]** Category/severity/source filters only after there are multiple findings or windows worth filtering.
- **[FR-§12.5-034]** Export button after export/privacy surfaces are ready.
- **[FR-§12.5-035]** Share controls only after redacted-by-default export and revocable links are implemented.

Layer gating:

- **[FR-§12.5-036]** The first VOD page must center one selected review window and one Coach Card enrichment path.
- **[FR-§12.5-037]** Optional native/local capture status must not appear on this page until the native/local capture layer exists, and even then it is operational status only.
- **[FR-§12.5-038]** Full-game, multi-window, clip-library, export polish, and broad filter controls are secondary or deferred surfaces.

Important interaction:

- **[FR-§12.5-039]** Clicking a finding jumps the video to the timestamp.
- **[FR-§12.5-040]** Clicking evidence opens the exact clip, timeline event, or local-log summary behind the claim.
- **[FR-§12.5-041]** Timeline markers should distinguish mistake, positive, objective, teamfight, lane, recall, and vision categories.
- **[FR-§12.5-042]** Next/previous finding controls should let the user review the VOD like a film session.
- **[FR-§12.5-043]** Each VOD-sourced finding should expose whether its claims are `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, or `limited_data`.
- **[FR-§12.5-044]** Failed VOD jobs should not consume credits.
- **[FR-§12.5-045]** Export should include clip-linked findings, not only text.

### 12.6 Progress Page

Sections:

- **[FR-§12.6-001]** Active habit:
  - **[FR-§12.6-002]** Current cue.
  - **[FR-§12.6-003]** Success metric.
  - **[FR-§12.6-004]** Recent evidence.
- **[FR-§12.6-005]** Habit history:
  - **[FR-§12.6-006]** Completed.
  - **[FR-§12.6-007]** Improved.
  - **[FR-§12.6-008]** Regressed.
  - **[FR-§12.6-009]** Paused.
- **[FR-§12.6-010]** Recurring mistake memory:
  - **[FR-§12.6-011]** Pattern cards with evidence and trend.
- **[FR-§12.6-012]** Recurring strengths:
  - **[FR-§12.6-013]** Positive patterns worth repeating.
- **[FR-§12.6-014]** Role/champion detail:
  - **[FR-§12.6-015]** Expandable, not the first screen.
- **[FR-§12.6-016]** Weekly coach note:
  - **[FR-§12.6-017]** Short summary of what changed this week.

Progress rules:

- **[FR-§12.6-018]** Progress should feel like a habit ledger, not a metrics dump.
- **[FR-§12.6-019]** Every active weakness should be paired with at least one strength.
- **[FR-§12.6-020]** Celebrate avoided mistakes and clean games against the current habit, not only wins.
- **[FR-§12.6-021]** Avoid shame language.

### 12.7 Coach Chat Page

Purpose:

- **[FR-§12.7-001]** Let eligible users ask follow-up questions about games and moments the system has already reviewed.
- **[FR-§12.7-002]** The MVP should begin with scoped reviewed-moment follow-up before a full chat page.

Product rule:

- **[FR-§12.7-003]** Coach Chat is not a generic League chatbot.
- **[FR-§12.7-004]** The user must select reviewed evidence before the chat input becomes the primary action.
- **[FR-§12.7-005]** Chat should be easiest to enter from a report, finding, VOD timestamp, current habit, or progress pattern.

Primary flows:

- **[FR-§12.7-006]** Start from a match report: "Ask about this game".
- **[FR-§12.7-007]** Start from a finding: "Ask why this mattered".
- **[FR-§12.7-008]** Start from a VOD-sourced finding: "Ask about this timestamp".
- **[FR-§12.7-009]** Start from a Coach Card: "Ask about this moment".
- **[FR-§12.7-010]** Start from the current habit: "How do I practice this next game?"
- **[FR-§12.7-011]** Start from Progress: "Compare this pattern across recent games."
- **[FR-§12.7-012]** Start from the chat page and select one match, several matches, or all reviewed games.
- **[FR-§12.7-013]** Ask longitudinal questions across champion, role, or time period.

UI requirements:

- **[FR-§12.7-014]** Scope selector: one reviewed match, one VOD review, selected matches, champion, role, current focus habit, or all reviewed games.
- **[FR-§12.7-015]** Empty state: "Choose reviewed evidence first. This coach answers from your reports, VOD-sourced findings, local logs, and saved patterns."
- **[FR-§12.7-016]** Evidence drawer showing cited findings, timestamps, clips, and report sections.
- **[FR-§12.7-017]** Suggested prompts based on the selected game.
- **[FR-§12.7-018]** Clear warning when the answer is based only on stats/timeline and not VOD.
- **[FR-§12.7-019]** Upgrade gating for users without chat access.
- **[FR-§12.7-020]** Generic League questions should be redirected toward reviewed evidence rather than answered as broad advice.
- **[FR-§12.7-021]** Each answer should include direct answer, evidence used, limits, and next-game habit where relevant.
- **[FR-§12.7-022]** Active-match lockout if League is detected as running in a match.
- **[FR-§12.7-023]** Source-scope banner showing whether the answer is based on VOD, timeline, local logs, stats, or knowledge.
- **[FR-§12.7-024]** Refusal state for unsupported hidden-information questions.
- **[FR-§12.7-025]** Thread deletion and export controls.

Example suggested prompts:

- **[FR-§12.7-026]** "What was the biggest reason I lost this game?"
- **[FR-§12.7-027]** "Was this death mechanical or decision-based?"
- **[FR-§12.7-028]** "What did I do well this match?"
- **[FR-§12.7-029]** "What is one habit I should focus on next game?"
- **[FR-§12.7-030]** "Show me patterns across my last five ranked games."

### 12.8 Privacy, Consent, And Legal Surfaces

Minimum product surfaces before launch:

- **[FR-§12.8-001]** Account linking screen showing data accessed, purpose, storage, unlinking, deletion, RSO/manual preview status, and whether match/VOD/chat data becomes coaching memory.
- **[FR-§12.8-002]** Riot disclaimer surface in footer, account linking, reports/exports, optional native app About/settings if built, shared report pages, and billing/onboarding where relevant.
- **[FR-§12.8-003]** Privacy/Data settings with export data, delete account, unlink Riot account, delete VODs, delete reports, delete chat, delete local logs, delete clips, revoke share links, reset mistake memory, and view consent history.
- **[FR-§12.8-004]** Deletion UI that explains source-specific consequences. Deleting a VOD removes playable video, generated clips, VOD-sourced evidence, VOD-sourced chat retrieval, VOD-sourced memory occurrences, and public share links. Reports may remain only after affected claims are removed, retracted, or downgraded to remaining non-deleted evidence.
- **[FR-§12.8-005]** Deletion status UI that distinguishes immediate retrieval/share disablement from async hard deletion, object-storage cleanup, vector cleanup, model-artifact redaction, report revision, and memory recalculation.
- **[FR-§12.8-006]** Replay/VOD processing consent modal explaining `.rofl` rendering, video processing, third-party exposure, retention, generated clips, audio, model providers, and deletion.
- **[FR-§12.8-007]** Native first-run consent explaining local logging, capture/recording, local storage, upload timing, no live advice, pause controls, and local data deletion if optional native capture is built.
- **[FR-§12.8-008]** Share confirmation explaining names/chat/voice exposure and offering redacted export.
- **[FR-§12.8-009]** Chat scope banner showing selected match/history scope and source limits.
- **[FR-§12.8-010]** Billing checkout showing price, renewal, tier limits, VOD credits, cancellation, refunds/credits policy, free tier availability, and non-paywalled privacy rights.
- **[FR-§12.8-011]** Terms/acceptable use prohibiting live assistance misuse, harassment through shared clips, scraping, impersonation, and API bypass.
- **[FR-§12.8-012]** Subprocessor/model disclosure listing storage, video processing, AI providers, billing, auth, analytics, and support processors.

---

## 13. Web Replay Rendering UX Plan

The first serviceable product must work through the web app. Replay rendering is a backend capability surfaced through simple web progress states.

Availability:

- **[FR-§13.0-001]** `.rofl` replay rendering is available from the web app for the supported Layer 3 canary scope as soon as VOD-backed reviewed moments ship.
- **[FR-§13.0-002]** The user uploads/selects the `.rofl`; backend render workers produce WebM/MP4 clips.
- **[FR-§13.0-003]** No desktop install, local helper, manual recording, manual trimming, or codec conversion is required for the normal flow.
- **[FR-§13.0-004]** Optional native/local capture is deferred and should not appear as a primary daily destination until its own entry criteria are met.

### 13.1 Main Views

- **[FR-§13.1-001]** Review setup: match, target player/role, review scope, replay upload/dropzone, fallback video upload.
- **[FR-§13.1-002]** Replay render status: replay uploaded, metadata extracted, render queued, rendering selected windows, rendered clip ready, analysis running.
- **[FR-§13.1-003]** Failure state: unsupported patch, invalid replay, capacity unavailable, Replay API unavailable, render failed, low alignment confidence, fallback upload available.
- **[FR-§13.1-004]** Evidence preview: rendered clip thumbnails, selected timestamps, support labels, privacy controls.
- **[FR-§13.1-005]** Settings: retention, audio processing for fallback videos, deletion, share/export controls.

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

- **[FR-§13.2-001]** Current patch only; no old-patch archive promise until patch rollover is proven.
- **[FR-§13.2-002]** One platform/region or one render environment family first.
- **[FR-§13.2-003]** One target participant per job.
- **[FR-§13.2-004]** One selected review window per job.
- **[FR-§13.2-005]** Explicitly compatible patches/client environments only.
- **[FR-§13.2-006]** Narrow maximum window length, such as 45-75 seconds, until cost and reliability are proven.
- **[FR-§13.2-007]** One cost-controlled render profile, such as 720p/30fps or another chosen default.
- **[FR-§13.2-008]** Hard concurrency cap, such as one or two render slots during private beta.
- **[FR-§13.2-009]** No audio by default.
- **[FR-§13.2-010]** No full-game rendering.
- **[FR-§13.2-011]** No multi-window bundles.
- **[FR-§13.2-012]** No clip library.
- **[FR-§13.2-013]** No user-facing promise of instant processing.
- **[FR-§13.2-014]** No paid credit or provisional review-unit consumption until a usable review is produced.
- **[FR-§13.2-015]** Internal manual supervision is acceptable during private beta as long as users are never asked to convert, record, trim, or codec-manage replay files.

Allowed:

- **[FR-§13.2-016]** Upload `.rofl` through signed URLs.
- **[FR-§13.2-017]** Show target windows selected from Riot timeline and user input.
- **[FR-§13.2-018]** Queue server-side render jobs.
- **[FR-§13.2-019]** Show render progress, retryable failures, fallback upload options, and privacy/deletion controls.
- **[FR-§13.2-020]** Render selected windows first and expand to bundles/full-game only after the selected-window path is reliable.

Forbidden:

- **[FR-§13.2-021]** Asking users to manually convert `.rofl` files as the normal flow.
- **[FR-§13.2-022]** Requiring users to record a whole replay manually before the product can help.
- **[FR-§13.2-023]** Requiring a desktop/local helper for the first `.rofl` review flow.
- **[FR-§13.2-024]** Live-game analysis, tactical recommendations, report previews, or chat.
- **[FR-§13.2-025]** Uploading replay/video artifacts without explicit consent.

`vod_confirmed` label requirements:

- **[FR-§13.2-026]** The rendered clip covers the claimed moment.
- **[FR-§13.2-027]** The relevant player/action is visible enough to support the claim.
- **[FR-§13.2-028]** Game-time/video-time alignment is adequate for the claim.
- **[FR-§13.2-029]** The model observation cites the clip window.
- **[FR-§13.2-030]** The quality gate confirms the claim does not exceed the visible evidence.

If any requirement fails, the claim remains `timeline_supported`, `stat_inferred`, `limited_data`, or unpublished.

### 13.3 Optional Native Capture Later

Native/local capture is a later expansion, not part of the initial web-serviceable product.

Only allowed:

- **[FR-§13.3-001]** Show minimal recording/logging status.
- **[FR-§13.3-002]** Show "analysis will be ready after match".
- **[FR-§13.3-003]** Show storage/capture health and privacy controls.
- **[FR-§13.3-004]** Allow the user to stop logging/recording.

Forbidden:

- **[FR-§13.3-005]** Tactical recommendations.
- **[FR-§13.3-006]** Map prompts.
- **[FR-§13.3-007]** Live matchup advice.
- **[FR-§13.3-008]** Any overlay except a capture-status indicator.
- **[FR-§13.3-009]** Live stats, score, gold, CS, objective timers, item state, ability state, summoner spell state, enemy tracking, performance labels, warnings, report previews, evidence drawers, or coach chat.

Technical guardrails:

- **[FR-§13.3-010]** No live model calls during `CAPTURING_IN_GAME`.
- **[FR-§13.3-011]** No live overlay except a capture-status indicator; capture-status overlays must be independently reviewed before release.
- **[FR-§13.3-012]** No live chat or evidence drawer while an active match is detected.
- **[FR-§13.3-013]** No live upload-to-analysis; uploads may be queued locally and analysis begins after finalization.
- **[FR-§13.3-014]** No tactical notifications, sounds, or prompts based on game events.
- **[FR-§13.3-015]** No Riot API keys or server secrets in any native binary if one exists later.
- **[FR-§13.3-016]** No broad file scanning; only explicitly configured replay/video folders for later native capture.
- **[FR-§13.3-017]** Device pairing tokens should be revocable, scoped, and rotated if native capture exists later.
- **[FR-§13.3-018]** Native updates should be signed.
- **[FR-§13.3-019]** Uninstall should include a delete-local-data path.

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

- **[FR-§13.4-001]** Native capture registers a device with the API after web login if this later layer exists.
- **[FR-§13.4-002]** The API issues short-lived upload tokens.
- **[FR-§13.4-003]** The native binary never contains Riot API secrets.
- **[FR-§13.4-004]** Local logs are uploaded only after match completion, replay completion, or session completion.
- **[FR-§13.4-005]** Late, duplicated, and unmatched uploads are normal states.
- **[FR-§13.4-006]** Use idempotency keys based on `client_session_id`, `batch_index`, and checksum.
- **[FR-§13.4-007]** Match linking should be confidence-scored using PUUID, observed start/end time, duration, champion/role metadata when available, and platform region.
- **[FR-§13.4-008]** A late matched log should enqueue a new report revision with `support_label=local_log_supported` where appropriate instead of mutating an old published report.

---

## 14. Backend Services

### 14.1 API Service

Responsibilities:

- **[FR-§14.1-001]** Auth/session management.
- **[FR-§14.1-002]** User/account management.
- **[FR-§14.1-003]** Riot account linking.
- **[FR-§14.1-004]** Match import requests.
- **[FR-§14.1-005]** Review-window selection and reviewed-moment APIs.
- **[FR-§14.1-006]** Coach Card retrieval.
- **[FR-§14.1-007]** Report retrieval.
- **[FR-§14.1-008]** Evidence retrieval APIs for report claims.
- **[FR-§14.1-009]** Mistake memory, practice habit, and habit-attempt APIs.
- **[FR-§14.1-010]** Coach chat thread/message APIs.
- **[FR-§14.1-011]** Replay asset, replay render job, render status, render-worker orchestration, and rendered-asset upload APIs.
- **[FR-§14.1-012]** VOD upload signed URLs.
- **[FR-§14.1-013]** Subscription/tier checks and review-credit accounting.
- **[FR-§14.1-014]** Optional native/local capture device registration only if that later layer exists.
- **[FR-§14.1-015]** Source lifecycle registry and source-lineage traversal.
- **[FR-§14.1-016]** Synchronous retrieval-disablement for deletion requests before async hard deletion/revision jobs.
- **[FR-§14.1-017]** Tenant isolation enforcement and RLS-safe query patterns.
- **[FR-§14.1-018]** Manual-preview versus verified-account authorization gates.
- **[FR-§14.1-019]** Consent records, privacy deletion requests, export requests, and share-link revocation.
- **[FR-§14.1-020]** Account unlinking and source-deletion propagation.
- **[FR-§14.1-021]** Log redaction so secrets, signed URLs, chat content, video URLs, and API keys do not leak into logs or crash reports.

Layer gating:

- **[FR-§14.1-022]** Layers 1/2 expose Riot import, Coach Card, report, evidence, and quality-check APIs.
- **[FR-§14.1-023]** Mistake memory and habit-attempt APIs activate with Layer 4.
- **[FR-§14.1-024]** Replay render, VOD signed upload, and review-credit APIs activate with Layer 3/5.
- **[FR-§14.1-025]** Coach chat APIs activate with Layer 6/10.
- **[FR-§14.1-026]** Server-side replay render APIs activate with Layer 3; optional native/local capture device registration activates only in the later native capture layer.

### 14.2 Riot Sync Worker

Responsibilities:

- **[FR-§14.2-001]** Fetch match IDs.
- **[FR-§14.2-002]** Fetch match detail.
- **[FR-§14.2-003]** Fetch match timeline.
- **[FR-§14.2-004]** Fetch Data Dragon metadata.
- **[FR-§14.2-005]** Normalize raw data.
- **[FR-§14.2-006]** Respect rate limits and retry headers.
- **[FR-§14.2-007]** Centralize Riot API key use on the server only.
- **[FR-§14.2-008]** Implement per-key/per-user throttles, retry headers, backoff, queueing, caching, audit logs, and kill switches.

### 14.3 Coaching Worker

Responsibilities:

- **[FR-§14.3-001]** Generate stat/timeline reports.
- **[FR-§14.3-002]** Generate `timeline_supported` Coach Cards.
- **[FR-§14.3-003]** Select and prioritize candidate review windows.
- **[FR-§14.3-004]** Generate deterministic candidate claims before model synthesis.
- **[FR-§14.3-005]** Pass only validated candidate claims and evidence summaries into final synthesis for Layer 2 timeline Coach Cards.
- **[FR-§14.3-006]** Combine match data with local logs when optional native/local-log enrichment exists.
- **[FR-§14.3-007]** Create category findings.
- **[FR-§14.3-008]** Generate CS/min phase trackers and long-term farming trend analysis.
- **[FR-§14.3-009]** Evaluate build path and item timing against champion, role, matchup, enemy team, and game state.
- **[FR-§14.3-010]** Evaluate rune choices against matchup, role, champion plan, and observed playstyle.
- **[FR-§14.3-011]** Generate win condition reads and post-game "which lane/side should we have played toward" analysis.
- **[FR-§14.3-012]** Generate role-specific coaching modules for laners, junglers, supports, and carries.
- **[FR-§14.3-013]** Attach claim-level evidence references, confidence, and support labels to every major finding.
- **[FR-§14.3-014]** Populate `known`, `inferred`, `unknown`, `repeatable_cue`, `data_limitations`, and finding-level `quality_status` for every publishable major finding.
- **[FR-§14.3-015]** Store claim-level validator results with each published finding.
- **[FR-§14.3-016]** Separate known facts, inferred coaching interpretation, and unknown evidence gaps in report output.
- **[FR-§14.3-017]** Refuse to publish model-created facts that are not traceable to candidate claims or evidence items.
- **[FR-§14.3-018]** Calibrate finding severity against evidence strength so `stat_inferred` issues cannot become critical without stronger support.
- **[FR-§14.3-019]** Run report quality gates before publishing.
- **[FR-§14.3-020]** Run targeted retry/refinement passes for fixable quality failures.
- **[FR-§14.3-021]** Generate mistake pattern updates and persistent practice habits when Layer 4 exists.
- **[FR-§14.3-022]** Generate habit attempts after later match imports when Layer 4 exists.
- **[FR-§14.3-023]** Generate final report JSON and display text.
- **[FR-§14.3-024]** Version report schemas.
- **[FR-§14.3-025]** Reject report generation for active or unfinalized live/local capture sessions if optional native capture exists.
- **[FR-§14.3-026]** Retrieval-disable or delete derived report chunks and pattern occurrences when source reports/matches are deleted.

### 14.4 Video Worker

Responsibilities:

- **[FR-§14.4-001]** Consume rendered replay outputs exactly like uploaded videos after FFmpeg probe succeeds.
- **[FR-§14.4-002]** Probe video metadata.
- **[FR-§14.4-003]** Segment video, starting with selected reviewed-moment windows.
- **[FR-§14.4-004]** Extract frames/clips.
- **[FR-§14.4-005]** Run visual analysis.
- **[FR-§14.4-006]** Link findings to timestamps.
- **[FR-§14.4-007]** Manage processing costs.
- **[FR-§14.4-008]** Enforce duration caps and review-credit policies.
- **[FR-§14.4-009]** Extract role-specific review windows, including lane phase, first clear, first reset, objective setup, side-lane transition, and decisive fights.
- **[FR-§14.4-010]** Produce visual observations for wave state, spacing, clear efficiency, pathing, teamfight positioning, and target selection.
- **[FR-§14.4-011]** Produce camera/map-awareness observations only from uploaded player-POV evidence or a future source that captures camera state; replay-rendered world VOD must mark camera awareness as unsupported.
- **[FR-§14.4-012]** Emit VOD segment observations as `evidence_items` that can be reused by reports and chat.
- **[FR-§14.4-013]** Write publishable VOD coaching claims into canonical `coaching_claims` under durable `coaching_findings`.
- **[FR-§14.4-014]** Enforce VOD retention/deletion status before processing.
- **[FR-§14.4-015]** Delete generated clips, VOD segment artifacts, embeddings, share links, and VOD-sourced evidence when the parent VOD is deleted.

### 14.4.1 Replay Render Worker

Replay rendering is backend infrastructure, not a browser task and not a required desktop app.

Replay rendering is also a compliance-sensitive production dependency. Before public launch, the render-worker architecture, replay-control usage, client environment, and storage/consent flow must be represented accurately in the Riot Developer Portal product description or otherwise reviewed through the appropriate Riot channel. If approval, patch compatibility, or capacity is uncertain, the product must fall back to timeline-only review or user-provided video without pretending visual review occurred.

Responsibilities:

- **[FR-§14.4.1-001]** Consume `replay_render_request` jobs from Redis while persisting authoritative state in Postgres.
- **[FR-§14.4.1-002]** Fetch uploaded `.rofl` files from private object storage using short-lived service credentials.
- **[FR-§14.4.1-003]** Verify replay file integrity, region/platform metadata, patch/client compatibility, render budget, and requested windows.
- **[FR-§14.4.1-004]** Run isolated replay-capable render environments for supported League client versions.
- **[FR-§14.4.1-005]** Launch replay playback inside the render environment, seek to selected windows, record output, and encode WebM/MP4 artifacts.
- **[FR-§14.4.1-006]** Prefer selected-window rendering first; do not default to full-game rendering until latency, cost, storage, and quality are proven.
- **[FR-§14.4.1-007]** Upload rendered artifacts to private object storage with checksums.
- **[FR-§14.4.1-008]** Update `replay_render_jobs`, `vod_assets`, and related status fields after each durable step.
- **[FR-§14.4.1-009]** Emit structured phase-level status events: `worker_preflight`, `fetching_replay`, `environment_preparing`, `client_launching`, `replay_loading`, `replay_api_ready`, `seeking_window`, `recording_window`, `uploading_rendered_artifact`, and `verifying_rendered_artifact`.
- **[FR-§14.4.1-010]** Register worker capabilities: supported client versions, render profiles, environment family, max concurrency, health, and Replay API schema hash.
- **[FR-§14.4.1-011]** Acquire jobs through short-lived leases; heartbeat during each phase; release, retry, or fail jobs on lease expiry according to attempt count and durable stage.
- **[FR-§14.4.1-012]** Use idempotency keys based on `replay_asset_id + requested_window_set_digest + render_profile_id + environment_family + required_client_version`; do not include a specific worker ID so jobs can retry on another worker.
- **[FR-§14.4.1-013]** Emit the full required failure enum defined in section 10.3, including policy/blocking states such as `client_auth_required`, `client_terms_or_update_blocked`, and `anti_cheat_or_policy_blocked`.
- **[FR-§14.4.1-014]** Never decide billing. Workers report render facts; the API/credit service decides hold release, partial acceptance, refund, or consumption.
- **[FR-§14.4.1-015]** Never consume paid credits for failed technical render jobs.
- **[FR-§14.4.1-016]** Keep render-worker logs free of signed URLs, user secrets, Riot API keys, chat text, raw private video links, and full replay object URLs. Store structured and redacted diagnostic logs in private object storage with retention controls.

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

- **[FR-§14.4.1-017]** `input_signed_get_url_ref`, worker credentials, and callback auth are opaque secret references; raw signed URLs are never serialized into durable logs or model-visible artifacts.
- **[FR-§14.4.1-018]** `target_puuid_ref` should be encrypted, hashed, or otherwise minimized for the worker; the worker needs targeting context, not broad account history.
- **[FR-§14.4.1-019]** `render_profile.profile_id`, `environment_family`, and `required_client_version` are part of job idempotency and capability matching.
- **[FR-§14.4.1-020]** The worker must verify replay checksum, requested windows, render profile, patch/client compatibility, and Replay API readiness before recording.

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

- **[FR-§14.4.1-021]** Railway may run the dispatcher/orchestrator and status/event ingestion, but render execution should default to a specialized host until ordinary app hosting is proven to satisfy League client OS/GPU/display/client-version, Replay API, object-storage, isolation, and policy requirements.
- **[FR-§14.4.1-022]** Keep the render worker contract portable so this subsystem can move among Railway, Fly.io, AWS/GCP/Azure cloud workstations, Kubernetes, bare-metal GPU/graphics hosts, a controlled physical render box, or another approved specialized host without changing the web/API contract.

Contract coverage anchors:

- **[FR-§14.4.1-023]** `replay_render_request` payloads must include the listed schema/job, tenant/user, replay asset, match context, requested windows, render profile, storage, callback, and budget fields.
- **[FR-§14.4.1-024]** Successful `replay_render_result` payloads must include the listed environment, output, metrics, and log fields for each rendered window.
- **[FR-§14.4.1-025]** Failed `replay_render_result` payloads must include the listed failure code, failure stage, retryability, user-visible message key, diagnostic artifact, credit action, and next-action fields.

### 14.4.2 AI Analysis Pipeline

The MVP AI pipeline should use the OpenAI API directly, not the OpenAI Agents SDK as the core execution engine.

Primary approach:

- **[FR-§14.4.2-001]** Use OpenAI Responses API for multimodal analysis, structured observations, final synthesis, and evaluator/quality passes.
- **[FR-§14.4.2-002]** Use Structured Outputs / JSON Schema for model responses whenever observations become durable product state.
- **[FR-§14.4.2-003]** Packetize clips into selected frames/keyframes/crops plus structured context for observation calls rather than assuming full-match native video ingestion.
- **[FR-§14.4.2-004]** Keep an internal `AiProvider` abstraction so future providers can be tested, but implement OpenAI first.
- **[FR-§14.4.2-005]** Use cheaper/smaller models only for low-risk classification or prefiltering; use the strongest selected model for high-value VOD coaching synthesis.
- **[FR-§14.4.2-006]** Store model input digests, prompt versions, model versions, raw attempt artifacts, structured outputs, costs, and quality-gate results.

Do not use Agents SDK for MVP core analysis because the first product needs deterministic, inspectable, retryable worker steps with explicit cost and quality controls. Agentic tool loops may be introduced later for Pro/full-game reviews after the deterministic pipeline proves quality.

Pipeline:

1. **[FR-§14.4.2-007]** Riot context builder converts match/timeline data into compact structured context: target player, champion, role, rank context, teams, objectives, deaths, items, gold/XP swings, and nearby timeline events.
2. **[FR-§14.4.2-008]** Candidate claim builder creates deterministic timeline/stat claims for Layer 2, including death/objective timing, item/CS windows, gold/XP swings, and explicit missing-evidence limits.
3. **[FR-§14.4.2-009]** Review-window selector chooses candidate windows programmatically from deaths, objective setups, recall/tempo spots, jungle pathing windows, lane-priority conflicts, and major swings.
4. **[FR-§14.4.2-010]** Video packet builder uses FFmpeg/PyAV/OpenCV to probe rendered video, extract clips/keyframes/crops, align game-time/video-time, and attach nearby Riot timeline context.
5. **[FR-§14.4.2-011]** Observation calls send selected frame packets plus structured context to OpenAI Responses API and require JSON observations with visible evidence, known/inferred/unknown fields, better-play options, confidence, and limitations.
6. **[FR-§14.4.2-012]** Programmatic validator rejects or downgrades hidden-information claims, unsupported visual claims, generic advice, timestamp mismatches, missing evidence, and findings without a practical better play.
7. **[FR-§14.4.2-013]** Claim-level validator verifies every generated claim against source scope, visibility-to-player, camera perspective, timestamp alignment, and evidence refs.
8. **[FR-§14.4.2-014]** Synthesis call generates the final Coach Card/report only from validated observations, candidate claims, and timeline facts.
9. **[FR-§14.4.2-015]** Final evaluator checks generic prose, role/rank fit, hollow positivity, finding overload, hidden-information implications, and one-habit clarity.
10. **[FR-§14.4.2-016]** Persistence writes `evidence_items`, `coaching_claims`, `coaching_findings`, `claim_evidence_refs`, summary `finding_evidence_refs`, report JSON, quality checks, and model attempt artifacts.
11. **[FR-§14.4.2-017]** Publication occurs only after deterministic blocking checks pass.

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

- **[FR-§14.4.2-018]** A VOD observation is not itself a published coaching claim.
- **[FR-§14.4.2-019]** A publishable VOD claim requires a compatible observation, sufficient timestamp alignment for the claimed precision, primary evidence refs to the segment, and any needed timeline context.
- **[FR-§14.4.2-020]** Replay-world observations may support visible world-state claims, but camera-awareness and cursor/screen-attention claims must be blocked unless the evidence scope is uploaded player POV or a future camera-state source.
- **[FR-§14.4.2-021]** Replay-only hidden information may be described only as post-game context and cannot be used as the fault basis unless visibility-to-player/team evidence supports it.
- **[FR-§14.4.2-022]** The merge step must separate visible fact, coaching inference, better-play alternative, positive behavior, and limitation claims into separate `coaching_claims`.
- **[FR-§14.4.2-023]** If the observation cannot support a better-play cue or repeatable positive cue, it may remain an evidence item or limitation but must not publish as a major finding.

### 14.5 Mistake Memory Service

Responsibilities:

- **[FR-§14.5-001]** Normalize report findings and VOD-sourced findings into persistent mistake/strength pattern keys.
- **[FR-§14.5-002]** Track weighted occurrences across matches using severity, impact, evidence strength, recency, role/champion fit, and rank band.
- **[FR-§14.5-003]** Maintain separate states for `watchlist_pattern`, `active_pattern`, `current_focus_habit`, `one_game_focus_habit`, `positive_strength_pattern`, `archived`, and `source_removed`.
- **[FR-§14.5-004]** Apply occurrence weights, evidence caps, dispute caps, role/champion fit, and source-deletion recalculation before promoting any habit.
- **[FR-§14.5-005]** Promote recurring issues into active focus habits.
- **[FR-§14.5-006]** Track habit attempts as `not_observed`, `succeeded`, `repeated`, `unclear`, or `needs_vod`.
- **[FR-§14.5-007]** Promote recurring strengths into positive patterns when evidence shows repeatable value.
- **[FR-§14.5-008]** Avoid merging unrelated cross-role or cross-champion events into one habit unless the behavior is genuinely transferable.
- **[FR-§14.5-009]** Decay inactive patterns and track recent wins against the pattern.
- **[FR-§14.5-010]** Track when a habit improves or regresses.
- **[FR-§14.5-011]** Expose progress data to Current Habit first, then to Progress pages after that layer exists. Do not require or center a broad dashboard.
- **[FR-§14.5-012]** Feed recurring pattern context into future reports and coach chat.
- **[FR-§14.5-013]** Make pattern evidence visible, exportable, archivable/resettable, and deletable.
- **[FR-§14.5-014]** Remove or recalculate occurrences when source reports, VODs, or local logs are deleted.
- **[FR-§14.5-015]** Never let `limited_data` or `stat_inferred` findings promote a durable pattern by volume alone.
- **[FR-§14.5-016]** Reject memory writes for manual-preview subjects unless an approved ownership-verification model has upgraded the subject.

### 14.6 Coach Chat Service

Responsibilities:

- **[FR-§14.6-001]** Create and manage chat threads.
- **[FR-§14.6-002]** Enforce subscription-tier access.
- **[FR-§14.6-003]** Start with scoped "Ask about this moment" follow-up before broad chat surfaces.
- **[FR-§14.6-004]** Resolve tenant, user, deletion status, source lifecycle status, allowed match set, and allowed source set first, then retrieve relevant report, claim, finding, evidence, VOD observation, local-log, and mistake-pattern chunks only from layers that are active.
- **[FR-§14.6-005]** Generate grounded answers with citations.
- **[FR-§14.6-006]** Separate answer, evidence, inference, limits, confidence, and practice habit in the response schema.
- **[FR-§14.6-007]** Store chat messages and cited evidence.
- **[FR-§14.6-008]** Refuse or qualify answers when evidence is missing.
- **[FR-§14.6-009]** Support match-scoped and cross-match questions.
- **[FR-§14.6-010]** Include current focus habit and recurring mistake context when relevant.
- **[FR-§14.6-011]** Enforce that match-specific evidence is retrieved before longitudinal memory or generic champion knowledge influences the answer.
- **[FR-§14.6-012]** Enforce recurring-memory retrieval before generic champion knowledge.
- **[FR-§14.6-013]** Enforce active-match lockout.
- **[FR-§14.6-014]** Enforce `tenant_id`, `user_id`, source scope, retrieval eligibility, source deletion status, and tenant isolation at the service/database layer.
- **[FR-§14.6-015]** Refuse live tactical help, hidden-information guesses, teammate scoring, and MMR/ELO replacement framing.
- **[FR-§14.6-016]** Refuse teammate intent, griefing, comms, true-MMR, and live tactical questions through schema-level `answer_type = refused | insufficient_evidence`.
- **[FR-§14.6-017]** Store per-answer claim objects, not only final text.
- **[FR-§14.6-018]** Support chat thread export and deletion.

Implementation notes:

- **[FR-§14.6-019]** Use a structured prompt that separates evidence from user question.
- **[FR-§14.6-020]** Use a retrieval layer backed by Postgres full-text search and/or vector search.
- **[FR-§14.6-021]** Keep source filters strict by `tenant_id` and `user_id` so users can never retrieve another player's private reviews.
- **[FR-§14.6-022]** Exclude active/unfinalized local capture sessions and deleted sources from retrieval.
- **[FR-§14.6-023]** Version chat prompts and answer schemas the same way report schemas are versioned.
- **[FR-§14.6-024]** Add evaluator checks for unsupported hidden-information claims, generic answers, missing citations, and answers that imply live-game coaching.
- **[FR-§14.6-025]** Use a citation verifier that rejects assistant messages before storage if any match-specific claim lacks an allowed citation.
- **[FR-§14.6-026]** Use a generic-knowledge-dominance evaluator so League theory can frame an answer only after reviewed-game evidence has done the core work.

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

- **[FR-§14.7-001]** Railway service: FastAPI API.
- **[FR-§14.7-002]** Railway service: Python worker process for Riot import, report generation, quality gates, memory updates, chat chunking, and video packet preparation.
- **[FR-§14.7-003]** Railway Redis: queue transport/cache/transient coordination.
- **[FR-§14.7-004]** Supabase Postgres: durable database and job authority.
- **[FR-§14.7-005]** Cloudflare R2 or Supabase Storage: `.rofl`, rendered WebM/MP4, clips, frames, and artifacts.
- **[FR-§14.7-006]** Replay render dispatcher/orchestrator and status/event ingestion: Railway-compatible.
- **[FR-§14.7-007]** Replay render execution workers: specialized host by default until proven otherwise. The execution host must satisfy League client OS/GPU/display/client-version requirements, Replay API readiness, object-storage access, isolation, log redaction, and policy approval.
- **[FR-§14.7-008]** The API contract must not change when moving render execution among Railway, a cloud GPU/workstation VM, a bare-metal render box, Kubernetes, or another provider.
- **[FR-§14.7-009]** OpenAI API: multimodal observations, structured outputs, final synthesis, and evaluator passes.

Required controls:

- **[FR-§14.7-010]** Route-aware Riot API rate limiting and retry handling.
- **[FR-§14.7-011]** Separate job steps for match list, match detail, timeline, normalization, report generation, quality checks, and publication.
- **[FR-§14.7-012]** Idempotency keys for imports, raw snapshots, report generation, replay assets, replay render jobs, rendered asset uploads, VOD upload completion, VOD segments, local log batches, and knowledge chunks.
- **[FR-§14.7-013]** Exponential backoff for transient HTTP/provider failures, while honoring provider retry headers when available.
- **[FR-§14.7-014]** Dead-letter states for repeated job failures.
- **[FR-§14.7-015]** Model outputs stored as attempt artifacts and published only after quality checks pass.
- **[FR-§14.7-016]** Private object storage keys, signed uploads/downloads, checksum verification, and lifecycle cleanup for raw VODs/clips.
- **[FR-§14.7-017]** Pull-based render worker leases with capability registration, lease expiry, phase heartbeats, and health checks.
- **[FR-§14.7-018]** A worker capability registry for `environment_family`, supported client versions, render profiles, max concurrency, health, and Replay API schema hash.
- **[FR-§14.7-019]** Redacted render logs and diagnostic bundles stored privately with retention limits.
- **[FR-§14.7-020]** Correlation IDs from API request through worker jobs.
- **[FR-§14.7-021]** Metrics for queue depth, job age, Riot API retries, report quality pass/fail rate, evidence coverage, VOD segment success rate, render success rate by patch/environment, render queue age, render wall-clock per clip second, alignment confidence distribution, failure-code distribution, fallback-video rate, processing cost, and chat citation coverage.
- **[FR-§14.7-022]** Tests that assert chat retrieval always filters by `tenant_id`, `user_id`, resolved match scope, resolved source scope, retrieval eligibility, deletion status, and tier.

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

- **[FR-ADR-001-001]** The app can log during games, but coaching feedback is generated after the match.
- **[FR-ADR-001-002]** Any future native/local capture workflow must enforce the `DISCONNECTED -> LINKED_IDLE -> CAPTURING_IN_GAME -> MATCH_ENDED_PENDING_UPLOAD -> UPLOADING_POST_GAME -> PROCESSING_POST_GAME -> REPORT_READY` state machine.
- **[FR-ADR-001-003]** During `CAPTURING_IN_GAME`, coaching UI, chat, analysis output, report generation, contextual stats, alerts, evidence drawers, and upload-to-analysis are disabled.
- **[FR-ADR-001-004]** All report generation, chat retrieval, evidence drawers, and match-specific model calls must pass the `source_session` gate: post-game eligible or published, not active, not unfinalized, not deleted, and covered by valid consent.

Rationale:

- Keeps the product focused on learning.
- Reduces Riot policy risk.
- Avoids creating a live decision assistant.

Trade-off:

- Requires more backend state and source-state gating, but prevents product drift from post-game review into live tactical assistance.

### ADR-002: PUUID as Canonical Player ID

Decision:

- **[FR-ADR-002-001]** Store users by PUUID and display Riot ID.

Rationale:

- Riot's current direction is away from summoner-name-based identity.
- PUUID is stable for match/history lookups.

### ADR-003: Monorepo

Decision:

- **[FR-ADR-003-001]** Use a monorepo with web, API, replay-render workers, AI/video workers, and shared packages.

Rationale:

- Shared schemas matter heavily.
- Web, API, render workers, and AI/video workers need shared schemas and product language.
- Keeps early development fast.

### ADR-004: Web-First Product With Server-Side Replay Rendering

Decision:

- **[FR-ADR-004-001]** The first serviceable product is a web app.
- **[FR-ADR-004-002]** `.rofl` replay rendering is handled by backend/server-side render workers, not by a required desktop app.
- **[FR-ADR-004-003]** Users upload/select replays through the web app and receive rendered WebM/MP4 clips plus coaching in the web app.
- **[FR-ADR-004-004]** Layer 3 proves this through a stable replay/VOD job contract plus a narrow private render canary before broad external availability.
- **[FR-ADR-004-005]** Optional native/local capture is deferred and must never be required for the first VOD-backed reviewed-moment flow.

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

- **[FR-ADR-005-001]** VOD review must be a queued asynchronous workflow, not a request/response API call.
- **[FR-ADR-005-002]** VOD processing uses separate state machines for assets, jobs, and segments.
- **[FR-ADR-005-003]** Replay inputs, replay render jobs, rendered VOD assets, VOD analysis jobs, and VOD segments have separate state families.
- **[FR-ADR-005-004]** Segment observations become `evidence_items`; publishable VOD claims become canonical `coaching_claims` under `coaching_findings`.
- **[FR-ADR-005-005]** Segment budgets, deterministic segment keys, partial-completion policy, and backfill windows are required cost and quality controls.
- **[FR-ADR-005-006]** Credits/review units use hold/release/consume states and are consumed only after a passed review or explicit user acceptance of a usable partial/limited result.

Rationale:

- Video processing is slow and expensive.
- Jobs need retries, progress state, and partial outputs.
- Segment-level state prevents expensive successful analysis from being rerun after a later merge or publish failure.

### ADR-005.5: ROFL Replay Rendering Is A First-Class Evidence Path

Decision:

- **[FR-ADR-005-007]** A downloaded `.rofl` replay is the preferred consumer input for VOD-backed reviewed-moment coaching when available.
- **[FR-ADR-005-008]** `.rofl` files must be rendered into WebM/MP4 through compatible server-side replay render environments before visual analysis.
- **[FR-ADR-005-009]** The product owns replay rendering as backend infrastructure; users should not be asked to manually convert, record, trim, install helpers, or codec-manage replays as the normal flow.
- **[FR-ADR-005-010]** Fallback video upload remains optional for unsupported patches, render failures, capacity limits, or users who already have a recording.
- **[FR-ADR-005-011]** The first render proof is a current-patch, one-window, one-target-participant, one-profile private canary with hard concurrency caps and no full-game or old-patch promise.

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

- **[FR-ADR-006-001]** The AI chat bot must answer from retrieved report/VOD/local-log evidence, not from generic League knowledge alone.
- **[FR-ADR-006-002]** Chat must resolve an explicit thread scope, allowed match set, and allowed source/evidence set before full-text or vector retrieval.
- **[FR-ADR-006-003]** Retrieval must filter by `tenant_id`, `user_id`, allowed matches, allowed source objects, source lifecycle status, retrieval eligibility, deletion status, quality status, source type, and subscription tier before semantic ranking.
- **[FR-ADR-006-004]** Chat must retrieve match-specific reviewed evidence first, scoped mistake/strength memory second, and generic champion knowledge only as labeled context after reviewed evidence has answered what it can.
- **[FR-ADR-006-005]** Match-specific chat claims must be represented as claim objects with citations and validator results before an assistant message is stored.
- **[FR-ADR-006-006]** Generic League knowledge may frame an answer only after scoped reviewed-game evidence has answered what it can.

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

- **[FR-ADR-007-001]** Every major match-specific claim must include evidence references, a confidence value, and a canonical support label.
- **[FR-ADR-007-002]** Every major finding must be stored as a durable `coaching_findings` row with one or more `coaching_claims` linked to `evidence_items` through `claim_evidence_refs`.
- **[FR-ADR-007-003]** Support labels are assigned per major claim, not just per report or finding.
- **[FR-ADR-007-004]** The canonical persisted labels are `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, and `limited_data`; deprecated phrase labels are normalized before persistence.
- **[FR-ADR-007-005]** Evidence compatibility checks are assigned per claim. A finding may not inherit `vod_confirmed` for all text merely because one VOD segment exists.
- **[FR-ADR-007-006]** If a finding contains multiple major claims with different support levels, the claims must be persisted separately under the finding or the finding must be split into atomic findings.
- **[FR-ADR-007-007]** Every major finding must separate known facts, inferred coaching interpretation, unknown evidence gaps, repeatable cue, and data limitations.
- **[FR-ADR-007-008]** Evidence objects carry privacy, redaction, visibility, and source-deletion metadata.
- **[FR-ADR-007-009]** Evidence objects must record source scope, player visibility, and camera perspective.
- **[FR-ADR-007-010]** Replay-world VOD and uploaded player-POV evidence are distinct. Camera/map-awareness, screen-attention, cursor-visible mechanics, and player-POV UI claims require uploaded player-POV evidence or a future camera-state source.

Rationale:

- This is the core trust mechanism that separates the product from vague AI coaching.
- Users should know whether a claim was `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, or `limited_data`.
- Evidence citations stay central, but they are private by default and governed by export, deletion, and sharing controls.

Trade-off:

- Report generation becomes stricter and harder.
- Some reports may need to show "limited data" instead of pretending to know.

### ADR-008: Mistake Memory Is A Core Product Primitive

Decision:

- **[FR-ADR-008-001]** Recurring mistakes and recurring strengths are first-class entities, not just dashboard summaries.
- **[FR-ADR-008-002]** Pattern promotion uses weighted evidence, recency, role/champion fit, rank band, and decay.
- **[FR-ADR-008-003]** `limited_data` findings can support later review but cannot independently promote an active habit or strength.
- **[FR-ADR-008-004]** Durable recurring patterns require explicit weighted thresholds and contribution caps.
- **[FR-ADR-008-005]** A single critical `vod_confirmed` issue may create a temporary one-game focus habit, but must not be represented as a recurring pattern.
- **[FR-ADR-008-006]** Disputed, deleted, `limited_data`, and `stat_inferred` findings are capped or excluded by deterministic rules.
- **[FR-ADR-008-007]** Manual-preview subjects are not memory-eligible until account ownership is verified.

Rationale:

- Improvement happens over repeated games, not one isolated report.
- This creates a durable moat against basic stat tools because the product learns the player's habits.

Trade-off:

- Requires careful normalization so patterns are useful and not noisy.

### ADR-009: Reports Must Pass Coaching Quality Gates

Decision:

- **[FR-ADR-009-001]** Reports should be scored before publication and withheld or regenerated if they are too generic, unsupported, or not actionable.
- **[FR-ADR-009-002]** `pass`, `needs_revision`, `limited_data`, and `fail` have distinct product behavior. `limited_data` may be shown only with visible limits and a conservative measurable habit; `fail` is never shown.
- **[FR-ADR-009-003]** Quality gates apply to report-level structure and finding-level evidence, not just final prose.
- **[FR-ADR-009-004]** Quality gates also apply at the claim level.
- **[FR-ADR-009-005]** A `pass` report requires one evidenced or conservative evidence-backed positive behavior and one measurable primary habit.
- **[FR-ADR-009-006]** Model-as-judge evaluators may require revision, but deterministic validators own evidence compatibility, source deletion, active-match lockout, tenant isolation, and publication permission.

Rationale:

- AI coaching products lose trust quickly when they produce confident generic advice.
- Quality gates keep the product closer to a serious coaching standard.

Trade-off:

- More model/worker cost.
- Slower report generation in some cases.

### ADR-010: Privacy And Consent Are Product Primitives

Decision:

- **[FR-ADR-010-001]** Consent records, deletion requests, exports, share links, retention rules, and source-deletion markers are first-class product/data-model concerns.
- **[FR-ADR-010-002]** Deleting a source must synchronously retrieval-disable descendant findings, claims, evidence refs, knowledge chunks, embeddings, clips, signed URLs, share links, and mistake-memory occurrences. Hard deletion and report revision may be asynchronous, but retrieval disablement is not best effort.
- **[FR-ADR-010-003]** Content-bearing model attempt artifacts are derived artifacts and must be deleted or redacted when their source is deleted. Minimal non-content operational audit may remain.
- **[FR-ADR-010-004]** Privacy controls are available to all users regardless of subscription tier.

Rationale:

- The product stores sensitive gameplay history, VODs, local logs, coaching judgments, and chat history.
- Evidence-backed coaching builds trust only if users can understand, export, delete, and control the data behind it.

Trade-off:

- Adds implementation work early, but avoids retrofitting privacy into core evidence, VOD, chat, and memory systems later.

### ADR-011: Reviewed Moment Is The MVP Product Unit

Decision:

- **[FR-ADR-011-001]** The first shippable coaching output is a Coach Card for one reviewed moment, not a full analytics report.
- **[FR-ADR-011-002]** Broad reports, dashboards, and chat should compose around reviewed moments after the reviewed-moment loop proves useful.
- **[FR-ADR-011-003]** Server-rendered selected-moment VOD should ship before optional native/local logging and before full-game VOD. Manual selected-moment upload is only the fallback path.
- **[FR-ADR-011-004]** The MVP Coach Card must prove one claim-level evidence chain, one evidenced or conservative evidence-backed positive behavior, and one measurable next-game habit before broader report modules expand.

Rationale:

- The product thesis depends on users feeling that a coach reviewed their game.
- One high-confidence moment with evidence, a better play, an evidence-backed positive behavior, and a next-game habit proves the coaching loop faster than a broad stat report.
- A thin replay-rendered VOD proof lets the product test premium emotional value without building native/local capture, local logs, or full-game video review.

Trade-off:

- The MVP covers fewer roles and fewer report sections, but the coaching quality bar is higher.

### ADR-012: Raw Inputs, Derived Metrics, Evidence, And Publications Are Separate

Decision:

- **[FR-ADR-012-001]** Riot match/timeline payloads are stored as immutable raw snapshots while retained.
- **[FR-ADR-012-002]** Normalized tables store only facts needed for lists, filters, joins, and common heuristics.
- **[FR-ADR-012-003]** Derived metrics are first-class reproducible artifacts with schema versions, input digests, source lineage, deletion status, and retrieval eligibility.
- **[FR-ADR-012-004]** Evidence items are user-facing citation targets that point to raw snapshot paths, derived metrics, report sections, VOD segments, local-log windows, or mistake patterns.
- **[FR-ADR-012-005]** Coaching claims are the enforceable citation grain for match-specific assertions.
- **[FR-ADR-012-006]** Coaching findings are the durable user-facing coaching units that group claims into reviewed moments and habits.
- **[FR-ADR-012-007]** Reports are generated publication artifacts and are revised by creating new versions, not by overwriting old published reports.
- **[FR-ADR-012-008]** Mistake memory and chat chunks cite published findings/claims/evidence; they do not become independent truth stores or uncited model memory.
- **[FR-ADR-012-009]** Source lifecycle and lineage connect raw inputs, normalized facts, derived metrics, evidence, claims, findings, reports, memory, chat chunks, storage objects, and model artifacts without collapsing them into one store.

Rationale:

- This separation keeps Layer 1/2 small while preserving auditability and later VOD/chat compatibility.
- It lets reports be regenerated safely when parser, prompt, model, local-log, or VOD inputs change.

Trade-off:

- Adds a few early schema fields and digest calculations, but prevents painful rewrites when evidence sources expand.

### ADR-013: Python, Supabase Postgres, Railway, And Direct OpenAI API For MVP

Decision:

- **[FR-ADR-013-001]** Build the backend API in Python with FastAPI.
- **[FR-ADR-013-002]** Build AI/video/background workers in Python.
- **[FR-ADR-013-003]** Use SQLAlchemy 2.x plus Alembic for Postgres access and migrations.
- **[FR-ADR-013-004]** Use Pydantic and JSON Schema for API/worker/model-output validation.
- **[FR-ADR-013-005]** Use Supabase Postgres as the primary database and durable source of truth.
- **[FR-ADR-013-006]** Use Postgres full-text and `pgvector` for retrieval when chat/memory retrieval begins.
- **[FR-ADR-013-007]** Use Redis for queues/cache/transient coordination, with durable job state in Postgres.
- **[FR-ADR-013-008]** Deploy MVP API and workers on Railway where feasible.
- **[FR-ADR-013-009]** Use Cloudflare R2 or Supabase Storage for `.rofl`, rendered video, clips, frames, and artifacts.
- **[FR-ADR-013-010]** Use OpenAI Responses API directly for MVP AI analysis and final synthesis; do not use Agents SDK as the core execution engine.
- **[FR-ADR-013-011]** Treat replay render execution as a specialized host concern unless Railway or another ordinary app host is proven to satisfy League client OS/GPU/display/client-version, Replay API, object-storage, isolation, and policy requirements.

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

> A ranked player in any of the five roles imports one painful ranked game, receives one evidence-calibrated and rank-calibrated reviewed moment, commits to one next-three-games habit, can upload a `.rofl` replay for selected-window visual confirmation where supported, and later sees whether that habit repeated, improved, or could not be judged.

The first external beta must feel like a coach assignment, not a dashboard, report library, VOD platform, chat app, or companion utility.

First external beta includes:

- **[FR-§16.0-001]** Focused ranked match import for top, jungle, mid, ADC, and support.
- **[FR-§16.0-002]** One selected review window.
- **[FR-§16.0-003]** One role/rank-calibrated Coach Card that is `timeline_supported`, `vod_confirmed`, or explicitly limited according to available evidence.
- **[FR-§16.0-004]** Data receipt showing what was and was not reviewed.
- **[FR-§16.0-005]** One positive behavior.
- **[FR-§16.0-006]** One primary next-three-games habit.
- **[FR-§16.0-007]** Current Habit page with the committed cue.
- **[FR-§16.0-008]** Thin habit attempt tracking across later ranked games.
- **[FR-§16.0-009]** Server-side `.rofl` rendering for one selected window where supported.
- **[FR-§16.0-010]** Manual video fallback for render failures or unsupported patches.
- **[FR-§16.0-011]** Explicit limited-data and render-failure states.
- **[FR-§16.0-037]** In-depth selected-window role analysis for top, jungle, mid, ADC, and support, with taxonomy, quality gates, evidence requirements, and habit patterns for each role.
- **[FR-§16.0-038]** Rank-band calibrated coaching depth for every published Coach Card and VOD-backed reviewed moment.

First external beta excludes:

- **[FR-§16.0-012]** Full dashboards.
- **[FR-§16.0-013]** Broad report libraries as a primary destination.
- **[FR-§16.0-014]** Full-game VOD notebooks as the first experience.
- **[FR-§16.0-015]** Role eligibility beyond top, jungle, mid, ADC, support, or role-specific broad analysis that is not evidence-backed.
- **[FR-§16.0-016]** Standalone coach chat.
- **[FR-§16.0-017]** Native/local capture.
- **[FR-§16.0-018]** Rune import, scouting, overlays, or live advice.
- **[FR-§16.0-019]** Visible paid packaging unless the beta is explicitly monetized.

Public paid expansion should wait for Subscription Packaging And Credits. Native/local capture and local logging should wait until replay-rendered VOD demand and capture/upload friction are proven. Server-side replay rendering is part of the first VOD evidence beta.

Shipping gates:

- **[FR-§16.0-020]** Internal prototype: Layers 0 through 2 prove the evidence spine and one readable Coach Card.
- **[FR-§16.0-021]** First external beta: Layers 0 through 4 plus the role/rank VOD-depth feature track prove review window selection, immediate habit commitment, Current Habit, thin habit attempts, selected-window VOD contract, replay-rendered VOD confirmation where possible, and role/rank-calibrated selected-window coaching across all five roles.
- **[FR-§16.0-022]** Monetized beta: Layer 5 adds entitlements, credits, billing, upgrade copy, and refund/limited-data policy.
- **[FR-§16.0-023]** Chat beta: Layer 6 adds controlled reviewed-moment follow-up, not broad generic chat.
- **[FR-§16.0-024]** Optional native/local capture beta: only after replay-rendered web VOD demand and local capture/log friction are proven.

Layer 0-5 coherence gate:

- **[FR-§16.0-025]** Layers 0-5 are sufficient to build the coherent Reviewed Moment + Habit Beta plus monetized scoped review credits.
- **[FR-§16.0-026]** Layers 0-5 and the role/rank VOD-depth feature track may define schema stubs, copy placeholders, and quality gates for later capabilities, but must not implement native/local capture, full-game VOD notebooks, full-history chat, broad dashboards, full replay automation, or public share/export polish.
- **[FR-§16.0-027]** If a Layer 0-5 task does not improve the first reviewed moment, claim-level evidence, Current Habit, selected-window replay/VOD proof, thin habit attempts, privacy/deletion/account ownership, or scoped billing/credits, defer it.
- **[FR-§16.0-028]** Layer 5 monetization is allowed to package only review scopes that exist and pass quality/credit gates; it must not sell future native capture, full-game replay rendering, or full chat as available benefits.

Recommended sequence:

```text
Layer 0: Foundation and evidence spine
Layer 1: Focused ranked role import
Layer 2: Timeline Coach Card + report-embedded habit + Current Habit handoff
Layer 2.5a: Internal usage/entitlement scaffolding, no visible paywall emphasis
Layer 3A: Selected-window VOD contract and fallback video pipeline
Layer 3B: Narrow current-patch replay-render canary
Layer 3.5: Missing-evidence upgrade copy and locked previews backed by real VOD states
Layer 4: Thin persistent habit attempts for first external beta
Layer 4.5: In-depth selected-window role/rank coaching for top, jungle, mid, ADC, and support
Layer 5: Monetized packaging and credits
```

### First External Beta Success Criteria

The beta is successful only if users carry the review into the next queue. Track:

- **[FR-§16.0-029]** Coach Card completion: eligible match import to published Coach Card.
- **[FR-§16.0-030]** Habit activation: user accepts or can restate the next-game cue.
- **[FR-§16.0-031]** Replay proof: `.rofl` upload attempt rate and successful selected-window render rate.
- **[FR-§16.0-032]** Evidence trust: usefulness rating for timeline-only vs `vod_confirmed` cards.
- **[FR-§16.0-033]** Second-session behavior: user imports at least one later ranked game after committing the habit.
- **[FR-§16.0-034]** Habit attempt classification: `succeeded`, `repeated`, `not_observed`, `unclear`, or `needs_vod`.
- **[FR-§16.0-035]** Second-review demand: user requests another review or uploads another replay.
- **[FR-§16.0-036]** Quality: user feedback rates findings as `useful`, `wrong`, `too_generic`, `needs_video`, or `not_actionable`.

Do not treat report views, dashboard visits, or generic account signups as proof of the wedge.

### Layer 0: Foundation And Evidence Schema

Goal:

- **[FR-§16-L0-001]** Set up the web-first repo, local dev, shared schemas, evidence spine, and primary web UI shell.

Deliverables:

- **[FR-§16-L0-002]** Monorepo scaffold.
- **[FR-§16-L0-003]** Primary web app shell.
- **[FR-§16-L0-004]** API service shell.
- **[FR-§16-L0-005]** Database schema/migrations.
- **[FR-§16-L0-006]** Local Docker Compose for Postgres and Redis.
- **[FR-§16-L0-007]** Basic auth placeholder.
- **[FR-§16-L0-008]** Minimal local UI primitives needed for Review a Game, Coach Card, Current Habit, evidence drawers, and settings/privacy.
- **[FR-§16-L0-009]** Finding, evidence, review window, reviewed moment, report envelope, and quality-check schemas.
- **[FR-§16-L0-010]** Claim-level source/evidence schema, compatibility result schema, and evidence scope fields.
- **[FR-§16-L0-011]** Tenant/user isolation primitives.
- **[FR-§16-L0-012]** Source session, lifecycle, lineage, object-storage metadata, and synchronous retrieval-disablement primitives.
- **[FR-§16-L0-013]** Canonical claim support-label enum: `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, `limited_data`.
- **[FR-§16-L0-014]** Minimal model attempt artifact schema with content-bearing artifact deletion/redaction semantics.
- **[FR-§16-L0-015]** Stub schemas for habit, habit attempt, feedback, credits, VOD, local logs, and chat citations may be documented in `packages/coaching-schema`, but do not require production tables yet.
- **[FR-§16-L0-016]** `EvidenceItem`, `ClaimEvidenceRef`, `CoachingClaim`, `CoachingFinding`, `ReportEnvelope`, and `QualityCheck` schemas in `packages/coaching-schema`.
- **[FR-§16-L0-017]** Migrations for users/tenants/source lifecycle/account profiles/account links/manual lookup sessions/matches/raw snapshots/participants/user match subjects/derived metrics/jobs/review windows/reviewed moments/reports/findings/claims/evidence/claim refs/quality checks.
- **[FR-§16-L0-018]** First Coach Card quality gate skeleton.
- **[FR-§16-L0-019]** Basic privacy/delete controls and a data-export request shell for generated reports; polished sharing/export surfaces wait until their layer explicitly ships.
- **[FR-§16-L0-020]** Riot disclaimer visible in product surfaces used by the MVP.

### Layer 1: Focused Riot Match Import MVP

Goal:

- **[FR-§16-L1-001]** Import ranked matches and identify role-specific review windows for top, jungle, mid, ADC, and support.

Deliverables:

- **[FR-§16-L1-002]** Manual Riot ID lookup preview clearly labeled as unverified.
- **[FR-§16-L1-003]** Manual lookup sessions with short retention and no durable ownership claims.
- **[FR-§16-L1-004]** Riot account profile table separated from user account link verification.
- **[FR-§16-L1-005]** User match subject table with ownership, memory, chat, and share eligibility flags.
- **[FR-§16-L1-006]** PUUID resolution.
- **[FR-§16-L1-007]** Match list import.
- **[FR-§16-L1-008]** Match detail/timeline storage.
- **[FR-§16-L1-009]** Immutable raw match/timeline snapshots stored by hash.
- **[FR-§16-L1-010]** Normalized match and participant rows.
- **[FR-§16-L1-011]** Narrow derived metrics for citation-worthy metrics, plus evidence items for deaths, objectives, item completions where available, and CS phase metrics.
- **[FR-§16-L1-012]** Compact eligible match picker.
- **[FR-§16-L1-013]** Supporting match detail drawer only where it helps explain the selected review window.
- **[FR-§16-L1-014]** Ranked role match filter.
- **[FR-§16-L1-015]** Candidate review-window selector for deaths, objective setup, resets, farm-drop windows, and major swings.
- **[FR-§16-L1-016]** Prototype limits that prevent manual lookup from creating durable mistake memory, private chat, paid account history, or account-ownership claims.

### Layer 2: Timeline Coach Card

Goal:

- **[FR-§16-L2-001]** Generate one evidence-backed Coach Card from Riot data that gives the user one specific next-game cue without pretending to see video.

Product rule:

- **[FR-§16-L2-002]** The first screen must show coach verdict, next-three-games habit, reviewed moment, evidence-backed positive behavior, support label, and limitations before any chart, tab, locked section, or secondary finding.

Timeline-only forbidden claims:

- **[FR-§16-L2-003]** Do not make major claims about wave state, spacing, exact positioning, mechanics, target selection, player intent, teammate intent, enemy intent, or hidden jungle pathing unless later compatible evidence supports them. Camera/map-awareness, screen-attention, and cursor-visible claims require player-POV evidence or a future camera-state source.

Deliverables:

- **[FR-§16-L2-004]** Report schema.
- **[FR-§16-L2-005]** Reviewed moment schema.
- **[FR-§16-L2-006]** Review window schema.
- **[FR-§16-L2-007]** Basic stat/timeline analysis.
- **[FR-§16-L2-008]** CS/min phase tracker.
- **[FR-§16-L2-009]** First build/rune/matchup notes only when they directly affect the reviewed moment.
- **[FR-§16-L2-010]** First short ADC job-to-be-done / win-condition note with confidence label.
- **[FR-§16-L2-011]** Deterministic timeline candidate claims before model synthesis.
- **[FR-§16-L2-012]** Claim-level schema and validator.
- **[FR-§16-L2-013]** Source/claim compatibility matrix for timeline-only analysis.
- **[FR-§16-L2-014]** One major improvement.
- **[FR-§16-L2-015]** Positive feedback section.
- **[FR-§16-L2-016]** Support/confidence labels on claim-level findings.
- **[FR-§16-L2-017]** Major findings stored as `coaching_findings` rows with major assertions stored as `coaching_claims`.
- **[FR-§16-L2-018]** Claim-level citations stored through `evidence_items` and `claim_evidence_refs`; `finding_evidence_refs` may remain a summary convenience.
- **[FR-§16-L2-019]** Report JSON references finding IDs and claim IDs.
- **[FR-§16-L2-020]** Quality checks block publication when a major finding lacks primary evidence.
- **[FR-§16-L2-021]** Quality checks also block or revise generic prose, missing positive behavior, missing next-game habit, unsupported visual/hidden-information claims, live-advice language, and role/rank mismatches.
- **[FR-§16-L2-022]** Publication blocked when model output introduces uncited facts not present in candidate claims or evidence items.
- **[FR-§16-L2-023]** One primary next-game habit stored in the report payload.
- **[FR-§16-L2-024]** Habit commitment CTA that sends the user to Current Habit immediately after the Coach Card.
- **[FR-§16-L2-025]** Current Habit shell may display the report-embedded habit before persistent habit attempts exist.
- **[FR-§16-L2-026]** Coach Card page UI.

### Layer 2.5: Internal Entitlements, Free Coach Memo, And Habit Shell

Goal:

- **[FR-§16-L2.5-001]** Add the Current Habit shell and internal usage/entitlement scaffolding without turning the first experience into a paywall or pricing funnel.

Layer 2.5 is split into two parts:

Layer 2.5a, before replay rendering:

- **[FR-§16-L2.5-002]** First-run onboarding.
- **[FR-§16-L2.5-003]** Current Habit page shell.
- **[FR-§16-L2.5-004]** Report entitlement snapshots.
- **[FR-§16-L2.5-005]** Usage events.
- **[FR-§16-L2.5-006]** Internal feature flags for Free/Core/VOD depth.
- **[FR-§16-L2.5-007]** Missing-evidence copy primitives.

Layer 2.5b, after replay rendering proof:

- **[FR-§16-L2.5-008]** Locked-section previews.
- **[FR-§16-L2.5-009]** Public upgrade prompts.
- **[FR-§16-L2.5-010]** Billing placeholder UI.
- **[FR-§16-L2.5-011]** Provisional review-unit messaging that maps to future VOD credits.

Rule:

- **[FR-§16-L2.5-012]** Visible upgrade prompts should not appear before the user has received a complete useful Coach Card and before the VOD path has real success/failure states.
- **[FR-§16-L2.5-013]** Layer 2.5b is not a full shipping layer by itself. Its visible packaging pieces become the explicit Layer 3.5 once Layer 3B has produced trustworthy VOD success/failure states.

Deliverables:

- **[FR-§16-L2.5-014]** Free Coach Memo / Coach Card format.
- **[FR-§16-L2.5-015]** Core Habit Coach continuity-focused Coach Card/report format.
- **[FR-§16-L2.5-016]** First-run onboarding flow and sample Coach Card state.
- **[FR-§16-L2.5-017]** Current Habit page shell that can display the report-embedded primary habit; persistent habit attempts wait until Layer 4.
- **[FR-§16-L2.5-018]** Report entitlement snapshot model.
- **[FR-§16-L2.5-019]** Locked-section preview components only after Layer 3B render canary proof and Layer 3.5 visible packaging begins.
- **[FR-§16-L2.5-020]** Usage event tracking for free Coach Cards, Core Habit Coach depth/continuity, and provisional review-unit placeholders; real VOD credits and paid enforcement wait until Layer 5.
- **[FR-§16-L2.5-021]** Billing/upgrade placeholder UI without full Stripe integration only when monetized beta or Layer 3.5 visible packaging begins.
- **[FR-§16-L2.5-022]** Plain upgrade copy tied to missing evidence, mistake memory, chat, and VOD credits after it can point to real states.
- **[FR-§16-L2.5-023]** Provisional private-beta review units that can later map cleanly to paid VOD credits.

### Layer 3A: Selected-Window VOD Contract And Pipeline

Goal:

- **[FR-§16-L3A-001]** Build the durable VOD/replay contract, object-storage workflow, state machines, consent, probe, selected-window segment, evidence, and review-unit hold semantics without depending on render-host success.

Non-goals:

- **[FR-§16-L3A-002]** Full-game rendering.
- **[FR-§16-L3A-003]** Multiple rendered windows per review.
- **[FR-§16-L3A-004]** Role-phase VOD packages.
- **[FR-§16-L3A-005]** Clip library.
- **[FR-§16-L3A-006]** Sharing/export polish.
- **[FR-§16-L3A-007]** Audio processing.
- **[FR-§16-L3A-008]** Timestamp-aware chat.

Deliverables:

- **[FR-§16-L3A-009]** `.rofl` replay selection/upload UI with fallback video upload for selected-window processing.
- **[FR-§16-L3A-010]** Replay asset model.
- **[FR-§16-L3A-011]** Replay render job model.
- **[FR-§16-L3A-012]** VOD asset model.
- **[FR-§16-L3A-013]** VOD analysis job model.
- **[FR-§16-L3A-014]** VOD segment model.
- **[FR-§16-L3A-015]** Signed upload flow for `.rofl` and fallback video.
- **[FR-§16-L3A-016]** Private object storage with checksums, short-lived signed URLs, retention, deletion propagation, and no public bucket ACLs.
- **[FR-§16-L3A-017]** Render status APIs and host-portable worker lease contract.
- **[FR-§16-L3A-018]** Fallback video upload path for pipeline validation and unsupported render cases.
- **[FR-§16-L3A-019]** Review-window selection.
- **[FR-§16-L3A-020]** Video metadata worker and FFmpeg probe for rendered or uploaded videos.
- **[FR-§16-L3A-021]** Separate replay-asset, replay-render-job, VOD-asset, VOD-analysis-job, and segment state machines.
- **[FR-§16-L3A-022]** Deterministic segment keys and segment-level retry behavior.
- **[FR-§16-L3A-023]** Video-time to game-time alignment fields, alignment status, citation mode, and confidence.
- **[FR-§16-L3A-024]** Segment extraction for selected window only.
- **[FR-§16-L3A-025]** Segment observations stored as `evidence_items`.
- **[FR-§16-L3A-026]** VOD observations include evidence scope, player visibility, camera perspective, and whether the source can support camera-awareness claims.
- **[FR-§16-L3A-027]** Evidence drawer with clip timestamp, support label, alignment/limitation copy, and private-by-default controls.
- **[FR-§16-L3A-028]** Partial/limited result acceptance and review-unit restoration semantics.
- **[FR-§16-L3A-029]** VOD upload consent, retention controls, private-by-default assets, deletion propagation, and redacted sharing flow.
- **[FR-§16-L3A-030]** VOD/replay deletion synchronously revokes signed URLs, share links, VOD-derived evidence, VOD-derived chunks, and VOD-derived memory eligibility before asynchronous hard deletion.

### Layer 3B: Replay Render Canary

Goal:

- **[FR-§16-L3B-001]** Prove that a user can upload a recent `.rofl`, the backend can render one selected review window, and the Coach Card can be visually confirmed or honestly left timeline-only without losing trust.

Render beta constraints:

- **[FR-§16-L3B-002]** One platform/region first, preferably the founder or earliest private beta region.
- **[FR-§16-L3B-003]** Current patch only.
- **[FR-§16-L3B-004]** One render environment image/version active at a time.
- **[FR-§16-L3B-005]** One target participant.
- **[FR-§16-L3B-006]** Render one selected window only.
- **[FR-§16-L3B-007]** One supported environment family.
- **[FR-§16-L3B-008]** Support only explicitly compatible patches/client environments.
- **[FR-§16-L3B-009]** Use one cost-controlled render profile, initially 720p/30fps WebM first, with MP4 remux/transcode only if product compatibility requires it.
- **[FR-§16-L3B-010]** Hard concurrency cap.
- **[FR-§16-L3B-011]** No audio by default.
- **[FR-§16-L3B-012]** Do not promise instant processing.
- **[FR-§16-L3B-013]** Do not consume paid credits or provisional review units for technical failures, and consume only after quality passes or the user accepts a limited result.
- **[FR-§16-L3B-014]** Do not label a claim `vod_confirmed` unless the clip visibly supports that claim and alignment confidence is sufficient.
- **[FR-§16-L3B-015]** No full-game rendering, multi-window bundles, old-patch replay archive, or public SLA promise.
- **[FR-§16-L3B-016]** Private beta copy must say replay rendering is in beta, render failures restore the review unit, and fallback video is optional.

Canary success criteria:

- **[FR-§16-L3B-017]** Render success rate by current patch and environment.
- **[FR-§16-L3B-018]** Median render queue age.
- **[FR-§16-L3B-019]** Median render wall-clock time per clip second.
- **[FR-§16-L3B-020]** Alignment confidence distribution.
- **[FR-§16-L3B-021]** Failure-code distribution.
- **[FR-§16-L3B-022]** Percentage of jobs requiring fallback video.
- **[FR-§16-L3B-023]** Percentage of reports downgraded to `limited_data` despite render success.
- **[FR-§16-L3B-024]** User usefulness rating for the `vod_confirmed` or VOD-limited finding.
- **[FR-§16-L3B-025]** Successful behavior across at least one patch rollover before public expansion.

Deliverables:

- **[FR-§16-L3B-026]** Server-side replay render job orchestration.
- **[FR-§16-L3B-027]** Render worker pool/environment plan.
- **[FR-§16-L3B-028]** Patch/client compatibility detection.
- **[FR-§16-L3B-029]** Replay-control readiness check inside render workers.
- **[FR-§16-L3B-030]** Server-side `.rofl` launch and selected-window render control.
- **[FR-§16-L3B-031]** WebM/MP4 rendered output upload to private object storage.
- **[FR-§16-L3B-032]** Render worker capability registration, lease acquisition, heartbeat, lease expiry, and phase-level status events.
- **[FR-§16-L3B-033]** Required render failure enum and user-visible message mapping.
- **[FR-§16-L3B-034]** Render failure states for unsupported patch, capacity unavailable, Replay API unavailable, render failure, user cancel, policy/client blocks, and low alignment confidence.
- **[FR-§16-L3B-035]** Fallback video upload UI for the same selected-window review scope.
- **[FR-§16-L3B-036]** `vod_confirmed` claims written into canonical `coaching_claims` under `coaching_findings`.
- **[FR-§16-L3B-037]** VOD claim-level compatibility validator so replay-world VOD does not become player-POV evidence.
- **[FR-§16-L3B-038]** `needs_more_context`, `completed_partial`, and `limited_data` outcomes with explicit acceptance/refund behavior.
- **[FR-§16-L3B-039]** VOD coaching claims are marked memory-eligible through canonical `coaching_claims`/`coaching_findings`; actual mistake-pattern occurrence writes begin in Layer 4.
- **[FR-§16-L3B-040]** Patch-rollover render test before public expansion.

### Layer 3.5: Evidence-Gap Upgrade Copy And Visible Packaging Prep

Goal:

- **[FR-§16-L3.5-001]** Introduce missing-evidence upgrade copy, locked-preview states, and review-unit messaging only after the selected-window VOD pipeline and replay-render canary can honestly explain success, failure, fallback, and limited-data outcomes.

Non-goals:

- **[FR-§16-L3.5-002]** Stripe checkout.
- **[FR-§16-L3.5-003]** Paid credit consumption.
- **[FR-§16-L3.5-004]** Public promise of broad replay-render availability.
- **[FR-§16-L3.5-005]** Full billing navigation as a primary destination.
- **[FR-§16-L3.5-006]** Upgrade-first onboarding.

Deliverables:

- **[FR-§16-L3.5-007]** Missing-evidence CTAs backed by real states:
  - **[FR-§16-L3.5-008]** `timeline_supported` finding that needs visual confirmation.
  - **[FR-§16-L3.5-009]** `stat_inferred` finding that needs VOD before becoming decisive.
  - **[FR-§16-L3.5-010]** replay render unavailable because of unsupported patch, capacity, policy/client block, or low alignment.
  - **[FR-§16-L3.5-011]** player-POV evidence needed for camera/screen/cursor claims.
- **[FR-§16-L3.5-012]** Locked-preview components for deeper reviewed moments, VOD confirmation, mistake continuity, and controlled follow-up, but only below the complete Coach Card and habit.
- **[FR-§16-L3.5-013]** Provisional review-unit copy that matches Layer 3A/3B hold, release, partial-acceptance, and fallback behavior.
- **[FR-§16-L3.5-014]** Upgrade language that sells proof, precision, continuity, or controlled follow-up without saying the timeline Coach Card was not a real review.
- **[FR-§16-L3.5-015]** Product analytics for which evidence gaps naturally trigger replay upload, fallback video upload, second review demand, or Core continuity interest.

Rules:

- **[FR-§16-L3.5-016]** The first Free/early experience must still end with a useful habit, not a locked preview.
- **[FR-§16-L3.5-017]** "Unlock the real review" and similar copy is forbidden.
- **[FR-§16-L3.5-018]** Public VOD CTAs stay scoped to selected-window visual confirmation until render reliability, patch rollover, and cost gates support broader promises.
- **[FR-§16-L3.5-019]** Billing/Stripe integration and paid credit enforcement wait until Layer 5.

### Layer 4: Mistake Memory And Habit Attempts

Goal:

- **[FR-§16-L4-001]** Make the product feel like a coach over repeated games by tracking one active habit across the next three ranked games. Full pattern promotion can mature after the attempt loop works.

Deliverables:

- **[FR-§16-L4-002]** Initial ranked role mistake categories.
- **[FR-§16-L4-003]** Thin habit assignment persistence.
- **[FR-§16-L4-004]** Habit attempt status across the next three ranked games: `not_observed`, `succeeded`, `repeated`, `unclear`, `needs_vod`.
- **[FR-§16-L4-005]** Basic finding feedback: `useful`, `obvious`, `wrong`, `too_generic`, `needs_video`, `not_actionable`.
- **[FR-§16-L4-006]** Initial mistake pattern normalization for the five ADC beta patterns.
- **[FR-§16-L4-007]** Pattern promotion only after evidence thresholds are met.
- **[FR-§16-L4-008]** Persistent `practice_habits`, `habit_attempts`, and `user_feedback_on_findings`.
- **[FR-§16-L4-009]** Promotion of memory-eligible `coaching_claims`/`coaching_findings`, including timeline-only and `vod_confirmed` findings, into `mistake_pattern_occurrences` only after evidence thresholds pass.
- **[FR-§16-L4-010]** Exact occurrence weights, promotion thresholds, `stat_inferred` caps, `limited_data` caps, dispute rules, and source-deletion recalculation.
- **[FR-§16-L4-011]** Separate `one_game_focus_habit` from durable recurring patterns.
- **[FR-§16-L4-012]** Current focus habit.
- **[FR-§16-L4-013]** Habit attempts across the next three ranked games.
- **[FR-§16-L4-014]** Report quality gates.
- **[FR-§16-L4-015]** Current Habit page remains the primary post-review destination.
- **[FR-§16-L4-016]** Broad progress dashboard, trend charts, drill plans, weekly notes, cross-role aggregation, and full strength-pattern promotion are deferred.
- **[FR-§16-L4-017]** Memory context available to future reports and controlled chat as cited pattern evidence, not as uncited model memory.
- **[FR-§16-L4-018]** Verified account-linking gate for production saved profiles, or an approved alternative ownership-verification model.
- **[FR-§16-L4-019]** Manual-preview findings are not eligible for pattern occurrence writes, active habits, private reviewed-history chat, account-linked paid history, or shareable progress profiles.
- **[FR-§16-L4-020]** Mistake memory evidence inspection, archive/reset, export, and source-deletion propagation.

### Layer 5: Subscription Packaging And Credits

Goal:

- **[FR-§16-L5-001]** Turn the entitlement scaffolding into real subscription tiers, VOD credits, and processing-cost controls before expensive review and chat usage expands publicly.

Deliverables:

- **[FR-§16-L5-002]** Free Coach Memo limits.
- **[FR-§16-L5-003]** Core Habit Coach limits.
- **[FR-§16-L5-004]** VOD Review Pass selected-moment credit.
- **[FR-§16-L5-005]** Pro Review Credits plan that exposes only review scopes that actually exist.
- **[FR-§16-L5-006]** Usage metering.
- **[FR-§16-L5-007]** Stripe integration for monetized beta.
- **[FR-§16-L5-008]** Billing UI that discloses price, renewal, tier limits, VOD credits, cancellation, refunds/credits policy, free tier availability, and non-paywalled privacy rights.
- **[FR-§16-L5-009]** Upgrade prompts tied to missing evidence, continuity, or controlled follow-up after a useful Coach Card and habit.
- **[FR-§16-L5-010]** Credit refund/restoration path for failed technical jobs, no-usable-review outcomes, and failed quality gates.
- **[FR-§16-L5-011]** Riot disclaimer surfaces.
- **[FR-§16-L5-012]** Billing renewal/cancellation disclosures.
- **[FR-§16-L5-013]** Privacy controls available to all tiers.
- **[FR-§16-L5-014]** VOD/chat consent surfaces.

### Layer 6: Controlled Reviewed-Moment Follow-Up

Goal:

- **[FR-§16-L6-001]** Let users ask a small number of grounded follow-up questions about reviewed moments.

Deliverables:

- **[FR-§16-L6-002]** "Ask about this moment" action.
- **[FR-§16-L6-003]** Evidence-scoped retrieval.
- **[FR-§16-L6-004]** Scope resolver that converts the selected reviewed moment into an explicit allowed evidence/finding set before retrieval.
- **[FR-§16-L6-005]** Retrieval order that uses match-specific reviewed evidence before scoped memory and generic knowledge.
- **[FR-§16-L6-006]** Citation verifier before assistant messages are stored.
- **[FR-§16-L6-007]** Cited answer schema.
- **[FR-§16-L6-008]** Structured chat answer schema with per-claim citations.
- **[FR-§16-L6-009]** Known-vs-inferred limits.
- **[FR-§16-L6-010]** Follow-up usage caps.
- **[FR-§16-L6-011]** Hidden-information refusal policy.
- **[FR-§16-L6-012]** Generic-knowledge-dominance evaluator.
- **[FR-§16-L6-013]** Teammate intent and emotional blame redirect evaluator.
- **[FR-§16-L6-014]** Active-match lockout.
- **[FR-§16-L6-015]** Source-deletion-aware retrieval.
- **[FR-§16-L6-016]** Chat thread export and deletion.

### Layer 7: Role Expansion

Goal:

- **[FR-§16-L7-001]** Maintain role-specific and rank-calibrated reviewed-moment taxonomies, quality gates, VOD evidence rules, and habit patterns for top, jungle, mid, ADC, and support without enabling live coaching or unsupported broad analysis. This is no longer an ADC-to-jungle expansion; it is the depth track that makes the all-role MVP real.

Deliverables:

- **[FR-§16-L7-002]** Reviewed-moment taxonomy for all five ranked roles.
- **[FR-§16-L7-003]** Role-specific and rank-band-specific quality gates.
- **[FR-§16-L7-004]** Role-specific habit patterns with rank-calibrated complexity and success metrics.
- **[FR-§16-L7-005]** Role/champion-specific selected-window analysis for top, jungle, mid, ADC, and support.
- **[FR-§16-L7-006]** Matchup, win-condition, pathing, wave, vision, build, and rune modules where they materially affect the reviewed moment and evidence quality supports them.
- **[FR-§16-L7-007]** VOD-required claim maps per role, including which claims can be confirmed by replay-world VOD and which require uploaded player-POV evidence.
- **[FR-§16-L7-008]** High-rank depth gates that permit intricate tempo, matchup, and decision-tree coaching only when evidence and role context are strong enough.

### Layer 8: Optional Native Capture And Local Logs

Goal:

- **[FR-§16-L8-001]** Add optional native/local logging after the web reviewed-moment and server-rendered VOD loops have proven value. This layer must not be required for the initial replay upload and coaching flow.

Deliverables:

- **[FR-§16-L8-002]** Native/local capture app only if justified by entry criteria.
- **[FR-§16-L8-003]** Login/device pairing for local logs/capture.
- **[FR-§16-L8-004]** Local game detection.
- **[FR-§16-L8-005]** Live Client Data polling.
- **[FR-§16-L8-006]** Local event log format.
- **[FR-§16-L8-007]** Upload after match.
- **[FR-§16-L8-008]** Local-log report enrichment.
- **[FR-§16-L8-009]** Native post-game state machine.
- **[FR-§16-L8-010]** Active-match UI restricted to capture/logging status only.
- **[FR-§16-L8-011]** Native first-run consent and local delete controls.
- **[FR-§16-L8-012]** No Riot API keys or server secrets in native code or bundles.
- **[FR-§16-L8-013]** Revocable, scoped, rotated device pairing tokens.
- **[FR-§16-L8-014]** Signed native app updates.
- **[FR-§16-L8-015]** Configured-folder-only file access; no broad filesystem scanning.
- **[FR-§16-L8-016]** Uninstall path that can delete local app data.

Entry criteria:

- **[FR-§16-L8-017]** Web app can import matches.
- **[FR-§16-L8-018]** Web app can generate evidence-backed Coach Cards.
- **[FR-§16-L8-019]** Replay-rendered reviewed-moment VOD has repeat demand.
- **[FR-§16-L8-020]** Users cite local evidence/capture friction as a major blocker after the web replay-rendering flow exists.
- **[FR-§16-L8-021]** Mistake memory is useful enough that better local timing would improve it.
- **[FR-§16-L8-022]** Local logging or capture materially improves top findings.
- **[FR-§16-L8-023]** Native post-game state machine is implemented and tested.
- **[FR-§16-L8-024]** Backend rejects coaching/chat/report generation for active or unfinalized sessions.
- **[FR-§16-L8-025]** Active-match UI has been reviewed for forbidden live UX.

### Layer 9: Full VOD Upload Review

Goal:

- **[FR-§16-L9-001]** Expand from the Layer 3A/3B selected-window contract into selected-moment bundles and full-game VOD notebooks only after selected-window cost, storage, alignment, privacy/deletion, and quality gates are reliable.

Deliverables:

- **[FR-§16-L9-002]** VOD upload UI.
- **[FR-§16-L9-003]** Signed upload flow.
- **[FR-§16-L9-004]** Video metadata worker.
- **[FR-§16-L9-005]** Segmenting pipeline.
- **[FR-§16-L9-006]** Asset/job/segment state machines.
- **[FR-§16-L9-007]** Segment-level cost tracking and budget policy.
- **[FR-§16-L9-008]** Multi-window credit/refund policy that extends the Layer 3 partial/limited acceptance model instead of charging for failed windows.
- **[FR-§16-L9-009]** Backfill windows when quality checks find unsupported decisive claims.
- **[FR-§16-L9-010]** Timestamped findings UI.
- **[FR-§16-L9-011]** Role-specific VOD review templates for laners, junglers, supports, and carries.
- **[FR-§16-L9-012]** Full-depth VOD coaching claims with positive feedback, better-play alternatives, and practice habits.
- **[FR-§16-L9-013]** Full-depth VOD claim compatibility matrix, including replay-world vs uploaded-player-POV distinctions.
- **[FR-§16-L9-014]** Clickable evidence drawer for each major VOD-sourced finding.
- **[FR-§16-L9-015]** VOD segment observations write to `evidence_items`.
- **[FR-§16-L9-016]** VOD coaching claims write to canonical `coaching_claims` under `coaching_findings` and, when Layer 4 memory is active, into mistake memory after evidence thresholds pass.
- **[FR-§16-L9-017]** Full-game rendering from `.rofl` remains out of scope here unless the Layer 3B render canary has matured beyond selected windows; uploaded full VOD can be analyzed without implying full replay-render automation.

### Layer 10: Full Ask-the-Coach Chat

Goal:

- **[FR-§16-L10-001]** Let higher-tier users ask grounded follow-up questions about games already reviewed by the system.

Deliverables:

- **[FR-§16-L10-002]** Chat thread and message models.
- **[FR-§16-L10-003]** Knowledge chunk generation from `coaching_findings`, `coaching_claims`, `evidence_items`, report sections, VOD observations, local-log summaries, and active mistake patterns.
- **[FR-§16-L10-004]** Scope resolver before retrieval.
- **[FR-§16-L10-005]** Retrieval service filtered by tenant, user, resolved match scope, resolved source scope, source lifecycle status, retrieval permission, deletion status, quality status, source type, and subscription tier.
- **[FR-§16-L10-006]** Retrieval order that uses resolved match evidence first, scoped recurring-memory evidence second, and generic champion knowledge only as labeled context.
- **[FR-§16-L10-007]** Citation verifier before assistant messages are stored.
- **[FR-§16-L10-008]** Chat API with cited evidence.
- **[FR-§16-L10-009]** Chat API with per-answer claim objects and citation quality checks.
- **[FR-§16-L10-010]** Match report "Ask about this game" entry point.
- **[FR-§16-L10-011]** VOD-sourced finding "Ask about this timestamp" entry point.
- **[FR-§16-L10-012]** Coach Chat page with scope selector and evidence drawer.
- **[FR-§16-L10-013]** Chat answers include current habit and recurring mistake context when relevant.
- **[FR-§16-L10-014]** Tier gating for Core scoped follow-up and Pro VOD chat.
- **[FR-§16-L10-015]** Hidden-information refusal policy.
- **[FR-§16-L10-016]** Generic-knowledge-dominance evaluator and teammate-blame redirect evaluator.
- **[FR-§16-L10-017]** Active-match lockout.
- **[FR-§16-L10-018]** Source-deletion-aware retrieval.
- **[FR-§16-L10-019]** Chat thread export and deletion.
- **[FR-§16-L10-020]** Per-answer known/inferred/unknown limits.

### Layer 11: Auto-Capture And Full Replay Automation

Goal:

- **[FR-§16-L11-001]** Reduce remaining capture friction for Pro/VOD users only after selected-window server-side replay rendering, Layer 9 VOD depth, and optional native capture have each met their entry criteria.

Deliverables:

- **[FR-§16-L11-002]** Native/local capture settings.
- **[FR-§16-L11-003]** Full-game replay render automation only where cost, storage, patch compatibility, alignment, policy approval, deletion semantics, and UX are proven.
- **[FR-§16-L11-004]** Configured replay-folder detection with explicit consent.
- **[FR-§16-L11-005]** Segment recording.
- **[FR-§16-L11-006]** Upload queue.
- **[FR-§16-L11-007]** Match-to-VOD linking.
- **[FR-§16-L11-008]** Replay/post-game state feature flag.
- **[FR-§16-L11-009]** Separate auto-record and auto-upload consent.
- **[FR-§16-L11-010]** Post-game-only upload/analysis gating.

---

## 17. Initial Implementation Checklist

### Planning

- [x] Create initial `PLAN.md`.
- [x] Decide exact initial backend stack: Python FastAPI, SQLAlchemy, Alembic, Pydantic.
- [x] Decide database stack: Supabase Postgres with Postgres full-text and `pgvector` when retrieval begins.
- [x] Decide MVP deployment target: Railway for API/workers/Redis-compatible services where feasible, with replay rendering kept portable for specialized hosts.
- [x] Decide MVP AI execution model: direct OpenAI Responses API calls with Structured Outputs, not Agents SDK as the core pipeline.
- [x] Decide auth provider: Supabase Auth for MVP.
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
- [ ] **[FR-§17.1-001]** Verify Riot policy position for server-side commercial replay-client automation before production.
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
- [ ] Enforce the first-session journey: Start Review -> account lookup/link -> latest eligible ranked match in the player's role -> system-selected review window -> timeline Coach Card -> data receipt -> habit commitment -> Current Habit.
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
- [ ] Implement review-window selection for ranked games across top, jungle, mid, ADC, and support.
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

- **[FR-§18.0-001]** Initial player segment: ranked players in top, jungle, mid, ADC, or support across all rank bands, with early QA weighted toward Gold-Emerald but explicit acceptance for lower and higher ranks through rank-calibrated coaching.
- **[FR-§18.0-002]** First role focus: all five ranked roles. Role-specific depth is required for the selected-window MVP and must not collapse into ADC heuristics with renamed labels.
- **[FR-§18.0-003]** First VOD shape: selected-window VOD contract first, replay-rendered reviewed-moment clips from `.rofl` where possible through the Layer 3B canary, fallback uploaded video for the same selected-window scope, selected-moment bundles and role-phase review later, full-game VOD later still.
- **[FR-§18.0-004]** First chat shape: scoped reviewed-moment follow-up before broad match or cross-game chat.
- **[FR-§18.0-005]** First paid moment: support both Core Habit Coach for habit continuity and a one-off VOD Review Pass for one serious reviewed moment.
- **[FR-§18.0-006]** First beta name and promise: Reviewed Moment + Habit Beta; review one moment from the last ranked game in the player's role, leave with one cue for the next three games, and optionally use `.rofl` replay rendering to visually confirm the selected window where supported.
- **[FR-§18.0-007]** First login posture: saved reports, habits, memory, VOD uploads, and private follow-up require login; users can see a demo/mock Coach Card before account creation.
- **[FR-§18.0-008]** VOD-required claim classes: wave state, spacing, target selection, cooldown trading, and mechanical execution require compatible visual evidence before becoming major findings, or must be clearly labeled as missing evidence. Camera/map-awareness, screen-attention, cursor-visible mechanics, and player-POV UI claims specifically require uploaded player-POV evidence or a future source that captures camera state; replay-rendered world VOD is insufficient.
- **[FR-§18.0-009]** First upgrade posture: visible upgrade prompts explain missing evidence, continuity, or controlled follow-up after a useful Coach Card and habit; they must not be the first memorable product outcome.
- **[FR-§18.0-010]** Manual Riot ID lookup posture: manual lookup is an unverified prototype preview only. Durable mistake memory, private account-history chat, account-linked paid history, VOD-to-account ownership, and shareable long-term profiles require Riot Sign On or another approved ownership-verification flow.
- **[FR-§18.0-011]** Claim-level evidence posture: durable `coaching_findings` remain the user-facing coaching unit, but mixed-strength assertions inside a finding live in `coaching_claims` and resolve through `claim_evidence_refs` to durable `evidence_items`.
- **[FR-§18.0-012]** Source-of-truth posture: raw inputs, normalized facts, derived metrics, `evidence_items`, `coaching_claims`, and `coaching_findings` are the auditable truth path. Reports, mistake memory, and chat chunks may denormalize for UX or retrieval, but they must cite upstream records and cannot become independent model memory.
- **[FR-§18.0-013]** Source lifecycle posture: retrieval disabling, share-link revocation, memory exclusion, report suppression/revision, and model-context exclusion happen synchronously when a source is deleted or disabled; hard deletion of objects, chunks/embeddings, generated clips, report JSON revisions, and model artifact redaction may complete through auditable background jobs.
- **[FR-§18.0-014]** Layer 0-5 plus the role/rank VOD-depth feature track are enough for a coherent Reviewed Moment + Habit Beta plus monetized scoped credits. Native/local capture, full-game VOD notebooks, full-history chat, broad dashboards, public share/export polish, and full replay automation are explicitly later than the first reviewed-moment loop.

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
   - Settled for MVP: Supabase Auth, aligned with Supabase Postgres and the provisioned Supabase project keys.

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

- **[FR-§19.0-001]** Evidence.
- **[FR-§19.0-002]** Confidence.
- **[FR-§19.0-003]** Impact level.
- **[FR-§19.0-004]** Known facts, inferred interpretation, and unknown evidence gaps.
- **[FR-§19.0-005]** A better play or repeatable behavior.
- **[FR-§19.0-006]** A practice habit.
- **[FR-§19.0-007]** A support label and data limitation note when relevant.
- **[FR-§19.0-008]** Durable finding and claim IDs for traceability.
- **[FR-§19.0-009]** Claim-level evidence refs to non-deleted `evidence_items` and validator results for every major match-specific claim.
- **[FR-§19.0-010]** A traceable source-of-truth path from raw source or derived metric through evidence, claims/findings, report rendering, memory, and any chat chunks.

Every Coach Card should additionally have:

- **[FR-§19.0-011]** One reviewed moment.
- **[FR-§19.0-012]** One coach verdict.
- **[FR-§19.0-013]** One evidenced or conservative evidence-backed positive behavior for `pass`.
- **[FR-§19.0-014]** One primary next-game habit.
- **[FR-§19.0-015]** One visible evidence drawer.
- **[FR-§19.0-016]** One visible data receipt.
- **[FR-§19.0-017]** A first-screen layout where the next-game cue is identifiable without opening a drawer, scanning a chart, or reading secondary sections.

The app should distinguish:

- **[FR-§19.0-018]** Claims confirmed by compatible video evidence.
- **[FR-§19.0-019]** Inferred mistakes from stats/timeline.
- **[FR-§19.0-020]** Possible issues that need VOD confirmation.
- **[FR-§19.0-021]** Claims that specifically need player-POV evidence.
- **[FR-§19.0-022]** Fully passed reports from limited-data reports that are useful but incomplete.
- **[FR-§19.0-023]** Replay-rendered world/spectator evidence, uploaded player-POV evidence, and fallback uploaded-video evidence.
- **[FR-§19.0-024]** Video-supported reports from timeline-only reports that lack visual evidence.
- **[FR-§19.0-025]** Claim-level support labels from finding-level report summaries.

The app should avoid:

- **[FR-§19.0-026]** Generic advice.
- **[FR-§19.0-027]** Overconfident claims from incomplete data.
- **[FR-§19.0-028]** Any live-match coaching, report preview, chat answer, model call, or retrieval from active/unfinalized local capture sessions.
- **[FR-§19.0-029]** Any report generation, chat retrieval, model context, share-link access, or memory promotion from deleted, disabled, quarantined, failed, or manually unverified sources.
- **[FR-§19.0-030]** Visual coaching claims when `.rofl` rendering failed and no fallback video exists.
- **[FR-§19.0-031]** Exact game-time claims when only low-alignment or unaligned clip time exists.
- **[FR-§19.0-032]** Consuming credits or provisional review units before a usable review is published or explicitly accepted.
- **[FR-§19.0-033]** Judging every death as bad.
- **[FR-§19.0-034]** Ignoring good plays.
- **[FR-§19.0-035]** Producing huge reports without priority.
- **[FR-§19.0-036]** Making the first experience feel like a generic match report instead of a reviewed moment.
- **[FR-§19.0-037]** Letting visible paywalls or upgrade previews become the first memorable product outcome.
- **[FR-§19.0-038]** Letting manual Riot ID preview unlock durable ownership-dependent features.
- **[FR-§19.0-039]** Exposing private VODs, local logs, chat, evidence drawers, or mistake memory without user scope and deletion/export controls.
- **[FR-§19.0-040]** Letting reports, mistake memory, or chat chunks become uncited truth stores that can outlive or outrank their source evidence.

Dangerous generic AI coach failure modes:

- **[FR-§19.0-041]** Unsupported certainty: the report claims intent, wave state, camera awareness, enemy pathing, or comms without evidence. Prevention: require known/inferred/unknown fields and downgrade unsupported claims.
- **[FR-§19.0-042]** Replay-to-POV drift: replay-rendered VOD is treated as if it shows the player's original camera, attention, or cursor. Prevention: evidence scope and camera-perspective compatibility gates.
- **[FR-§19.0-043]** Render-failure hallucination: report prose implies visual review happened after `unsupported_patch`, `replay_api_unavailable`, `alignment_low`, or another render failure. Prevention: render/VOD status gates, `vod_confirmed` label requirements, and timeline-only fallback copy.
- **[FR-§19.0-044]** Alignment overclaim: a clip-time observation is attached to an exact game timestamp when alignment is low or unknown. Prevention: `alignment_status`, `time_citation_mode`, and report copy rules that cite clip time separately from Riot timeline facts.
- **[FR-§19.0-045]** Credit trust failure: a technical render, upload, analysis, or quality-gate failure consumes a paid credit. Prevention: hold/release/consume states, partial acceptance, and worker/API separation where render workers never decide billing.
- **[FR-§19.0-046]** Omniscient replay blame: hidden enemy positions visible in post-game replay are used to criticize decisions. Prevention: visibility-to-player labels and hidden-information gates.
- **[FR-§19.0-047]** Claim-label leakage: a finding with one VOD-supported claim causes all prose to appear `vod_confirmed`. Prevention: claim-level support labels and compatibility validators.
- **[FR-§19.0-048]** Stat-card masquerading as coaching: the report lists metrics without explaining why they mattered or what to practice. Prevention: every major finding needs why-it-mattered, better play, and a measurable habit.
- **[FR-§19.0-049]** Advice flattening across skill bands: a Silver ADC and Master jungler receive the same coaching shape. Prevention: quality gates check rank band, role, champion, tier, and analysis level.
- **[FR-§19.0-050]** Pattern overpromotion: unrelated deaths across roles become one fake recurring mistake. Prevention: weighted promotion scoring, role/champion matching, evidence thresholds, and decay.
- **[FR-§19.0-051]** Hollow positivity: the report praises the player without showing the valuable behavior. Prevention: positive findings need evidence, context, and a repeatable cue.
- **[FR-§19.0-052]** Finding overload: a paid report buries the one useful habit under too many notes. Prevention: report caps are maximums, and every report must name a primary focus before secondary detail.
- **[FR-§19.0-053]** Hidden cue failure: the user cannot identify the one next-game cue without opening drawers or reading charts. Prevention: Coach Card UX quality gates require the cue above optional detail.
- **[FR-§19.0-054]** Generic chat answer: Ask-the-Coach answers with League theory instead of the reviewed game. Prevention: retrieve match-specific evidence first and cite it before adding `knowledge_based` framing.
- **[FR-§19.0-055]** Uncited chat claim: Ask-the-Coach says "your second death was avoidable" without a citation. Prevention: citation verifier blocks storage/publication of uncited match-specific claims.
- **[FR-§19.0-056]** Confidence inflation: timeline or stat inference receives a strong confidence label. Prevention: calibration validator caps confidence by support label and claim class.
- **[FR-§19.0-057]** Better-play impossibility: the report recommends "crash wave then reset" when wave state is unknown. Prevention: better-play validator requires compatible evidence or a conservative alternative.
- **[FR-§19.0-058]** Role mismatch: an ADC receives jungle pathing correction as the primary habit. Prevention: role/rank validator checks target participant context before publication.
- **[FR-§19.0-059]** Privacy drift: evidence, VOD clips, logs, chat, or mistake-memory occurrences outlive their source data. Prevention: source-deletion propagation, retrieval disabling, export/delete controls, and private-by-default evidence objects.
- **[FR-§19.0-060]** Live-boundary drift: optional native capture status grows into live stats, alerts, or soft tactical prompts. Prevention: `CAPTURING_IN_GAME` quarantine, forbidden live UX list, active-match lockout, and server-side rejection of analysis/chat/model calls.
- **[FR-§19.0-061]** Manual-preview ownership leak: a typed Riot ID lookup creates saved ownership, paid account history, private account-history chat, VOD ownership, or shareable profiles. Prevention: `manual_lookup_sessions`, unverified `user_match_subjects`, and ownership-gated feature flags that can change only after approved verification.
- **[FR-§19.0-062]** Deleted-source drift: old report JSON, chunks, embeddings, generated clips, share links, memory occurrences, or model artifacts remain usable after source deletion. Prevention: synchronous retrieval/share/model-context disablement plus auditable asynchronous cleanup jobs.

The strongest version of the product will feel like:

- **[FR-§19.0-063]** "This coach saw the game."
- **[FR-§19.0-064]** "It noticed what mattered."
- **[FR-§19.0-065]** "It gave me one habit I can actually practice next game."

---

## 20. Product Value Thesis

This product has significant user value only if it does what existing tools do not do well.

### 20.1 What Existing Tools Already Do Well

The market already has strong products for:

- **[FR-§20.1-001]** Build recommendations.
- **[FR-§20.1-002]** Rune imports.
- **[FR-§20.1-003]** Champion select scouting.
- **[FR-§20.1-004]** In-game overlays.
- **[FR-§20.1-005]** Match history.
- **[FR-§20.1-006]** Basic post-game stats.
- **[FR-§20.1-007]** Profile lookup.
- **[FR-§20.1-008]** Champion stats and tier lists.
- **[FR-§20.1-009]** Generic performance badges.

These features are necessary but not sufficient.

### 20.2 What This Product Must Do Better

The product should separate itself by becoming the player's coaching system of record.

It must:

- **[FR-§20.2-001]** Find the one moment worth fixing next.
- **[FR-§20.2-002]** Review games with evidence.
- **[FR-§20.2-003]** Explain the why behind mistakes.
- **[FR-§20.2-004]** Highlight positive behaviors.
- **[FR-§20.2-005]** Require positive behaviors to be evidenced or plainly marked unavailable in limited-data reports.
- **[FR-§20.2-006]** Remember recurring patterns.
- **[FR-§20.2-007]** Turn repeated patterns into practice habits.
- **[FR-§20.2-008]** Let users ask follow-up questions about reviewed games.
- **[FR-§20.2-009]** Use compatible VOD/player-POV review to validate what stats cannot prove, without treating replay-world footage as player POV.
- **[FR-§20.2-010]** Be honest about uncertainty.
- **[FR-§20.2-011]** Ground chat in scoped reviewed evidence before memory or generic knowledge.
- **[FR-§20.2-012]** Feel closer to a coach's notebook than an analytics dashboard.
- **[FR-§20.2-013]** Make paid tiers feel like better evidence, continuity, and controlled follow-up, not like withheld basic coaching.
- **[FR-§20.2-014]** Keep the first habit visible enough that the user can carry it into the next queue without studying a report.
- **[FR-§20.2-015]** Make every early component earn its place by supporting reviewed moments, claim-level evidence, VOD proof, habit memory, privacy/deletion, account ownership, scoped billing, or controlled follow-up.
- **[FR-§20.2-016]** Treat Current Habit as the post-review home until the next-three-games loop is proven.
- **[FR-§20.2-017]** Keep dashboard-like progress, broad reports, full-game VOD, and standalone chat secondary until the reviewed-moment habit loop is proven.

### 20.3 Do Not Build Traps

Avoid these traps:

- **[FR-§20.3-001]** Building a generic stats dashboard as the core product.
- **[FR-§20.3-002]** Competing mainly on rune/build import.
- **[FR-§20.3-003]** Leading with a live overlay.
- **[FR-§20.3-004]** Producing long reports users will not act on.
- **[FR-§20.3-005]** Making unsupported AI claims.
- **[FR-§20.3-006]** Hiding uncertainty.
- **[FR-§20.3-007]** Letting `limited_data` or weak `stat_inferred` findings promote durable active patterns by volume.
- **[FR-§20.3-008]** Letting chat answer from generic League knowledge before cited reviewed-game evidence.
- **[FR-§20.3-009]** Asking for payment before the user receives one useful habit.
- **[FR-§20.3-010]** Treating VOD review as a small add-on instead of the premium differentiator.
- **[FR-§20.3-011]** Delaying all VOD proof until after optional native capture or broad Core features.
- **[FR-§20.3-012]** Expecting users to manually convert `.rofl` replays, record whole games, trim clips, or manage codecs before the product can coach visually.
- **[FR-§20.3-013]** Treating chat as generic League Q&A instead of reviewed-game coaching.
- **[FR-§20.3-014]** Selling "unlimited VOD" or vague premium access without clear review credits, failure handling, and partial-result policy.
- **[FR-§20.3-015]** Making native/local-log benefits look available before their entry criteria are met.
- **[FR-§20.3-016]** Adding services, tables, routes, or UI surfaces in Layers 0-5 that do not directly support the reviewed-moment, evidence, VOD proof, habit, privacy, ownership, or scoped-credit loop.

### 20.4 Success Criteria

The product is working if users say:

- **[FR-§20.4-001]** "It found the mistake I keep making."
- **[FR-§20.4-002]** "It found the exact moment that tilted the game."
- **[FR-§20.4-003]** "It showed me the exact clip."
- **[FR-§20.4-004]** "It explained why the play lost value."
- **[FR-§20.4-005]** "It told me what to do next game."
- **[FR-§20.4-006]** "It remembered that I fixed this habit."
- **[FR-§20.4-007]** "It feels more specific, faster, and more useful than a stat tracker."

Operational wedge proof:

- **[FR-§20.4-008]** The user reaches a published Coach Card from an eligible match.
- **[FR-§20.4-009]** The user accepts or can restate the next-game cue.
- **[FR-§20.4-010]** VOD confirmation materially improves trust compared with timeline-only cards.
- **[FR-§20.4-011]** The user imports at least one later ranked game after committing the habit.
- **[FR-§20.4-012]** The product classifies the habit attempt as succeeded, repeated, not observed, unclear, or needs VOD.
- **[FR-§20.4-013]** Upgrade interest appears after users see a real habit and a concrete evidence or continuity gap, not before.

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

> A web app that starts with "Review a Game", imports a ranked match for top, jungle, mid, ADC, or support by Riot ID, selects one high-impact review window, generates one evidence-backed Coach Card from match/timeline data, and routes the user immediately into Current Habit with a committed next-three-games cue. Then layer in the selected-window VOD contract, `.rofl` replay rendering through portable server-side render workers for optional VOD confirmation, fallback video upload for the same selected-window scope, thin habit-attempt persistence on the Current Habit page, and paid-depth gates through clear entitlements, review-unit holds, partial-result acceptance, and review credits only after VOD proof is trustworthy.

---

## Appendix A: Functional Requirement Index

This index is auto-derived during pipemaxxer Batch 1. It exists so the TDD,
strategy, and beads can mechanically verify 100% coverage. Every test ID in the
TDD must reference at least one FR-ID listed here. Every bead must reference at
least one FR-ID.

Total FR count: 2433
Body FR count: 2423
Body section ID count: 2344
Body FR uniqueness rule: FR IDs are defined exactly once before Appendix A; Appendix A may repeat IDs only as cross-references.
Verification grep line count for section IDs: 2415
Cross-cutting FR count: 10
Verification grep line count for cross-cutting IDs: 38
Total ADR heading count: 14 (13 numbered ADRs plus ADR-005.5; every ADR heading has FR-ADR IDs)
Total layer count: 15 (L0, L1, L2, L2.5, L3A, L3B, L3.5, L4, L5, L6, L7, L8, L9, L10, L11)

### By Section

| Section | FR Range | Count | Notes |
|---|---|---:|---|
| §1 Product North Star | FR-§1.0-001 .. FR-§1.4-009 | 97 | Strategy/positioning |
| §2 Core Product Sections | FR-§2.0-001 .. FR-§2.4-012 | 98 | Reviewed-moment primitive |
| §3 Riot Compliance Guardrails | FR-§3.1-001 .. FR-§3.6-011 | 40 | Post-game boundary, launch gates |
| §4 Data Sources | FR-§4.1-001 .. FR-§4.6-009 | 80 | Riot APIs, RSO, Replay API, retention |
| §5 Subscription Tiers And Credit Packaging | FR-§5.0-001 .. FR-§5.7-025 | 194 | Free/Core/VOD/Pro/Mastery |
| §6 Current Technical Architecture | FR-§6.1-001 .. FR-§6.3-009 | 39 | Stack and infrastructure |
| §7 System Architecture | FR-§7.1-001 .. FR-§7.1-023 | 23 | Architecture/evidence spine |
| §8 Data Model Draft | FR-§8.1-001 .. FR-§8.6-036 | 257 | Schemas, versioning, mistake memory |
| §9 Coaching Engine Design | FR-§9.1-001 .. FR-§9.9-031 | 322 | Quality gates, prioritization, chat |
| §10 VOD Review Pipeline | FR-§10.0-001 .. FR-§10.6-048 | 177 | State machines, segments, depth |
| §11 Match Analysis Pipeline | FR-§11.1-001 .. FR-§11.3-028 | 75 | Match analysis pipeline |
| §12 Web App UX Plan | FR-§12.1-001 .. FR-§12.8-012 | 216 | Web UX requirements |
| §13 Web Replay Rendering UX Plan | FR-§13.0-001 .. FR-§13.4-008 | 66 | Replay rendering UX/local semantics |
| §14 Backend Services | FR-§14.1-001 .. FR-§14.7-022 | 187 | API, workers, render, chat, ops |
| §16 MVP Build Layers | FR-§16.0-001 .. FR-§16-L11-010 | 338 | 15 layer deliverable lists and gates |
| §17 Initial Implementation Checklist | FR-§17.1-001 | 1 | Compliance/replay-render production gate spot-check |
| §18 Settled Decisions And Open Questions | FR-§18.0-001 .. FR-§18.0-014 | 14 | Settled product decisions |
| §19 Quality Bar for "Flawless" Coaching | FR-§19.0-001 .. FR-§19.0-065 | 65 | Coaching quality bar |
| §20 Product Value Thesis | FR-§20.1-001 .. FR-§20.4-013 | 55 | Value thesis and traps |
| §15 ADRs | FR-ADR-001-001 .. FR-ADR-013-011 | 79 | Architectural decisions, including ADR-005.5 |

### By Build Layer (cross-reference for strategy)

| Layer | Goal | FR-IDs | Depends on | Cross-cutting FRs to enforce at boundary |
|---|---|---|---|---|
| L0 | Foundation + evidence schema | FR-§16-L0-* | — | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L1 | Riot match import (ranked roles) | FR-§16-L1-* | L0 | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L2 | Timeline Coach Card | FR-§16-L2-* | L0, L1 | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L2.5 | Internal entitlements + habit shell | FR-§16-L2.5-* | L0, L2 | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L3A | Selected-window VOD contract | FR-§16-L3A-* | L0, L2 | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L3B | Replay render canary | FR-§16-L3B-* | L0, L2; parallelizable with L3A through the shared VOD/render contract | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L3.5 | Evidence-gap upgrade copy | FR-§16-L3.5-* | L2.5, L3A, L3B | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L4 | Mistake memory + habit attempts | FR-§16-L4-* | L0, L1, L2 | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L5 | Subscription packaging | FR-§16-L5-* | L2.5, L3.5 | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L6 | Controlled reviewed-moment chat | FR-§16-L6-* | L0, L2, L4 | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L7 | Role/rank selected-window coaching depth | FR-§16-L7-* | L4 stability; L6 if chat parity expands with role scope | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L8 | Optional native capture | FR-§16-L8-* | L0 source-session gates, L3B render outcomes, L4 habit/memory outcomes | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L9 | Full VOD upload review | FR-§16-L9-* | L3A, L3B; L5 if monetized full-VOD credits are exposed | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L10 | Full Ask-the-Coach chat | FR-§16-L10-* | L6, L4; L9 for VOD-wide chat scope | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |
| L11 | Auto-capture + full replay automation | FR-§16-L11-* | L8, L9, matured L3B render automation | FR-CC-001, FR-CC-002, FR-CC-003, FR-CC-004, FR-CC-005, FR-CC-006, FR-CC-007, FR-CC-008, FR-CC-009, FR-CC-010 |

Layer dependency notes for strategy:

- L0 schema and source-lifecycle primitives are prerequisites for L1, L2, L3A, L4, L6, and L8 even when those layers list a more specific immediate dependency.
- L2 depends on L1 because Coach Cards need imported `match_participants`, `user_match_subjects`, derived metrics, and candidate `review_windows`.
- L4 depends on L1 and L2 because `mistake_pattern_occurrences` cite verified `user_match_subjects`, `coaching_findings`, `coaching_claims`, and evidence refs.
- L3A and L3B may run in parallel after L0/L2 contract work starts; L3.5 may not start until both the selected-window VOD pipeline and render canary produce real success/failure states.
- L6 depends on L4 because controlled chat retrieves from reviewed findings plus mistake/strength patterns; generic knowledge cannot replace those anchors.
- L8 entry criteria are gated on L3B replay-render outcomes and L4 habit/memory usefulness, not on timeline Coach Cards alone.

### Migration Boundary Coverage

The §8.1 migration boundary table is a layer-gating contract. TDD and strategy must expand each comma-separated table/table-family entry in the referenced cell into its own presence/absence assertion under the row FR ID.

| Layer | Migrate status | Governing FR | Cell coverage |
|---|---|---|---|
| L0 | Production migrations | FR-§8.1-056 | `users`, tenant primitives, consent/export/deletion requests, source lifecycle, storage objects, analysis jobs, support-label enums, minimal model attempts |
| L0 | Shared schema stubs only | FR-§8.1-056 | report/finding/claim/evidence JSON schemas plus VOD/chat/habit citation shapes |
| L0 | Must not migrate yet | FR-§8.1-056 | VOD assets, chat messages, practice habits, paid credits |
| L1 | Production migrations | FR-§8.1-057 | Riot profiles/links, manual lookup, matches, raw snapshots, participants, `user_match_subjects`, derived metrics, initial evidence, review windows |
| L1 | Shared schema stubs only | FR-§8.1-057 | habit, chat, and VOD target schemas |
| L1 | Must not migrate yet | FR-§8.1-057 | durable memory, private history chat, account-linked paid history from manual lookup |
| L2 | Production migrations | FR-§8.1-058 | reports, reviewed moments, findings, claims, claim evidence refs, optional summary refs, quality checks |
| L2 | Shared schema stubs only | FR-§8.1-058 | chat answer schema and VOD observation schema |
| L2 | Must not migrate yet | FR-§8.1-058 | `coach_knowledge_chunks`, `coach_chat_messages`, VOD assets |
| L2.5 | Production migrations | FR-§8.1-059 | subscription entitlements, usage events, report entitlement snapshots |
| L2.5 | Shared schema stubs only | FR-§8.1-059 | credit ledger schema, billing event schema, share-link schema |
| L2.5 | Must not migrate yet | FR-§8.1-059 | Stripe billing records, VOD credit ledger, chat, share links unless sharing explicitly ships |
| L3 | Production migrations | FR-§8.1-060 | replay assets, replay render jobs, VOD assets/jobs/segments, render environment/worker health if needed, VOD consent fields |
| L3 | Shared schema stubs only | FR-§8.1-060 | full-game VOD schema and native local logs |
| L3 | Must not migrate yet | FR-§8.1-060 | persistent memory writes unless Layer 4 active; broad chat chunks |
| L4 | Production migrations | FR-§8.1-061 | mistake patterns, mistake occurrences, practice habits, habit attempts, user finding feedback |
| L4 | Shared schema stubs only | FR-§8.1-061 | chat memory citations |
| L4 | Must not migrate yet | FR-§8.1-061 | paid credits unless Layer 5 active; native local capture |

### ADR Reflection Anchors

| ADR | Normative reflection anchors for TDD |
|---|---|
| ADR-001 | FR-§3.5-001 .. FR-§3.5-010; FR-§9.9-011; FR-§9.9-013; FR-§14.3-025; FR-§14.6-013; FR-§16-L8-010; FR-§16-L8-024 |
| ADR-005.5 | FR-ADR-005-007 .. FR-ADR-005-011; FR-§10.3-001 .. FR-§10.3-024; FR-§14.4.1-001 .. FR-§14.4.1-025; FR-§16-L3B-002 .. FR-§16-L3B-040 |
| ADR-007 | FR-§8.2-001 .. FR-§8.2-044; FR-§9.8-005; FR-§9.8-009; FR-§9.8-019 .. FR-§9.8-022; FR-ADR-007-001 .. FR-ADR-007-010 |
| ADR-008 | FR-§8.4-031 .. FR-§8.4-051; FR-§9.7-018 .. FR-§9.7-023; FR-§14.5-001 .. FR-§14.5-016; FR-§16-L4-007 .. FR-§16-L4-020 |
| ADR-013 | FR-§6.1-005 .. FR-§6.1-017; FR-§6.3-001 .. FR-§6.3-009; FR-§14.4.2-001 .. FR-§14.4.2-006; FR-§16-L0-002 .. FR-§16-L0-006 |

### State-Machine Transition Anchors

FR-§10.0-008 requires TDD and validator tests to reference the state-machine family plus exact transition string. These `ST-*` anchors are stable transition identifiers, not FR IDs; tests should cite both the relevant `ST-*` anchor and the governing FR.

| Anchor | State machine | Transition or state set |
|---|---|---|
| ST-§10.0-RA-001 | replay_assets | `created -> upload_pending` |
| ST-§10.0-RA-002 | replay_assets | `upload_pending -> uploaded` |
| ST-§10.0-RA-003 | replay_assets | `uploaded -> checksum_verified` |
| ST-§10.0-RA-004 | replay_assets | `checksum_verified -> metadata_extracting` |
| ST-§10.0-RA-005 | replay_assets | `metadata_extracting -> metadata_ready` |
| ST-§10.0-RA-006 | replay_assets | `metadata_ready -> linked_to_match` |
| ST-§10.0-RA-007 | replay_assets | `linked_to_match -> renderable_candidate` |
| ST-§10.0-RA-TERMINAL | replay_assets | `upload_expired`, `invalid_replay`, `match_link_failed`, `deleted` |
| ST-§10.0-RRJ-001 | replay_render_jobs | `created -> render_planning` |
| ST-§10.0-RRJ-002 | replay_render_jobs | `render_planning -> waiting_for_supported_environment` |
| ST-§10.0-RRJ-003 | replay_render_jobs | `waiting_for_supported_environment -> queued` |
| ST-§10.0-RRJ-004 | replay_render_jobs | `queued -> leased` |
| ST-§10.0-RRJ-005 | replay_render_jobs | `leased -> worker_preflight` |
| ST-§10.0-RRJ-006 | replay_render_jobs | `worker_preflight -> rendering` |
| ST-§10.0-RRJ-007 | replay_render_jobs | `rendering -> artifact_uploading` |
| ST-§10.0-RRJ-008 | replay_render_jobs | `artifact_uploading -> artifact_verifying` |
| ST-§10.0-RRJ-009 | replay_render_jobs | `artifact_verifying -> completed` |
| ST-§10.0-RRJ-TERMINAL | replay_render_jobs | `needs_supported_environment`, `needs_user_fallback_video`, `completed_partial`, `failed_retryable`, `failed_final`, `cancel_requested`, `cancelled`, `source_deleted` |
| ST-§10.0-VA-001 | vod_assets | `created -> upload_pending` |
| ST-§10.0-VA-002 | vod_assets | `upload_pending -> uploaded` |
| ST-§10.0-VA-003 | vod_assets | `uploaded -> checksum_verified` |
| ST-§10.0-VA-004 | vod_assets | `checksum_verified -> probing` |
| ST-§10.0-VA-005 | vod_assets | `probing -> ready_for_analysis` |
| ST-§10.0-VA-006 | vod_assets | `ready_for_analysis -> analysis_linked` |
| ST-§10.0-VA-007 | vod_assets | `analysis_linked -> archived` |
| ST-§10.0-VA-TERMINAL | vod_assets | `upload_expired`, `invalid_file`, `probe_failed`, `deleted` |
| ST-§10.0-VAJ-001 | vod_analysis_jobs | `created -> credit_hold_pending` |
| ST-§10.0-VAJ-002 | vod_analysis_jobs | `credit_hold_pending -> queued` |
| ST-§10.0-VAJ-003 | vod_analysis_jobs | `queued -> selecting_segments` |
| ST-§10.0-VAJ-004 | vod_analysis_jobs | `selecting_segments -> analyzing_segments` |
| ST-§10.0-VAJ-005 | vod_analysis_jobs | `analyzing_segments -> merging_observations` |
| ST-§10.0-VAJ-006 | vod_analysis_jobs | `merging_observations -> generating_findings` |
| ST-§10.0-VAJ-007 | vod_analysis_jobs | `generating_findings -> quality_checking` |
| ST-§10.0-VAJ-008 | vod_analysis_jobs | `quality_checking -> awaiting_user_acceptance_for_partial` |
| ST-§10.0-VAJ-009 | vod_analysis_jobs | `awaiting_user_acceptance_for_partial -> publishing` |
| ST-§10.0-VAJ-010 | vod_analysis_jobs | `publishing -> completed` |
| ST-§10.0-VAJ-TERMINAL | vod_analysis_jobs | `completed_partial`, `limited_data`, `needs_more_context`, `failed_retryable`, `failed_final`, `cancel_requested`, `cancelled`, `source_deleted` |
| ST-§10.0-SEG-001 | vod_segments | `candidate -> selected` |
| ST-§10.0-SEG-002 | vod_segments | `selected -> queued` |
| ST-§10.0-SEG-003 | vod_segments | `queued -> running` |
| ST-§10.0-SEG-004 | vod_segments | `running -> succeeded` |
| ST-§10.0-SEG-TERMINAL | vod_segments | `skipped_budget`, `skipped_duplicate`, `failed_retryable`, `failed_final` |

### Repeated Constraint Unification

| Constraint | Canonical cross-cutting FR | Local FR anchors |
|---|---|---|
| Manual Riot ID preview cannot unlock durable ownership-dependent features | FR-CC-005 | FR-§4.2-001 .. FR-§4.2-008; FR-§8.1-042; FR-§8.1-043; FR-§8.1-057; FR-§8.4-036; FR-§9.8-025; FR-§14.1-018; FR-§14.5-016; FR-§16-L1-016; FR-§16-L4-019 |
| Legacy support labels must not re-enter persisted schemas, prompts, reports, fixtures, or model artifacts | FR-CC-008 | FR-§8.2-001 .. FR-§8.2-006; FR-§8.2-044; FR-§9.8-009; FR-ADR-007-004 |
| Active-match lockout is a service/data gate, not a prompt-only rule | FR-CC-006 | FR-§1.0-008 .. FR-§1.0-010; FR-§3.5-001 .. FR-§3.5-010; FR-§9.8-026; FR-§9.8-029; FR-§14.6-012 |

### Cross-Cutting Coverage Matrix

| Constraint FR | Required local anchors for TDD and beads |
|---|---|
| FR-CC-001 | FR-§1.0-008 .. FR-§1.0-010; FR-§3.5-001 .. FR-§3.5-010; FR-§9.9-011; FR-§9.9-013; FR-§10.2-001 .. FR-§10.2-006; FR-§10.3-020 .. FR-§10.3-024; FR-§14.3-025; FR-§14.6-013; FR-§16-L8-010; FR-§16-L8-024; FR-§16-L11-010 |
| FR-CC-002 | FR-§3.2-008; FR-§3.3-005; FR-§3.6-004; FR-§14.2-007; FR-§14.7-010; FR-§16-L8-012 |
| FR-CC-003 | FR-§6.3-002; FR-§7.1-013; FR-§8.1-041; FR-§8.6-016; FR-§8.6-030 .. FR-§8.6-034; FR-§9.8-060; FR-§14.1-017; FR-§14.6-014; FR-§14.7-022 |
| FR-CC-004 | FR-§3.6-008; FR-§3.6-009; FR-§4.6-002; FR-§4.6-003; FR-§7.1-010; FR-§7.1-014; FR-§8.4-044 .. FR-§8.4-046; FR-§9.8-023; FR-§9.8-024; FR-§10.1-020; FR-§14.1-016; FR-§14.4-015; FR-§14.6-022 |
| FR-CC-005 | FR-§4.2-001 .. FR-§4.2-008; FR-§8.1-042; FR-§8.1-043; FR-§8.4-036; FR-§9.8-025; FR-§14.1-018; FR-§14.5-016; FR-§16-L1-016; FR-§16-L4-019 |
| FR-CC-006 | FR-§3.5-003; FR-§3.5-004; FR-§8.6-015; FR-§8.6-032; FR-§9.8-026; FR-§9.8-029; FR-§9.9-023; FR-§14.3-025; FR-§14.6-013; FR-§16-L8-024 |
| FR-CC-007 | FR-§7.1-001 .. FR-§7.1-023; FR-§8.2-020; FR-§8.2-035 .. FR-§8.2-043; FR-§9.8-001 .. FR-§9.8-005; FR-§14.3-013; FR-§14.4-012; FR-§14.4-013 |
| FR-CC-008 | FR-§8.2-001 .. FR-§8.2-006; FR-§8.2-044; FR-§9.8-009; FR-§9.8-069; FR-ADR-007-004; FR-§16-L0-013 |
| FR-CC-009 | FR-§8.3-027; FR-§9.8-051 .. FR-§9.8-065; FR-§9.8-077; FR-§14.3-019; FR-§14.4.2-012 .. FR-§14.4.2-017; FR-ADR-009-001 .. FR-ADR-009-006 |
| FR-CC-010 | FR-§2.0-015; FR-§8.2-015 .. FR-§8.2-017; FR-§8.2-038; FR-§9.8-020; FR-§10.6-045 .. FR-§10.6-048; FR-§13.2-026 .. FR-§13.2-030; FR-§16-L3B-037 |

### Hard Constraints (cross-cutting)

These FRs apply across ALL layers and must be tested at every layer boundary:

| Constraint FR | Description | Sections |
|---|---|---|
| FR-CC-001 | Riot post-game-only — no live coaching ever | §1, §3, §9.9, §10, §14 |
| FR-CC-002 | No Riot keys client-side | §3, §4, §14.1 |
| FR-CC-003 | Tenant isolation enforced at DB/service layer | §6, §7, §8, §9, §14 |
| FR-CC-004 | Source-deletion-aware retrieval (synchronous disable) | §3, §4.6, §7, §8, §9, §10, §14 |
| FR-CC-005 | Manual-preview subjects never get durable features | §4.2, §8.1, §8.4, §9.8, §14.1, §14.5, §16 |
| FR-CC-006 | Active-match lockout at service layer (not prompt) | §3.5, §9, §14 |
| FR-CC-007 | Evidence spine: every major claim has finding+claim+evidence | §7, §8.2, §9.8 |
| FR-CC-008 | Canonical support labels only (no legacy names) | §8.2, §9.8 |
| FR-CC-009 | Quality gates block publication, not soft-warn | §8.3, §9.8 |
| FR-CC-010 | replay-rendered VOD ≠ player-POV (claim compatibility matrix) | §8.2, §9.8, §10 |
