# Product Wedge and Roadmap Review

Source reviewed: `PLAN.md` only.

## 1. Executive verdict

`PLAN.md` has the right strategic center: **not more stats; a coach that reviewed your game**. The strongest parts of the plan are the post-game-only boundary, evidence labels, mistake memory, one-habit practice loops, VOD-confirmed coaching, and scoped reviewed-game chat. Those are the ingredients that can make the product feel like a serious coach instead of a League dashboard with an LLM bolted on.

The main problem is sequencing. The current MVP layers make the first shipped experience look too much like a stat/timeline report, while the emotional proof point, VOD review, arrives only at Layer 5 after Core Coach and desktop. That creates a positioning contradiction: the plan says VOD is the premium emotional core, but the roadmap asks users to believe the product is different before they see the thing that makes it different.

My recommendation is to replace the first shippable wedge with a narrower, sharper loop:

> **A web-first Reviewed Moment Coach for ranked ADC players: import one match, upload or identify one decisive moment, receive one timestamped coaching card, carry one habit into the next three games, and see whether that mistake repeats.**

This keeps the web-first belief intact and still defers desktop. It does **not** require full-game VOD review on day one. It brings forward a tiny VOD-backed proof point: one selected moment, one timestamp, one better play, one habit, one memory update. That is enough to prove whether users feel, “this coach actually reviewed my game.”

The revised order should be:

1. Riot import and evidence schema.
2. One role, one match, one coach card.
3. Manual selected-moment VOD upload before desktop.
4. Mistake memory and habit attempts immediately, not as a dashboard extra.
5. Subscription and VOD credit architecture before broad feature buildout.
6. Controlled reviewed-moment follow-up, not a generic chat page.
7. Desktop only after manual upload/capture friction is proven to block paid VOD demand.

The product should not launch as “AI match history.” It should launch as “the fastest way to get one serious review moment from your last ranked loss.”

## 2. What to preserve from the current plan

The plan should keep these principles almost unchanged:

| Product principle | Keep? | Why |
|---|---:|---|
| Web-first primary surface | Keep | Onboarding, reports, billing, uploads, chat, and habit memory belong on the web. Desktop is capture infrastructure, not the product. |
| Post-game-only coaching | Keep | This is a quality, positioning, and compliance advantage. Do not drift toward overlays or live tactical calls. |
| Evidence labels | Keep | “Confirmed from VOD,” “supported by timeline,” and “inferred from stats” are central to trust. |
| VOD as premium emotional core | Keep, but bring forward | VOD cannot sit behind four non-VOD layers if it is the emotional proof of differentiation. |
| Mistake memory | Keep and elevate | This is not a dashboard feature. It is the reason the app becomes a coach over repeated games. |
| One-habit practice loop | Keep and enforce harder | Every report should collapse into one next-game cue. The habit loop must outrank report completeness. |
| Reviewed-game chat only | Keep | Chat should be a follow-up layer over reviewed evidence, never a generic League Q&A bot. |
| Quality gates | Keep | Quality gates are essential if the product wants to avoid AI slop. Start small but strict. |

The plan’s product taste is strong. The issue is not that it lacks good ideas. The issue is that it keeps too many good ideas alive at once.

## 3. The first-user segment should be much narrower

### Recommended first segment

Optimize the first version for:

> **Gold to Emerald ranked solo queue ADC / bot carry players who play several ranked games per week, feel stuck, and are willing to upload a clip or VOD after a painful loss.**

This is narrower than “Silver to Diamond ranked players” and much safer than “all roles.”

### Why ADC / bot carry first

ADC is the best first wedge because the product can combine Riot timeline signals and VOD signals in a way users immediately understand.

The most common coaching moments are visible and emotionally legible:

- “You died before dragon.”
- “You were too far forward before your frontline engaged.”
- “You gave up mid-wave farm after lane phase.”
- “You fought before spending gold.”
- “You positioned inside threat range instead of waiting for cooldowns.”
- “You did one good thing: you waited out the engage before walking forward.”

These are easier to show in a short clip than broad jungle macro. Jungle is attractive because timeline/objective data is rich, but strong jungle coaching often requires reading lane states, camera context, pathing intent, and what was visible. That makes it a better second wedge once the evidence pipeline is stronger.

ADC also creates a useful emotional wedge: many ADC players feel games are chaotic, teammates are unreliable, and deaths are hard to evaluate. A coach that can say, “this specific death was not just team gap; here is your controllable decision,” can create a powerful conversion moment.

### Rank band

Gold to Emerald is the right first band.

- Below Gold, coaching often needs to be simpler and more fundamentals-heavy; users may get value, but the product can become generic quickly.
- Diamond and above will punish weak or overconfident analysis; they are useful expert testers, not the first paid wedge.
- Gold to Emerald players are good enough to understand concepts like reset timing, objective setup, threat range, wave crash, and teamfight role, but still have repeated, coachable mistakes.

### Explicitly exclude from MVP positioning

For the first wedge, do not optimize for:

- All roles.
- All ranks.
- ARAM, normals, flex queue, or Clash.
- Live overlay users.
- Players looking for rune imports or champion select scouting.
- Master+ players expecting human-coach-grade nuance.
- Beginners who need a League curriculum more than reviewed-game coaching.

The product can import any match technically, but the first marketing, heuristics, report UI, examples, and quality bar should be for ranked ADC review.

### First mistake taxonomy for the wedge

Start with a tiny set of recurring ADC patterns:

1. **Death before objective**  
   Died within a setup window before dragon, baron, grubs, herald, or final fight.

2. **Unsafe damage window / front-line positioning**  
   Walked forward before enemy engage, cooldowns, or flank threat were resolved.

3. **Farm drop after lane**  
   Strong or acceptable lane CS turns into mid-game ARAM/farm neglect.

4. **Bad reset or unspent gold before fight**  
   Stayed on map through a key fight despite a spendable item spike.

5. **Positive pattern: disciplined fight entry**  
   Waited for frontline/cooldowns and entered a fight at the correct time.

That is enough. Do not launch with a giant taxonomy that claims to understand every role and every macro situation.

## 4. The revised MVP wedge

### Current wedge risk

The current first build target is:

> “A web app that imports a Riot match by Riot ID and generates the first evidence-backed post-game coaching report from match detail and timeline data, including source labels, one positive observation, one major improvement, and one next-game habit.”

That is technically sensible, but strategically insufficient. A user can still experience it as:

> “Another match report with nicer wording.”

Evidence labels help, but source-labeled timeline inference is not the same emotional product as a coach reviewing gameplay. The first shipped version needs a small VOD proof point, not a full VOD system.

### New wedge: Reviewed Moment MVP

The MVP should be reframed as:

