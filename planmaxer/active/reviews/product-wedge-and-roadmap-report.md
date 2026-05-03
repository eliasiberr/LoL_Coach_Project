# Product Wedge And Roadmap Review

_Source reviewed: `PLAN.md` only._

## Executive verdict

The plan has the right thesis: **not more stats; a coach that reviewed your game.** The main risk is not strategic confusion. The main risk is that the implementation plan is so complete that the first beta could accidentally feel like a platform, a report generator, or an entitlement system before it feels like a coach.

The first shippable product should be defined more brutally:

> A Gold–Emerald ADC uploads or imports one painful ranked game, receives one evidence-calibrated reviewed moment, commits to one next-three-games habit, and later sees whether that habit repeated, improved, or could not be judged.

Everything that does not make that loop stronger should be deferred. The plan should treat broad reports, full dashboards, chat, full VOD, role expansion, and polished subscription UX as later compositions around the reviewed moment—not as first-beta requirements.

The strongest calls I would make:

1. **Move the Current Habit commitment into Layer 2, not Layer 2.5.** The habit is not an entitlement surface. It is the product’s second half.
2. **Split Layer 2.5.** Keep internal entitlement/usage scaffolding early, but defer visible paywall/upgrade UI until after the first timeline Coach Card and VOD render proof are trustworthy.
3. **Keep server-side `.rofl` rendering early, but define it as a narrow render proof, not a production replay infrastructure project.** Selected current-patch windows only, hard capacity limits, clear failure states, no full-game rendering, no multi-window VOD notebook.
4. **Make Layer 4 thinner for external beta.** The beta needs persistent habit attempts, not the full mistake-memory engine. Pattern promotion can mature later.
5. **Reframe Core packaging around habit continuity, not “full reports.”** “More report depth” is too close to OP.GG-with-prose. Core should sell continuity: current habit, repeated reviewed moments, and whether the player is improving.

The product should pass this single test after the first session:

> The user can close the app, queue again, and say exactly what cue they are practicing next game.

If the user instead remembers a CS chart, a match list, a locked report section, or an upload workflow, the wedge failed.

---

## 1. Sharper first beta definition

### Recommended beta name

**Reviewed Moment + Habit Beta**

Do not call it a dashboard beta, report beta, VOD beta, or AI coach beta. Those names invite the wrong evaluation criteria. The beta is testing whether one reviewed moment can become a next-game behavior.

### First-user segment

The current segment is good but should be tightened.

Recommended first beta segment:

> Gold II to Emerald IV ranked solo/duo ADC or bot carry mains who play at least 4 ranked games per week, usually queue again after losses, have 1–3 primary champions, and are willing to download/upload a recent `.rofl` replay for one painful ranked game.

Why this narrower segment is better:

- They are good enough to care about reset timing, objective setup, fight entry, and farm retention.
- They are not so high-elo that weak matchup or wave-state reasoning will be punished immediately.
- ADC is the cleanest role for the initial taxonomy: death before objective, unsafe damage window, farm drop after lane, bad reset, disciplined fight entry.
- Repeated ranked volume is required for next-three-games habit attempts.
- A user who does not play another ranked game soon cannot validate the habit loop.

Exclude from first external beta:

- Jungle, support, mid, top, ARAM, normals, flex queue, and Clash.
- Master+ players who require high-specificity VOD reasoning immediately.
- Users primarily seeking builds, runes, scouting, overlays, or live help.
- Users who want full-game VOD review as the first experience.
- Users whose main comparison point is a general League chatbot.

### First beta product promise

Use promise language like:

> Review one moment from your last ranked ADC game. Leave with one cue for your next three games.

Avoid:

- “Analyze your whole game.”
- “AI VOD coach for every mistake.”
- “Full post-game dashboard.”
- “Unlimited coaching reports.”
- “Ask anything about League.”

### First beta loop

The first external beta should have exactly this flow:

1. **Start Review.** User logs in or uses clearly labeled manual Riot ID lookup preview.
2. **Import one eligible ranked ADC match.** Default to the latest eligible ranked solo/duo ADC match.
3. **Select one decisive review window.** System picks the top candidate; user can choose another only from a tiny candidate set.
4. **Generate timeline Coach Card immediately.** It must be useful even without VOD.
5. **Show the data receipt.** “This review used Riot match/timeline data. It cannot confirm spacing, wave state, camera, mechanics, or exact positioning without video.”
6. **Ask for `.rofl` only when visual evidence would materially improve confidence.** Do not block the first value moment on replay upload.
7. **Render one selected replay window server-side where supported.** If rendering succeeds, revise or enrich the Coach Card with clip-linked evidence.
8. **If rendering fails, preserve trust.** Keep the timeline card, mark visual claims unavailable, do not consume any credit, and offer fallback manual video upload.
9. **Commit the habit.** The user accepts one cue for the next three ranked games.
10. **Track attempts.** On later imported ranked games, the product marks the habit as succeeded, repeated, not observed, unclear, or needs VOD.

### First beta must-have surfaces

Before external beta, the product needs:

- Review a Game flow.
- Compact eligible match picker.
- Timeline-supported Coach Card.
- Data receipt and evidence limitations.
- Evidence drawer for top finding.
- One positive behavior.
- One next-three-games habit.
- Current Habit page with committed cue.
- Thin habit attempt tracking across later ranked matches.
- `.rofl` upload and selected-window render for supported cases.
- Render failure states and manual clip fallback.
- Finding usefulness feedback.
- Source deletion for reports/VOD artifacts.
- Basic privacy/consent copy appropriate to the shipped beta.

### First beta explicit non-goals

These should not be in the first external beta:

- Full dashboard.
- Full report library as a primary destination.
- Broad match detail pages.
- Full-game VOD review.
- Multi-role support.
- Standalone coach chat.
- Native/local capture.
- Live overlays or active-match status beyond future capture-only states.
- Rune import, build planner, scouting, or champion select helper.
- Category tabs as the main reading path.
- Public sharing/export polish unless absolutely required for beta operations.
- Paid checkout unless the beta is explicitly monetized.

### First beta success metrics

The plan needs explicit wedge metrics. Suggested beta thresholds:

| Question | Metric | Target direction |
|---|---|---|
| Did users reach the coaching moment? | Imported eligible match → published Coach Card | High completion, low confusion |
| Did the card create an action? | User can state the next-game habit; habit accepted | Primary activation metric |
| Did evidence improve trust? | Timeline-only usefulness vs VOD-confirmed usefulness rating | VOD should materially lift confidence |
| Did users come back? | User imports at least one next ranked game after habit commitment | Proves loop beyond one-off admiration |
| Did the habit become observable? | Attempt classified as succeeded/repeated/not observed/unclear | Proves memory machinery can work |
| Did users want another review? | Second review request or `.rofl` upload attempt | Strongest demand signal |
| Did rendering preserve trust? | Failed render jobs that still leave user with useful timeline card | Failure-state quality metric |
| Did the coach avoid slop? | User marks finding useful/not generic/wrong/needs video | Quality calibration |

The most important success question is not “did users like the report?” It is:

> Did the review change what they tried to do in the next game?

---

## 2. Product architecture tightening

The four primitives in the plan are right: reviewed moment, Coach Card, evidence spine, habit memory. The product architecture should make those primitives visible and should demote everything else.

### Recommended object hierarchy

The user-facing product should feel organized around this chain:

```text
Review Session
  -> Reviewed Moment
  -> Coach Card
  -> Habit Assignment
  -> Habit Attempts
  -> Habit Memory
```

The backend can keep the richer evidence spine, but the user should not feel like they are navigating database concepts, reports, metrics, jobs, and modules.

### Make “Current Habit” the post-review home

After the first Coach Card, the app should not send the user to a dashboard or report archive. It should send them to Current Habit.

The Current Habit page should answer:

1. What am I practicing next game?
2. Why was this chosen?
3. What evidence supports it?
4. What happened in my last attempt?

Until that loop is sticky, progress charts, pattern libraries, category pages, and detailed trend views should be treated as distractions.

### Rename “report” in the user experience

Keep `player_match_reports` and report schemas internally. Externally, lean into:

- Coach Card
- Reviewed Moment
- Current Habit
- Match Notebook
- Film Review, only when VOD exists

“Report” is serviceable, but it nudges the product toward analytics. The wedge needs coach language.

### Make the data receipt unavoidable

Every Coach Card should open with a compact data receipt:

```text
Reviewed with: Riot timeline + match stats
Not seen: wave state, spacing, mechanics, camera, exact positioning
Confidence: Medium
Upgrade path: Upload replay to visually confirm this moment
```

For VOD-confirmed cards:

```text
Reviewed with: Riot timeline + rendered replay clip
Seen in video: fight entry, positioning, death timing
Not known: team comms, player intent, hidden enemy information
Confidence: Strong
```

This makes timeline-only output honest without making it feel weak.

---

## 3. Keep / defer / kill calls for Layers 0–5

### Summary table

| Layer | Keep before first external beta | Defer | Kill for now |
|---|---|---|---|
| 0 Foundation | Web/API shell, Postgres/Redis, core evidence spine, finding/evidence/report schemas, quality gate skeleton, minimal privacy/delete, Riot disclaimer | Full privacy automation, exports, share links, future table migrations | Large design system, broad navigation, production migrations for future chat/local/full VOD |
| 1 Riot import | Manual Riot ID preview or verified link, PUUID, recent ranked ADC import, raw snapshots, normalized facts, evidence items, candidate review windows | Broad match detail, non-ADC role UI, historical dashboards | Public multi-role import experience, generic profile pages |
| 2 Timeline Coach Card | One reviewed moment, one major finding, one positive, one habit, evidence drawer, source labels, quality gates | Full reports, category breakdowns, dense CS/build/rune shelves, broad win-condition modules | “Full report” as first experience, visual claims without VOD |
| 2.5 Entitlements / shell | Current Habit shell, usage events, entitlement snapshots, internal feature flags | Visible paywalls, billing placeholder UI, locked previews, Core-vs-Free marketing | Upgrade-first onboarding, paywall copy before proven VOD state |
| 3 Replay-rendered VOD | One `.rofl` selected-window render, current supported patch only, fallback manual clip, explicit failure states, VOD-confirmed evidence item | Full-game rendering, multi-window bundles, clip library, sharing/export polish | Asking users to convert/record/trim, rendering every candidate, claiming “seen” on low alignment |
| 4 Habit attempts | One active habit, next-three-games attempts, feedback, evidence-safe attempt statuses | Full pattern engine, trend charts, cross-role memory, drill plans | Progress dashboard as main product, promoting weak inferred patterns |
| 5 Packaging | Free Coach Memo, Core continuity, VOD Review Pass, Pro credits, refund policy | AI Mastery, full-game VOD pricing, broad chat pricing | Unlimited VOD, native/local capture as paid tier, hollow free teaser |

