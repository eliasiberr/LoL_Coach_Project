# UX, Conversion, And Monetization Review For `PLAN.md`

Source constraint: this review is based only on the provided `PLAN.md` content. It does not use `MARKET_ANALYSIS.md` or any other research document.

## 1. Executive Thesis

`PLAN.md` has a strong product thesis: post-game coaching, evidence-backed findings, mistake memory, VOD review, and reviewed-game chat. The risk is not lack of ambition. The risk is that the interface becomes a dense analytics product with coach language added on top.

The core UX shift I recommend is:

> Treat every reviewed match as a coach's notebook page, not as a dashboard.

A coach's notebook has a point of view. It tells the player what mattered, why it mattered, what to repeat, and what to practice next. The metrics and clips are supporting evidence, not the spine of the experience.

The monetization shift I recommend is:

> Price tiers by coaching depth and evidence quality, not by arbitrary feature piles.

That means each tier should answer a different level of coaching certainty:

- **Free / Starter:** “Here is the coaching style. I can make a useful but limited read from Riot data.”
- **Core Coach:** “I can review your matches in depth from stats/timeline and remember your patterns.”
- **Advanced Coach:** “I can improve timing accuracy with local logs and let you ask follow-up questions about reviewed evidence.”
- **VOD Review / Pro:** “I can actually see the gameplay, link feedback to clips, and answer timestamp-aware follow-ups.”
- **Future Mastery:** “I can turn your reviewed-game history into a structured improvement program with drills and feedback loops.”

The strongest version of the app should make users feel:

> “I played first. The coach reviewed after. It showed me why. I asked one follow-up. Now I know the one habit to practice next game.”

Everything else should be subordinate to that loop.

---

## 2. Product Experience Principles To Add

### 2.1 The Report Is The Product

The plan currently names many surfaces: Dashboard, Matches, Reports, VOD Review, Coach Chat, Progress, Desktop Companion, Settings/Billing. That navigation is reasonable, but the actual emotional product is the reviewed match.

The match report should be the place where the product proves itself. Dashboard, Progress, Chat, and VOD should all reinforce the report loop instead of competing with it.

Recommended hierarchy:

1. **Coach verdict:** What mattered most in this match?
2. **One next-game habit:** What should I practice immediately?
3. **Evidence-backed moments:** What proof supports the verdict?
4. **Positive reinforcement:** What should I keep doing?
5. **Details:** CS/min, build, runes, timeline, categories, filters.
6. **Follow-up:** Ask scoped questions about this reviewed game.

Charts should usually appear as evidence for a coaching point, not as standalone panels.

### 2.2 Evidence Should Be Available, Not Everywhere

The plan correctly says every major claim needs evidence. The UI risk is citation clutter. The solution is evidence density control:

- The verdict can cite the strongest 1 to 2 evidence groups, not every sentence.
- Each major finding gets one visible evidence affordance.
- Detailed evidence opens in a drawer.
- Confidence is shown as plain language first: **Strong**, **Medium**, **Tentative**.
- Numeric confidence can live in a tooltip or advanced detail row.
- The top of the report includes a “data receipt” explaining what the coach used and what it could not see.

The player should never have to wonder “Why does the coach believe this?” But they also should not see citation badges after every sentence.

### 2.3 Paid Tiers Should Sell Better Proof, Not Basic Respect

Free users need a real coaching moment. They should get a verdict, one finding, one positive, one habit, and plain evidence labels. Do not make the free tier feel hollow.

Paid tiers should unlock:

- More depth.
- More history.
- Better evidence.
- Better precision.
- Follow-up questions.
- VOD clips.
- Longitudinal memory.

The upgrade should feel like: “I want the coach to be more certain and more specific,” not “I have to pay to get anything useful.”

### 2.4 VOD Must Be Usage-Metered

The current `Pro / VOD Review` tier risks implying unlimited expensive video processing. That creates a user expectation and margin problem.

VOD should be packaged as credits or review units. Monthly plans can include credits, and users can buy add-on credits. Pro should mean “best VOD workflow and included credits,” not “unlimited full-game video analysis.”

### 2.5 Chat Must Always Start From Evidence

A global “Coach Chat” nav item can accidentally create a generic League chatbot. Keep the nav item if desired, but the chat page must force scope selection before the input feels usable.

The ideal chat prompt is not:

> “Ask me anything about League.”

It is:

> “Choose reviewed evidence, then ask about it.”

Chat should be strongest when entered from a report, a VOD finding, a timestamp, or a current habit.

---

## 3. Recommended First-Run / Onboarding Flow

The first-run flow should start inside the working coaching experience. It should not feel like a landing-page funnel.

### 3.1 First Screen

Use a simple “Start your first review” screen with three elements:

1. **Connect or enter Riot ID.**
   - Primary path: connect Riot account when RSO is available.
   - Prototype path: manually enter Riot ID.

2. **A one-sentence product promise.**
   - “Play first. Review after. Leave with one habit for next game.”

3. **A plain data disclosure.**
   - “Starter reports use Riot match and timeline data. They cannot confirm wave state, spacing, camera movement, or exact positioning without VOD/local logs.”

This disclosure is not legal fine print. It is a trust-building product moment.

### 3.2 Import And Select First Match

After account connection:

- Import the latest eligible ranked matches.
- Show a compact match picker if multiple matches are available.
- Default to the most recent ranked solo queue match with enough timeline data.
- Let the user pick another match, but do not overcomplicate this step.

For users with no eligible matches:

- Show a realistic sample notebook report.
- Make it clear it is a sample.
- Let them connect later or import after playing a game.

### 3.3 Minimal Preference Capture

Do not ask for a long onboarding survey. Capture only what improves report quality immediately:

- Main role, if not inferable.
- Current improvement goal, optional.
- Preferred coach tone, optional: direct, balanced, encouraging.

The report should work without these preferences.

### 3.4 First Starter Report

The first report should not show all product sections. It should show a one-page “Starter Coach Snapshot”:

