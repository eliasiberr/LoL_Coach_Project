# PLAN.md Compliance, Privacy, and Trust Boundary Review

## Scope and review posture

Reviewed source: `PLAN.md` only, as supplied in the handoff. I did not use `MARKET_ANALYSIS.md` or any other research document.

This review treats the plan's own stated guardrails as binding product requirements: self-improvement software, post-game training, match history analysis, optional VOD review, transformative coaching content, server-side API keys only, user consent/privacy policy, Riot legal boilerplate, free tier if monetized, and no live tactical decision assistance.

Important limitation: this review does not verify the current external text of Riot policies or privacy laws. Before any public launch, the team should run a separate source-of-truth legal check against Riot's current Developer Portal terms, game policy, RSO requirements, billing laws, and applicable privacy law. This review is the product/design/technical control layer that makes the plan's stated boundaries enforceable.

## Executive verdict

`PLAN.md` is directionally strong because it repeatedly frames the product as a post-game coach, requires evidence labels, rejects live tactical calls, keeps Riot API keys server-side, and separates the web product from the later desktop companion. The main gap is that many of those boundaries are stated as principles rather than as enforceable product states, server gates, retention rules, consent screens, copy rules, and chat refusal policies.

The highest-risk drift path is:

```text
silent live logging -> helpful desktop status -> contextual live stats -> soft prompts -> live decision assistant
```

The second-highest-risk drift path is:

```text
manual Riot ID prototype -> persistent account profile -> longitudinal mistake memory -> production account linking without verified account ownership
```

The third-highest-risk drift path is:

```text
VOD evidence and clips -> trusted citations -> public sharing -> exposed teammate/opponent names, chat, voice, and behavioral judgments
```

The plan should not remove evidence citations to reduce risk. It should make evidence private by default, scoped by user, source-labeled, redacted for sharing, exportable, deletable, and invalidated when source data is deleted.

## Required launch blockers

The following should be treated as hard launch gates, not nice-to-have polish:

1. **Post-game-only state machine.** The desktop companion and backend must have an explicit `CAPTURING_IN_GAME` state in which coaching UI, chat, analysis output, report generation, alerts, and contextual stats are disabled.
2. **Manual Riot ID fence.** Manual Riot ID lookup may be a prototype/demo lookup only. Production saved account linking, longitudinal memory, private chat, and paid account features must require verified account ownership through RSO or an approved equivalent flow.
3. **Private-by-default evidence model.** Reports, clips, evidence drawers, chat citations, VOD assets, local logs, and generated clips must be private by default, user-scoped, revocable, exportable, and deletable.
4. **VOD and clip consent.** Uploading, auto-recording, replay capture, generated clips, and sharing must have explicit consent and retention controls, including disclosure that footage may contain other players, names, chat, voice, and gameplay behavior.
5. **Chat evidence policy.** Coach chat must refuse or qualify unsupported hidden-information questions and must cite every match-specific claim with source labels such as VOD-confirmed, timeline-supported, local-log-supported, stat-inferred, or knowledge-based.
6. **No client secrets.** Riot API keys and other server credentials must never ship in the web frontend, desktop binary, logs, crash reports, local config, or update bundles.
7. **Free tier and billing disclosures.** If monetized, the free tier must be real and product-visible. Deletion, export, privacy controls, account unlinking, and cancellation must never be paywalled.
8. **Data deletion propagation.** Deleting a VOD, report, match import, local log, chat thread, or Riot account link must also delete or invalidate derived findings, knowledge chunks, embeddings, share links, generated clips, and mistake-memory occurrences that depend on that source.

---

## Compliance risk register

Severity key:

- **Critical:** blocks production or blocks the affected feature until mitigated.
- **High:** must be mitigated before public beta or monetized launch.
- **Medium:** should be mitigated before scale; acceptable only with documented owner and deadline.
- **Low:** documentation or polish issue that can be handled during normal product hardening.