### Layer 0: Foundation

Keep:

- Monorepo scaffold.
- Web app shell focused on Review a Game and Current Habit.
- API and worker shells.
- Postgres/Redis local dev.
- Core tables for users, Riot accounts, matches, raw snapshots, participants, analysis jobs, review windows, reviewed moments, reports, findings, evidence, finding refs, and quality checks.
- Shared schemas for `EvidenceItem`, `CoachingFinding`, `ReportEnvelope`, and `QualityCheck`.
- Minimal deletion controls for reports and uploaded sources.
- Riot disclaimer on visible MVP surfaces.
- Quality gate skeleton from the start.

Defer:

- Production migrations for VOD, chat, local logs, full mistake memory, and credit ledgers until their layers begin.
- Fully automated export flows, unless required for the exact beta launch posture.
- Share links.
- A large design system.

Kill for now:

- Any dashboard shell that implies broad analytics are the center of the product.
- Any navigation item that makes the first product look like a companion app.

### Layer 1: Focused Riot import

Keep:

- Manual Riot ID lookup preview with strong unverified labeling, or verified account link if available.
- Ranked solo/duo ADC filtering.
- Recent match import.
- Match detail and timeline snapshots stored immutably.
- Evidence items for deaths, objectives, item completions, unspent gold windows where inferable, and CS phase metrics.
- Candidate review-window selector for the initial ADC taxonomy.

Defer:

- Broad match lists for all roles.
- Full match detail pages.
- Public “profile” pages.
- Deep build/rune modules except where they directly explain the reviewed moment.

Kill for now:

- Making imported match history the main product surface.
- Letting users browse stats before they get a reviewed moment.

### Layer 2: Timeline Coach Card

Keep:

- One Coach Card with one primary finding.
- One positive behavior.
- One measurable next-game habit.
- Data receipt.
- Evidence drawer.
- Source label and confidence.
- Known/inferred/unknown separation.
- Quality gates for unsupported claims, missing evidence, missing habit, missing positive, live-advice language, hidden-information claims, and generic prose.

Defer:

- Full reports.
- Multiple major findings.
- Category tabs.
- CS trend charts.
- Build/rune shelves except as supporting details.
- Detailed win-condition analysis unless it is short, calibrated, and directly tied to the reviewed moment.

Kill for now:

- Any above-the-fold chart.
- Any Coach Card that has more than one primary habit.
- Any timeline-only card that claims wave state, spacing, exact positioning, mechanics, camera/map awareness, or target selection.

### Layer 2.5: Entitlements and shell

This layer should be split.

Keep early:

- First-run onboarding.
- Current Habit shell.
- Report entitlement snapshot model.
- Usage events.
- Internal feature flags for Free/Core/VOD depth.
- Copy primitives for missing evidence.

Defer until after Layer 3 proof:

- Public locked-section components.
- Billing placeholder page.
- Upgrade prompts that imply VOD is reliable before the render path has proven it.
- Visible Core vs Free depth marketing.

Kill for now:

- Paywall-first UI.
- A first-run experience that ends with locked previews instead of a habit.

### Layer 3: Replay-rendered reviewed-moment VOD

Keep:

- `.rofl` upload/selection through the web app.
- One selected review window.
- Server-side rendering into WebM/MP4.
- Private object storage.
- Patch/client compatibility detection.
- Replay-control readiness checks.
- Explicit failure states.
- Manual clip fallback.
- Clip-linked evidence drawer.
- VOD-confirmed finding written into canonical `coaching_findings`.
- No credit consumption for technical failure.

Defer:

- Full-game VOD review.
- Multiple rendered windows.
- Role-phase review.
- Clip library.
- Share/export polish.
- Audio processing.
- Timestamp-aware chat.
- Advanced alignment correction.

Kill for now:

- Rendering whole games by default.
- Letting users manually convert `.rofl` as the normal path.
- Publishing a VOD-confirmed label when alignment or visibility is weak.
- Making the external beta wait for a fully generalized render fleet.

### Layer 4: Mistake memory and habit attempts

Keep:

- One active habit.
- Persistent habit assignment.
- Next-three-games attempt rows.
- Evidence-safe statuses: `not_observed`, `succeeded`, `repeated`, `unclear`, `needs_vod`.
- Basic feedback on findings.
- Memory context available to future Coach Cards only when cited.

Defer:

- Full weighted pattern promotion.
- Positive strength pattern promotion.
- Trend charts.
- Cross-role aggregation.
- Drill plans.
- Weekly coach notes.
- Broad progress page.