> **A Reviewed Moment Coach that finds one high-impact moment from your last ranked ADC game, explains it with evidence, and turns it into one habit for your next three games.**

The first product does not need to review a whole game. It needs to review one moment so convincingly that the user believes the system can become their coach.

### First user flow

1. User lands on a page framed around a pain: “Find the one mistake to fix from your last ranked loss.”
2. User enters Riot ID or connects account.
3. App imports recent ranked solo queue matches and identifies ADC games.
4. User selects one game, ideally a loss or close win.
5. App preselects likely review windows from timeline: deaths, objective setup, large gold swing, late-game teamfight.
6. User either:
   - uploads a full VOD and the app reviews only the selected window, or
   - uploads a clip for the selected window, or
   - proceeds with timeline-only analysis and sees a clear limitation label.
7. App generates one **Coach Card**:
   - coach verdict;
   - one reviewed moment;
   - what happened;
   - why it mattered;
   - better play;
   - one positive behavior;
   - one next-game habit;
   - evidence drawer;
   - confidence and source label.
8. App creates or updates a mistake-memory pattern.
9. User queues next game with one active habit.
10. After the next match import, app says whether the pattern repeated, improved, or needs more evidence.

This creates a habit loop from the first session. It also avoids pretending a stat report is equivalent to VOD review.

### What users see if they upload no VOD

The no-VOD path must still be useful, but it should not pretend to be the premium promise.

A timeline-only report should say something like:

> “I can prove you died 42 seconds before dragon and your team lost setup afterward. I cannot confirm wave state, spacing, or whether the fight was mechanically playable without video. Upload the clip around 12:10–12:55 and I’ll confirm the better play.”

That is still coach-like because it is honest. It also creates a natural upgrade prompt: the app is not asking the user to pay for more charts; it is asking for the missing evidence needed to confirm the coaching call.

### What must be true for the MVP to succeed

The first MVP succeeds only if users say one of these:

- “It found the exact moment that tilted the game.”
- “It showed me why that death mattered.”
- “It gave me one thing I can actually remember next game.”
- “It noticed this is becoming a pattern.”
- “I want it to review another moment.”

If users instead say, “cool report,” the wedge is not sharp enough.

## 5. Revised roadmap sequencing

The current eight layers are too linear and put VOD, chat, packaging, and desktop in the wrong relative order. The main change is to bring a narrow manual VOD proof forward and push desktop later.

### Recommended revised layers

| Revised layer | Name | Goal | Ship shape |
|---:|---|---|---|
| 0 | Foundation and evidence schema | Create the product skeleton around findings, evidence, habits, and review windows. | Web shell, API, DB, Riot client, report/finding/evidence schemas, quality gate skeleton. |
| 1 | Focused Riot import | Import ranked ADC matches and identify review windows. | Riot ID input, PUUID resolution, match/timeline import, ADC match selector, death/objective/fight windows. |
| 2 | Timeline Coach Card | Prove that one evidence-backed moment can become one habit. | One coach verdict, one major finding, one positive, one next-game habit, source labels. |
| 3 | Manual reviewed-moment VOD | Bring forward the premium proof without building full VOD or desktop. | Upload a clip or full VOD; process only selected window; timestamped finding; VOD-confirmed label. |
| 4 | Mistake memory and habit attempts | Make the app feel like a coach over multiple games. | Pattern occurrence, current habit, next-three-games loop, improvement/regression state. |
| 5 | Paid packaging and credits | Align value with cost before expensive features expand. | Free Coach Memo, Core Coach, one-off VOD Review Pass, Pro credit subscription. |
| 6 | Controlled follow-up | Let users ask about reviewed evidence without launching generic chat. | “Ask about this moment” and “Why was this the habit?” with citations and hard scope. |
| 7 | Role expansion | Add roles only when the reviewed-moment loop works for ADC. | Jungle next, then mid/support/top based on evidence quality and demand. |
| 8 | Desktop capture companion | Reduce capture/upload friction after VOD demand is proven. | Local capture, replay segmenting, upload queue; web remains report/chat/billing surface. |
| 9 | Full-game VOD and advanced chat | Expand depth after the economics and quality gates work. | Full-game review credits, cross-game chat, richer longitudinal memory. |

### Why this sequence is better

It directly tests the riskiest assumption: whether users emotionally value AI-reviewed gameplay. It also avoids the cost and complexity of desktop, full-game VOD, and broad role coverage until the product has evidence of demand.

The key roadmap correction is:

> **VOD upload should move before desktop. Full-game VOD can stay late. Manual selected-moment VOD must move early.**

## 6. Clear keep / kill / defer calls

### Keep now

| Surface | Call | MVP shape |
|---|---:|---|
| Web app | Keep | Main product surface for import, review, upload, habit, billing. |
| Riot match import | Keep | Required baseline and review-window selection. |
| Evidence labels | Keep | Required for every major claim. |
| Quality gates | Keep | Start with strict checks on one finding, not a complex scoring system. |
| Manual VOD upload | Keep now, narrowed | Selected-moment clip or full VOD processed as a selected window. |
| Mistake memory | Keep now, narrowed | Track 3–5 ADC patterns, not a huge taxonomy. |
| Practice habit | Keep now | One primary habit for next three games. |
| Positive feedback | Keep now | One positive behavior per review card. |
| Reviewed-game chat | Keep later, narrowed | Start as controlled follow-up on one reviewed moment. |
| Subscription design | Keep now | Design cost-aware credits before VOD usage expands. |

### Keep but narrow hard

| Surface | Current risk | Revised shape |
|---|---|---|
| Match history | Becomes generic dashboard | Use primarily to select the next game to review. |
| Reports | Can become 18-section bloat | Replace MVP report with one Coach Card plus expandable evidence. |
| Build/rune analysis | Competes with incumbents | Only mention when directly tied to the reviewed moment or habit. |
| Win condition read | Easy to overclaim | One short “your job this game” paragraph; label confidence. |
| Progress dashboard | Can become vanity analytics | Show current habit, pattern evidence, and last attempt only. |
| Matchup tips | Can become generic advice | Only include one matchup-specific better play when evidence supports it. |

### Defer

| Surface | Defer until | Reason |
|---|---|---|
| Desktop companion | Manual VOD/capture friction blocks paid demand | Desktop is expensive and should solve a proven capture problem. |
| Live Client Data logging | Advanced paid users need better timing | Not required for first “coach reviewed my game” moment. |
| Replay API capture | Desktop exists and users demand lower-friction VOD | Exploration risk is too high for the wedge. |
| Full-game VOD review | Selected-moment VOD quality and economics work | Full-game review is costlier and harder to make consistently good. |
| All-role support | ADC loop proves retention/conversion | Broad coverage will dilute coaching quality. |
| Deep jungle pathing | Jungle becomes second wedge | Requires stronger evidence and role-specific quality gates. |
| Full chat page | Reviewed-moment follow-up works | A standalone chat page invites generic Q&A behavior. |
| Exportable reports | Users ask to share/save reviews | Not required for first paid conversion. |
| Future AI Mastery tier | Pro VOD and habit memory are working | It adds roadmap noise now. |