1. **Coach verdict.**
   - One to two sentences about what most affected the game.

2. **Top finding.**
   - One major mistake or missed opportunity.
   - One evidence affordance.
   - Plain source label.

3. **Positive to repeat.**
   - One thing the user did well.

4. **Next-game habit.**
   - One cue, one duration, one success metric.

5. **What would improve this review.**
   - Core: full timeline and mistake memory.
   - Advanced: local logs and reviewed-game chat.
   - VOD: clip-confirmed review.

This first report should be useful enough that the player recognizes the coaching style, but shallow enough that paid depth is clearly desirable.

### 3.5 Habit Commitment

End onboarding by asking the user to commit to one habit:

> “Practice this for your next 3 ranked games?”

The CTA should take them to the Dashboard, where the habit becomes the main object on the page. This completes the loop and teaches the app model immediately.

---

## 4. Match Report Page Hierarchy

The report page should be designed for a tilted player with 90 seconds of patience. The top of the report must be enough.

### 4.1 Recommended Default Layout

#### Top Bar: Match Identity + Data Receipt

Show:

- Champion, role, result, queue, date, duration.
- Data used: Riot match, Riot timeline, local logs, VOD, coach knowledge.
- Data missing: no VOD, no local logs, no replay, etc.

Example:

```text
Data used: Match timeline + stats.
Not available: VOD or local logs, so spacing and wave state are inferred, not confirmed.
```

This should be visible before any claim.

#### Section 1: Coach Verdict

A single notebook-style card:

- **Verdict title:** “This loss was mostly about objective setup timing, not lane damage.”
- **Why:** two to three sentences.
- **Evidence summary:** one compact chip, such as “2 deaths before objective windows.”
- **Confidence label:** “Medium — timeline supported, no VOD.”

No charts in this card unless a tiny sparkline directly supports the verdict.

#### Section 2: Next-Game Habit

This should appear before deep analysis.

Card fields:

- Habit title.
- Cue.
- Duration.
- Success metric.
- Why this habit was chosen.
- “Start tracking this” or “Mark as focus” action.

Example:

```text
Habit: Reset before objectives.
Cue: If dragon spawns in 60 seconds and you have 900+ gold, reset before contesting river.
Duration: Next 3 ranked games.
Success metric: No deaths within 60 seconds before dragon or baron.
```

#### Section 3: Top Coaching Moments

Default to three cards, even if the paid tier generated more findings. Additional findings can be under “More review notes.”

Each card should include:

- Timestamp or phase.
- Severity as priority language: “High impact,” “Medium impact,” “Positive.”
- What happened.
- Why it mattered.
- Better play.
- Evidence affordance.
- Source label.
- Optional “Ask about this” action.

This section is the main proof layer.

#### Section 4: Positive Reinforcement

A positive should not be buried below mistake charts.

Show at least one “Keep doing this” card near the top:

- What went well.
- Why it matters.
- When to repeat it.
- Evidence affordance.

This makes the product feel like coaching, not grading.

#### Section 5: Win Condition And Role Job

This belongs above detailed metrics, because it frames the match.

Show:

- Your champion’s job.
- Your team’s likely win condition.
- Enemy team’s likely win condition.
- Whether your decisions supported that job.

Keep it short. Long composition analysis can expand.

#### Section 6: Review Details Shelves

Move dense modules into collapsible shelves:

- CS/min by phase.
- Build path review.
- Rune review.
- Matchup notes.
- Timeline of turning points.
- Category breakdown.
- Role-specific detail.

These should not be the page spine. They are reference material for users who want depth.

#### Section 7: Practice Plan

The bottom can expand the habit into:

- Primary habit.
- Optional secondary habit.
- Positive behavior to repeat.
- Suggested drill.
- Games remaining in the current habit cycle.

The primary habit still appears near the top. The bottom practice section is the detailed plan.

### 4.2 The 90-Second Stress Test

A tilted player should be able to read the report in this path:

- **0–20 seconds:** Coach verdict and data receipt.
- **20–45 seconds:** Top high-impact moment and why it mattered.
- **45–60 seconds:** Positive to repeat.
- **60–90 seconds:** Next-game habit and success metric.

If the user cannot get these four things without scrolling past charts, the report has failed the product promise.

### 4.3 What To De-emphasize

The plan currently lists CS/min tracker, build path, rune optimization, matchup tips, lane/pathing review, timeline, and category tabs as report sections. They are all useful, but they should not compete for first-level attention.

Recommended treatment:

- **CS/min:** visible as a small evidence module if it influenced the verdict; otherwise in details.
- **Build/runes:** show a verdict line first, then expand into item/rune specifics.
- **Timeline:** show only major turning points by default; full timeline is secondary.
- **Category tabs:** avoid using tabs as the main report navigation; they make the page feel like analytics software.
- **Filters:** useful in VOD and report archives, but not primary on a single match report.

---

## 5. Evidence Affordance Model

### 5.1 Evidence Receipt

Every report and VOD review should start with a compact evidence receipt.

Example:

```text
This review used:
✓ Riot match data
✓ Riot timeline
— Desktop local logs not available
— VOD not available

Some coaching notes are timeline-supported rather than visually confirmed.
```

For VOD:

```text
This review used:
✓ Uploaded VOD
✓ Riot match timeline
✓ Clip timestamps
— Mouse/camera input not available unless visible in recording
```

### 5.2 Plain-Language Source Labels

Use plain labels in the UI, while preserving the structured labels in the schema.

| Schema label | UI label | User meaning |
|---|---|---|
| `confirmed_from_vod` | Seen in video | The coach visually observed it in the reviewed footage. |
| `supported_by_timeline` | Backed by timeline | Riot timeline strongly supports the claim. |
| `supported_by_local_log` | Backed by local log | Desktop logs improved timestamp/state accuracy. |
| `inferred_from_stats` | Estimated from stats | Plausible from numbers, but not visually confirmed. |
| `knowledge_based` | Coach context | Based on champion, matchup, comp, or general game knowledge. |