Kill for now:

- Calling weak timeline inference “memory” too early.
- Promoting a recurring mistake from low-confidence or unrelated observations.
- Showing a progress dashboard before the user has completed the next-three-games loop.

### Layer 5: Subscription packaging and credits

Keep:

- Free Coach Memo.
- Core habit continuity.
- VOD Review Pass.
- Pro Review Credits.
- Stripe only when monetized beta begins.
- Credit refund/restoration on failed technical or quality jobs.
- Clear VOD duration/review-scope limits.
- Privacy rights available to all users.

Defer:

- Future AI Mastery.
- Full-game VOD pricing.
- Native/local capture packaging.
- Broad chat packaging.

Kill for now:

- “Unlimited VOD.”
- “Unlimited full reports” if it encourages report bloat.
- Any pricing ladder that sells access to generic stats rather than evidence depth and habit continuity.

---

## 4. Critique of Layer 2.5 and Layer 3 ordering

The current ordering is directionally right but product-risky.

Layer 2.5 exists to avoid rework around Free/Core depth, usage events, and upgrade surfaces. That is sensible architecturally. The risk is that visible entitlements and locked previews appear before the product has proven the emotional premium moment: “this coach actually saw my game.”

### What is right about Layer 2.5 before Layer 3

- Usage metering and report entitlement snapshots prevent later billing rewrites.
- Free vs Core depth needs to be reflected in report payloads early.
- Current Habit shell needs to exist before persistent habit attempts.
- Missing-evidence copy should be designed before VOD so timeline-only cards remain honest.

### What is weak

- Billing placeholder UI before VOD proof can make the product feel like a SaaS funnel instead of a coach.
- Locked previews before repeated value can make Free feel hollow.
- Upgrade CTAs tied to VOD can disappoint users if the render path is still unreliable.
- Layer 2.5 groups two different things: core habit UX and monetization scaffolding.

### Recommended reorder

Use this sequence instead:

```text
Layer 0: Foundation and evidence spine
Layer 1: Focused ranked ADC import
Layer 2: Timeline Coach Card + report-embedded habit + Current Habit shell
Layer 2.5a: Internal usage/entitlement scaffolding, no visible paywall emphasis
Layer 3: Narrow replay-rendered reviewed-moment VOD proof
Layer 3.5: Missing-evidence upgrade copy and locked previews now backed by real VOD states
Layer 4: Thin persistent habit attempts for first external beta
Layer 5: Monetized packaging and credits
```

The biggest change is that **Current Habit moves up** and **visible monetization moves down**.

Layer 3 should not wait for full entitlement polish. Conversely, public monetization should not launch until Layer 3 has enough reliability that “Review this moment with VOD” is a credible CTA.

---

## 5. Timeline Coach Card vs “this coach saw my game”

Layer 2 can be valuable before VOD, but only if the product is brutally honest about what it reviewed.

Timeline-only should not pretend to be VOD. It should feel like:

> “I reviewed the match timeline and found the highest-value timing mistake. I can tell you what happened around objectives, deaths, gold, items, and farm. I cannot see wave state, spacing, mechanics, or camera without video.”

### Timeline-only claims that are safe

Good timeline-supported Coach Card topics:

- Death within a defined window before dragon, baron, herald, or grubs.
- Large unspent gold before a key fight.
- Reset timing before objective spawn.
- CS drop after lane phase.
- Item completion after the fight where the spike mattered.
- Repeated death timing pattern.
- Objective participation timing.
- Positive discipline such as not dying before setup windows.

### Timeline-only claims that should be blocked or downgraded

Do not make these major claims without VOD:

- “You mispositioned.”
- “The wave was bad.”
- “You spaced too far forward.”
- “You should have targeted X.”
- “You missed an obvious cooldown window.”
- “You failed to look at minimap.”
- “Your support griefed.”
- “The jungler was pathing here.”
- “You mechanically misplayed.”

Those can appear only as missing-evidence notes or tentative questions.

### Product copy rule

The CTA should not be “unlock the real review.” That invalidates the timeline Coach Card.

Better CTA:

> “Visually confirm this moment with replay.”

Or:

> “This review can see the timing and outcome. Replay review can confirm the spacing and fight entry.”

That preserves the value of the free/timeline product while giving a natural reason to render VOD.

---

## 6. Minimal server-side replay render beta

The belief that server-side `.rofl` rendering is an early premium evidence path is correct. The weak version of that belief is assuming that “early” means “generalized production rendering infrastructure.” It should not.

The first render beta should prove only this:

> A user can upload a recent `.rofl`, the backend renders one selected window, the coach uses that clip to confirm or correct one finding, and failure states preserve trust.

### Minimal render beta scope

Start with:

- One selected review window per job.
- Current supported patch only, with explicit unsupported-patch fallback.
- A narrow maximum window length, such as 45–75 seconds.
- One render profile, such as 720p/30fps or another cost-controlled default.
- No audio by default.
- No full-game rendering.
- No multi-window bundles.
- No clip library.
- No user-facing promise of instant processing.
- No paid credit consumption until a usable review is produced.
- Manual operations allowed internally during private beta, as long as the user is not asked to convert, record, trim, or codec-manage anything.