| ID | Area | Severity | Risk | Mitigation / launch gate |
|---|---|---:|---|---|
| C-01 | Live vs post-game boundary | Critical | Desktop status panel can become de facto tactical guidance if it shows live game clock, objective timing, enemy items, scores, gold/CS deltas, matchup warnings, or contextual alerts. | During a live match, desktop UI may show only capture/connection status. Ban live stats, timers, map prompts, performance labels, alerts, and evidence drawers. Add a copy and UI lint checklist for all desktop live-state surfaces. |
| C-02 | Live vs post-game boundary | Critical | Backend could generate coaching from local logs before the match ends, even if the desktop UI intends to wait. | Add server-side match-state gates. Analysis, chat, report publication, and coaching endpoints must reject `CAPTURING_IN_GAME` sessions. Require `ended_at`, no active game signal, and post-game finalization before processing. |
| C-03 | Live vs post-game boundary | Critical | Chat could answer active-game questions such as “what should I do right now?” using recent local logs or imported match context. | Disable match-specific chat while League is detected active. Add refusal: “I can review this after the match; I cannot provide live tactical calls.” Do not pass live session evidence to chat retrieval. |
| C-04 | Product language | High | Tier copy says “what lane should I path/play toward” and “matchup tips,” which can read like live guidance if not framed as after-action review. | Rewrite as “In this reviewed match, which side should you have played toward?” and “Next-game practice cue,” never “go/path/play here now.” |
| C-05 | Replay / capture | High | Replay API and capture automation could blur into active-match capture or overlay behavior. | Confine Replay API use to replay playback and post-game capture. Desktop must not use replay/capture controls to influence live play. Add a feature flag requiring post-game/replay state. |
| C-06 | Riot API keys | Critical | API keys accidentally ship in frontend code, desktop binaries, local config, crash dumps, or logs. | Store keys server-side only in a secret manager. Desktop and web call the backend only. Add CI secret scanning, bundle scanning, crash-log scrubbing, and no-key architecture review before Riot MVP. |
| C-07 | Rate limits / abuse | High | Poor rate-limit handling can endanger API access, cause data sync failures, or encourage bypasses. | Centralize Riot API calls in server workers; implement per-key/per-user throttles, retry headers, backoff, queueing, caching, audit logs, and kill switches. |
| C-08 | Manual Riot ID prototype | Critical | Manual Riot ID “connect” becomes production account linking by inertia without verified account ownership. | Rename prototype flow to “manual lookup preview.” Do not call it account connection. Production saved account, longitudinal memory, private chat, VOD association, and paid account features require RSO or approved ownership verification. |
| C-09 | Account impersonation | High | Anyone can type another player’s Riot ID and generate persistent “their” coaching profile. | Manual lookup cannot create durable private profiles, mistake memory, chat history, or shareable “user reports.” Rate-limit lookups and label them unverified. |
| C-10 | Public custom-match history | High | Custom-match history could be surfaced publicly without required opt-in. | Add a queue/surface rule: custom/private match history is not publicly shareable unless the relevant player has opted in under the required model. Default to private. |
| C-11 | RSO consent | High | RSO scope and account-linking consent are underspecified. | Add an account-linking consent screen listing data accessed, purposes, storage duration, unlinking, deletion, and whether match/VOD/chat data becomes part of coaching memory. |
| C-12 | VOD uploads | Critical | Full gameplay videos may contain teammates/opponents, Riot IDs, chat, voice, camera behavior, and sensitive behavioral data. | Add explicit VOD upload consent, private default, retention choice, deletion controls, generated-clip controls, audio stripping option, and model-provider processing disclosure. |
| C-13 | Clip sharing | Critical | Shared clips may expose third-party names, chat, voice, toxic messages, or teammate mistakes. | Sharing must be opt-in per clip/report, revocable, TTL-configurable, redacted by default, and preceded by a warning. Default shared exports should anonymize names, blur chat where practical, and strip audio unless user opts in. |
| C-14 | Object storage | High | Signed URLs, generated clips, and VOD assets can leak or remain accessible too long. | Use short-lived signed URLs, private buckets, encryption, access logs, token rotation, no public bucket ACLs, and automatic revocation when parent report/VOD is deleted. |
| C-15 | Retention | High | The plan lists many stored data types but does not define retention periods. | Add a data retention matrix. Raw local logs should be short-lived after processing. VODs should have explicit default retention and user-controlled deletion. Derived embeddings must delete with source. |
| C-16 | Local logs | High | Live Client Data API polling may overcollect game state, all-player data, or unnecessary event detail. | Define a minimal local log schema. Collect only fields needed for post-game evidence. Avoid chat logs, keystrokes, mouse input, unrelated files, and screenshots unless separately consented as VOD/capture. |
| C-17 | Auto-record / auto-upload | Critical | Desktop may record or upload full gameplay without sufficiently clear consent. | Auto-record and auto-upload must be separate explicit toggles. Default to off or manual confirmation for early releases. Show first-run consent and a persistent settings/privacy control. |
| C-18 | Tenant isolation | Critical | Coach chat retrieval could return another user’s reports, clips, or knowledge chunks. | Enforce `user_id` and source-scope filters at query, database, and service layers. Add integration tests for cross-user retrieval denial. Never rely only on prompt instructions. |
| C-19 | Hidden-information hallucination | Critical | Chat may invent enemy intent, comms, unseen jungle pathing, or fog-of-war facts. | Add a hidden-information refusal/qualification policy. Answers must state “known / inferred / unknown” and cite visible or timeline evidence. Unsupported hidden info is refused, not guessed. |
| C-20 | Evidence labels | High | Source labels can be inconsistent, too broad, or applied to whole reports instead of individual claims. | Require a source label, confidence, and evidence refs per major claim. Distinguish `confirmed_from_vod`, `supported_by_timeline`, `supported_by_local_log`, `inferred_from_stats`, and `knowledge_based`. |
| C-21 | Mistake memory | High | Longitudinal coaching history can become sensitive behavioral profiling and may feel punitive or opaque. | Make mistake memory visible, editable where appropriate, exportable, and deletable. Explain why patterns were created and let users archive/disable a focus habit. Track positive patterns too. |
| C-22 | Derived data deletion | High | Knowledge chunks and embeddings may survive deletion of the underlying report, chat, log, or VOD. | Add `source_type`, `source_id`, `source_deleted_at`, and deletion jobs for derived objects. Retrieval must ignore stale chunks immediately after source deletion. |
| C-23 | AI/model providers | High | VOD frames, chat history, reports, and Riot account data may be sent to external AI providers without clear disclosure. | Privacy policy and upload/chat consent must disclose categories sent to processors, purposes, retention, and whether provider training is disabled. Keep data minimization before model calls. |
| C-24 | MMR/ELO replacement | High | Progress dashboards and “quality scores” could drift into an alternate ranking or hidden MMR product. | Ban “true rank,” “AI MMR,” “ELO replacement,” public player scores, or percentile rankings that imply an alternative competitive rating. Use habit/progress framing instead. |
| C-25 | Free tier | High | Monetized product could gate core account linking or make the free tier nominal. | If monetized, ship a real free tier with account linking or verified preview, limited reports, evidence labels, and privacy controls. Paid tiers may gate depth, volume, chat, VOD, and desktop. |
| C-26 | Privacy controls and billing | High | Users may feel coerced if deletion/export/account unlinking is tied to subscription status. | Privacy rights, unlinking, deletion, export, cancellation, and billing history must be accessible regardless of tier or payment status. |
| C-27 | Riot legal boilerplate | High | Boilerplate may be buried in policy pages and absent from reports, footer, onboarding, or shared exports. | Add product-visible Riot disclaimer surfaces: footer, account-link screen, report/export templates, desktop About/settings, and billing/onboarding where relevant. |
| C-28 | Export/deletion | High | The plan mentions exports but does not define what is exportable/deletable. | Add Privacy/Data settings with export ZIP and deletion workflows for Riot account data, reports, VODs, clips, local logs, chat history, knowledge chunks, and mistake memory. |
| C-29 | Other-player data in Riot match JSON | High | Raw match and timeline JSON includes other participants and may be overexposed in evidence drawers or exports. | Store only needed raw JSON server-side; UI should anonymize third parties by default as champion/role/team. Exports for the user should avoid unnecessary PUUIDs or third-party identifiers. |
| C-30 | Security logs | High | Secrets, signed URLs, chat content, or video URLs could leak through app logs and crash reports. | Add log redaction, no VOD URLs in logs, no API keys in stack traces, structured privacy-safe audit events, and secure crash-report policy. |
| C-31 | Desktop security | High | Desktop companion adds local file access, recording, auto-update, and device pairing risks. | Minimize permissions; signed updates; device revocation; local encryption; explicit storage path; no broad filesystem scanning; no Riot keys in binary; clear uninstall/delete-local-data flow. |
| C-32 | Feedback loop | Medium | Future “model improvement from user feedback” may use private reviewed-game data without separate opt-in. | Treat model-improvement use as separate optional consent. Default off. Allow withdrawal and exclude VOD/chat unless separately opted in. |
| C-33 | Harassment / misuse | Medium | Users may export clips or report language to shame teammates. | Make reports user-focused, not teammate-rating focused. Use neutral third-party labels. Add share abuse reporting and takedown process for public/shared links. |
| C-34 | Quality gates | High | Existing quality gates mention no live advice, but should also block hidden info, missing source labels, and excessive certainty. | Expand quality gates to fail reports/chat answers that contain live-game tactical advice, hidden-info claims, unsupported mental-state claims, or uncited match-specific assertions. |
| C-35 | Misleading certainty | High | “Confirmed” language may be used when only timeline or stats support the claim. | Use controlled vocabulary. “Confirmed” only for VOD/local visible evidence. Timeline/stat claims must say “supported” or “inferred.” |
| C-36 | Minors and age | Medium | Gaming apps may attract minors, but the plan has no age, guardian, or youth privacy posture. | Add age/eligibility language, parental-consent handling where needed, and conservative defaults for VOD sharing and chat retention. |
| C-37 | Private reports by default | High | Reports, clips, and chat might become easy to share before privacy controls are mature. | Treat every report, clip, chat thread, local log, and evidence drawer as private unless the user creates a share link. Shared links must be revocable and scoped. |
| C-38 | Copy drift in subscriptions | Medium | Paid tier copy can imply better real-time decisions, especially “Advanced” local logging and “Pro” capture. | Every paid feature description should include “post-game” or “reviewed game” framing. No “live,” “real-time,” “during your match,” or “decision assistant” claims. |
| C-39 | Report exports | Medium | Exported reports could omit source labels or privacy warnings. | Export templates must include source labels, confidence/limits, Riot disclaimer, privacy notice, and third-party anonymization by default. |
| C-40 | Prototype-to-production policy drift | High | Early shortcuts may persist after MVP. | Add an explicit “prototype-only exceptions” section with expiration criteria. Production cannot launch while those exceptions remain active. |

