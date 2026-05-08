# Reviewed Moment + Habit Beta - Optimize TDD

## Your Mission

Perform a fresh-eyes audit of `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md` and `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-bootstrap.md`. Strengthen the test plan until it can drive implementation from red to green without relying on unstated product assumptions.

## What To Read

- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md` - target - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-bootstrap.md` - target - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md` - SOT #1 - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-architecture.md` - architecture - SKIM
- `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - verify original constraints - REFERENCE

## Audit Dimensions

1. Requirement coverage: every spec requirement ID appears in the coverage matrix.
2. Acceptance criterion coverage: every important AC has a test assertion, not just a loose scenario.
3. Test-to-medium fit: pure schemas use unit/property tests, DB constraints use migration/integration tests, flows use E2E, external services use fakes/contract tests.
4. Compliance: live-boundary and Riot policy constraints have negative tests.
5. Evidence integrity: claim labels, compatibility, citations, and deleted-source behavior have hard assertions.
6. Coaching quality: generic advice, missing habit, missing positive behavior, unsupported visual claims, and uncited facts fail publication.
7. Replay/VOD: selected-window rendering, fallback upload, segment alignment, private storage, failure states, and credit restoration are covered.
8. Manual preview: unverified lookup cannot create durable ownership-dependent objects.
9. Bootstrap realism: setup commands match pnpm/uv/Postgres/Redis/object storage and do not invent npm/yarn/Bun or Node backend defaults.
10. Greenfield sequencing: tests are grouped so scaffolding can land in shippable layers without hiding later coverage.

## Scope Drift Detection

Enumerate every requirement in the spec and verify it maps to test IDs. If a later layer section has thinner testing detail than early sections, fix it. Phases are execution order, not importance tiers.

## Step-by-Step Workflow

1. Generate a requirement-to-test matrix and compare it to the TDD's matrix.
2. Check every test ID has expected fixture, action, assertion, and verification medium.
3. Strengthen vague tests into concrete assertions.
4. Add missing negative tests for the `PLAN.md` Section 19 failure modes.
5. Check the bootstrap for exact local setup and fake provider strategy.
6. Ensure validation commands include expected repo scripts once scaffolded and `ubs <changed-files>` for changed code before commit.
7. Make edits directly to the TDD/bootstrap.

## Follow-Up Pass

After fixes, re-open:

- `planmaxer/active/reviews/coaching_engine_quality_review_report.md` Section 3 and Section 10.
- `planmaxer/active/reviews/evidence_spine_compliance_review_report.md` Section 8 and Section 9.
- `planmaxer/active/reviews/replay_rendering_ops_review_report.md` Section 3, Section 6, and Section 8.

Ask:

- Is there a failing test for replay-world VOD being misused as player POV?
- Is there a failing test for manual lookup writing mistake memory or private reviewed-history chat?
- Is there a failing test for a report with a major finding but no primary evidence?
- Is there a failing test for deleted VOD clips or evidence remaining retrievable?
- Is there a failing test for visible upgrade copy appearing before a complete useful Coach Card and habit?
- Is there a failing test for credits consumed by render failure, no-usable-review, or quality-gate failure?

Fix the TDD if any answer is no.
