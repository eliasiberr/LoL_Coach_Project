# Reviewed Moment + Habit Beta - Optimize Spec

## Your Mission

Perform a comprehensive fresh-eyes audit of the spec and architecture created in step 01. You are improving documents, not writing product code. Your job is to make Source of Truth #1 precise enough that test authors and implementation agents can work without reinterpreting `PLAN.md`.

## What To Read

Target documents:

- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md` - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-architecture.md` - READ FULLY

Verify against:

- `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - authoritative source - READ TARGETED SECTIONS FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - constraints - SKIM
- `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/evidence_spine_compliance_review_report.md` - evidence/privacy check - SKIM
- `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/coaching_engine_quality_review_report.md` - coaching gate check - SKIM
- `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/replay_rendering_ops_review_report.md` - replay/VOD check - SKIM

## Think Independently

Audit these dimensions:

1. Product wedge: the first successful flow must be one reviewed moment, one Coach Card, one positive behavior, one next-game habit, and Current Habit routing.
2. Layer discipline: Layers 0-5 must be complete enough for beta; Layer 8 native capture, Layer 9 full VOD, Layer 10 full chat, and Layer 11 automation must stay gated.
3. Evidence spine: raw snapshots, normalized facts, derived metrics, evidence items, claims, findings, reports, memory, and chat chunks must not collapse into model prose.
4. Claim compatibility: timeline-only, replay-world VOD, uploaded player-POV video, local logs, stats, and knowledge must have distinct support labels and validator outcomes.
5. Riot compliance: no live tactical help, no active-match retrieval/model calls, no MMR/ELO replacement, no secrets in frontend/native code.
6. Manual lookup: unverified manual Riot ID cannot create durable memory, ownership, private chat, VOD ownership, paid account history, or shareable profiles.
7. Replay/VOD: users upload/select `.rofl`; backend render workers handle playback/rendering. Fallback upload is optional for selected-window cases.
8. Privacy/deletion: source lifecycle and deletion propagation must cover derived evidence, chunks, embeddings, clips, reports, model artifacts, share links, signed URLs, and memory.
9. Entitlements: paid gates cannot make the first useful habit feel withheld and cannot gate privacy/export/delete rights.
10. Verification readiness: each requirement needs acceptance criteria concrete enough for TDD mapping.

## Scope Drift Detection

This is blocking. Search the target documents for language that implies a `PLAN.md` requirement has been cut, weakened, or indefinitely delayed. Then enumerate every Layer 0-5 deliverable in `PLAN.md` Section 16 and Section 17 and verify coverage in the spec.

Drift checklist:

- [ ] Every `PLAN.md` Layer 0 deliverable maps to requirement IDs.
- [ ] Every `PLAN.md` Layer 1 deliverable maps to requirement IDs.
- [ ] Every `PLAN.md` Layer 2 deliverable maps to requirement IDs.
- [ ] Layer 2.5a internal scaffolding and Current Habit shell are present without leading with paid UX.
- [ ] Layer 3A selected-window VOD contract is present independently from render-host success.
- [ ] Layer 3B replay render canary has patch, environment, capability, lease, heartbeat, failure, fallback, and alignment requirements.
- [ ] Layer 3.5 visible packaging copy is gated on real VOD states.
- [ ] Layer 4 habit attempts and mistake memory eligibility rules are present.
- [ ] Layer 5 subscription, credit, refund/restoration, and privacy rights are present.
- [ ] No source lifecycle or claim/evidence model requirement was reduced to prose-only behavior.

## Step-by-Step Workflow

1. Read the target spec and architecture fully.
2. Build a coverage matrix: `PLAN.md` Section 16 + relevant Section 17 checklist item -> spec requirement ID -> architecture section.
3. Fix missing IDs, vague acceptance criteria, inconsistent terminology, or untestable behavior.
4. Cross-check key data models and state machines against `PLAN.md` Sections 8, 10, and 14.
5. Cross-check UX against `PLAN.md` Section 12 and Section 13.
6. Cross-check quality gates against `PLAN.md` Section 19.
7. Re-run the scope drift detection above.

## Follow-Up Pass

After fixes, re-open:

- `PLAN.md` around Sections 8.2, 9.8, 10.0, 14.4.1, 16, and 19.
- `planmaxer/active/reviews/replay_rendering_ops_review_report.md` Sections 3, 7, and 8.
- `planmaxer/active/reviews/evidence_spine_compliance_review_report.md` Sections 1, 4, 5, and 9.

Ask:

- Would a database engineer know which tables, fields, enums, indexes, and constraints belong in Layer 0 versus later layers?
- Would a web engineer know exactly what is above the fold on Coach Card and Current Habit screens?
- Would a backend engineer know which states block report generation and chat retrieval?
- Would a worker engineer know when a render failure restores a review unit and when partial/limited results can be accepted?
- Would a test engineer be able to write a failing test for every requirement without asking product clarifications?

Fix anything that fails those questions.
