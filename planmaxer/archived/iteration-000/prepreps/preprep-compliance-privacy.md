# Pre-Prep: Riot Compliance, Privacy, Consent, And Trust Boundaries

Use this prompt after receiving `planmaxer/active/reviews/review-compliance-privacy.md` or an equivalent reviewer response.

## Step 1: Pre-Prep Research

Read these files in order:

1. `AGENTS.md`
2. `PLAN.md`
3. `planmaxer/active/handoffs/handoff-compliance-privacy.md`
4. The reviewer response for this domain

Build a precise mental model of the current plan before editing. Pay special attention to:

- Riot compliance boundary, post-game state machine, manual lookup limits, RSO requirement, VOD/replay consent, deletion propagation, chat retrieval filters, and non-paywalled privacy rights.
- Any future native/local capture language that could imply live advice.
- Launch gates that require current official Riot policy review.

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

- Any live tactical prompt, live contextual stat, report preview, active-match chat, or hidden-information claim.
- Any manual lookup path that creates durable ownership-bound features.
- Any API key, signed URL, server secret, VOD link, or chat content leakage risk.
- Any source deletion that fails to disable downstream retrieval.
- Any privacy or billing right gated by subscription.

Make small targeted corrections.

## Step 4: Sync Pass

Update adjacent references in `PLAN.md` if your edits changed names, layers, schemas, states, tiers, entry criteria, open questions, or immediate next steps. Keep terminology consistent across product, architecture, data model, UX, and roadmap sections.

Do not modify Planmaxer artifacts during integration except to leave reviewer output in `planmaxer/active/reviews/` if needed.