### 5.3 Evidence Drawer Anatomy

Each major finding should have one “View evidence” affordance that opens a drawer.

Drawer contents:

- Main evidence summary.
- Timeline events.
- VOD clip, if available.
- Local log facts, if available.
- Stat comparison, if relevant.
- “What I can’t confirm” note.
- Confidence label.

The drawer should answer:

> “Why does the coach believe this?”

It should not become a raw data dump.

### 5.4 Evidence Density Rules

Add these rules to the plan:

- Do not attach citation badges to every sentence.
- Every major finding needs one evidence affordance.
- Verdicts can cite evidence groups, not every underlying event.
- Confidence appears on findings, not in every paragraph.
- If a claim is uncertain, soften the claim in the copy before relying on a low-confidence badge.
- Use “I can’t confirm this without VOD/local logs” in plain English.

### 5.5 Missing Evidence Copy

Missing evidence should feel honest, not like a dark-pattern upsell.

Bad:

```text
Upgrade to see the truth.
```

Better:

```text
This review can see the death timing and objective outcome, but not your exact spacing or wave state. Upload VOD to confirm the moment visually.
```

The upgrade CTA can follow, but the disclosure should stand on its own.

---

## 6. Dashboard And Progress Model

The Dashboard should answer one question:

> “What should I work on next?”

It should not be a general analytics dashboard.

### 6.1 Recommended Dashboard Layout

#### Primary Card: Current Focus Habit

This card should dominate the dashboard.

Contents:

- Habit title.
- Cue.
- Why selected.
- Evidence count from recent games.
- Next-game success metric.
- Current progress through the habit cycle.

Example:

```text
Current focus: Reset before objectives.
Why this habit: In 4 of your last 9 ranked games, your most costly death happened within 60 seconds before dragon or baron.
Next-game cue: If dragon spawns in 60 seconds and you have 900+ gold, reset before contesting vision.
```

#### Secondary Card: Last Match Review

Show:

- Last match verdict.
- Whether it reinforced the current habit.
- One positive.
- Link to report.

#### Secondary Card: Recent Pattern Memory

Show three pattern states:

- **Active focus:** the main habit.
- **Improving:** a pattern where the user is getting better.
- **Strength:** a repeated positive behavior.

This makes the product motivational, not just corrective.

#### Secondary Card: Review Queue

Show:

- Reports ready.
- VOD jobs processing.
- Uploads waiting.
- Desktop logs waiting to sync.

Keep this operational, not dominant.

#### Detail Area: Trends

Use compact trends, not a wall of charts:

- Habit success trend.
- Mistake category trend.
- Positive pattern trend.
- Role/champion filter.

Charts should be small and tied to a sentence.

### 6.2 Progress Page As Habit Ledger

The Progress page should be a coaching history, not a metrics dump.

Recommended sections:

1. **Active habit.**
   - Current cue, success metric, recent evidence.

2. **Habit history.**
   - Completed, improved, regressed, paused.

3. **Recurring mistake memory.**
   - Pattern cards with evidence and trend.

4. **Recurring strengths.**
   - Positive patterns worth repeating.

5. **Role/champion detail.**
   - Expandable, not the first screen.

6. **Weekly coach note.**
   - A short summary: “What changed this week?”

### 6.3 Motivation Rules

Mistake memory can feel punitive if mishandled. The product should show progress as behavior change, not just failure tracking.

Rules:

- Every active weakness should be paired with at least one strength.
- Celebrate avoided mistakes, not only wins.
- Track “clean games against habit,” such as no deaths before objectives.
- Avoid shame language like “you keep throwing.”
- Use coach language: “This is the highest-value habit to practice next.”

---

## 7. VOD Review UX

VOD is the premium emotional core. It must feel materially different from stat/timeline reports.

### 7.1 VOD Entry Flow

The entry flow should be:

1. Select a match or upload standalone VOD.
2. Choose review scope.
3. Show credit cost before upload/processing.
4. Upload or capture video.
5. Show job progress.
6. Return a clip-linked coach notebook.

### 7.2 Review Scope Options

Use scope options that map to processing cost:

- **Selected-moment review:** deaths, objective fights, decisive swings.
- **Role-phase review:** lane phase, first jungle clear, support roam/vision phase, or teamfight package.
- **Full-game review:** full timeline of major moments, still grouped and prioritized.

Do not imply that every full-game review catches every tiny input mistake. The product promise should be “high-impact coaching moments,” not exhaustive frame-by-frame judgment.

### 7.3 VOD Job States

The VOD page should show clear job states with human-readable copy.

Recommended states:

1. **Waiting for upload.**
   - “Choose a video or use desktop capture.”

2. **Uploading.**
   - Show file progress and allow cancel.

3. **Validating video.**
   - Check format, duration, resolution, audio/video presence.

4. **Queued.**
   - “Your review is in the processing queue.”

5. **Aligning with match timeline.**
   - If match-linked, align VOD time with game timeline.

6. **Selecting review windows.**
   - Deaths, objectives, lane phase, decisive fights.

7. **Analyzing clips.**
   - Visual coaching pass.

8. **Composing coach notebook.**
   - Merge VOD observations with timeline/match data.

9. **Quality check.**
   - Validate evidence, positives, habit, uncertainty language.

10. **Ready.**
   - Review available.

11. **Limited result.**
   - Some clips could not be analyzed, but a partial review is available.

12. **Failed / refunded.**
   - Explain why and do not consume credit for failed processing.

### 7.4 VOD Result Layout

Use a two-pane “film notebook” layout:

- **Left:** video player with timeline markers.
- **Right:** prioritized findings list.

The default findings list should show high-impact moments first, not every category. Filters can exist but should not dominate.

Finding card anatomy:

- Timestamp range.
- Title.
- Impact label.
- What happened.
- Why it mattered.
- Better play.
- Positive nearby behavior, if relevant.
- Practice cue.
- Evidence label: “Seen in video,” “Backed by timeline,” etc.
- “Ask about this timestamp” action.