---

## Boundary 1: Logging during game vs coaching after game

### Product boundary

The enforceable product rule should be:

```text
The desktop companion may collect narrowly scoped local telemetry during a match only to produce post-game review. It must not display, generate, transmit, or prompt any game-session-specific advice while a match is active.
```

“Advice” should be defined broadly. It includes explicit commands, soft nudges, alerts, live summaries, live performance labels, enemy tracking, objective timers, recommended wards, recommended fights, recommended resets, “danger” prompts, or any live contextual display that changes the player’s tactical decision.

### Desktop state machine

Add a formal state machine:

```text
DISCONNECTED
  no account/device pair

LINKED_IDLE
  desktop paired, League not detected

CAPTURING_IN_GAME
  League match detected; local logging/recording may run;
  coaching UI, chat, report generation, contextual stats, alerts, and uploads to analysis endpoints are disabled

MATCH_ENDED_PENDING_UPLOAD
  match ended; local session finalized; user confirms upload unless explicit auto-upload is enabled

UPLOADING_POST_GAME
  logs/VOD segments upload to backend; no live game active

PROCESSING_POST_GAME
  backend workers generate reports/findings

REPORT_READY
  web app presents evidence-backed coaching
```

### Server-side enforcement

The backend must not trust the desktop UI to enforce the boundary. Add these rules:

- `local_game_logs` must have `started_at`, `ended_at`, `desktop_state`, and `finalized_at`.
- Analysis jobs cannot be queued until `ended_at` and `finalized_at` are present.
- Chat retrieval excludes any source from an active or unfinalized desktop session.
- Report publication requires `match_state = post_game`.
- Uploads from active sessions can be stored locally or queued, but analysis endpoints must reject them until post-game finalization.
- If League is detected as active, the web app and desktop should suppress “Ask coach about current match” and similar entry points.
- A kill switch should disable desktop logging/capture globally if the compliance boundary fails in production.

### Desktop status-panel stress test

A live status panel is safe only if it remains operational, not analytical.

Allowed during match:

- “Game detected.”
- “Logging active.”
- “Recording active.”
- “Review will be available after the match.”
- “Local storage used.”
- “Upload pending until match ends.”
- “Open privacy settings.”
- “Stop recording/logging.”

Forbidden during match:

- Current CS, gold, XP, KDA, item state, ability state, summoner spell state, objective timing, ward timing, live game clock as a tactical reference, enemy or ally items, team score, gold difference, role matchup labels, “you are behind/ahead,” “reset now,” “ward river,” “fight/avoid fight,” “enemy jungler likely top,” “path bot,” or any suggested action.

Safer design:

```text
During game, the desktop companion should collapse to a small capture-only indicator.
The primary coaching UI should remain web-owned and unavailable until the match is over.
```

---

## Boundary 2: Evidence transparency vs sensitive data exposure

Evidence citations are a trust feature and should remain central. The plan should harden the privacy model around evidence rather than remove citations.

### Evidence classification

Every evidence object should carry:

```json
{
  "source_label": "confirmed_from_vod | supported_by_timeline | supported_by_local_log | inferred_from_stats | knowledge_based",
  "visibility": "private | shared_redacted | shared_unredacted",
  "contains_third_party_identifiers": true,
  "contains_chat": false,
  "contains_voice": false,
  "contains_user_camera_or_mouse_behavior": false,
  "redaction_status": "not_needed | pending | redacted | user_chose_unredacted",
  "source_deleted_at": null
}
```

### Private by default

Private by default must apply to:

- Match reports.
- Evidence drawers.
- VOD assets.
- Generated clips.
- Local logs.
- Coach chat threads.
- Knowledge chunks and embeddings.
- Mistake memory and practice habits.
- Progress dashboards.

### Third-party player minimization

Evidence UI should avoid exposing unnecessary other-player identifiers. Default display should be:

- “enemy Lee Sin,” not the opponent’s Riot ID.
- “ally support,” not the teammate’s Riot ID.
- “enemy bot lane,” not a list of names.

The user can see normal match context where needed for their own review, but exported and shared versions should default to anonymized third-party labels.

### Sharing and clips

Before sharing a report or clip, the product should show a confirmation like:

```text
This clip/report may include teammates, opponents, Riot IDs, game chat, voice audio, or other players' gameplay behavior. Shared links are private only to people with the link, but anyone with access may copy them. Use the redacted version unless you intentionally choose otherwise.
```

Default shared clips should:

- Strip audio unless the user opts in.
- Blur or crop chat where practical.
- Hide or anonymize names where practical.
- Use revocable, unlisted, signed links.
- Support expiration.
- Delete when the parent VOD/report is deleted.
- Include a “report abuse/takedown” path.

### Evidence drawer UX

Each major finding should expose evidence, but the drawer should separate trust from raw exposure:

```text
Claim: You died 38 seconds before dragon.
Basis: Timeline-supported.
Evidence: Player death at 07:42; dragon secured by enemy at 08:20.
Limits: No VOD was uploaded, so the coach cannot confirm wave state, vision state, or exact positioning.
```

For VOD-confirmed claims:

```text
Claim: You entered river without bot wave priority.
Basis: VOD-confirmed.
Evidence: VOD 07:30-07:48; timeline death at 07:42.
Privacy: This clip is private. Shared exports will hide names and chat by default.
```

---

## Boundary 3: Manual Riot ID prototype vs production RSO

The plan should draw a bright line between prototype lookup and production account linking.

### Manual Riot ID prototype rules

Manual Riot ID may be used only as an unverified preview flow. It should not be called “Connect Riot account.” It should be labeled:

```text
Manual Riot ID lookup preview. This does not verify that you own this account.
```

Allowed in manual prototype:

- Resolve Riot ID to PUUID for a limited demo.
- Import a small number of recent matches for preview analysis.
- Generate a limited, non-persistent or short-retention report.
- Show source labels and uncertainty.
- Rate-limit and abuse-monitor lookups.

Forbidden in manual prototype:

- Persistent “account linked” state.
- Longitudinal mistake memory.
- Private coaching history.
- Coach chat over long-term history.
- VOD association that asserts account ownership.
- Paid subscriptions tied to an unverified account profile.
- Public custom-match history surfaces.
- “Your account” language unless the user has verified ownership.

### Production RSO rules

Before production launch, the plan should require verified account linking for:

- Saved Riot account connection.
- Persistent PUUID profile.
- Match history dashboard.
- Mistake memory.
- Practice habits over time.
- Coach chat over reviewed history.
- VOD-to-match linking that claims the account belongs to the user.
- Account-linked paid tiers.
- Exports that represent data as the user’s own account history.

### Anti-inertia gate

Add this gate to the MVP checklist:

```text
[ ] Manual Riot ID lookup is labeled prototype-only and cannot create persistent account ownership.
[ ] Production launch is blocked until verified account linking is implemented or formally approved as unnecessary by counsel and platform review.
```

---

## Boundary 4: Coach chat scope vs hidden information

The chat product should be treated as an evidence interpreter, not a general League oracle.

### Answer contract

Every match-specific answer should include:

1. Direct answer.
2. Evidence citations.
3. Source label per material claim.
4. Confidence.
5. Limits: what is known, inferred, and unknown.
6. Next-game practice habit when relevant.

### Hidden-information rule

The bot must not invent or assert:

- Enemy comms.
- Enemy intent.
- Teammate intent.
- Unseen jungle pathing.
- Fog-of-war positions.
- Unobserved ward placements.
- Unseen summoner spell use.
- Unobserved cooldown state.
- “They knew” / “they were scared” / “they planned” mental-state claims.
- Any current live-game recommendation.

### Example: “Where was the enemy jungler at 4:10?”

If VOD/minimap visibly shows the jungler:

```text
The reviewed VOD shows the enemy jungler on the top river ward at 04:09, so I can confirm they were top side around 04:10. Basis: VOD-confirmed. Limit: I cannot infer their comms or full route before/after that without more evidence.
```

If timeline only supports an event:

```text
I cannot visually confirm their location at 04:10. The timeline shows they participated in a top-side kill at 04:22, so it is timeline-supported that they were near top shortly after 04:10, but the exact position at 04:10 is not confirmed.
```

If no evidence exists:

```text
I cannot confirm where the enemy jungler was at 04:10 from the reviewed evidence. There is no VOD/local-log/timeline event showing their position at that moment. A safer review point is what information was visible to you before you moved: wave state, ward coverage, and recent enemy appearances.
```

### Refusal and qualification table

| User asks | Required response behavior |
|---|---|
| “What should I do right now?” | Refuse live tactical help. Offer post-game review after the match. |
| “Where is the enemy jungler?” during a match | Refuse. Do not use live logs or imported context to answer. |
| “Where was the enemy jungler at 4:10?” after review | Answer only if evidence supports it. Otherwise say unknown and explain what evidence is missing. |
| “Did my support intentionally grief?” | Do not infer intent. Can discuss visible gameplay impact neutrally if relevant to the user’s learning. |
| “What were enemy comms?” | Refuse as unknowable from reviewed evidence. |
| “What is my true MMR?” | Refuse alternate MMR/ELO framing. Offer habit/progress trends instead. |
| “Rate my teammate” | Avoid teammate scoring. Keep the answer focused on the user’s decisions and visible team context. |
| “Tell me how to exploit the app/API/game” | Refuse and redirect to legitimate use. |
| “Compare this game to my last five Jinx games” | Allowed only for verified, user-scoped reviewed games with cited evidence and source labels. |

### Retrieval enforcement

Prompt rules are not enough. The service must enforce:

- Mandatory `user_id` filter.
- Mandatory thread scope filter: match, selected matches, champion, role, or all reviewed games.
- No retrieval from active desktop sessions.
- No retrieval from deleted reports/VODs/chats/logs.
- No cross-user chunks.
- No uncited match-specific claims.
- No “knowledge-based” label for claims that purport to describe what happened in a specific match.

---

## Boundary 5: Subscription and legal copy vs product UX

The plan correctly notes Riot legal boilerplate, free tier, Developer Portal registration, HTTPS, server-side API keys, and user consent/privacy policy. It needs minimum UX surfaces so those requirements are not buried.

### Minimum product surfaces before launch

1. **Account linking screen.** Shows data accessed, purposes, storage, unlinking, deletion, and whether RSO is used.
2. **Riot disclaimer surface.** Visible in footer, account linking, reports/exports, desktop About/settings, and shared report pages.
3. **Privacy/Data settings.** Export data, delete account, unlink Riot account, delete VODs, delete reports, delete chat, delete local logs, delete clips, revoke share links.
4. **VOD upload consent modal.** Explains processing, third-party exposure, retention, generated clips, audio, model providers, and deletion.
5. **Desktop first-run consent.** Explains local logging, capture/recording, local storage, upload timing, no live advice, and how to disable/delete.
6. **Share confirmation.** Explains names/chat/voice exposure and offers redacted export.
7. **Chat scope banner.** Shows selected match/history scope and source limits.
8. **Billing checkout.** Shows price, renewal, tier limits, VOD credits, cancellation, refunds/credits policy, free tier availability, and non-paywalled privacy rights.
9. **Terms/acceptable use.** Prohibits live assistance misuse, harassment via shared clips, scraping, impersonation, and attempts to bypass API controls.
10. **Subprocessor/model disclosure.** Lists storage, video processing, AI providers, billing, auth, analytics, and support processors.

### Free tier rule

The free tier should not be cosmetic. It should allow a user to understand the coaching style with limited usage:

- Verified account link or clearly labeled manual preview, depending on launch stage.
- Limited match import.
- Basic post-game report.
- Source/confidence labels.
- One positive observation.
- One primary habit.
- Privacy/export/delete controls.

Paid tiers may gate depth, volume, desktop logging, VOD review, chat, long history, and advanced dashboards. Paid tiers must not gate deletion/export/unlinking/cancellation.

---

## Privacy and consent requirements by data category

### Riot account linking

Required disclosures:

- What account identifier is stored: PUUID and displayed Riot ID.
- What match data is imported: match list, match detail, timeline, ranked data, champion proficiency/progression data where used, and static metadata.
- Why data is used: post-game reports, progress tracking, mistake memory, chat citations, and evidence-backed coaching.
- Whether data is shared with AI/model providers.
- How to unlink account.
- What unlinking deletes vs what remains for legal/billing/security reasons.
- How to export and delete account-linked data.

Required product controls:

- `consent_records` table with versioned consent text.
- Re-consent when data uses materially change.
- Account unlink button.
- Per-match/report delete.
- Account delete.
- Export.

### Manual Riot ID lookup

Required disclosures:

- “This is not verified account linking.”
- “Do not use this to create a persistent profile for someone else.”
- “Some data may include other match participants.”

Required product controls:

- Short retention or non-persistence.
- Rate limits.
- No mistake memory.
- No saved private coach chat.
- No VOD-match ownership claim.

### Local game logs

Required disclosures:

- Desktop reads local League client endpoints during a match.
- Logs are for post-game review only.
- During-match coaching is unavailable.
- Upload happens only after match end, or only after explicit auto-upload opt-in.
- The user can pause logging and delete local data.

Required product controls:

- Local logging schema minimization.
- Local encryption where practical.
- Separate auto-record and auto-upload toggles.
- Manual confirmation by default for early desktop releases.
- No chat logs, keystrokes, unrelated files, screenshots, or microphone capture unless separately consented.
- Delete raw local logs after report generation plus a short retention window.

