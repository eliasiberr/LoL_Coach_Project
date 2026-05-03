# Pre-Prep: UX, Entitlements, Pricing, And Conversion Moments

Use this prompt after receiving `planmaxer/active/reviews/review-ux-monetization.md` or an equivalent reviewer response.

## Step 1: Pre-Prep Research

Read these files in order:

1. `AGENTS.md`
2. `PLAN.md`
3. `planmaxer/active/handoffs/handoff-ux-monetization.md`
4. The reviewer response for this domain

Build a precise mental model of the current plan before editing. Pay special attention to:

- First-run flow, Coach Card hierarchy, Current Habit shell, VOD/replay upload and render status, evidence disclosure, upgrade copy, credit policy, and refund/partial-result behavior.
- The requirement that the app feel like a coach notebook, not a dashboard.
- How each tier sells better evidence, continuity, or processing capacity.

## Step 2: Feedback Integration

Paste reviewer feedback here:

```md
<INSERT REVIEWER RESPONSE HERE>
```

Classify each recommendation as `accept`, `accept with changes`, `defer`, or `reject`, and briefly explain why. Then update only the portions of `PLAN.md` owned by this domain unless a recommendation clearly requires a coordinated cross-domain edit.

Preserve these invariants:

- `PLAN.md` remains the canonical source of truth.
- The product remains web-first and post-game only.
- Server-side `.rofl` replay rendering remains the early VOD evidence path.
- Native/local capture stays deferred until its entry criteria are met.
- Major coaching claims keep evidence refs, source labels, confidence, and known/inferred/unknown limits.
- Privacy, deletion, export, unlinking, cancellation, and share revocation remain available regardless of tier.

When editing, write the plan as if the improved version had always been the plan. Do not add changelog language.

## Step 3: Fresh-Eyes Optimization

Re-read the edited `PLAN.md` and check for:

- Any first screen that behaves like a landing page or generic dashboard.
- Any upgrade prompt that hides uncertainty or missing evidence.
- Any credit behavior that charges for failed technical jobs.
- Any VOD/replay flow that asks users to manually convert or record replays.
- Any report UI that fails the 90-second tilted-player test.

Make small targeted corrections.

## Step 4: Sync Pass

Update adjacent references in `PLAN.md` if your edits changed names, layers, schemas, states, tiers, entry criteria, open questions, or immediate next steps. Keep terminology consistent across product, architecture, data model, UX, and roadmap sections.

Do not modify Planmaxer artifacts during integration except to leave reviewer output in `planmaxer/active/reviews/` if needed.