### 7.5 Clip Navigation

Required interactions:

- Clicking a finding jumps the player to the timestamp.
- Timeline markers show mistake, positive, objective, teamfight, lane, recall, or vision categories.
- Next/previous finding buttons move through the review like a coach’s film session.
- Evidence drawer can show the exact clip, timeline event, and local-log facts behind the claim.
- Export includes the clip-linked findings, not just text.

### 7.6 VOD Credit Transparency

Before processing, show:

- Review type.
- Credit cost.
- What the review will and will not analyze.
- Whether a failed job consumes credits. Recommendation: failed jobs should not consume credits.
- Whether partial jobs consume credits. Recommendation: partial jobs should consume credits only if the user receives a usable review; otherwise refund or offer retry.

This avoids the “I paid monthly, why can’t I upload unlimited VODs?” problem.

---

## 8. Coach Chat UX

Chat is a premium experience only if it is grounded in reviewed evidence. Otherwise it becomes a generic chatbot.

### 8.1 Best Chat Entry Points

Prioritize these entry points over the global chat page:

1. **From a match report:** “Ask about this game.”
2. **From a finding:** “Ask why this mattered.”
3. **From a VOD timestamp:** “Ask about this clip.”
4. **From the current habit:** “How do I practice this next game?”
5. **From Progress:** “Compare this pattern across recent games.”

These entry points automatically set scope, which improves answer quality and reduces generic prompts.

### 8.2 Global Chat Page

The global Coach Chat page should start with scope selection. The input should not feel fully active until a scope is chosen.

Scope options:

- One reviewed match.
- One VOD review.
- Selected matches.
- Champion.
- Role.
- Current focus habit.
- All reviewed games, for higher tiers only.

Empty-state copy:

```text
Choose reviewed evidence first. This coach answers from your reports, VOD findings, local logs, and saved patterns.
```

### 8.3 Handling Generic Questions

If the user asks a generic League question, the bot should redirect into the product premise.

Example:

```text
I can help best when I can connect the answer to one of your reviewed games. Choose a reviewed Jinx match and I’ll explain the right trading pattern using your actual lane evidence.
```

For paid users, the bot can include brief general context only when it is connected to reviewed evidence.

### 8.4 Chat Answer Layout

Every answer should have:

- Direct answer.
- Evidence used.
- Limits / what is not known.
- Next-game habit when relevant.

Example structure:

```text
Answer: Your 12:40 death was mainly a decision mistake, not a mechanics mistake.
Evidence used: VOD clip 12:32–12:48, timeline event at 13:15, objective spawn timer.
Limit: I cannot know team comms or intent.
Practice cue: Before face-checking river, wait for support/jungle proximity or push mid first.
```

### 8.5 Chat Tiering

Recommended tier behavior:

- **Starter:** no open chat; show locked suggested questions on reports so users understand the premium behavior.
- **Core:** no general chat; optionally allow a small number of fixed “explain this finding” expansions generated as part of the report, not live chat.
- **Advanced:** reviewed-game chat over stat/timeline/local-log evidence.
- **VOD / Pro:** timestamp-aware chat over VOD clips and VOD findings.
- **Mastery:** chat across all reviewed games, habits, drills, and feedback-rated findings.

This keeps chat premium while protecting the reviewed-game premise.

---

## 9. Revised Tier And Monetization Model

### 9.1 Tier Philosophy

Each tier should map to a clearer improvement in coaching depth and evidence quality.

| Tier | Promise | Evidence quality | Coaching depth | Main conversion lever |
|---|---|---|---|---|
| Free / Starter | See the coaching style | Stats/timeline, limited | One-page snapshot | “I want the full review and memory.” |
| Core Coach | Get full post-game coaching | Stats/timeline | Full reports + mistake memory | “The coach tracks my patterns.” |
| Advanced Coach | Get more precise reviewed-game coaching | Stats/timeline + local logs | Better timing + scoped chat | “I can ask follow-ups grounded in my games.” |
| VOD Review / Pro | See the exact moment | VOD + timeline + clips | Timestamped visual review | “The coach actually saw my game.” |
| AI Mastery | Build a training program | Full reviewed history | Weekly plans + drills | “The coach runs my improvement loop.” |

### 9.2 Free / Starter: Exact Experience

Recommended Free / Starter entitlement:

- Connect Riot account or add Riot ID during prototype.
- Import latest match list for orientation.
- Generate **3 Starter Coach Snapshots at signup**, then **1 Starter Snapshot per week**.
- Snapshot includes:
  - Coach verdict.
  - One top finding.
  - One positive.
  - One next-game habit.
  - Basic CS/min, death, build, rune, and objective summary.
  - Plain data receipt and source label.
- Show locked previews for:
  - Full timeline review.
  - Mistake memory.
  - More findings.
  - Progress dashboard depth.
  - Chat.
  - VOD clip confirmation.
- No open chat.
- No VOD processing included.
- Limited report archive, such as the latest 3 snapshots.

Why this works:

- Free users see a real coach-like result.
- They do not get enough depth or continuity to replace Core.
- The upgrade prompt is grounded in what the report could not fully prove.

### 9.3 Core Coach

Recommended Core entitlement:

- Unlimited match import.
- Full stat/timeline reports within a generous monthly fair-use cap.
- Role/champion/matchup-specific coaching.
- Full CS/min phase review.
- Build/rune review with rationale.
- Win condition and role job review.
- Top 6 to 10 findings per report.
- Positive plays.
- Mistake memory across recent matches.
- Current focus habit.
- Progress page and habit history.
- Exportable text report.

Recommended boundary:

- Core does not include open chat.
- Core does not include local logs.
- Core does not include VOD credits by default, though VOD credits can be purchased as add-ons.

Core should be the main paid product for daily ranked players.

### 9.4 Advanced Coach

Recommended Advanced entitlement:

- Everything in Core.
- Desktop companion.
- Local active-game logs uploaded after match.
- More precise timing and item-spike analysis.
- Better objective setup windows.
- Better death and reset review.
- Local-log source labels.
- Reviewed-game chat over stat/timeline/local-log reports.
- Evidence drawer in chat.
- Higher report fair-use cap.