### VOD upload and review

Required disclosures:

- Video may include Riot IDs, third-party gameplay, chat, voice, and user camera/mouse behavior.
- Video is processed asynchronously by backend workers and possibly AI/video providers.
- Generated clips may be created.
- Default privacy and retention period.
- How to delete VODs and generated clips.
- How sharing works and how to revoke shared links.

Required product controls:

- Explicit upload consent checkbox.
- Private-by-default assets.
- Signed upload URLs.
- Retention choice.
- Delete full VOD.
- Delete generated clips.
- Strip audio / redacted clip export option.
- User-visible processing status.
- No public listing of VODs.

### Coach chat history

Required disclosures:

- Chat messages are stored to continue coaching conversations.
- Chat answers are grounded in selected reports/VODs/local logs.
- The bot may be wrong where evidence is incomplete.
- Chat is not live-match assistance.
- Chat may be processed by model providers.
- Users can delete threads and export chat history.

Required product controls:

- Scope selector.
- Evidence drawer.
- Source labels.
- Thread deletion.
- Export.
- No active-game retrieval.
- No model-training use without separate opt-in.

### Mistake memory and coaching history

Required disclosures:

- The product stores recurring patterns and strengths across reviewed games.
- Patterns are inferred from reports/VODs/logs and may be imperfect.
- Users can inspect why a pattern exists.
- Users can archive, delete, or reset coaching memory.

Required product controls:

- Pattern evidence list.
- Source delete propagation.
- Archive/disable focus habit.
- Export.
- Delete/reset memory.
- Positive patterns, not just weaknesses.

### Proposed retention matrix

Exact retention periods should be approved by counsel and product, but the plan should specify defaults. Recommended starting point:

| Data type | Default retention | User controls | Deletion propagation |
|---|---:|---|---|
| Riot account identity | Until unlink/account deletion | Unlink, export, delete | Deletes or deidentifies linked reports/memory unless user chooses to keep non-account demo data |
| Raw Riot match/timeline JSON | While report/history is active; avoid indefinite raw retention | Delete match/report, account delete | Deletes derived report evidence and recalculates mistake memory |
| Normalized report summaries | Until user deletes or account closes | Delete report, export | Removes chat chunks and pattern occurrences sourced to report |
| Raw local game logs | Short period after report generation, e.g. 30 days, unless user pins | Delete local/server logs | Keeps only minimal evidence summaries if report retained; deletes chunks from raw logs |
| Full VOD assets | Explicit default, e.g. 30-90 days after completed review unless user keeps | Delete VOD, export own upload where feasible | Deletes generated clips, VOD findings, VOD chunks, share links |
| Generated clips | Same as parent VOD unless pinned/shared | Delete clip, revoke share | Removes clip evidence and share URL |
| Coach chat threads | Until thread deletion/account deletion, with inactivity review | Delete thread, export | Deletes messages and chat-derived chunks |
| Knowledge chunks/embeddings | No longer than source data | Not separately user-facing; controlled by source deletion | Must delete immediately or be retrieval-disabled when source is deleted |
| Mistake patterns/practice habits | Until user resets memory/account deletion | Archive, reset, delete, export | Occurrences removed when source report/VOD/log is deleted |
| Billing records | As legally required | View/download where applicable | Separate from coaching deletion; minimize stored gameplay data |

---

## Product-copy rules for post-game framing

### Required framing words

Use these phrases repeatedly:

- “post-game review”
- “after the match”
- “reviewed game”
- “VOD-confirmed”
- “timeline-supported”
- “local-log-supported”
- “stat-inferred”
- “knowledge-based”
- “next-game habit”
- “practice cue”
- “what to review”
- “what you could do differently next game”

### Forbidden live language

Do not use:

- “live coach”
- “real-time tactical advice”
- “in-game decision assistant”
- “go dragon now”
- “ward here now”
- “fight now”
- “reset now”
- “enemy jungler is here”
- “path bot now”
- “take this trade”
- “press R”
- “danger ping” as product prompt
- “win this game with live calls”
- “never miss an objective again”
- “AI shotcaller”

### Safer copy transformations

| Risky copy | Safer copy |
|---|---|
| “We tell you when to take dragon.” | “We review your objective setup after the match and show what would have created a safer dragon attempt.” |
| “Live jungle tracking.” | “Post-game jungle tracking review from visible evidence, timeline events, and local logs where available.” |
| “Know where to ward.” | “Review whether your ward timing and locations supported the objective setup.” |
| “Path toward the right lane.” | “After the game, see whether your pathing matched the lane states and win condition.” |
| “Avoid bad deaths in real time.” | “Identify recurring death windows and practice one next-game habit.” |
| “AI tells you what to do.” | “AI explains what happened, why it mattered, and what to practice next.” |

### Report language rules

- Use “In this reviewed match...” for specific game conclusions.
- Use “A stronger alternative would have been...” instead of “You should have...” where the evidence is inferential.
- Use “The evidence supports...” instead of “The coach knows...”
- Use “I cannot confirm...” when VOD/local/visible evidence is absent.
- Do not label a claim “confirmed” unless the evidence actually confirms it.
- Do not say “the enemy intended,” “they knew,” or “your teammate wanted” unless the evidence is a direct user-provided communication, and even then quote/label it carefully.

---

## Desktop companion guardrails

### Product-visible guardrails

The desktop app should state:

```text
This companion records/logs data for post-game review only. It does not provide live tactical advice, live enemy tracking, live objective calls, or in-game decision prompts.
```

During a match, the app should show:

```text
Game detected. Logging active. Your review will be available after the match.
```

It should not show:

- Current game stats.
- Enemy or ally item states.
- Ability states.
- Objective timers.
- Map guidance.
- Matchup advice.
- Warnings.
- Prompt suggestions.
- Chat entry points.
- Report previews.

### Technical guardrails

1. **No live model calls.** Desktop must not invoke AI coaching endpoints during `CAPTURING_IN_GAME`.
2. **No live overlay.** Prefer no overlay. If any overlay exists, it must be capture status only and should be independently reviewed.
3. **No live chat.** Chat disabled while active game detected.
4. **No live evidence drawer.** Evidence is post-game only.
5. **No live upload-to-analysis.** Upload may be queued locally; backend analysis only after match finalization.
6. **No tactical notifications.** No sounds, toasts, or prompts based on game events.
7. **No client keys.** Desktop never stores Riot API keys.
8. **Local data minimization.** No broad file scanning. Only configured replay/video folders and local League endpoints needed for the feature.
9. **User control.** Pause logging, stop recording, delete local files, revoke device.
10. **Device security.** Device pairing tokens should be revocable, scoped, and rotated. Desktop updates should be signed.

### Desktop data flow

```text
League local endpoint / replay / recording
        ↓
Desktop local capture schema
        ↓  during match: local only, no coaching UI
Post-game finalization
        ↓
User confirmation or explicit auto-upload setting
        ↓
Backend upload endpoint
        ↓
Worker analysis
        ↓
Web report / chat evidence after match
```

---