### Kill from the MVP

| Surface / idea | Kill call | Replacement |
|---|---:|---|
| “Top 3 things to improve” as a default | Kill | One primary habit, one optional secondary only in paid/deep reviews. |
| 18-section report layout | Kill | Coach Card first; details in drawers. |
| Build/rune optimization as a named MVP surface | Kill | “Only when it changed the reviewed moment.” |
| Dashboard as first emotional product surface | Kill | First emotional surface is the reviewed moment. |
| Desktop Companion nav in MVP | Kill | Do not show unavailable future capability in primary nav. |
| Generic Coach Chat page | Kill | Use scoped “Ask about this reviewed moment.” |
| Unlimited VOD or unlimited chat packaging | Kill | Use credits and scoped follow-up to control cost. |
| Future AI Mastery tier in near-term plan | Kill | Move to parking lot. It distracts from the wedge. |

## 7. Product architecture changes

The plan’s architecture is broadly reasonable, but the core product object should not be “report.” A report is a container. The user’s emotional experience is a reviewed moment that becomes a habit.

### Add a core primitive: `reviewed_moments`

A `reviewed_moment` is the product’s atomic coaching unit.

```text
reviewed_moments
  id
  user_id
  match_id
  role
  champion_id
  review_window_start
  review_window_end
  source_mode            # timeline_only | clip_uploaded | vod_window | desktop_capture
  title
  coach_verdict
  primary_finding_id
  positive_finding_id nullable
  primary_habit_id
  quality_status
  created_at
```

This lets the app ship the coach promise without needing a full report or full VOD.

### Add `review_windows`

Review windows are candidate moments selected before analysis.

```text
review_windows
  id
  match_id
  user_id
  window_type            # death | objective_setup | teamfight | lane_phase | reset | gold_swing
  timestamp_start
  timestamp_end
  selection_reason
  priority_score
  selected_by            # system | user
  vod_required_for_confidence boolean
```

The user should feel like the system is finding reviewable moments, not asking them to upload a random file into a black box.

### Add `habit_attempts`

Mistake memory should not only store patterns. It should track attempts against a current habit.

```text
habit_attempts
  id
  practice_habit_id
  match_id
  status                 # not_observed | succeeded | repeated | unclear | needs_vod
  evidence_json
  created_at
```

This is how the product becomes a coach between games.

### Add `user_feedback_on_findings`

The user must be able to rate whether a finding felt accurate or useful.

```text
user_feedback_on_findings
  id
  user_id
  finding_id
  rating                 # useful | obvious | wrong | too_generic | needs_video | not_actionable
  note nullable
  created_at
```

Without feedback, the system will not know whether its coaching feels true.

### Add `review_credits`

VOD economics need a first-class usage object.

```text
review_credits
  id
  user_id
  credit_type            # selected_moment | lane_phase | full_game | follow_up_pack
  source                 # subscription | one_off_purchase | promo | refund
  status                 # available | consumed | refunded | expired
  consumed_by_job_id nullable
  expires_at nullable
  created_at
```

This avoids vague tier promises like “Pro includes VOD review” without controlling processing cost.

## 8. Report UX: actionability must dominate completeness

The plan says reports should be readable and habit-driven, but the proposed report sections are too broad for an MVP. A report with win condition, team composition, matchup, CS, build, runes, pathing, mistakes, positives, timeline, categories, and practice plan will bury the core promise.

### MVP report structure

Use this structure instead:

1. **Coach verdict**  
   One sentence: “This game mostly swung on your 12:42 death before third dragon, not your lane phase.”

2. **The reviewed moment**  
   Timestamp, clip if available, source label, confidence.

3. **Why it mattered**  
   One paragraph tied to objective, gold, tempo, or fight outcome.

4. **Better play**  
   One concrete alternative: “Reset on 1,250 gold when dragon was 58 seconds out; arrive with Noonquiver instead of contesting river late.”

5. **Positive behavior to repeat**  
   One positive note from the same game.

6. **Next-three-games habit**  
   Cue, duration, success metric.

7. **Evidence drawer**  
   Timeline event, VOD timestamp, relevant stats, known vs inferred limits.

Everything else should be expandable, paid, or deferred.

### The UI hierarchy should be ruthless

The user should be able to answer three questions within 20 seconds:

- What was the main coach verdict?
- What should I do differently next game?
- What evidence supports this?

If they have to scan charts to find the answer, the product has become a dashboard.

## 9. Habit loop design

Mistake memory and one-habit loops are core, but the plan needs a stronger product ritual around them.

### The habit should be an active quest, not a report footer

Every serious review should create a habit with:

- one cue;
- one trigger window;
- one success metric;
- a next-three-games duration;
- a visible status after each imported match.

Example:

```text
Focus habit: Reset before dragon setup.
Cue: If dragon is under 75 seconds away and you have 900+ gold, spend before contesting river.
Duration: Next 3 ranked ADC games.
Success metric: No death within 60 seconds before dragon or baron while holding 900+ gold.
```

The product should then update the habit after the next match:

```text
Attempt 1: Improved.
You had 1,150 gold before second dragon and recalled 51 seconds before spawn. You arrived on time and did not die during setup.
```

That is the “coach memory” feeling. A trend chart is secondary.

### Habit states

Use clear states:

- `active`: current focus.
- `succeeded`: habit cue occurred and user handled it correctly.
- `repeated`: same mistake happened again.
- `unclear`: timeline cannot prove enough.
- `needs_vod`: app needs video to judge execution.
- `graduated`: habit improved across the intended window.
- `regressed`: habit returned after graduation.

This will make mistake memory more concrete than generic progress tracking.

## 10. Subscription packaging critique

The current tier model has too many layers and does not yet align cleanly with user value or processing cost.

The biggest issues:

1. **Free, Core, Advanced, Pro, and Future AI Mastery create too much cognitive load.** Users will not know whether they are buying reports, chat, VOD, local logging, or a training plan.
2. **VOD and chat costs are under-specified.** Any tier that implies unlimited VOD or broad chat risks bad unit economics.
3. **The user may want one great review, not a monthly app.** The packaging should support one-off VOD review without forcing subscription commitment.
4. **Advanced Coach is awkward before desktop.** If desktop is deferred, an Advanced tier built around local logs should not sit in the main packaging story yet.
5. **Core Coach must convert on memory and habits, not “more report sections.”** Paid conversion should be based on specificity and continuity, not charts.