Advanced should feel materially richer because findings become more specific and users can ask follow-up questions.

### 9.5 VOD Review / Pro As Credits

Recommended packaging:

- VOD should be available as an add-on credit system for Core and Advanced.
- A Pro/VOD plan can include a monthly credit bundle, priority processing, clip library, and timestamp-aware chat.
- Do not sell unlimited VOD review unless there is a hard usage cap hidden in terms; that will create distrust.

Recommended credit model:

| Review type | Suggested credit cost | Output |
|---|---:|---|
| Selected-moment review | 1 credit | Deaths, objective fights, decisive swings, 3–8 clip-linked findings. |
| Role-phase review | 2 credits | Lane phase, first clear, support roam/vision phase, or teamfight package. |
| Full-game VOD notebook | 4 credits | Prioritized full-game review with 10–25 grouped findings. |
| Re-analysis of new segments | 1+ credits | Additional clips or missed windows. |

Credit rules:

- Credits are consumed only after a usable review is produced.
- Failed technical jobs refund automatically.
- Limited/partial jobs either refund or ask user to accept the partial review before consuming credits.
- Monthly included credits can roll over for one billing cycle with a cap.
- Add-on credits can be purchased by Core, Advanced, and Pro users.

Pro should be described as:

> “VOD Review Lab: clip-linked coaching with monthly review credits.”

This sets the correct expectation.

### 9.6 Future AI Mastery

Keep this deferred. It should not be the first premium expansion.

When introduced, it should include:

- More VOD credits.
- Weekly improvement plans.
- Drill assignments.
- Feedback loop on findings.
- Coach chat across full reviewed history.
- Habit completion review.

Mastery should be a training program, not just a bigger bundle.

---

## 10. Upgrade Moments That Feel Earned

Upgrade prompts should appear where the user naturally encounters a limit in coaching certainty or depth.

### 10.1 Missing VOD Evidence

Trigger:

- A finding is labeled “Estimated from stats.”
- The claim involves spacing, wave state, teamfight positioning, camera/map awareness, or mechanics.

Copy:

```text
This is estimated from timeline data. VOD review can confirm the exact spacing and decision window.
```

CTA:

```text
Review this moment with VOD
```

### 10.2 Missing Local Logs

Trigger:

- The report discusses recall timing, item-spike timing, objective setup windows, first clear, or reset discipline.

Copy:

```text
Desktop logs would make this timing review more precise by capturing your local game state after the match.
```

CTA:

```text
Unlock Advanced timing review
```

### 10.3 Mistake Memory Limit

Trigger:

- Free user has multiple snapshots with similar findings.

Copy:

```text
This may be a recurring pattern. Core tracks it across your games and turns it into a focus habit.
```

CTA:

```text
Start mistake memory
```

### 10.4 Chat Follow-Up Lock

Trigger:

- User clicks “Ask about this game” or “Ask about this timestamp.”

Copy for Core/Free:

```text
Chat answers are grounded in reviewed evidence. Advanced unlocks follow-up questions over reports and local logs. VOD Review unlocks timestamp-aware clip chat.
```

CTA:

```text
Unlock reviewed-game chat
```

### 10.5 Full Report Detail Lock

Trigger:

- Free snapshot shows a top finding and a locked “More review notes” section.

Copy:

```text
Starter shows the highest-impact note. Core unlocks the full report: win condition, timeline, build/rune review, mistake memory, and practice plan.
```

CTA:

```text
Unlock full report
```

### 10.6 VOD Credit Purchase

Trigger:

- User uploads a VOD or asks to visually confirm a stat-inferred finding.

Copy:

```text
VOD review uses credits because video analysis is processed per review. This selected-moment review costs 1 credit.
```

CTA:

```text
Use 1 credit
```

---

## 11. Navigation Recommendations

The current primary navigation is acceptable, but the weight should change.

Recommended nav:

1. **Dashboard** — current habit and review queue.
2. **Matches** — imported match list.
3. **Reports** — report archive.
4. **VOD Review** — premium film review queue and library.
5. **Progress** — habit ledger and mistake memory.
6. **Coach Chat** — scoped evidence chat, premium.
7. **Desktop Companion** — Advanced/Pro setup, not a daily destination.
8. **Settings/Billing** — account, privacy, subscription, credits.

Potential issue: putting Coach Chat too high can encourage generic chatbot behavior. If that happens in testing, make Chat a contextual action first and a nav item second.

---

## 12. Concrete Git-Diff Style Edits To `PLAN.md`

These are the changes I would make to `PLAN.md`. I am not modifying `PLAN.md` directly.

### 12.1 Add A UX North Star Section

```diff
@@
 ### 1.2 Strategic Differentiators
@@
 The product must be meaningfully better than the current marketplace in seven ways:
@@
 7. Coaching quality gates.
    - Reports should fail internal validation if they are generic, unsupported, not role-specific, or missing actionable next steps.
+
+### 1.4 UX North Star: Coach Notebook, Not Dashboard
+
+The app should feel like a coach's notebook, not a cluttered analytics dashboard.
+
+Every primary coaching surface should answer four questions in order:
+
+1. What should I work on next?
+2. Why does it matter?
+3. What evidence supports it?
+4. What should I repeat next game?
+
+Default hierarchy:
+
+- Coach verdict.
+- One primary next-game habit.
+- Evidence-backed high-impact moments.
+- Positive reinforcement.
+- Detailed metrics and timelines as supporting shelves.
+- Scoped follow-up questions.
+
+Charts, category breakdowns, filters, and timelines are supporting evidence. They should not become the main reading path.
+
+Stress test:
+
+> A tilted player opens a report after a loss and has 90 seconds of patience. They should understand the verdict, one key mistake, one positive behavior, and one next-game habit without scanning a dashboard.
```

### 12.2 Revise Free / Starter