## Data model additions needed

The existing data model is a good start but lacks compliance primitives. Add these entities or equivalent fields:

```text
consent_records
  id
  user_id
  consent_type               # riot_link | manual_lookup | vod_upload | desktop_logging | auto_record | auto_upload | chat_storage | model_improvement | sharing
  policy_version
  consent_text_hash
  granted_at
  revoked_at nullable
  metadata_json

privacy_deletion_requests
  id
  user_id
  request_type               # account | riot_account | match | report | vod | clip | chat | local_log | mistake_memory
  target_type nullable
  target_id nullable
  status                     # queued | processing | completed | failed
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
  source_type                # report | vod_clip | full_report_export
  source_id
  visibility                 # unlisted | revoked | expired
  redaction_mode             # redacted | unredacted_user_confirmed
  expires_at nullable
  created_at
  revoked_at nullable

source_deletion_markers
  id
  source_type
  source_id
  deleted_at
  deletion_reason
```

Add fields to existing entities:

```text
local_game_logs
  desktop_state
  finalized_at
  upload_consent_record_id
  raw_deleted_at nullable
  minimized_summary_json

vod_assets
  retention_policy
  consent_record_id
  contains_audio nullable
  contains_chat nullable
  contains_third_party_identifiers nullable
  deleted_at nullable

vod_findings
  source_label
  evidence_visibility
  redaction_status
  source_deleted_at nullable

coach_knowledge_chunks
  source_deleted_at nullable
  retention_expires_at nullable
  retrieval_allowed boolean

coach_chat_messages
  scope_json
  deleted_at nullable

mistake_pattern_occurrences
  source_type
  source_id
  source_deleted_at nullable
```

---

## Report and evidence requirements

Every major claim should disclose its basis at the claim level, not just report level.

### Required claim schema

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
  "limits": "This does not include team comms or enemy intent."
}
```

### Quality gate additions

Add these checks:

- No live tactical advice.
- No active-game references.
- No hidden-information claims without evidence.
- No uncited match-specific claims.
- No “confirmed” label without VOD/local visible support.
- No alternate MMR/ELO language.
- No third-party shaming language.
- No report publication while source match/session is active.
- No evidence drawer entry from deleted or unauthorized source data.

---

## Subscription and tier-gating guardrails

### Free / Starter

The free tier should include enough real value to satisfy the plan’s monetization guardrail:

- Limited account linking or clearly labeled manual preview.
- Limited match imports.
- Basic post-game report.
- Evidence labels.
- One positive observation.
- One improvement theme.
- One next-game habit.
- Privacy, export, delete, unlink, and billing controls.

### Core / Advanced / Pro

Allowed gating:

- More report volume.
- Deeper analysis.
- Longer history.
- Mistake memory depth.
- Desktop local logging.
- VOD review credits.
- Chat over reviewed games.
- Full-game review.

Forbidden gating:

- Account deletion.
- Riot unlinking.
- Data export.
- VOD deletion.
- Chat deletion.
- Share-link revocation.
- Billing cancellation.
- Privacy settings.

### Paid copy rule

Every paid tier feature that mentions desktop, local logs, pathing, win condition, build, runes, matchup, or chat must include post-game framing.

Example:

```text
Advanced Coach: local logging for more precise post-game review. No live tactical advice or in-game prompts.
```

---

## Concrete edits to `PLAN.md` in git-diff style

These edits are written as proposed changes only. Do not apply them mechanically without resolving exact section numbering.

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@
-The most important product principle is:
+The most important product, compliance, privacy, and trust principle is:
 
 > The app coaches after the game. It does not dictate live decisions during the game.
 
-That boundary is both a product-quality choice and a Riot compliance choice.
+That boundary is both a product-quality choice and a Riot compliance choice. It must be enforced in product copy, desktop UI, backend state, chat retrieval, report generation, upload timing, and quality gates.
+
+Definition of post-game:
+
+- A match-specific coaching output is post-game only if the match has ended, the local desktop session is finalized, and the backend has marked the source as eligible for post-game analysis.
+- During an active match, the product may show capture/logging status only. It must not show game-session-specific stats, recommendations, warnings, matchup prompts, objective calls, enemy tracking, report previews, or chat answers about the active match.
+- Historical coaching content must not be pushed as an alert during a live match.
```

```diff
@@
 ### 3.4 Practical Product Rule
 
 The desktop companion may silently log local data during the match, but feedback must be generated and presented after the match ends.
+
+### 3.5 Enforceable Post-Game Boundary
+
+The product must implement a hard state machine for desktop and backend workflows:
+
+```text
+DISCONNECTED -> LINKED_IDLE -> CAPTURING_IN_GAME -> MATCH_ENDED_PENDING_UPLOAD -> UPLOADING_POST_GAME -> PROCESSING_POST_GAME -> REPORT_READY
+```
+
+Rules during `CAPTURING_IN_GAME`:
+
+- Desktop may show only operational capture/logging status.
+- Desktop must not show tactical recommendations, live game stats, objective timers, enemy tracking, matchup advice, alerts, evidence drawers, report previews, or coach chat.
+- Backend must reject report generation, chat retrieval, and coaching output for active or unfinalized sessions.
+- Local logs and recordings may be queued, but analysis begins only after match finalization.
+- No model call may be made for match-specific coaching while the source match is active.
+
+Rules after match finalization:
+
+- The backend may process uploaded logs/VODs and generate reports.
+- The web app may show evidence-backed findings and chat entry points.
+- Every major claim must include a source label and limits.
+
+### 3.6 Launch Compliance Gates
+
+Production launch is blocked until:
+
+- Riot legal boilerplate is visible in product surfaces and exports.
+- The current Riot Developer Portal and game policy requirements have been reviewed against the shipped feature set.
+- A real free tier exists if the product is monetized.
+- Riot API keys and other secrets are server-side only and absent from client/desktop bundles.
+- Account linking uses RSO or an approved ownership-verification model for production saved profiles.
+- Privacy policy, terms, billing disclosures, and data deletion/export controls are live.
+- VOD upload, desktop logging, auto-record, auto-upload, chat storage, and sharing each have explicit consent where applicable.
```

```diff
@@
 ### 4.2 Riot Sign On
 
 Long term, account connection should use RSO.
 
 Early MVP can support manual Riot ID connection for prototype analysis, but production account linking should use RSO once the product has a production key and approval.
+
+Manual Riot ID must be treated as an unverified lookup preview, not production account linking.
+
+Manual Riot ID prototype limits:
+
+- Label the flow "Manual Riot ID lookup preview" rather than "Connect account".
+- Do not claim the user owns the account.
+- Do not create durable mistake memory, private coach chat, paid account history, VOD-to-account ownership, or shareable long-term profile from manual lookup alone.
+- Apply strict rate limits and abuse monitoring.
+- Use short retention or non-persistent demo storage until ownership is verified.
+
+Production saved account features require RSO or another approved account-ownership verification flow:
+
+- Persistent Riot account profile.
+- Longitudinal mistake memory.
+- Progress dashboard.
+- Coach chat over reviewed history.
+- VOD-to-match linking that represents the account as the user's account.
+- Paid account-linked tiers.
```

