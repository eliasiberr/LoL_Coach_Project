# Reviewed Moment + Habit Beta - Create Beads

## First Action

Invoke the `/beads-from-sources` skill.

## Your Mission

Create dependency-aware Beads from the three sources of truth. Beads are the actual implementation work orders. Each bead must be self-contained, embed the relevant spec and TDD content, reference the strategy for order only, and preserve 100% of the Reviewed Moment + Habit Beta scope.

## Source Documents

- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md` - SOT #1 - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md` - SOT #2 - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-strategy.md` - SOT #3 ordering - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-bootstrap.md` - environment setup - SKIM
- `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - Beads, bv, AgentMail, no-deletion, validation - READ RELEVANT SECTIONS

## Cardinal Rule: Zero Scope Drift

100% spec coverage is mandatory. If any spec feature has zero corresponding beads, this is a blocking failure. Beads embed spec and TDD content; they do not paraphrase away requirements.

## Key Context From Codebase Research

- `br` exists at `/Users/elias/.local/bin/br`; `bd` is not installed.
- `.beads/` does not currently exist, so bead creation may need to initialize Beads according to the selected tool's safe workflow.
- `bv` exists at `/opt/homebrew/bin/bv`; only robot flags are allowed.
- There is no git repo detected, so bead execution prompts must tell implementers to initialize git only if the user/project state requires it and to use `main`.

## Step-by-Step Workflow

### Step 0: Read SOTs

Read the spec, TDD, and strategy fully. Build a requirement/test/phase matrix before creating issues.

### Step 1: Invoke the Skill

Run `/beads-from-sources` with:

- Spec: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md`
- TDD: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md`
- Strategy: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-strategy.md`
- Bead prefix: `lol-beta`
- CLI preference: `br`

### Step 2: Feature-Specific Guidance

Create beads across implementation surfaces:

- Monorepo scaffold and toolchain.
- Shared schemas and generated JSON schemas.
- Database migrations and source lifecycle.
- Web shell, Review a Game, Coach Card, Current Habit, evidence drawer, settings/privacy.
- API service, Riot client/import, job orchestration, report/evidence endpoints.
- Worker services for Riot sync, coaching generation, quality checks, VOD probe, render orchestration, deletion jobs.
- Selected-window VOD/replay assets, object storage, signed URLs, segment alignment, fallback upload.
- Replay render canary worker contracts, capability registration, leases, heartbeats, failure codes.
- Mistake memory and habit attempts.
- Entitlements, review units, Stripe, credits, restoration/refunds.
- Compliance/privacy/legal surfaces and launch gates.

### Step 3: Verify Output

- [ ] Every spec requirement ID appears in at least one bead.
- [ ] Every TDD test ID appears in at least one bead's acceptance criteria.
- [ ] Beads include dependencies that enforce safe order.
- [ ] Each bead has clear file surfaces and validation commands.
- [ ] No bead asks agents to delete files.
- [ ] No bead asks for native/local capture, full-game VOD, full-history chat, role expansion, or replay automation ahead of their layer gates.
- [ ] Beads use `main` as the branch name where branch wording appears.

### Step 4: Follow-Up Pass

After bead creation, run a fresh coverage review:

- Compare the bead graph to `PLAN.md` Section 16 layer deliverables.
- Compare bead validation to the TDD coverage matrix.
- Use `br ready --json` if `.beads/` exists to ensure an initial ready set is present.
- Use `bv --robot-triage` only if `.beads/` exists and `bv` can read the graph.

Ask:

- Can an agent implement each bead from the bead description alone?
- Does each bead include test-first instructions for its scope?
- Do cross-service beads identify migration/API/schema ordering?
- Are render canary beads isolated from later full-game/automation ambitions?
- Are manual Riot preview and ownership verification rules impossible to miss?

### Step 5: Scope-Preservation Check

Produce or update a coverage table: spec requirement ID -> bead IDs -> TDD test IDs. If any spec requirement has no bead, create the missing bead before proceeding.