```diff
@@
 ### 5.1 Free / Starter
@@
 Purpose:
 
 - Let players connect, see value, and understand the coaching style.
+
+Product rule:
+
+- Free should be a real coach snapshot, not a hollow teaser.
+- Free should demonstrate the writing style, evidence labels, one positive, and one habit.
+- Free should not provide enough depth, history, or follow-up to replace paid review.
 
 Features:
 
 - Connect Riot account or manually add Riot ID during prototype.
-- Automatic match import.
-- Basic post-game report.
+- Automatic match import for the recent match list.
+- 3 Starter Coach Snapshots at signup, then 1 Starter Snapshot per week.
+- A Starter Snapshot includes:
+  - Coach verdict.
+  - One highest-impact finding.
+  - One positive behavior to repeat.
+  - One next-game habit.
+  - Basic CS/min, death, vision, objective, build, and rune summary.
+  - Plain evidence label and data limitation disclosure.
 - CS/min, gold, vision, deaths, objectives.
 - Basic build path summary.
 - Basic rune summary.
 - Simple matchup context where available.
-- Simple "top 3 things to improve".
+- One top thing to improve, with locked preview of deeper findings.
 - One simple next-game habit.
 - Clear label when advice is stat-inferred rather than VOD-confirmed.
-- Limited match history.
-- Limited number of reports per week/month.
+- Limited report archive, such as the latest 3 Starter Snapshots.
+- No open coach chat.
+- No VOD processing included.
+- Upgrade prompts tied to missing evidence, deeper report sections, and mistake memory.
```

### 12.3 Revise Core Coach

```diff
@@
 ### 5.2 Core Coach
@@
 Purpose:
 
 - The main paid stat/timeline coaching product.
+
+Product promise:
+
+- Full post-game coaching from Riot match and timeline data.
+- The player gets depth, recurring mistake memory, progress tracking, and full report details.
+- Core should feel like the daily ranked-player plan.
 
 Features:
 
 - Full post-game analysis from Riot match and timeline data.
+- Unlimited match import.
+- Full AI reports within a generous monthly fair-use cap.
 - Role-specific feedback.
@@
 - Progress dashboard.
+
+Boundaries:
+
+- Core does not include open-ended coach chat by default.
+- Core does not include desktop local logs.
+- Core does not include VOD review by default, but users can buy VOD credits as an add-on.
+
+Upgrade path:
+
+- Upgrade to Advanced for local-log precision and reviewed-game chat.
+- Buy VOD credits or upgrade to VOD Review / Pro for clip-confirmed coaching.
```

### 12.4 Revise Advanced Coach

```diff
@@
 ### 5.3 Advanced Coach
@@
 Purpose:
 
 - Unlock richer post-game analysis through the local desktop companion.
 - Add conversational follow-up for previously reviewed games.
+
+Product promise:
+
+- More precise evidence and scoped follow-up questions.
+- Advanced should feel materially richer because local logs improve timing confidence and chat lets users interrogate reviewed evidence.
 
 Features:
@@
 - Evidence drawer showing which report/local-log facts support each chat answer.
+
+Chat scope:
+
+- Advanced chat answers from reviewed stat/timeline reports, local-log-enriched findings, saved practice habits, and mistake memory.
+- It should not answer as a generic League chatbot.
+- If a question needs VOD evidence, the chat should say so and offer VOD review.
```

### 12.5 Convert Pro / VOD Review To Credits

```diff
@@
 ### 5.4 Pro / VOD Review
@@
 Purpose:
 
 - The premium actual gameplay review product.
+
+Packaging rule:
+
+- VOD review should be usage-metered with credits or review units.
+- A monthly Pro/VOD plan can include credits, priority processing, clip library, and timestamp-aware chat.
+- Do not imply unlimited full-game video analysis.
+
+Suggested VOD credit model:
+
+- Selected-moment review: 1 credit.
+  - Deaths, objective fights, decisive swings, and 3 to 8 clip-linked findings.
+- Role-phase review: 2 credits.
+  - Lane phase, first jungle clear, support roam/vision phase, or teamfight package.
+- Full-game VOD notebook: 4 credits.
+  - Prioritized full-game review with 10 to 25 grouped findings.
+- Re-analysis of additional segments: 1+ credits.
+
+Credit rules:
+
+- Credits are consumed only after a usable review is produced.
+- Failed technical jobs refund automatically.
+- Partial jobs either refund or ask the user to accept the partial result before consuming credits.
+- Monthly credits may roll over for one billing cycle with a cap.
+- Core and Advanced users can buy VOD credits as add-ons.
 
 Features:
```

### 12.6 Add Monetization Data Models

```diff
@@
 ### 8.1 Core Entities
@@
 users
   id
   email
   created_at
   subscription_tier
+
+subscription_entitlements
+  id
+  user_id
+  plan_key
+  report_limit_monthly
+  starter_snapshot_limit_weekly
+  chat_answer_limit_monthly nullable
+  local_logs_enabled
+  vod_review_enabled
+  vod_credits_included_monthly
+  current_period_start
+  current_period_end
+  created_at
+  updated_at
+
+usage_events
+  id
+  user_id
+  event_type
+  related_report_id nullable
+  related_vod_job_id nullable
+  quantity
+  metadata_json
+  created_at
+
+vod_credit_ledger
+  id
+  user_id
+  source_type
+  delta
+  balance_after
+  related_vod_job_id nullable
+  expires_at nullable
+  created_at
+
+report_entitlement_snapshots
+  id
+  report_id
+  user_id
+  plan_key
+  report_depth
+  available_sections_json
+  locked_sections_json
+  created_at
```

### 12.7 Revise Report Sections Around Notebook Hierarchy