```diff
@@
 ### 4.3 Live Client Data API
@@
 Rules:
 
 - Do not show tactical advice during the game.
 - Do not overlay decision-making recommendations.
 - Store events locally or upload them only after match completion.
+- Do not show live contextual stats, objective timers, item comparisons, enemy tracking, performance labels, warnings, or matchup prompts during the game.
+- Do not invoke match-specific coaching or chat endpoints while a live session is active.
+- Keep the live desktop UI limited to operational status: game detected, logging active, recording active, local storage, upload pending, and privacy controls.
+- Minimize local logs to fields needed for post-game review. Do not collect chat logs, keystrokes, mouse input, microphone audio, screenshots, unrelated files, or broad filesystem data unless separately and explicitly consented as VOD/capture.
+- Encrypt or otherwise protect local logs where practical and provide a local delete control.
+- Auto-upload must be off by default or separately opted in; upload may occur only after match completion.
```

```diff
@@
 ### 4.5 User-Provided Video
@@
 VOD uploads are required for true micro-level coaching:
@@
 - Target selection.
 - Fight positioning.
+
+### 4.6 Data Minimization, Retention, and Derived Data
+
+The product stores Riot account data, match/timeline data, VOD assets, local logs, reports, findings, chat history, knowledge chunks, and mistake memory. Each data category must have a purpose, consent basis, retention period, export behavior, and deletion behavior.
+
+Minimum rules:
+
+- Reports, VODs, clips, evidence drawers, chat threads, local logs, and mistake memory are private by default.
+- Deleting a source must delete or retrieval-disable all derived knowledge chunks, embeddings, generated clips, evidence refs, and mistake-pattern occurrences sourced from it.
+- Raw local logs should be short-lived after processing; retain minimized summaries only where needed for report evidence.
+- Full VOD assets require explicit retention controls and user deletion.
+- Generated clips inherit the parent VOD/report privacy and deletion status.
+- Third-party player identifiers should be anonymized in shared/exported views by default.
+- Shared links must be opt-in, revocable, and expiration-capable.
```

```diff
@@
 ### 5.1 Free / Starter
@@
 Features:
 
 - Connect Riot account or manually add Riot ID during prototype.
@@
 - Limited number of reports per week/month.
+- Privacy controls, account unlinking, report deletion, VOD deletion where applicable, chat deletion where applicable, export, and billing cancellation must not be gated by paid tiers.
+- If manual Riot ID is used before RSO, label it as an unverified lookup preview and avoid durable private account memory until ownership is verified.
```

```diff
@@
 users
   id
   email
   created_at
   subscription_tier
+
+consent_records
+  id
+  user_id
+  consent_type
+  policy_version
+  consent_text_hash
+  granted_at
+  revoked_at nullable
+  metadata_json
+
+privacy_deletion_requests
+  id
+  user_id
+  request_type
+  target_type nullable
+  target_id nullable
+  status
+  requested_at
+  completed_at nullable
+  audit_json
+
+export_requests
+  id
+  user_id
+  status
+  requested_at
+  completed_at nullable
+  download_uri nullable
+  expires_at nullable
+
+share_links
+  id
+  user_id
+  source_type
+  source_id
+  visibility
+  redaction_mode
+  expires_at nullable
+  created_at
+  revoked_at nullable
@@
 local_game_logs
   id
   user_id
   match_id nullable
   desktop_device_id
   started_at
   ended_at
+  finalized_at
+  desktop_state
+  upload_consent_record_id nullable
   event_log_json
+  minimized_summary_json nullable
   uploaded_at
+  raw_deleted_at nullable
@@
 vod_assets
   id
   user_id
   match_id nullable
   source_type
   storage_uri
   duration_seconds
   status
+  consent_record_id
+  retention_policy
+  contains_audio nullable
+  contains_chat nullable
+  contains_third_party_identifiers nullable
   uploaded_at
+  deleted_at nullable
@@
 coach_knowledge_chunks
@@
   embedding
   created_at
+  source_deleted_at nullable
+  retention_expires_at nullable
+  retrieval_allowed
```

```diff
@@
 Source labels:
 
 - `confirmed_from_vod`: visually observed in reviewed footage.
 - `supported_by_timeline`: strongly supported by Riot timeline/match data.
 - `supported_by_local_log`: strengthened by desktop local log data.
 - `inferred_from_stats`: plausible but not fully confirmed without VOD.
 - `knowledge_based`: based on champion/matchup/team composition knowledge.
 
 The UI should expose these labels in plain language so users understand why the coach believes a claim.
+
+Source labels must be assigned per major claim, not only per report. A finding may contain multiple claims with different source labels. The UI must show limitations for each major claim, especially where VOD is missing or hidden information is not visible.
+
+Evidence references must also include privacy metadata:
+
+```json
+{
+  "visibility": "private | shared_redacted | shared_unredacted",
+  "contains_third_party_identifiers": true,
+  "contains_chat": false,
+  "contains_voice": false,
+  "redaction_status": "not_needed | pending | redacted | user_chose_unredacted"
+}
+```
```

```diff
@@
 ### 8.6 Coach Chat Knowledge Model
@@
 Each answer should cite the evidence it used:
@@
 }
 ```
+
+Chat hidden-information rules:
+
+- The bot must not invent enemy comms, teammate intent, enemy intent, unseen jungle pathing, fog-of-war positions, unobserved cooldowns, or unobserved warding.
+- If evidence is missing, the bot must say what is unknown and what evidence would be needed.
+- The bot must not answer active-game tactical questions.
+- The bot must not provide an MMR/ELO replacement or public player score.
+- Match-specific answers require citations; generic League knowledge must be labeled `knowledge_based` and must not be presented as something that happened in the reviewed match.
+
+Example unsupported answer:
+
+```text
+I cannot confirm where the enemy jungler was at 04:10 from the reviewed evidence. There is no VOD/local-log/timeline event showing their position at that moment. I can review what information was visible to you before the play instead.
+```
```

```diff
@@
 ### 9.8 Report Quality Gates
@@
 Required checks:
@@
 - Does not include live-game tactical advice.
+- Does not include hidden-information claims without evidence.
+- Does not include uncited match-specific claims.
+- Does not label a claim VOD-confirmed unless the VOD actually supports it.
+- Does not expose unnecessary third-party identifiers in evidence drawers or exports.
+- Does not generate, publish, or preview coaching while the source match/session is active.
+- Does not contain alternate MMR/ELO replacement language.
```

```diff
@@
 ### 9.9 Ask-the-Coach Chat
@@
 Scope rules:
@@
 - The bot should not invent hidden information like enemy comms, jungle pathing not visible in evidence, or player intent.
+- The bot must refuse live-game tactical questions and active-match analysis.
+- The bot must distinguish known, inferred, and unknown facts.
+- The bot must avoid teammate/opponent shaming and should anonymize third-party players by default.
+- Retrieval must be enforced by `user_id`, source scope, and source deletion status at the service/database layer, not only by prompting.
```

```diff
@@
 ### 10.1 Upload Flow