### Recommended packaging architecture

Use fewer packages with clearer jobs.

| Package | Job | Included value | Cost control |
|---|---|---|---|
| Free Coach Memo | Let users feel the coaching style and comply with free-tier requirement. | Limited timeline Coach Cards, one active habit, limited match history, source labels, VOD CTA. | No expensive VOD by default; strict monthly report cap. |
| Core Coach | Daily scalable coaching from Riot data. | More timeline Coach Cards, mistake memory, habit attempts, focused progress, limited scoped follow-up. | Cap report generation and chat; no unlimited VOD. |
| VOD Review Pass | Serve the user who wants one great review. | One selected-moment or lane-phase VOD review, timestamped findings, included follow-up questions. | One credit consumed per review type; defined segment duration. |
| Pro Review Credits | Serve serious recurring users. | Monthly VOD credits, reviewed-game chat, clip library, deeper memory, future desktop capture. | Credit-based VOD, follow-up limits, retention limits. |
| Desktop Capture Add-on / Pro capability | Reduce upload friction once demand is proven. | Local capture, replay segment capture, upload queue. | Only offered when capture saves enough support/cost friction. |

### What happens to Advanced Coach

I would remove `Advanced Coach` as a named public tier for now.

Its features split naturally:

- Local logging and desktop capture belong to Pro once desktop exists.
- Reviewed-game chat belongs either to Core in limited form or to VOD reviews as included follow-up.
- Better timestamp accuracy is a capability, not a tier users understand.

A user does not wake up wanting “Advanced Coach.” They want either:

- continuous improvement after every ranked game, or
- a serious review of one painful game.

Package around those jobs.

### VOD credits should feel generous, not nickel-and-dimed

Do not charge per tiny interaction. Charge per completed review unit.

A selected-moment VOD review should include:

- the reviewed clip/window;
- 1–3 major findings;
- one positive;
- one habit;
- a small number of follow-up questions about that review.

A full-game VOD review should consume more credits or be a higher-priced review type, but it should still feel like a complete coaching artifact. The user should not feel punished for asking, “Wait, why was that death bad?” after paying for review.

### Upgrade prompts should be evidence-based

Avoid generic prompts like “Upgrade for deeper insights.” Use prompts that match the product thesis:

```text
I can prove the death timing from the Riot timeline, but I need video to judge wave state and positioning. Upload the 11:50–12:50 clip to confirm the better play.
```

That is a much stronger conversion prompt than paywalling more charts.

### Cost controls to build into the product spec

- Segment VOD by selected windows before full-game analysis.
- Put hard duration caps on selected-moment and lane-phase reviews.
- Include a failed-review refund path that restores credits when quality gates fail.
- Scope chat to reviewed evidence and include limited follow-up turns per VOD review.
- Delete or archive raw VODs by default after a clear retention period unless the user saves clips.
- Use “limited data” outputs rather than spending more model budget trying to make weak evidence sound confident.

## 11. Desktop entry criteria

The belief “web-first, desktop deferred” is correct. The missing piece is a stricter desktop gate.

Do not build desktop until the web MVP proves at least these conditions directionally:

- Users understand and value Coach Cards without needing desktop.
- A meaningful share of activated users attempt manual VOD/clip upload.
- The biggest VOD funnel loss is capture/upload friction, not lack of interest in coaching.
- A meaningful share of VOD users want a second review.
- Users explicitly ask for automatic capture, replay linking, or upload queues.
- The support burden around video files is high enough that desktop can reduce it.
- Local logs would materially increase confidence on the highest-value findings.

Suggested decision thresholds for a private beta or early public alpha:

- 30%+ of activated ranked ADC users upload or attempt to upload a clip when prompted by a timeline finding.
- 20%+ of users who receive one VOD-backed review request or buy another review.
- 40%+ of failed VOD attempts are due to capture, file, upload, or timestamp friction.
- 50%+ of paying VOD users say auto-capture would make them review more games.

These numbers are not sacred, but the principle is: desktop should be pulled by proven VOD demand, not pushed by architecture enthusiasm.

## 12. Answering the five roadmap tensions

### 12.1 VOD is differentiator, but late roadmap delays it

The current sequencing delays differentiation. Fix it by moving **manual selected-moment VOD** into the first shippable wedge. Keep full-game VOD late. Keep desktop late. Do not keep all VOD late.

A user should see either:

- a VOD-confirmed reviewed moment, or
- a timeline-supported moment with an explicit CTA to upload the missing clip.

That is how the first shipped product avoids feeling like another stat tracker.

### 12.2 Web-first low friction vs desktop-captured proof

Web-first is still right, but web MVP must include a proof path for video. Manual upload is enough. Browser upload plus Riot timeline is the right bridge.

The web MVP must prove:

- users will connect Riot;
- users will select a match;
- users will accept a one-habit review;
- users will upload or want to upload a clip;
- users will return after the next game to check habit progress.

Desktop becomes valuable only after these behaviors exist.

### 12.3 Broad role coverage vs sharp first segment

Broad role coverage is the most dangerous scope risk. Start with ADC. Then add jungle as the second role only after the ADC Coach Card quality bar is high.

Do not build universal role support through generic modules. Build one role to the point where users say, “this is how ADC games actually feel.” Then generalize the framework.

### 12.4 Habit formation vs report bloat

The plan says one primary habit, but the report sections fight that principle. The MVP should not include 18 visible sections. It should include one Coach Card and an evidence drawer.

Completeness is not the product value. Behavior change is the value.

### 12.5 Subscription packaging vs usage cost

Packaging should separate scalable timeline coaching from expensive VOD review. Core can be a subscription. VOD should be credit-based and optionally one-off. Chat should be scoped and included as follow-up, not unlimited.

The user who wants one great review should be able to buy one great review. That one-off purchase can become the bridge into Pro credits if the experience is excellent.

## 13. Risk register

| Risk | Why it matters | Mitigation |
|---|---|---|
| Users do not upload VOD | Premium promise depends on visual evidence. | Prompt around specific timeline windows; allow clip upload; teach capture setup; test one-off review demand. |
| Timeline reports feel generic | Incumbents already own stats. | Replace broad reports with Coach Cards and strict source labels. |
| AI overclaims without video | Trust dies quickly. | Require source labels, confidence, and “known vs inferred” limits. |
| Broad role support causes shallow coaching | Users notice generic advice. | Launch ADC only; expand role-by-role. |
| VOD costs exceed revenue | Video and chat can become expensive. | Segment windows, credits, duration caps, quality-fail refunds. |
| The product becomes punitive | Coaching that only criticizes feels bad. | Require one positive behavior per review. |
| Habit loop becomes fake | Users will distrust improvement claims if evidence is weak. | Use `unclear` and `needs_vod` states; avoid causal overclaiming. |
| Desktop distracts from wedge | Local capture can consume months before demand is proven. | Gate desktop on upload friction and repeat VOD demand. |
| Chat becomes generic League advice | It dilutes differentiation and increases cost. | Start with controlled follow-up on reviewed moments only. |
| Build/rune modules pull product toward incumbents | Users compare against mature tools. | Only surface build/rune when it materially affected the reviewed moment. |