```diff
@@
 ### 8.3 Report Sections
 
 Each report should include:
 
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
+- Data receipt: what evidence was used and what was missing.
+- Coach verdict: the main interpretation of the match.
+- One primary next-game habit.
+- Top high-impact coaching moments.
+- Positive behavior to repeat.
+- Win condition read and role job.
+- Practice plan for next games.
+- Detailed shelves:
+  - CS/min tracker by phase and compared against player history.
+  - Build path review.
+  - Rune setup review.
+  - Matchup overview.
+  - Lane/jungle pathing review where applicable.
+  - Timeline of major turning points.
+  - Category breakdown.
+  - Role/champion-specific advice.
+  - Optional VOD clips/evidence.
+
+UI rule:
+
+- The first screen should read like a coach note, not a metrics dashboard.
+- Dense metrics belong in supporting shelves unless they directly explain the verdict.
```

### 12.8 Add Evidence Density Rules

```diff
@@
 ### 8.2 Report Finding Schema
@@
 Source labels:
@@
 The UI should expose these labels in plain language so users understand why the coach believes a claim.
+
+Evidence UX rules:
+
+- Every major finding must have one visible evidence affordance.
+- Do not attach citation badges to every sentence.
+- The report verdict may cite evidence groups instead of every underlying event.
+- Confidence should be shown as plain language first: Strong, Medium, or Tentative.
+- Numeric confidence can appear in a tooltip or advanced detail.
+- If VOD or local logs are missing, disclose the limitation before presenting findings that depend on those sources.
+- Evidence drawers should answer "why does the coach believe this?" without becoming raw data dumps.
```

### 12.9 Revise Dashboard

```diff
@@
 ### 12.2 Dashboard
 
 Purpose:
 
 - Fast answer: "What should I work on next?"
 
 Elements:
 
-- Current focus habit.
-- Why this habit was chosen.
-- Evidence count for the habit across recent games.
-- Last match report.
-- Recent match list.
-- Mistake trend chart.
-- Positive trend chart.
-- Improvement streak.
-- VOD review queue.
+- Primary card: Current focus habit.
+  - Habit cue.
+  - Why this habit was chosen.
+  - Evidence count across recent games.
+  - Next-game success metric.
+  - Progress through the current habit cycle.
+- Secondary card: Last match review.
+  - Coach verdict.
+  - Whether the match reinforced the current habit.
+  - One positive behavior.
+- Secondary card: Pattern memory.
+  - Active focus.
+  - Improving pattern.
+  - Recurring strength.
+- Secondary card: Review queue.
+  - Reports ready.
+  - VOD jobs processing.
+  - Desktop logs waiting to sync.
+- Detail area: compact trends.
+  - Mistake trend.
+  - Positive trend.
+  - Improvement streak.
+  - Role/champion filters.
+
+Dashboard rule:
+
+- The current focus habit should dominate the page.
+- Charts should support the habit story, not compete with it.
```

### 12.10 Revise Match Report Page UX

```diff
@@
 ### 12.3 Match Report Page
 
 Sections:
 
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
+- Match identity and data receipt.
+- Coach verdict.
+- Primary next-game habit.
+- Top 3 coaching moments by default.
+- Positive behavior to repeat.
+- Win condition and role job.
+- Practice plan.
+- Detail shelves:
+  - CS/min tracker with phase breakdown.
+  - Build path optimization.
+  - Rune optimization.
+  - Matchup tips.
+  - Lane/jungle pathing review where applicable.
+  - Timeline.
+  - Category breakdown.
+  - More findings.
 
 UI rule:
@@
 - Each major claim should have an evidence affordance the user can open.
 - If the report is limited by missing VOD/local data, the page should say so plainly.
+- A tilted user should be able to read the verdict, one key mistake, one positive, and one habit within 90 seconds.
+- Category tabs and filters should not be the main reading path.
+- Finding cards should include: what happened, why it mattered, better play, evidence, source label, and practice cue.
```

### 12.11 Revise VOD Review Page UX

```diff
@@
 ### 12.4 VOD Review Page
 
 Sections:
 
-- Upload/dropzone or desktop capture status.
-- Job status.
-- Video player.
-- Timestamped findings.
-- Evidence-backed major mistakes.
-- Positive plays worth repeating.
-- Better-play alternatives.
-- One-habit practice plan.
-- Category filter.
-- Severity filter.
-- Source/confidence filter.
-- Export button.
+- Upload/dropzone or desktop capture status.
+- Match selection or standalone VOD mode.
+- Review scope selection.
+- Credit cost preview.
+- Job status with clear stages:
+  - Waiting for upload.
+  - Uploading.
+  - Validating video.
+  - Queued.
+  - Aligning with match timeline.
+  - Selecting review windows.
+  - Analyzing clips.
+  - Composing coach notebook.
+  - Quality check.
+  - Ready.
+  - Limited result.
+  - Failed/refunded.
+- Video player with timeline markers.
+- Prioritized timestamped findings.
+- Evidence-backed major mistakes.
+- Positive plays worth repeating.
+- Better-play alternatives.
+- One-habit practice plan.
+- Category/severity/source filters as secondary controls.
+- Export button.
@@
 Important interaction:
 
 - Clicking a finding jumps the video to the timestamp.
 - Clicking evidence opens the exact clip, timeline event, or local-log summary behind the claim.
+- Next/previous finding controls should let the user review the VOD like a film session.
+- Each VOD finding should expose whether it was seen in video, timeline-supported, local-log-supported, or inferred.
+- Failed VOD jobs should not consume credits.
```

### 12.12 Revise Coach Chat UX

```diff
@@
 ### 12.6 Coach Chat Page
@@
 Purpose:
 
 - Let higher-tier users ask follow-up questions about games the system has already reviewed.
+
+Product rule:
+
+- Coach Chat is not a generic League chatbot.
+- The user must select reviewed evidence before the chat input becomes the primary action.
+- Chat should be easiest to enter from a report, finding, VOD timestamp, or current habit.
 
 Primary flows:
@@
 - Start from a match report: "Ask about this game".
 - Start from a VOD finding: "Ask about this timestamp".
 - Start from the chat page and select one match, several matches, or all reviewed games.
 - Ask longitudinal questions across champion, role, or time period.
@@
 UI requirements:
 
 - Scope selector: current match, selected matches, champion, role, all reviewed games.
+- Empty state: "Choose reviewed evidence first. This coach answers from your reports, VOD findings, local logs, and saved patterns."
 - Evidence drawer showing cited findings, timestamps, clips, and report sections.
 - Suggested prompts based on the selected game.
 - Clear warning when the answer is based only on stats/timeline and not VOD.
 - Upgrade gating for users without chat access.
+- Generic League questions should be redirected toward reviewed evidence rather than answered as broad advice.
+- Each answer should include: direct answer, evidence used, limits, and next-game habit where relevant.
```

