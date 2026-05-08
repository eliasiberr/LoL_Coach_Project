# Reviewed Moment + Habit Beta - Create TDD

## First Action

Invoke the `/spec-to-tdd` skill.

## Your Mission

Create Source of Truth #2: a comprehensive TDD specification and bootstrap document for the Reviewed Moment + Habit Beta. The TDD must map every spec requirement to executable or clearly scoped tests across TypeScript web/packages, Python API/workers, database migrations, replay/VOD jobs, privacy/deletion, and E2E product journeys.

## Source Documents

Primary input:

- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md` - Spec SOT #1 - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-architecture.md` - Architecture companion - READ FULLY

Source context:

- `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - original plan - REFERENCE FOR AMBIGUITY
- `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - validation and stack rules - READ RELEVANT SECTIONS

Quality references:

- `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/coaching_engine_quality_review_report.md`
- `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/evidence_spine_compliance_review_report.md`
- `/Users/elias/Desktop/LoL_Coach_Project/planmaxer/active/reviews/replay_rendering_ops_review_report.md`

Outputs:

- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-bootstrap.md`

## Cardinal Rule: Zero Scope Drift

If it is in the spec, it gets test coverage. No exceptions. You may improve test design and choose appropriate test levels, but you may never leave a requirement untested because it is complex, cross-service, or scheduled later in execution order.

## Key Context From Codebase Research

- No test infrastructure exists yet; the TDD must define the initial test layout and commands rather than relying on local conventions.
- Expected TypeScript checks after scaffold: `pnpm install`, `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build`.
- Expected Python checks after scaffold: `ruff check .`, `ruff format --check .`, `pyright`, `pytest`.
- UBS must run on changed files before commits once files exist.
- The product requires E2E tests for first-run Review a Game -> Coach Card -> Current Habit and for VOD/replay failure and limited-data states.

## Step-by-Step Workflow

### Step 0: Load the Spec

Read the spec and architecture fully. Extract every requirement ID and acceptance criterion.

### Step 1: Invoke the Skill

Run `/spec-to-tdd` with:

- Source: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md`
- Architecture: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-architecture.md`
- TDD output: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md`
- Bootstrap output: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-bootstrap.md`

### Step 2: Feature-Specific Guidance

Make the TDD cover at least these test bands:

- Shared schema unit tests for evidence items, claim refs, claims/findings, report envelopes, source labels, compatibility results, quality checks, habit attempts, feedback, VOD/replay states, and credit states.
- Database migration tests for tenant isolation, ownership flags, source lifecycle, raw snapshots, derived metrics, evidence, claims, reports, jobs, object metadata, and deletion/retrieval-disablement primitives.
- API tests for Riot manual preview limits, PUUID resolution, route-aware Riot client behavior, idempotent match import, job creation, report retrieval, evidence drawer resolution, upload signing, render status, entitlements, and privacy controls.
- Worker tests for Riot sync idempotency, deterministic candidate claims, Coach Card synthesis validation, quality-gate retries, VOD probe/segment alignment, render lease/heartbeat expiry, fallback states, and deletion jobs.
- E2E tests for the 90-second Coach Card first screen, Current Habit commitment, manual preview warnings, selected-window replay upload states, fallback upload, limited-data acceptance, and credit restoration.
- Compliance tests that reject active-match report/chat/model calls and live tactical advice.

### Step 3: Verify Output

- [ ] Every spec requirement ID maps to one or more test IDs.
- [ ] Test IDs name test level and target surface.
- [ ] Bootstrap defines exact local scaffolding prerequisites for pnpm, uv, Postgres, Redis, object storage, env vars, and fake Riot/OpenAI providers.
- [ ] TDD includes deterministic fixtures for ranked ADC matches, timeline events, review windows, replay/VOD assets, and render failure states.
- [ ] TDD includes negative tests for unsupported visual claims, replay-world-to-POV drift, hidden-information claims, manual lookup ownership leaks, deleted-source retrieval, and credit trust failures.

### Step 4: Follow-Up Pass

Re-read the TDD and bootstrap against:

- `PLAN.md` Section 19 dangerous failure modes.
- `PLAN.md` Section 3 compliance guardrails.
- `PLAN.md` Section 10 VOD pipeline.
- `PLAN.md` Section 14 backend services.
- `PLAN.md` Section 17 checklist.

Ask:

- Does every dangerous AI coach failure mode have at least one test or evaluator gate?
- Do E2E tests prove the first memorable outcome is a habit, not a chart, paywall, or upload chore?
- Do deletion tests verify retrieval/share/model-context disablement synchronously?
- Do render tests distinguish unsupported patch, capacity unavailable, Replay API unavailable, render failure, user cancel, policy/client block, and low alignment?
- Do billing tests prove technical failures do not consume credits?

### Step 5: Scope-Preservation Check

Enumerate every spec requirement ID. If any ID lacks test coverage, the TDD fails. Scan the TDD for wording that implies a spec feature is untested or not part of this pipeline. Replace with concrete test coverage or an explicit manual verification gate when true automation is impossible at first scaffold.