## 14. Concrete edits to `PLAN.md` in git-diff style

Below are the edits I would make directly to the plan. They are intentionally product-level diffs, not implementation patches.

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@
-# AI League of Legends Coach - Initial Plan
+# AI League of Legends Coach - Product Plan
@@
-## 1. Product North Star
+## 1. Product North Star
@@
-Build a web-first AI League of Legends coaching product with an optional desktop companion for advanced local logging, replay capture, and auto-recording.
+Build a web-first AI League of Legends coaching product whose first shippable loop is a reviewed-game coaching moment, not a generic stats dashboard. The product should help a player import one ranked game, review one high-impact moment with evidence, turn that moment into one next-game habit, and remember whether the habit improves across later matches.
+
+Initial wedge:
+
+> A web-first Reviewed Moment Coach for ranked ADC players: import one match, upload or identify one decisive moment, receive one timestamped coaching card, carry one habit into the next three games, and see whether that mistake repeats.
@@
-The web app is the primary product surface. It should handle onboarding, Riot account connection, match import, reports, mistake memory, VOD upload/review, coach chat, progress tracking, subscriptions, and exports.
+The web app is the primary product surface. In the MVP, it should handle onboarding, Riot account connection, match import, selected review-window detection, a focused coaching card, manual clip/VOD upload for one reviewed moment, mistake memory, habit attempts, and subscriptions/credits. Broader dashboards, exports, full-game VOD, and desktop capture are later expansions.
@@
-The desktop app is not the initial product. It is a power-user companion that should be introduced only when local machine access creates clear value for Advanced and Pro workflows.
+The desktop app is not the initial product. It is a capture/logging companion that should be introduced only after the web product proves users want repeated VOD-backed reviews and manual capture/upload friction is blocking paid usage.
@@
-The most important product principle is:
+The most important product principles are:
 
 > The app coaches after the game. It does not dictate live decisions during the game.
+
+> The first user experience must show one reviewed moment and one next-game habit before it shows a broad analytics dashboard.
```

```diff
@@
 ### 1.1 Competitive Positioning
@@
-Short positioning:
+Short positioning:
 
 > Not more stats. A coach that reviewed your game.
+
+MVP positioning:
+
+> Find the one moment from your last ranked game that is worth fixing next.
+
+The first wedge is not a full companion app, a generic match history, or a build/rune optimizer. It is a post-game review ritual: reviewed moment -> better play -> one habit -> next-game attempt -> memory update.
```

```diff
@@
-### 1.2 Strategic Differentiators
+### 1.2 Strategic Differentiators
@@
-The product must be meaningfully better than the current marketplace in seven ways:
+The product must be meaningfully better than the current marketplace in these ways, in this order:
+
+0. Reviewed moment first.
+   - The first shippable product should produce one specific coaching moment, not a broad report.
+   - A meaningful coaching moment includes evidence, why it mattered, a better play, one positive behavior, and one next-game habit.
+   - If video is missing, the product should say exactly what it can and cannot know.
 
 1. Evidence-grounded feedback.
@@
 3. VOD-first premium value.
    - Stat analysis is the baseline. VOD review is the emotional core and premium differentiator.
    - The highest-value user moment should be: "This coach actually saw my game."
+   - The MVP should support manual selected-moment VOD review before desktop and before full-game VOD.
```

```diff
@@
-## 2. Core Product Sections
+## 2. Core Product Sections
+
+### 2.0 Core Coaching Primitive: Reviewed Moment / Coach Card
+
+The atomic product unit is a reviewed moment, not a report.
+
+A reviewed moment is a selected window from a match that produces a Coach Card with:
+
+- Coach verdict.
+- Timestamp or review window.
+- What happened.
+- Why it mattered.
+- Better play.
+- One positive behavior to repeat.
+- One next-game habit.
+- Evidence references.
+- Source label and confidence.
+- Known-vs-inferred limits.
+
+Full reports, VOD reviews, progress pages, and chat threads should all compose around reviewed moments and coaching findings.
```

```diff
@@
 ### 2.1 VOD Review System
@@
-This is the premium, high-fidelity coaching product.
+This is the premium, high-fidelity coaching product. The MVP version should be selected-moment VOD review, not full-game VOD.
@@
-The VOD review system should be built to support two modes:
+The VOD review system should be built to support three modes:
 
+- Reviewed-moment review: one user-selected or system-selected clip/window tied to a specific Coach Card.
 - Selected-moment review: deaths, objective fights, lane phase windows, major throws.
 - Full-game review: a complete timeline of the match with categorized coaching notes.
+
+Ship reviewed-moment review first. Ship full-game review only after the selected-moment pipeline is trusted and cost-controlled.
```

```diff
@@
 ### 2.2 Match History and Stat Analysis System
@@
-This is the scalable daily-use product.
+This is the scalable daily-use product, but it should not be the emotional wedge. In the MVP, match history exists mainly to select review windows, support evidence, and update habits.
@@
-It should analyze:
+For the first wedge, focus on ranked ADC games and only analyze the small set of signals required for high-confidence Coach Cards:
+
+- Deaths before objective setup.
+- Unspent gold before key fights.
+- CS/min and farm retention by phase.
+- Fight/death timing around major swings.
+- Basic role/champion context.
+- Positive repeatable behaviors.
+
+Later, expand into:
```

```diff
@@
 ### 2.3 Mistake Memory and Practice System
@@
-This is the product's long-term improvement layer.
+This is the product's coaching loop, not a dashboard add-on. It should ship with the first reviewed-moment MVP in narrow form.
@@
 Track recurring patterns such as:
+
+Initial ADC MVP patterns:
+
+- Death before objective.
+- Unsafe teamfight entry or front-line positioning.
+- Farm drop after lane phase.
+- Bad reset or unspent gold before fight.
+- Positive disciplined fight entry.
+
+Future patterns:
```

```diff
@@
-## 5. Subscription Tiers
+## 5. Subscription and Credit Packaging
@@
-### 5.1 Free / Starter
+### 5.1 Free Coach Memo
@@
-Purpose:
-
-- Let players connect, see value, and understand the coaching style.
+Purpose:
+
+- Satisfy the free-tier requirement.
+- Let players feel the coaching style.
+- Show the difference between timeline-supported and VOD-confirmed coaching.
@@
-Features:
+Features:
 
 - Connect Riot account or manually add Riot ID during prototype.
 - Automatic match import.