### 12.13 Add Readability Quality Gates

```diff
@@
 ### 9.8 Report Quality Gates
@@
 Required checks:
@@
 - Does not include live-game tactical advice.
+- Passes the 90-second readability path:
+  - Coach verdict is visible near the top.
+  - One primary habit is visible near the top.
+  - At least one positive is visible without opening a detail shelf.
+  - Dense charts are not required to understand the main recommendation.
+- Passes evidence density rules:
+  - Major findings have evidence affordances.
+  - The page does not attach citation badges to every sentence.
+  - Missing VOD/local data is disclosed in plain language.
```

### 12.14 Move Entitlements Earlier In MVP

```diff
@@
 ### Layer 2: Starter Report
@@
 Deliverables:
@@
 - Report page UI.
+
+### Layer 2.5: Entitlements And Starter Snapshot
+
+Goal:
+
+- Define Free vs Core report depth early so UX and data schemas do not need to be reworked later.
+
+Deliverables:
+
+- Starter Coach Snapshot format.
+- Core full-report format.
+- Report entitlement snapshot model.
+- Locked-section preview components.
+- Usage event tracking for Starter snapshots and Core reports.
+- Billing/upgrade placeholder UI without full Stripe integration.
+- Plain upgrade copy tied to missing evidence, mistake memory, chat, and VOD credits.
 
 ### Layer 3: Core Coach
```

### 12.15 Update VOD Pipeline With Credit Consumption

```diff
@@
 ### 10.1 Upload Flow
 
 1. User selects match or uploads video directly.
-2. Backend creates `vod_asset`.
-3. Video uploads to object storage through signed URL.
-4. Worker probes metadata with FFmpeg.
-5. Worker segments video into review windows.
-6. AI extracts observations per segment.
-7. Coaching engine merges observations with Riot timeline.
-8. Final report is generated.
-9. User sees timestamped report and clip-linked findings.
+2. User selects review scope and sees required VOD credits.
+3. Backend checks credit balance and creates a pending `vod_analysis_job`.
+4. Backend creates `vod_asset`.
+5. Video uploads to object storage through signed URL.
+6. Worker probes metadata with FFmpeg.
+7. Worker segments video into review windows.
+8. AI extracts observations per segment.
+9. Coaching engine merges observations with Riot timeline.
+10. Report quality gates run.
+11. Credits are consumed only if a usable review is produced.
+12. User sees timestamped report and clip-linked findings.
```

### 12.16 Remove Or Isolate The Market Analysis Source Reference

`PLAN.md` currently lists `MARKET_ANALYSIS.md` under sources checked. For this UX and monetization pass, I would isolate that reference so future reviewers do not accidentally treat it as required context.

```diff
@@
 ## 21. Sources Checked
@@
-- Market analysis companion doc: `/Users/elias/Desktop/LoL_Coach_Project/MARKET_ANALYSIS.md`
+
+Note:
+
+- UX, conversion, and monetization decisions in this plan should stand on the product promise and coaching loop. Market research documents may be consulted only when explicitly included in the review scope.
```

---

## 13. Highest-Priority Product Decisions

### Decision 1: Rename The Report Experience Internally

Use “Coach Notebook” internally and in some UI labels. “Report” is accurate but analytical. “Notebook” better matches the desired product feeling.

Suggested labels:

- Match Report page title: **Match Notebook**.
- Report archive: **Reviewed Matches**.
- VOD result: **VOD Notebook** or **Film Review**.
- Progress page: **Habit Ledger**.

### Decision 2: Make The Habit Card The Dashboard Hero

The dashboard should not start with match history or charts. It should start with the current habit.

This makes daily use clear:

1. Play game.
2. Review report.
3. Commit habit.
4. Return to dashboard.
5. Play next game with cue.

### Decision 3: Treat Evidence As A Product Primitive

Evidence is not just backend metadata. It needs UI states, labels, drawers, copy rules, missing-data rules, and upgrade triggers.

Add an evidence design system early:

- Source labels.
- Confidence labels.
- Data receipts.
- Evidence drawers.
- Missing-data disclosures.
- Clip links.
- Local-log facts.

### Decision 4: Do Not Ship Generic Chat

Chat should not launch until retrieval and evidence citations are credible. A weak generic chat experience would undermine the trust thesis.

Ship order:

1. Report-level suggested follow-up prompts.
2. Advanced scoped match chat.
3. VOD timestamp chat.
4. Cross-match pattern chat.

### Decision 5: Price VOD Separately From Subscription Access

Subscriptions can include VOD credits, but VOD itself should be metered.

This protects margins and makes the product promise clearer. Users know exactly what they are buying: a selected-moment review, role-phase review, or full-game VOD notebook.

---

## 14. Final Recommendation

The plan should keep its technical ambition but tighten the user experience around one loop:

> Review the match, understand the why, ask about reviewed evidence, practice one habit.

To make that work:

- Put the coach verdict and habit before charts.
- Make positives first-class.
- Use evidence drawers instead of citation clutter.
- Disclose missing VOD/local data plainly.
- Make the Dashboard a focus-habit surface.
- Make Progress a habit ledger.
- Make VOD a credit-based film review workflow.
- Make Chat scoped, evidence-grounded, and premium.
- Make each tier sell better coaching depth and proof.

The product should not feel like “League analytics plus AI.” It should feel like:

> “A coach reviewed my game, showed the proof, remembered my patterns, and gave me one thing to practice next.”
