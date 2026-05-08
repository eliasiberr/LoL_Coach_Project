# Holistic Pass Prompt: Unify PLAN.md After Review Integration

## Freshness Guard - 2026-05-08

Before editing `PLAN.md`, read the current implemented repo state and Batch 12 audit-fix context. The project is no longer docs-only: web/API/worker/replay-renderer code and tests exist, and `lol-coach-product-pipeline/audit-report-batch-12.md` currently reports `CRITICAL_GAPS`. Do not use old handoff wording that assumes no code or Phase 0a as current truth.

Run this after one or more domain reviews have been integrated through the matching pre-prep prompts.

## Mission

ULTRATHINK and perform a cross-plan coherence pass over the AI League of Legends Coach plan. The goal is not to rewrite the plan for style. The goal is to make `PLAN.md` internally consistent, implementable, layer-gated, and faithful to the value thesis:

> A web-first post-game coach that finds one reviewed moment, grounds it in evidence, highlights one positive behavior, gives one next-game habit, and remembers whether that habit improves.

## Step 1: Deep Read

Read, in this order:

1. `AGENTS.md`
2. `PLAN.md`
3. All current handoffs in `planmaxer/active/handoffs/`
4. All integrated reviewer notes, if any exist in `planmaxer/active/reviews/`
5. `/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/audit-report-batch-12.md` and `docs/plan-hub/status/lol-coach-product.yaml`

Build a full mental model of:

- Web-first reviewed-moment product wedge.
- Riot post-game-only compliance boundary.
- `.rofl` replay rendering as server-side backend infrastructure.
- Evidence spine and claim-level evidence discipline.
- Data model layer gating.
- VOD pipeline and render-worker failure states.
- Coaching generation, quality gates, mistake memory, and scoped chat.
- Subscription packaging and privacy rights.

## Step 2: Cross-Plan Improvement

With fresh eyes, scan `PLAN.md` for:

- Contradictions between sections.
- Inconsistent terminology.
- Layer violations, especially native/local capture or full-game VOD appearing too early.
- Source-label inconsistencies.
- Places where the plan says "reviewed moment first" but then designs a dashboard-first flow.
- Evidence claims that lack schema or quality-gate enforcement.
- Privacy/deletion rules that mention one artifact type but omit derived artifacts.
- Chat retrieval rules that are stated in prose but not enforceable through data/service filters.
- Replay rendering rules that shift normal burden back onto the user.
- Paid packaging that might gate basic privacy, deletion, export, or a real first habit.
- Open questions that are actually settled elsewhere.
- ADRs that no longer match layer plans or checklist items.

Make small targeted edits only. Do not create a parallel plan. Do not delete files.

## Step 3: Architectural Coherence

Ask:

- Does every component directly support reviewed moments, evidence, habits, VOD proof, memory, or scoped follow-up?
- Are broad dashboards, exports, native capture, full-game VOD, and full chat clearly later than the first reviewed-moment loop?
- Is complexity allocated to the backend evidence/worker systems rather than the user?
- Is the source-of-truth boundary clear between raw inputs, normalized facts, evidence, findings, reports, memory, and chat chunks?
- Are production launch gates specific enough for Riot compliance, privacy, retention, and account ownership?
- Are Layer 0-5 enough to build a coherent beta without accidentally implementing Layers 8-11?

Fix issues with local edits and sync related sections.

## Step 4: Sync

After edits, update these sections if affected:

- Section 16: MVP Build Layers.
- Section 17: Initial Implementation Checklist.
- Section 18: Settled Decisions And Open Questions.
- Section 19: Quality Bar.
- Section 20: Product Value Thesis.
- Section 22: Immediate Next Step.

Run targeted searches to catch stale terms, including legacy branch-name wording:

```bash
rg -n "native|local capture|full-game|\\.rofl|source_label|confirmed_from_vod|supported_by_timeline|inferred_from_stats|limited_data|manual Riot ID|chat|retrieval|delete|deletion|credit|habit|dashboard" PLAN.md
```

If you find legacy branch-name wording anywhere in code or docs, treat it as a bug and fix it to the project-appropriate wording.

## Step 5: Verification

Before finishing:

- Run `git diff -- PLAN.md` and review every edit.
- Run a repo-wide scan for legacy branch-name wording and fix any project-branch wording issues if present.
- If Beads exists, do not modify issue state unless the user asked.
- Do not run destructive cleanup commands.

Final response should summarize:

- What inconsistencies were fixed.
- Which sections changed.
- Any residual open questions that still need user/product decisions.