### What counts as VOD-confirmed

A finding can be labeled “Seen in video” only when:

- The rendered clip covers the claimed moment.
- The relevant player/action is visible enough to support the claim.
- Game-time/video-time alignment is adequate for the claim.
- The model observation cites the clip window.
- The quality gate confirms the claim does not exceed the visible evidence.

If any of these fail, the finding should be timeline-supported, estimated, limited-data, or not published.

### Render failure trust contract

Every render failure should map to a trust-preserving product state:

| Failure | User-facing behavior |
|---|---|
| Unsupported patch | Explain patch-bound replay playback; keep timeline Coach Card; offer fallback video upload; no credit consumed |
| Render capacity unavailable | Queue/retry or allow cancel; no credit consumed |
| Replay API unavailable | Retry on healthy worker; do not fake analysis |
| Render failed | Preserve timeline review; offer retry/fallback; no credit consumed |
| Low alignment confidence | Publish only timeline/video-time-limited findings; no exact game-clock claims |
| Target not visible | Do not label positioning/mechanics as seen; request better source or mark limited |

The timeline Coach Card should be the safety net. VOD failure should feel like “visual confirmation was unavailable,” not “the product failed.”

---

## 7. Habit loop vs report bloat

The plan correctly says the product should feel like a coach’s notebook. The implementation needs a stricter first-screen contract.

### The 90-second tilted-user screen

A tilted ADC after a loss should see this order:

1. **Coach verdict** — one sentence.
2. **Next-three-games habit** — cue, action, success metric.
3. **Reviewed moment** — timestamp/window and one-sentence summary.
4. **Why it mattered** — one concrete consequence.
5. **Better play** — one or two steps.
6. **Positive behavior** — one repeatable strength.
7. **Evidence and limits** — compact badges plus drawer.

Everything else goes below the fold or into drawers.

Do not put these above the habit:

- CS charts.
- Build/rune sections.
- Matchup explanation.
- Timeline visualization.
- Category filters.
- Multiple findings.
- Upgrade prompts.

### Thin habit attempt model for beta

For first external beta, the habit attempt model can be simple:

```text
Current habit: Reset before objectives
Cue: If dragon/baron spawns within 60 seconds and I have 900+ gold, reset before contesting river.
Attempt 1: repeated / succeeded / not observed / unclear / needs VOD
Attempt 2: repeated / succeeded / not observed / unclear / needs VOD
Attempt 3: repeated / succeeded / not observed / unclear / needs VOD
```

This is enough to make the product feel like it remembers. Full pattern promotion can wait.

### Quality gate addition

Add this blocking check:

> A Coach Card fails if a user cannot identify the one next-game cue without opening any drawer, chart, or secondary section.

This should be treated like an evidence quality gate, not just a design preference.

---

## 8. Packaging critique

The tier ladder maps to the right jobs: proof, continuity, one-off VOD, recurring VOD. The main problem is language. Some current descriptions make Core sound like a fuller analytics report, which risks collapsing the product into a stat app.

### Recommended packaging frame

| Package | Primary user job | Product promise | What it should not become |
|---|---|---|---|
| Free Coach Memo | “Is this coach useful?” | One real reviewed moment, one positive, one habit, honest limits | Hollow teaser or broad free stats app |
| Core Habit Coach | “Help me improve across ranked sessions.” | Timeline-backed Coach Cards, Current Habit, next-three-games attempts, mistake continuity | Full dashboard subscription |
| VOD Review Pass | “Review this painful game/moment seriously.” | One replay-rendered or fallback VOD-backed moment with timestamped evidence | Subscription trap or nickel-and-dime clip upload |
| Pro Film Review Credits | “Make VOD review a recurring workflow.” | Monthly review credits, priority processing, timestamp-aware evidence/follow-up when available | Unlimited VOD promise |
| Future AI Mastery | “Turn reviewed history into a training program.” | Deferred until the core loop is excellent | Premature premium bloat |

### Free Coach Memo

Free should be useful but narrow.

Recommended free promise:

- One complete Coach Card after signup.
- Maybe one limited weekly Coach Card after that.
- One top finding.
- One positive behavior.
- One next-game habit.
- Plain source label and limitations.
- No broad report archive.
- No open chat.
- No VOD processing.
- No durable full mistake memory unless account ownership and retention posture are ready.

Do not give Free enough breadth to become a generic match review app. Give it enough specificity to prove the coaching voice.

### Core Habit Coach

Core should sell continuity, not “more report sections.”

Better Core promise:

> Keep one active ranked habit, update it from reviewed games, and see whether you repeated or improved it across your next games.

Core should include:

- More timeline Coach Cards.
- Current Habit persistence.
- Habit attempt tracking.
- Mistake memory after evidence thresholds.
- More archive/history.
- Limited scoped follow-up only after Layer 6.

Core should not center:

- Dense CS dashboards.
- Build/rune analysis as independent modules.
- Full report depth as the main value.
- Unlimited report generation if it encourages low-quality reviews.

### VOD Review Pass

This is the cleanest package for the user with one painful game.