-- Basic post-game report.
-- CS/min, gold, vision, deaths, objectives.
-- Basic build path summary.
-- Basic rune summary.
-- Simple matchup context where available.
-- Simple "top 3 things to improve".
-- One simple next-game habit.
+- Limited timeline Coach Cards.
+- One active practice habit.
+- Limited match history.
+- One positive behavior per review.
+- Clear labels when advice is timeline-supported or stat-inferred rather than VOD-confirmed.
+- Upgrade CTA tied to missing evidence: upload the clip to confirm wave state, spacing, or positioning.
 - Clear label when advice is stat-inferred rather than VOD-confirmed.
 - Limited match history.
 - Limited number of reports per week/month.
@@
-### 5.2 Core Coach
+### 5.2 Core Coach
@@
-Purpose:
-
-- The main paid stat/timeline coaching product.
+Purpose:
+
+- The main paid scalable coaching subscription for players who want a habit loop after many ranked games.
@@
-Features:
+Features:
 
 - Full post-game analysis from Riot match and timeline data.
 - Role-specific feedback.
@@
-- Each report should produce 1 to 3 focus habits.
+- Each report should produce one primary habit by default. A secondary habit is optional and should not compete visually with the primary habit.
@@
-### 5.3 Advanced Coach
+### 5.3 VOD Review Pass
+
+Purpose:
+
+- Serve the user who wants one great review without forcing a subscription.
+
+Features:
+
+- One selected-moment or lane-phase VOD review credit.
+- Timestamped findings.
+- Better-play alternatives.
+- One positive behavior.
+- One next-three-games habit.
+- A limited number of follow-up questions about that reviewed moment.
+- Credit refund or restoration if quality gates fail.
+
+Cost controls:
+
+- Hard duration cap by review type.
+- Segment before analysis.
+- Follow-up chat scoped to reviewed evidence.
+- Raw VOD retention policy.
+
+### 5.4 Pro Review Credits
+
+Purpose:
+
+- Serve serious recurring users who want repeated VOD-backed review.
+
+Features:
+
+- Monthly VOD review credits.
+- Selected-moment, lane-phase, and later full-game review types.
+- Reviewed-game chat over VOD findings.
+- Mistake memory across VOD-confirmed patterns.
+- Clip library for repeated mistakes.
+- Desktop capture once desktop entry criteria are met.
+
+### 5.5 Deferred Desktop / Advanced Capabilities
+
+Advanced Coach should not be a public tier until desktop exists. Local logging, replay capture, and auto-recording should become Pro capabilities after web VOD demand is proven.
+
+### 5.6 Future AI Mastery Tier
```

```diff
@@
 ## 8. Data Model Draft
@@
 ### 8.1 Core Entities
@@
 player_match_reports
@@
   generated_at
+
+review_windows
+  id
+  user_id
+  match_id
+  window_type
+  timestamp_start
+  timestamp_end
+  selection_reason
+  priority_score
+  selected_by
+  vod_required_for_confidence
+
+reviewed_moments
+  id
+  user_id
+  match_id
+  role
+  champion_id
+  review_window_start
+  review_window_end
+  source_mode
+  title
+  coach_verdict
+  primary_finding_id
+  positive_finding_id nullable
+  primary_habit_id
+  quality_status
+  created_at
@@
 practice_habits
@@
   completed_at nullable
+
+habit_attempts
+  id
+  practice_habit_id
+  match_id
+  status
+  evidence_json
+  created_at
+
+review_credits
+  id
+  user_id
+  credit_type
+  source
+  status
+  consumed_by_job_id nullable
+  expires_at nullable
+  created_at
+
+user_feedback_on_findings
+  id
+  user_id
+  finding_id
+  rating
+  note nullable
+  created_at
```

```diff
@@
-### 8.3 Report Sections
+### 8.3 MVP Coach Card Sections
 
-Each report should include:
+Each MVP Coach Card should include:
 
-- Match summary.
-- Win condition read.
-- Team composition identity and how the player's champion fits it.
-- Matchup overview.
-- CS/min tracker by phase and compared against player history.
-- Build path review.
-- Rune setup review.
-- Lane/jungle pathing review where applicable.
-- Three biggest mistakes.
-- Positive plays.
-- Timeline of major turning points.
-- Category breakdown.
-- Role/champion-specific advice.
-- Practice plan for next games.
-- Optional VOD clips/evidence.
+- Coach verdict.
+- Reviewed moment timestamp/window.
+- What happened.
+- Why it mattered.
+- Better play.
+- One positive behavior.
+- One primary next-game habit.
+- Evidence drawer.
+- Source label, confidence, and known-vs-inferred limits.
+
+Full match reports may include broader sections later, but the MVP should not expose a dashboard-like report before the Coach Card is understood.
```

```diff
@@
 ## 12. Web App UX Plan
@@
-### 12.1 Primary Navigation
+### 12.1 Primary Navigation
@@
-Main sections:
+MVP sections:
 
-- Dashboard.
-- Matches.
-- Reports.
-- VOD Review.
-- Coach Chat.
-- Progress.
-- Desktop Companion.
-- Settings/Billing.
+- Review a Game.
+- Current Habit.
+- Reviewed Games.
+- Billing / Credits.
+- Settings.
+
+Deferred sections:
+
+- Full Dashboard.
+- Full VOD Review library.
+- Standalone Coach Chat.
+- Progress analytics.
+- Desktop Companion.
```

```diff
@@
-### 12.3 Match Report Page
+### 12.3 Coach Card Page
@@
-Sections:
+MVP sections:
 
-- Hero summary with match result, champion, role, scoreline.
-- Coach verdict.
-- Win condition and team composition read.
-- CS/min tracker with phase breakdown.
-- Build path optimization.
-- Rune optimization.
-- Matchup tips.
-- Lane/jungle pathing review where applicable.
-- Top mistakes.
-- Positive plays.
-- Timeline.
-- Category tabs.
-- Practice plan.
+- Coach verdict.
+- Reviewed moment.
+- Evidence label and confidence.
+- What happened.
+- Why it mattered.
+- Better play.
+- Positive behavior to repeat.
+- Next-three-games habit.
+- Evidence drawer.
+- Optional detail drawers for CS, build, runes, matchup, and timeline.
@@
-UI rule:
+UI rule:
@@
-- Reports must be readable, not noisy dashboards full of disconnected charts.
+- The Coach Card must be readable in under one minute.
+- The user should remember one action before queueing the next game.
```

```diff
@@
-## 16. MVP Build Layers
+## 16. MVP Build Layers
@@
-### Layer 0: Foundation
+### Layer 0: Foundation and Evidence Schema
@@
 Deliverables:
 
 - Monorepo scaffold.
 - Primary web app shell.
 - API service shell.
 - Database schema/migrations.
 - Local Docker Compose for Postgres and Redis.
 - Basic auth placeholder.
 - Initial design system.
