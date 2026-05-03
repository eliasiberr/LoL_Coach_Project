# Pre-Prep: Product Wedge And Roadmap

Use this prompt after receiving `planmaxer/active/reviews/review-product-wedge.md` or an equivalent reviewer response.

## Step 1: Pre-Prep Research

Read these files in order:

1. `AGENTS.md`
2. `PLAN.md`
3. `planmaxer/active/handoffs/handoff-product-wedge.md`
4. The reviewer response for this domain

Build a precise mental model of the current plan before editing. Pay special attention to:

- The reviewed-moment first loop.
- The layer order through monetized beta.
- The explicit rejection of dashboards, live overlays, broad chat, and desktop-first capture.
- How Free Coach Memo, Core Coach, VOD Review Pass, and Pro Review Credits map to user jobs.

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

- Any layer ordering contradictions.
- Any place where dashboards, reports, chat, role expansion, or billing compete with the reviewed-moment loop.
- Any promise that implies VOD precision before `.rofl` rendering or fallback video exists.
- Any tier that withholds basic dignity, privacy, or a useful first habit.
- Any copy that sounds like live coaching, scouting, overlay tooling, or generic stat-card software.

Make small targeted corrections.

## Step 4: Sync Pass

Update adjacent references in `PLAN.md` if your edits changed names, layers, schemas, states, tiers, entry criteria, open questions, or immediate next steps. Keep terminology consistent across product, architecture, data model, UX, and roadmap sections.

Do not modify Planmaxer artifacts during integration except to leave reviewer output in `planmaxer/active/reviews/` if needed.