It should include:

- One selected-moment or tightly scoped lane-phase review.
- Replay rendering where supported.
- Manual video fallback.
- Timestamped evidence.
- One revised Coach Card.
- One positive behavior.
- One habit.
- A small number of scoped follow-up questions only when controlled chat exists.
- Refund/restoration if rendering or quality gates fail.

The pass should not force a subscription. It is a proof product.

### Pro Review Credits

Pro should be for recurring film review, not “premium everything.”

Recommended shape:

- Core Habit Coach included or required.
- Monthly VOD credits.
- Credits consumed only after usable review.
- Clear selected-moment vs phase vs full-game costs once full-game exists.
- Priority queue if operationally supportable.
- Timestamp-aware follow-up only after controlled chat is stable.

Avoid “unlimited VOD” and avoid making users feel charged separately for every tiny step. One VOD Review Pass or one credit should cover the render + analysis + Coach Card for the scoped review.

### Two buying jobs should be obvious

User A: “I want one painful game reviewed.”

- Buy **VOD Review Pass**.
- No subscription required.
- One serious scoped review.

User B: “I want to improve over the next month.”

- Buy **Core Habit Coach**.
- Add **Pro Review Credits** if they want recurring visual confirmation.

If those two users cannot immediately tell what to buy, the packaging is too abstract.

---

## 9. Concrete edits to `PLAN.md`

Below are section-level replacement edits. They are intentionally product-facing rather than line-perfect because `PLAN.md` is long and sectioned.

### Edit 1 — Replace the opening of Section 16

```diff
--- a/PLAN.md
+++ b/PLAN.md
@@ Section 16. MVP Build Layers
-Layers 0 through 2 are buildable internal milestones, not the full product wedge. The first externally shippable product should include the reviewed-moment loop: focused Riot import, a timeline Coach Card, replay-rendered selected-window VOD confirmation from a downloaded `.rofl` where possible, manual clip/VOD fallback, and one active habit with attempt tracking.
+Layers 0 through 2 prove that the product can produce one honest, evidence-backed Coach Card. They are not the external beta by themselves.
+
+The first external beta is the Reviewed Moment + Habit Beta:
+
+> A Gold-to-Emerald ranked ADC imports one painful ranked game, receives one evidence-calibrated reviewed moment, uploads a `.rofl` replay for selected-window visual confirmation where supported, commits to one next-three-games habit, and later sees whether that habit repeated, improved, or could not be judged.
+
+The first external beta must feel like a coach assignment, not a dashboard, report library, VOD platform, chat app, or companion utility.
+
+First external beta includes:
+
+- Focused ranked ADC match import.
+- One selected review window.
+- One timeline-supported Coach Card.
+- Data receipt showing what was and was not reviewed.
+- One positive behavior.
+- One primary next-three-games habit.
+- Current Habit page with the committed cue.
+- Thin habit attempt tracking across later ranked games.
+- Server-side `.rofl` rendering for one selected window where supported.
+- Manual video fallback for render failures or unsupported patches.
+- Explicit limited-data and render-failure states.
+
+First external beta excludes:
+
+- Full dashboards.
+- Broad report libraries as a primary destination.
+- Full-game VOD review.
+- Multi-role expansion.
+- Standalone coach chat.
+- Native/local capture.
+- Rune import, scouting, overlays, or live advice.
+- Visible paid packaging unless the beta is explicitly monetized.
```

### Edit 2 — Add a first beta success subsection to Section 16

```diff
@@ Section 16. MVP Build Layers
+### First External Beta Success Criteria
+
+The beta is successful only if users carry the review into the next queue. Track:
+
+- Coach Card completion: eligible match import -> published Coach Card.
+- Habit activation: user accepts or can restate the next-game cue.
+- Replay proof: `.rofl` upload attempt rate and successful selected-window render rate.
+- Evidence trust: usefulness rating for timeline-only vs VOD-confirmed cards.
+- Second-session behavior: user imports at least one later ranked game after committing the habit.
+- Habit attempt classification: succeeded, repeated, not observed, unclear, or needs VOD.
+- Second-review demand: user requests another review or uploads another replay.
+- Quality: user feedback rates findings as useful, wrong, too generic, needs video, or not actionable.
+
+Do not treat report views, dashboard visits, or generic account signups as proof of the wedge.
```

### Edit 3 — Replace Layer 2 goal/deliverables emphasis

```diff
@@ Layer 2: Timeline Coach Card
-Goal:
-
-- Generate one evidence-backed Coach Card from Riot data that demonstrates coaching style without report bloat.
+Goal:
+
+- Generate one evidence-backed Coach Card from Riot data that gives the user one specific next-game cue without pretending to see video.
+
+Product rule:
+
+- The first screen must show coach verdict, next-three-games habit, reviewed moment, positive behavior, evidence label, and limitations before any chart, tab, locked section, or secondary finding.
+
+Timeline-only forbidden claims:
+
+- Do not make major claims about wave state, spacing, exact positioning, mechanics, camera/map awareness, target selection, player intent, teammate intent, enemy intent, or hidden jungle pathing unless later VOD/local evidence supports them.
```