+- Finding, evidence, review window, reviewed moment, habit, and credit schemas.
+- First report quality gate skeleton.
@@
-### Layer 1: Riot Match Import MVP
+### Layer 1: Focused Riot Match Import MVP
@@
-Goal:
-
-- Import and display real match history.
+Goal:
+
+- Import ranked matches and identify ADC review windows.
@@
 Deliverables:
@@
 - Match list UI.
 - Basic match detail page.
+- Ranked ADC match filter.
+- Candidate review-window selector for deaths, objective setup, and major swings.
@@
-### Layer 2: Starter Report
+### Layer 2: Timeline Coach Card
@@
-Goal:
-
-- Generate useful baseline post-game reports from Riot data that already demonstrate the evidence-first coaching style.
+Goal:
+
+- Generate one evidence-backed Coach Card from Riot data that demonstrates coaching style without report bloat.
@@
 Deliverables:
@@
-- Top 3 improvement items.
+- One major improvement.
 - Positive feedback section.
 - Source/confidence labels on findings.
 - One primary next-game habit.
-- Report page UI.
+- Coach Card page UI.
@@
-### Layer 3: Core Coach
+### Layer 3: Manual Reviewed-Moment VOD
+
+Goal:
+
+- Let users upload a clip or VOD for one selected review window and receive timestamped coaching.
+
+Deliverables:
+
+- Clip/full-VOD upload UI.
+- Signed upload flow.
+- Review-window selection.
+- Video metadata worker.
+- Segment extraction for selected window only.
+- VOD-confirmed finding.
+- Evidence drawer with clip timestamp.
+- VOD finding writes into mistake memory.
+
+### Layer 4: Mistake Memory and Habit Attempts
@@
-Goal:
-
-- Make the automated reports genuinely coach-like and start building player-specific mistake memory.
+Goal:
+
+- Make the product feel like a coach over repeated games by tracking one active habit.
@@
 Deliverables:
-
-- Role/champion-specific analysis.
-- Matchup tips.
-- Build path optimization.
-- Rune optimization.
-- Win condition and lane/side-to-play-toward analysis.
-- Mistake categories.
+
+- Initial ADC mistake categories.
 - Mistake pattern normalization.
 - Recurring mistake/strength tracking.
 - Current focus habit.
+- Habit attempts across next three ranked games.
 - Report quality gates.
-- Trend tracking.
-- Personalized practice goals.
 - Dashboard.
@@
-### Layer 4: Desktop Companion
+### Layer 5: Subscription Packaging and Credits
+
+Goal:
+
+- Gate value and processing cost cleanly before expensive VOD and chat usage expands.
+
+Deliverables:
+
+- Free Coach Memo limits.
+- Core Coach limits.
+- VOD Review Pass credit.
+- Pro Review Credits plan.
+- Usage metering.
+- Upgrade prompts tied to missing evidence.
+- Credit refund path for failed quality gates.
+
+### Layer 6: Controlled Reviewed-Moment Follow-Up
+
+Goal:
+
+- Let users ask a small number of grounded follow-up questions about reviewed moments.
+
+Deliverables:
+
+- "Ask about this moment" action.
+- Evidence-scoped retrieval.
+- Cited answer schema.
+- Known-vs-inferred limits.
+- Follow-up usage caps.
+
+### Layer 7: Role Expansion
+
+Goal:
+
+- Expand from ADC to the next role only after the ADC loop proves quality, retention, and willingness to pay.
+
+Deliverables:
+
+- Jungle reviewed-moment taxonomy.
+- Role-specific quality gates.
+- Role-specific habit patterns.
+
+### Layer 8: Desktop Companion
@@
 Entry criteria:
 
 - Web app can import matches.
-- Web app can generate evidence-backed reports.
-- Mistake memory is useful enough that better local timing would improve it.
-- Users have a reason to install the companion.
+- Web app can generate evidence-backed Coach Cards.
+- Manual VOD review has repeat demand.
+- Users cite capture/upload friction as a major blocker.
+- Mistake memory is useful enough that better local timing would improve it.
+- Local logging or capture materially improves top findings.
@@
-### Layer 5: VOD Upload Review
+### Layer 9: Full VOD Upload Review
@@
-### Layer 6: Ask-the-Coach Chat
+### Layer 10: Full Ask-the-Coach Chat
@@
-### Layer 8: Subscription Packaging
-Goal:
-
-- Gate tiers cleanly.
-
-Deliverables:
-
-- Stripe integration.
-- Tier limits.
-- Usage metering.
-- Billing UI.
-- Upgrade prompts that feel natural.
+Full subscription implementation may continue to evolve, but packaging and usage-credit decisions must be made before broad VOD/chat launch.
```

```diff
@@
 ## 17. Initial Implementation Checklist
@@
 ### Coaching MVP
@@
 - [ ] Define report JSON schema.
+- [ ] Define reviewed moment schema.
+- [ ] Define review window schema.
 - [ ] Define evidence reference schema.
 - [ ] Define finding source labels.
@@
-- [ ] Implement build path review.
-- [ ] Implement rune setup review.
-- [ ] Implement matchup tips module.
-- [ ] Implement win condition read.
-- [ ] Implement lane/side-to-play-toward review.
+- [ ] Implement only build/rune/matchup notes that directly affect the reviewed moment.
+- [ ] Implement one short ADC job-to-be-done / win-condition note with confidence label.
@@
 - [ ] Add one primary next-game habit to every report.
+- [ ] Add next-three-games habit attempt tracking.
@@
 - [ ] Render first report in web UI.
+- [ ] Render first Coach Card in web UI.
+
+### Reviewed Moment VOD MVP
+
+- [ ] Define selected review window upload flow.
+- [ ] Add signed upload endpoint for clip/full-VOD.
+- [ ] Segment only the selected review window.
+- [ ] Generate one VOD-confirmed finding.
+- [ ] Attach clip timestamp and source label.
+- [ ] Store VOD finding as mistake-memory occurrence.
+- [ ] Restore credit or mark limited-data if quality gate fails.
```

```diff
@@
 ## 18. Open Questions
@@
-1. Which initial player segment should we optimize for?
-   - Recommended: ranked solo queue players from Silver to Diamond.
+1. Which initial player segment should we optimize for?
+   - Recommended: Gold to Emerald ranked solo queue ADC / bot carry players who play several ranked games per week and are willing to upload a clip or VOD after a painful loss.
@@
-2. Which role should the first coaching heuristics target?
-   - Recommended: start with ADC or jungle, because signal is easier to explain from deaths/objectives/timeline.
+2. Which role should the first coaching heuristics target?
+   - Recommended: start with ADC. Jungle should be the second wedge after the reviewed-moment loop and evidence quality gates work.
@@
-4. Is the first VOD review meant to analyze full games or selected moments?
-   - Recommended: selected moments first, full-game later.
+4. Is the first VOD review meant to analyze full games or selected moments?
+   - Recommended: reviewed-moment clips first, selected moments second, full-game later.
```

```diff
@@
 ## 21. Sources Checked
