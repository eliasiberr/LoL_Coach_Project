# Holistic Pass: Cross-Plan Coherence After Review Integration

Run this prompt after one or more domain reviews have been integrated into `PLAN.md`.

## Step 1: Deep Read

Read these files in order:

1. `AGENTS.md`
2. `PLAN.md` cover to cover
3. Any reviewer responses in `planmaxer/active/reviews/` that were integrated in this iteration

Build a complete model of the plan before editing. `PLAN.md` is the source of truth.

## Step 2: Cross-Plan Improvement

With fresh eyes, look for contradictions or drift across the whole plan:

- The product promise says reviewed moment first, but a section implies dashboard/report breadth first.
- The roadmap says server-side `.rofl` rendering early, but a UX or backend section implies desktop/native capture is required.
- Timeline-supported findings are allowed, but a schema, UI, or quality gate implies unsupported visual certainty.
- Chat is scoped to reviewed evidence, but a UX/API section implies generic League Q&A.
- Manual Riot ID lookup is a prototype preview, but another section implies durable ownership-linked history.
- Privacy/deletion rights are universal, but tier or billing language implies gated controls.
- Reports, findings, evidence items, VOD observations, memory patterns, and chat chunks use inconsistent terminology.
- Layer 0-5 deliverables no longer match the source-of-truth layer descriptions.
- Open questions have become settled decisions, or settled decisions still appear as undecided.

Fix each issue with small targeted edits. Do not rewrite the plan wholesale.

## Step 3: Architectural Coherence

Ask:

- Does every major component serve the reviewed-moment coaching loop?
- Are raw inputs, derived metrics, evidence, findings, reports, memory, and chat clearly separated?
- Are replay render jobs separate from VOD analysis jobs everywhere?
- Are state machines and failure codes specific enough to prevent fake analysis, credit loss, or privacy drift?
- Are quality gates stated at the right level: schema, worker, API, retrieval, UI, and prompt?
- Are future features layer-gated instead of leaking into the MVP?

Make the plan internally consistent and stricter where needed.

## Step 4: Product Coherence

Check the first 90 seconds of the user experience in the plan:

- Start review.
- Import/select ranked ADC match.
- See data receipt and evidence limits.
- See one Coach Card.
- Understand one decisive moment.
- See one positive behavior.
- Leave with one next-game habit.
- Optionally upload `.rofl` for visual confirmation.

If any section makes this path less central, correct it.

## Step 5: Sync

Update related references in `PLAN.md` after each fix:

- Section names and layer references.
- Data model table lists.
- ADRs.
- MVP build layers.
- Implementation checklist.
- Settled decisions and open questions.
- Immediate next step.

Write final prose as if the corrected plan had always been the plan. Do not add changelog language.