### Edit 4 — Split Layer 2.5

```diff
@@ Layer 2.5: Entitlements And Free Coach Card
-Goal:
-
-- Define Free vs Core report depth, provisional review units, and upgrade placeholders early so UX and data schemas do not need to be reworked later.
-- Make first-run, locked previews, usage metering, and upgrade copy consistent with the evidence-depth ladder before paid features expand.
+Goal:
+
+- Add the Current Habit shell and internal usage/entitlement scaffolding without turning the first experience into a paywall or pricing funnel.
+
+Layer 2.5 should be split into two parts:
+
+Layer 2.5a, before replay rendering:
+
+- First-run onboarding.
+- Current Habit page shell.
+- Report entitlement snapshots.
+- Usage events.
+- Internal feature flags for Free/Core/VOD depth.
+- Missing-evidence copy primitives.
+
+Layer 2.5b, after replay rendering proof:
+
+- Locked-section previews.
+- Public upgrade prompts.
+- Billing placeholder UI.
+- Provisional review-unit messaging that maps to future VOD credits.
+
+Rule:
+
+- Visible upgrade prompts should not appear before the user has received a complete useful Coach Card and before the VOD path has real success/failure states.
```

### Edit 5 — Move habit commitment into Layer 2

```diff
@@ Layer 2: Timeline Coach Card
 Deliverables:
@@
 - One primary next-game habit stored in the report payload.
+- Habit commitment CTA that sends the user to Current Habit immediately after the Coach Card.
+- Current Habit shell may display the report-embedded habit before persistent habit attempts exist.
 - Coach Card page UI.
```

### Edit 6 — Replace Layer 3 with a narrower render beta

```diff
@@ Layer 3: Replay-Rendered Reviewed-Moment VOD
 Goal:
 
-- Let users provide a downloaded `.rofl` replay or fallback clip/VOD for one selected review window and receive timestamped coaching without manual conversion.
+- Prove that a user can upload a recent `.rofl`, the backend can render one selected review window, and the Coach Card can be visually confirmed or honestly left timeline-only without losing trust.
+
+Non-goals:
+
+- Full-game rendering.
+- Multiple rendered windows per review.
+- Role-phase VOD packages.
+- Clip library.
+- Sharing/export polish.
+- Audio processing.
+- Timestamp-aware chat.
+
+Render beta constraints:
+
+- Render one selected window only.
+- Support only explicitly compatible patches/client environments.
+- Use one cost-controlled render profile.
+- Do not promise instant processing.
+- Do not consume paid credits or provisional review units for technical failures.
+- Do not label a claim VOD-confirmed unless the clip visibly supports that claim and alignment confidence is sufficient.
```

### Edit 7 — Thin Layer 4 for first beta

```diff
@@ Layer 4: Mistake Memory And Habit Attempts
 Goal:
 
-- Make the product feel like a coach over repeated games by tracking one active habit.
+- Make the product feel like a coach over repeated games by tracking one active habit across the next three ranked games. Full pattern promotion can mature after the attempt loop works.
@@
 Deliverables:
 
 - Initial ranked ADC mistake categories.
-- Mistake pattern normalization.
-- Recurring mistake/strength tracking.
+- Thin habit assignment persistence.
+- Habit attempt status across the next three ranked games: not_observed, succeeded, repeated, unclear, needs_vod.
+- Basic finding feedback: useful, obvious, wrong, too_generic, needs_video, not_actionable.
+- Initial mistake pattern normalization for the five ADC beta patterns.
+- Pattern promotion only after evidence thresholds are met.
@@
-- Focused current-habit dashboard.
+- Current Habit page remains the primary post-review destination.
+- Broad progress dashboard, trend charts, drill plans, weekly notes, cross-role aggregation, and full strength-pattern promotion are deferred.
```

### Edit 8 — Packaging language in Section 5

```diff
@@ Section 5. Subscription Tiers And Credit Packaging
-The packaging should separate scalable timeline coaching from expensive VOD and chat usage.
+The packaging should separate habit continuity from expensive visual evidence. Paid tiers should sell better proof, precision, continuity, and follow-up, not generic report volume.
@@
-Packaging ladder:
+Packaging ladder:
@@
-| Core Coach | Fuller Riot match/timeline evidence across many games | Build a habit loop from repeated reviewed moments | Clip confirmation for claims stats cannot prove |
+| Core Habit Coach | Fuller Riot match/timeline evidence across many games | Keep one active habit, update it from reviewed moments, and track whether it improves | Clip confirmation for claims timeline data cannot prove |
@@
+Packaging rule:
+
+- Free proves the coaching style.
+- Core sells habit continuity.
+- VOD Review Pass sells one serious visual review.
+- Pro Review Credits sell recurring visual evidence.
+- No tier should make the product feel like a broad stats dashboard with more prose.
```

### Edit 9 — Add Coach Card first-screen rule to Section 12.4

```diff
@@ Section 12.4 Coach Card And Match Report Page
 UI rule:
@@
 - The next-game habit must be visible before optional details, charts, filters, or expanded evidence.
+- Above the fold, the page may show only: coach verdict, next-three-games habit, reviewed moment, why it mattered, better play, positive behavior, evidence label, and limitations. Charts, category tabs, build/rune shelves, matchup detail, upgrade prompts, and secondary findings must appear below this path.
+- A Coach Card fails UX quality if the user cannot identify the one next-game cue without opening any drawer or scanning any chart.
```

