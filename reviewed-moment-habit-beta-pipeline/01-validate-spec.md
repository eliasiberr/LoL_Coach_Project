# Reviewed Moment + Habit Beta - Validate Existing Spec

## Freshness Guard - 2026-05-08

This is a historical pipeline handoff. The repo is no longer greenfield: web/API/worker/replay-renderer code, tests, Beads, and plan-hub prompts now exist. Do not execute this as the current state unless the user explicitly asks to restart this older pipeline. For active work, use the whole-product plan-hub prompts and the Batch 12 `audit-fix` lane.

## First Action

No skill invocation for this step. This is a manual validation/editing pass over the existing plan-as-spec.

## Your Mission

Validate `PLAN.md` as Source of Truth #1 for the Reviewed Moment + Habit Beta. The output is a precise implementation spec plus architecture companion that preserves the full Layer 0-5 scope from `PLAN.md` while making every requirement testable and bead-ready.

Write:

- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-architecture.md`

## Source Documents

Read in this order:

1. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - project rules, stack, Riot compliance, no-deletion policy - READ FULLY
2. `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - authoritative source plan - READ FULLY
3. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/product-wedge-and-roadmap-report.md` - beta wedge quality reference - SKIM FOR CHECKS
4. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/evidence_spine_compliance_review_report.md` - evidence/compliance quality reference - SKIM FOR CHECKS
5. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/coaching_engine_quality_review_report.md` - coaching quality reference - SKIM FOR CHECKS
6. `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/replay_rendering_ops_review_report.md` - replay/VOD ops quality reference - SKIM FOR CHECKS

## Cardinal Rule: Zero Scope Drift

If it is in `PLAN.md`, it gets represented in the spec. No exceptions. You may improve HOW the plan is expressed, resequence WHEN slices are built, or strengthen ambiguous wording. You may never reduce WHAT the plan requires.

Layers are execution order, not importance tiers. Every Layer 0-5 requirement needed for the Reviewed Moment + Habit Beta must be carried into the spec with equivalent depth.

## Key Context From Codebase Research

- Historical note: when this handoff was generated, the repo was greenfield. That is no longer true; verify live state before using any codebase assumptions from this file.
- `PLAN.md` explicitly says the immediate next step is turning the plan into a concrete technical spec for the Reviewed Moment + Habit Beta path across Layers 0, 1, 2, 2.5a, 3A, 3B, 3.5, 4, and 5.
- The stack is already chosen: Next.js App Router and pnpm for web/packages; Python FastAPI, SQLAlchemy, Alembic, Pydantic, uv, Redis-backed workers, Supabase Postgres, S3-compatible object storage, Railway where feasible, and direct OpenAI Responses API with Structured Outputs.
- The core data contract centers on raw source snapshots -> normalized facts -> derived metrics -> evidence items -> coaching claims/findings -> reports, mistake memory, and chat chunks.
- Replay rendering is backend/server-side selected-window infrastructure, not a desktop app and not a user-managed conversion workflow.

## Step-by-Step Workflow

### Step 0: Read Before Editing

Read the source documents above. Build an inventory of every Layer 0-5 capability in `PLAN.md`, including the split Layer 2.5a/2.5b, Layer 3A/3B, and Layer 3.5 details.

### Step 1: Create the Spec

Create `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md` with stable requirement IDs. Use a readable ID scheme such as:

- `BETA-FND-*` for repo/scaffold/foundation
- `BETA-EVD-*` for evidence spine, claim labels, deletion, and privacy
- `BETA-RIOT-*` for Riot identity/import/manual preview
- `BETA-COACH-*` for Coach Card, generation, quality gates, and habits
- `BETA-UX-*` for web app flows and first-screen hierarchy
- `BETA-VOD-*` for selected-window VOD, replay assets, render jobs, failure states, and alignment
- `BETA-MEM-*` for mistake memory and habit attempts
- `BETA-BILL-*` for entitlements, review-unit holds, credits, and Stripe
- `BETA-CHAT-*` for controlled reviewed-moment follow-up if included in the Layer 0-5 beta surface
- `BETA-OPS-*` for jobs, workers, deployment, telemetry, data retention, and launch gates

Every requirement needs explicit acceptance criteria. Avoid vague language such as "handle appropriately"; name the states, tables, API behavior, UI behavior, validator behavior, and failure behavior.

### Step 2: Create the Architecture Companion

Create `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-architecture.md` with:

- Monorepo structure to scaffold only for layers being built.
- Web/API/workers/replay-renderer boundaries.
- Database schema groups and migration ordering.
- Evidence spine and source lifecycle.
- Riot API route handling, manual preview limits, and ownership verification gates.
- Coach Card generation pipeline and quality validators.
- VOD/replay selected-window states, leases, object storage, alignment, failure codes, and deletion propagation.
- Entitlement/credit hold/release/consume flow.
- Testing and observability strategy summary.

### Step 3: Verify Output

Check:

- [ ] Spec and architecture files exist at the manifest paths.
- [ ] Every Layer 0-5 deliverable from `PLAN.md` Section 16 appears in the spec.
- [ ] Section 17 checklist items relevant to Layers 0-5 appear as requirements, launch gates, or explicit implementation tasks.
- [ ] Manual Riot ID preview cannot unlock ownership-dependent features.
- [ ] `.rofl` is always treated as replay input requiring server-side rendering into video.
- [ ] No native/local capture implementation appears before Layer 8 entry criteria.
- [ ] Every major coaching claim path includes evidence refs, source labels, confidence, known/inferred/unknown limits, and compatibility validation.

### Step 4: Follow-Up Pass

Re-read the spec and architecture with fresh eyes. Open `PLAN.md` Sections 2, 7, 8, 9, 10, 12, 14, 16, 17, and 19 and prove each central contract appears in the new spec:

- Does the `EvidenceItem` / `ClaimEvidenceRef` / `CoachingClaim` / `CoachingFinding` / `ReportEnvelope` / `QualityCheck` family appear as explicit schema requirements?
- Does the architecture distinguish `replay_assets`, `replay_render_jobs`, `vod_assets`, `vod_analysis_jobs`, selected segments, rendered assets, fallback uploads, checksums, and signed URL revocation?
- Does the UX spec enforce Review a Game -> Riot account lookup/link -> eligible ranked ADC match -> selected review window -> Coach Card -> Current Habit?
- Does the coaching spec block timeline-only claims about wave state, spacing, target selection, mechanics, cooldown trading, camera/map awareness, intent, comms, and hidden enemy information?
- Does the deletion model synchronously disable retrieval/share/model context before asynchronous cleanup?
- Does the billing model keep privacy/export/delete rights available to all tiers?

### Step 5: Scope-Preservation Check

Enumerate every feature, subsystem, and layer deliverable in `PLAN.md`. For each one, mark its spec requirement ID. If any item has no ID, the spec is incomplete. Scan the output for language implying a requirement will not be implemented within this pipeline. Remove such language and replace it with concrete sequencing, requirements, or entry criteria.

## Key Reminders

- `PLAN.md` is authoritative.
- The beta is web-first and post-game-only.
- The first product memory should be one Coach Card and one habit, not a dashboard.
- VOD proof is selected-window first.
- Replay rendering is server-side.
- Manual lookup is an unverified preview.
- Source deletion affects evidence, claims, reports, memory, chat chunks, embeddings, clips, model artifacts, share links, and signed URLs.
- Zero scope drift: every Layer 0-5 plan requirement must be represented.