@@
-- Market analysis companion doc: `/Users/elias/Desktop/LoL_Coach_Project/MARKET_ANALYSIS.md`
+Note: Product wedge reviews should be scoped to `PLAN.md` unless a separate market-analysis review is explicitly requested.
```

```diff
@@
 ## 22. Immediate Next Step
@@
-Recommended next action:
-
-> Turn this `PLAN.md` into a concrete technical spec that centers the MVP around evidence-backed reports, mistake memory, and a path toward VOD review.
+Recommended next action:
+
+> Turn this `PLAN.md` into a concrete technical spec for the Reviewed Moment MVP: web Riot import, ranked ADC match selection, one evidence-backed Coach Card, manual selected-window VOD upload, one next-three-games habit, first mistake-memory update, and cost-aware review credits.
@@
-Suggested first build target:
-
-> A web app that imports a Riot match by Riot ID and generates the first evidence-backed post-game coaching report from match detail and timeline data, including source labels, one positive observation, one major improvement, and one next-game habit.
+Suggested first build target:
+
+> A web app that imports a ranked ADC match by Riot ID, selects one high-impact review window, generates one evidence-backed Coach Card from match/timeline data, allows the user to upload the clip for VOD confirmation, creates one next-three-games habit, and records whether the habit repeats in later matches.
```

## 15. Questions you are not asking but should be asking

1. **What is the smallest moment that makes a user say “this coach saw my game”?**  
   If the answer requires a full report, the MVP is too broad. The answer should probably be one timestamped moment.

2. **What claims are forbidden without VOD?**  
   The plan labels evidence sources, but it should explicitly define which coaching claims require video: wave state, spacing, target selection, camera/map awareness, cooldown trading, and many mechanical judgments.

3. **What does the product do when the user disagrees with a finding?**  
   A serious coach must handle “that wasn’t my fault” gracefully. The system needs finding feedback, dispute handling, and memory correction.

4. **What is the refund or credit policy when a VOD review fails quality gates?**  
   If users pay per review or consume credits, a failed/limited review needs a product policy, not just an internal status.

5. **How will users capture usable VOD before desktop exists?**  
   Manual upload is right for MVP, but the product must still teach users what file/clip length/resolution/timestamp it needs.

6. **What is the expected wait experience for async VOD review?**  
   The product needs a satisfying in-between state: selected window, queue status, what is being checked, and what the user will receive.

7. **How will you measure “habit improvement” without overclaiming causality?**  
   The product should say “this pattern did/did not appear again,” not “you improved because of us” unless evidence supports it.

8. **What is the minimum quality bar for a Coach Card to be shown?**  
   The plan has quality gates, but the MVP needs exact fail conditions: no evidence, no better play, generic language, no positive, no habit, unsupported role claim.

9. **What is the product’s tone when the player’s teammate really was the main issue?**  
   The coach should still find controllable lessons without falsely blaming the user.

10. **How will the product avoid making every death sound bad?**  
   Some deaths are acceptable trades, forced plays, or low-impact. Death review needs “acceptable death” and “not enough evidence” categories.

11. **What is the user’s first paid moment: subscription, one-off review, or credit pack?**  
   The answer changes onboarding, CTA copy, and cost controls.

12. **How many VOD minutes can the business afford to process per paid user?**  
   Packaging cannot be finalized until review types map to approximate processing cost bands.

13. **How will patch changes affect champion/build/rune advice?**  
   If build and rune claims are surfaced, the plan needs a freshness and patch-version policy.

14. **Should raw VOD be deleted by default?**  
   VOD privacy and retention are a user-trust issue. The plan needs defaults before upload launches.

15. **What is the first role expansion trigger?**  
   Do not add jungle because it is strategically interesting. Add it when ADC quality, retention, and paid demand hit defined thresholds.

16. **What is the coach allowed to say when confidence is low?**  
   Low-confidence outputs need useful language, not just a warning badge.

17. **How will the app onboard users who do not know how to review themselves?**  
   The product may need to teach “pick a death before objective” or “upload the 60 seconds around this moment.”

18. **What does a successful repeat session look like?**  
   The loop should be: finish game -> import -> check habit -> review one moment -> queue again. The plan should design that ritual explicitly.

19. **Will users want private coaching notes or shareable reports?**  
   Export is deferred, but social proof and creator use cases may matter later. Decide after the core review loop works.

20. **What is the product’s standard for positive feedback?**  
   Positive notes should be evidence-backed and repeatable, not generic encouragement.

## 16. Revised immediate technical spec target

The next technical spec should not be “evidence-backed reports with a path toward VOD.” That still makes VOD sound like a later add-on.

Use this spec target instead:

> **Reviewed Moment MVP Technical Spec**: Build a web app that imports ranked ADC matches by Riot ID, identifies candidate review windows from match/timeline data, generates one evidence-backed Coach Card, supports manual clip/full-VOD upload for the selected window, produces one VOD-confirmed or timeline-supported finding with source labels, creates one next-three-games habit, stores the first mistake-memory occurrence, and defines credit-based VOD usage controls.

### MVP acceptance criteria

The first shippable version should pass these product tests:

- A user can import a real ranked ADC match.
- The system can identify at least one plausible high-impact review window.
- The user can receive a Coach Card without VOD, with clear evidence limits.
- The user can upload a clip or VOD for that window.
- The system can produce one timestamped VOD-backed finding.
- The finding includes why it mattered, better play, confidence, source label, and one positive behavior.
- The review creates one active habit for the next three ranked games.
- The next imported match updates the habit attempt as succeeded, repeated, unclear, or needs VOD.
- The product has a clear free/core/VOD-credit packaging model before expensive review usage expands.

## 17. Final product thesis

The sharpest version of the plan is not “AI coaching for League players.” That is too broad.

It is:

> **A post-game coach for ranked players that finds the one moment worth fixing, proves it with match evidence or VOD, and remembers whether you fixed it.**

For the first wedge, make that:

> **A post-game Reviewed Moment Coach for Gold–Emerald ADC players.**

The plan should earn the right to become a full coaching system by first being excellent at one repeated ritual:

```text
Finish ranked game -> review one moment -> learn one better play -> queue with one habit -> check if it repeated.
```

Everything that strengthens that ritual should be kept. Everything that distracts from it should be killed or deferred.