### Edit 10 — Add render trust contract to Section 10.3

```diff
@@ Section 10.3 Replay Capture Flow
 Failure handling must be explicit:
@@
 - `alignment_low`: publish only limited-data findings unless timestamps can be corrected.
+
+Render trust contract:
+
+- A failed render does not mean the review failed. The timeline Coach Card remains available if it passed quality gates.
+- Technical render failures do not consume credits or provisional review units.
+- Unsupported patches should be explained as patch-bound replay playback, not as user error.
+- Low alignment or poor visibility prevents VOD-confirmed labels.
+- Manual video upload is a fallback, not the normal workflow.
```

---

## 10. Questions you are not asking but should be

1. **What is the exact definition of a “usable review”?**  
   This needs to be operational for credit consumption, beta QA, refunds, and trust. A usable review should probably require one actionable habit, one evidence-backed finding, one positive or honest limited-data note, and no unsupported major claim.

2. **What is the target time-to-first-habit?**  
   Timeline Coach Card generation should produce a habit quickly enough that the user still remembers the game. VOD can be async, but the first habit should not wait for rendering.

3. **What percentage of timeline Coach Cards should request VOD confirmation?**  
   If every card asks for VOD, timeline feels weak. If no cards ask for VOD, the premium path is unclear. The product needs a deliberate evidence-gap threshold.

4. **What happens when the system cannot find a good reviewed moment?**  
   The plan has quality gates, but the UX needs an honest “no strong review found” or “limited-data habit check” state. Publishing weak coaching is worse than admitting uncertainty.

5. **What is the minimum render reliability before public VOD CTAs appear?**  
   The plan includes failure states, but product should define the threshold for showing “Review this moment with VOD” broadly.

6. **How will beta users be recruited so they do not evaluate the product as a stat tracker?**  
   Messaging and recruiting source matter. Users from coaching/VOD-review contexts will judge the wedge differently from users expecting OP.GG convenience.

7. **Which exact ADC champions are in the first quality bar?**  
   “ADC” is still broad. Jinx, Kai’Sa, Ezreal, Draven, Caitlyn, and utility marksmen create different review challenges. The first examples and quality gates should probably focus on a small champion subset.

8. **What is the first habit taxonomy that can actually be measured from timeline data?**  
   Some habits are coach-useful but not observable without VOD. The first habits should be chosen partly by measurability: reset before objective, avoid death before objective, farm retention, unspent gold before fight.

9. **What is the policy for disputed findings?**  
   If a user marks a finding wrong, does it stop memory promotion? Does it lower future confidence? Does it trigger review? This matters because one bad memory promotion can poison trust.

10. **What is the cost ceiling per rendered reviewed moment?**  
   Packaging depends on render cost, model cost, storage, retry rate, and support burden. The credit system cannot be credible without a target unit economy.

11. **How much of replay rendering can be operationally manual in private beta?**  
   Users should not do manual conversion, but the team can tolerate internal manual supervision early. This distinction can save weeks while still testing user value.

12. **What is the fallback when RSO is not ready but habit memory wants persistence?**  
   The plan correctly says production saved account features require verified ownership. The beta needs a clear stance on whether persistent memory is limited, manually verified, or run under a restricted preview model.

13. **What is the exact “no dashboard” enforcement mechanism?**  
   The plan says coach notebook, not dashboard. The build needs a UI acceptance test: no charts above the habit, no category tabs as primary navigation, no match list as home after first review.

14. **What are the user-visible consequences of low confidence?**  
   Does the app hide the finding, downgrade severity, ask for VOD, or publish limited-data? This should be deterministic, not left to prose generation.

15. **What is the first moment when a user should be asked to pay?**  
   If payment appears before the user has received a real habit, trust drops. If payment appears after a high-confidence evidence gap, conversion should be cleaner.

---

## Final recommendation

The plan should become less ambitious at the first surface and more disciplined at the loop boundary.

The winning first product is not:

```text
Import matches -> generate reports -> add VOD -> add memory -> add chat
```

It is:

```text
Find one moment -> explain it honestly -> show evidence -> give one cue -> watch the next three games
```

The evidence spine, replay renderer, entitlements, and memory model are all justified only insofar as they strengthen that loop.

The revised roadmap should therefore be:

1. **Internal prototype:** timeline Coach Card with evidence and one habit.
2. **Habit shell:** Current Habit immediately after first card.
3. **Narrow VOD proof:** one `.rofl` selected-window render with honest failures.
4. **First external beta:** thin next-three-games attempt tracking.
5. **Monetized beta:** Core for continuity, VOD Review Pass for one painful game, Pro credits for recurring film review.
6. **Only then:** controlled follow-up chat, role expansion, optional native capture, full VOD, and broader progress analytics.

The product should be judged by whether a user says:

> “I know exactly what I’m practicing next game, and the app remembered whether I did it.”

That is the wedge. Everything else is support.