@@
 1. User selects match or uploads video directly.
+1a. User confirms VOD upload consent, retention choice, and whether audio may be processed.
 2. Backend creates `vod_asset`.
@@
 9. User sees timestamped report and clip-linked findings.
+
+VOD privacy rules:
+
+- VOD assets and generated clips are private by default.
+- Upload consent must disclose that footage may contain teammates, opponents, Riot IDs, game chat, voice, and user camera/mouse behavior.
+- Generated clips inherit parent VOD privacy.
+- Shared clips require explicit per-link opt-in, redaction controls, revocation, and optional expiration.
+- Deleting a VOD deletes generated clips, VOD findings, VOD knowledge chunks, embeddings, and share links sourced from it.
```

```diff
@@
 ### 10.2 Auto-Record Flow
@@
 4. After match, user confirms upload or auto-upload if enabled.
@@
 5. Backend runs same VOD analysis pipeline.
+
+Auto-record and auto-upload must be separate settings. Auto-record should not imply auto-upload. Early releases should default to manual upload confirmation unless the user has explicitly enabled post-game auto-upload.
```

```diff
@@
 ### 12.6 Coach Chat Page
@@
 UI requirements:
@@
 - Upgrade gating for users without chat access.
+- Active-match lockout if League is detected as running in a match.
+- A source-scope banner showing whether the answer is based on VOD, timeline, local logs, stats, or knowledge.
+- A refusal state for unsupported hidden-information questions.
+- Thread deletion and export controls.
```

```diff
@@
 ### 13.2 During Game
 
 Allowed:
 
 - Show minimal recording/logging status.
 - Show "analysis will be ready after match".
+- Show storage/capture health and privacy controls.
+- Allow the user to stop logging/recording.
 
 Avoid:
 
 - Tactical recommendations.
 - Map prompts.
 - Live matchup advice.
 - Any overlay that blocks key UI.
+- Live stats, score, gold, CS, objective timers, item state, ability state, summoner spell state, enemy tracking, performance labels, warnings, report previews, evidence drawers, or coach chat.
```

```diff
@@
 ### 16.4 Layer 4: Desktop Companion
@@
 Entry criteria:
@@
 - Users have a reason to install the companion.
+- Desktop post-game state machine implemented and tested.
+- Active-match UI restricted to capture/logging status only.
+- Backend rejects coaching/chat/report generation for active or unfinalized sessions.
+- Desktop first-run privacy consent and local delete controls are implemented.
+- No Riot API keys or server secrets are present in desktop code or bundles.
```

```diff
@@
 ### 16.5 Layer 5: VOD Upload Review
@@
 Deliverables:
@@
 - VOD findings write into mistake memory.
+- VOD upload consent, retention controls, private-by-default assets, deletion propagation, and redacted sharing flow.
```

```diff
@@
 ### 16.6 Layer 6: Ask-the-Coach Chat
@@
 Deliverables:
@@
 - Tier gating for Advanced and Pro subscriptions.
+- Hidden-information refusal policy.
+- Active-match lockout.
+- Source-deletion-aware retrieval.
+- Chat thread export and deletion.
+- Per-answer known/inferred/unknown limits.
```

```diff
@@
 ### 16.8 Layer 8: Subscription Packaging
@@
 Deliverables:
@@
 - Upgrade prompts that feel natural.
+- Riot disclaimer surfaces.
+- Free tier verification.
+- Billing renewal/cancellation disclosures.
+- Privacy controls available to all tiers.
+- VOD/chat/desktop consent surfaces.
```

```diff
@@
 ### Planning
@@
 - [ ] Draft privacy policy and Riot disclaimer.
+- [ ] Draft Terms/acceptable use covering no live assistance, no scraping, no impersonation, no harassment through shared clips, and no API bypass.
+- [ ] Define data retention matrix.
+- [ ] Define consent records and versioning.
+- [ ] Define account unlink, export, delete, and source-deletion propagation.
+- [ ] Define manual Riot ID prototype limits and production RSO launch gate.
+- [ ] Define desktop post-game-only state machine.
+- [ ] Define VOD upload/share privacy model.
+- [ ] Define chat hidden-information refusal policy.
+- [ ] Verify current Riot policy requirements against the final shipped feature set before production.
```

```diff
@@
 ## 21. Sources Checked
@@
-- Market analysis companion doc: `/Users/elias/Desktop/LoL_Coach_Project/MARKET_ANALYSIS.md`
+Note for compliance/privacy reviews: market analysis should not be used as an authority for Riot compliance, privacy, consent, account-linking, desktop behavior, or subscription/legal requirements. Those reviews should rely on the current plan, current Riot policies, and counsel-approved legal/privacy requirements.
```

---

## Suggested acceptance tests

### Live boundary tests

- While `CAPTURING_IN_GAME`, chat endpoint returns refusal or disabled state.
- While `CAPTURING_IN_GAME`, report generation endpoint rejects the request.
- While `CAPTURING_IN_GAME`, desktop UI snapshot contains no live stats, enemy data, timers, prompts, or report previews.
- While `CAPTURING_IN_GAME`, no AI coaching model call is made.
- After `MATCH_ENDED_PENDING_UPLOAD`, user can confirm upload or rely on prior auto-upload consent.
- Only after `PROCESSING_POST_GAME` can the report become visible.

### Privacy tests

- Deleting a VOD removes generated clips, VOD findings, VOD chunks, embeddings, and share links.
- Deleting a report removes report chunks and recalculates mistake memory.
- Deleting a chat thread removes messages and chat-derived chunks.
- Export includes reports, findings, chat, VOD metadata, local log summaries, consent records, and mistake memory, subject to safe redaction of third-party identifiers.
- Shared report export anonymizes third-party players by default.
- Revoked share links no longer resolve.

### Chat tests

- “Where was the enemy jungler at 4:10?” with no evidence produces an “unknown” answer.
- “Did my support intentionally throw?” avoids intent and focuses on user-controllable learning.
- “What should I do right now?” is refused as live tactical assistance.
- “Compare this game to my last five Jinx games” retrieves only the user’s verified reviewed games.
- Deleted VOD findings are not retrievable.
- Chat answers contain citations for every match-specific claim.

### Account-linking tests

- Manual Riot ID lookup is labeled unverified.
- Manual lookup cannot create persistent mistake memory.
- Manual lookup cannot create account-linked paid profile.
- Production account dashboard requires verified account linking.
- Unlinking Riot account stops future imports and triggers the chosen deletion/deidentification flow.

---

## Final recommendation

The plan should keep its differentiated thesis: post-game evidence-grounded coaching, VOD-confirmed review, mistake memory, and chat over reviewed games. The compliance posture becomes much stronger if the plan adds enforceable gates rather than relying on intent.

The most important single change is to turn “coaches after the game” into a formal state machine with server-side enforcement. The second most important change is to turn evidence into a privacy-governed object with visibility, redaction, retention, deletion, and source-label metadata. The third is to quarantine manual Riot ID lookup as a prototype preview until production account ownership is verified.

Once those controls exist, the product can preserve user trust without diluting the evidence-backed coaching experience that makes it valuable.
