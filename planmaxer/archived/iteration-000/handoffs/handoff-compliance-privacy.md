# Handoff: Riot Compliance, Privacy, Consent, And Trust Boundaries

## Expert Framing

You are a product counsel minded compliance architect for gaming SaaS, privacy-sensitive AI products, and developer-platform policy risk. You are not giving legal advice, but you know how to convert policy constraints into product, data, state-machine, consent, deletion, and launch gates that engineers can actually enforce.

Review only this canonical source:

- `PLAN.md`

Treat `PLAN.md` as the source of truth. If current Riot policy or RSO details are needed, cite that this must be verified against official Riot documentation before launch rather than relying on memory.

## Mission

ULTRATHINK and be meticulous. Your job is to harden the plan against trust, privacy, deletion, billing, account-linking, and live-assistance drift. The product should be unmistakably post-game coaching, not a live decision assistant, hidden-information tool, or data-hoarding replay service.

The central compliance thesis is:

> The app coaches after the game. It does not dictate live decisions during the game.

Make that boundary enforceable across UI, API, workers, chat retrieval, optional future native capture, model calls, and data retention.

## User Beliefs To Engage With

- Post-game coaching, match history analysis, and optional VOD review are the approved product direction.
- Live tactical calls, hidden-information guesses, enemy tracking, alternate MMR/ELO systems, and active-match report/chat previews are forbidden.
- Manual Riot ID lookup is acceptable only as an unverified prototype preview and must not create durable private account-linked features.
- Production saved profiles need RSO or another approved ownership-verification flow.
- Privacy rights, unlinking, deletion, export, billing cancellation, and share revocation must not be gated by paid tiers.

Challenge any weak assumptions, especially around RSO timing, manual lookup, VOD consent, `.rofl` rendering, share links, chat storage, and optional native capture.

## Essential Context

`PLAN.md` defines:

- Riot compliance guardrails and launch gates.
- A post-game state machine for any future native/local capture.
- Server-side replay rendering for uploaded `.rofl` files.
- Explicit VOD/replay consent, retention, private object storage, generated clips, redacted sharing, revocable links, and deletion propagation.
- Evidence-grounded chat with scope-first retrieval and active-match lockout.
- Manual Riot ID prototype limits and production RSO requirement.

## Tensions To Resolve

### 1. Useful Prototype Vs Account Ownership Claims

Manual Riot ID lookup is attractive for fast onboarding, but persistent memory, paid history, private chat, and VOD-to-account ownership require verification. Decide whether the plan draws the line sharply enough.

Stress test: a user manually enters a famous player's Riot ID. What features must remain unavailable or clearly labeled?

### 2. Post-Game Boundary Vs Future Native Capture Drift

The plan defers native capture but documents it in detail. Decide whether the state machine, forbidden live UX list, and backend lockouts are strong enough to prevent later product drift.

Stress test: during `CAPTURING_IN_GAME`, a future native app has local events and a paired web session. What calls, retrieval paths, and UI routes must fail closed?

### 3. Replay Rendering And VOD Consent Vs User Trust

Server-side `.rofl` rendering and VOD analysis can involve third-party Riot IDs, chat, audio, mouse/camera behavior, generated clips, and model providers. Decide whether consent, retention, redaction, and share controls are explicit enough.

Stress test: a user deletes a replay/VOD. What derived artifacts must disappear or become unretrievable, and how is that audited?

### 4. Evidence-Grounded Chat Vs Privacy Leakage

Chat retrieval is powerful but risky. Decide whether the scope resolver, `user_id` filtering, source-status checks, and deletion-aware chunks are sufficient.

Stress test: a user asks a broad cross-match question; another user's similar chunk exists. What prevents cross-user leakage?

### 5. Monetization Vs Required Free Tier And Rights

Riot policy and user trust both require a meaningful free tier and non-paywalled rights. Decide whether the tier plan keeps basic coaching, privacy, billing, export, deletion, and revocation accessible enough.

Stress test: a churned or free user wants to delete VODs, revoke links, export data, and cancel billing.

## What I Do Not Want

- Do not propose live decision assistance, live match stats, objective timers, enemy tracking, or soft tactical nudges.
- Do not make Riot API keys, signed URLs, server secrets, chat content, or raw VOD links visible in frontend/native logs or bundles.
- Do not rely on prompting alone for compliance; use backend state, route checks, and retrieval filters.
- Do not treat consent as a single checkbox covering every future data use.
- Do not let generated clips, embeddings, memory occurrences, or share links outlive deleted sources.

## What I Do Want

Deliver a review with:

- A launch-gate checklist for Riot/compliance/privacy risks.
- A stricter post-game enforcement model if needed.
- Manual lookup vs verified account-linking rules.
- VOD/replay consent, retention, sharing, deletion, and model-provider risk review.
- Chat and retrieval privacy threat model.
- Concrete edits to `PLAN.md` expressed in git-diff style or section-by-section replacement language.
- At least five questions I am not asking but should be asking.

## Context Docs To Attach

Attach:

- `PLAN.md`

If you are running as a native coding agent, write your complete response to:

- `planmaxer/active/reviews/review-compliance-privacy.md`

Do not modify `PLAN.md` directly.
