# AI LoL Coach — Generate Kickoff + Push Prompts

## Freshness Guard - 2026-05-08

This file is the historical generator handoff that produced the original kickoff/push/status docs. It assumed a greenfield repo and Phase 0a start. That is no longer true.

Current continuation docs are:

- `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/lol-coach-product-kickoff.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/lol-coach-product-push.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/lol-coach-product-fix-beads-push.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/status/lol-coach-product.yaml`

If regenerating these docs, preserve the current Batch 12 `audit-fix` priority, implemented-monorepo state, and `CRITICAL_GAPS` re-audit loop. Do not recreate greenfield/Phase 0a instructions.

## First Action

Invoke the `/beads-to-execution` skill.

---

## Your Mission

Generate the **kickoff prompt** (full agent onboarding), **push prompt** (continuation nudge), and **status file** for the AI League of Legends Coach implementation.

These are the documents agents will actually USE during implementation. They must be deeply feature-specific — reference actual file paths, actual schemas, actual commands. After the kickoff lands, the next 100+ beads of work begin. The kickoff is the agent's entry point.

---

## Source Documents

```
/Users/elias/Desktop/LoL_Coach_Project/PLAN.md                                     — SOT #1, the master spec with FR IDs
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md         — SOT #2, TDD with test IDs
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md   — Environment setup + per-layer scoping
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md    — SOT #3, phase ordering + gate criteria
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-architecture.md — Architecture diagrams (if produced)
/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md                                   — Project conventions, beads workflow, AgentMail
/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml    — Pipeline manifest
```

### Codebase context (study for kickoff specificity)

Historical generator context: this was greenfield when first generated. If rerun now, the kickoff must describe the live implemented monorepo and current audit-fix lane, not a no-code repo:
- Repo layout per AGENTS.md (apps/web, services/api, services/workers, services/replay-renderer, packages/coaching-schema, packages/shared, packages/ui, infra/docker)
- Tech stack per service (pnpm + Next.js + TS for web, uv + FastAPI + SQLAlchemy + Alembic + Pydantic for api/workers, Postgres + Redis + R2/Supabase Storage)
- Coordination tools: AgentMail (per AGENTS.md) and Beads (`br` preferred)
- The `ubs` bug scanner before each commit
- The "Landing the Plane" session-completion checklist from AGENTS.md

### Quality Bar

There are no prior kickoff prompts in this repo. The kickoff you produce sets the standard.

---

## Output Files

| File | Path | Purpose | Approx Length |
|------|------|---------|---------------|
| Kickoff | `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/lol-coach-product-kickoff.md` | Full agent onboarding for the entire L0-L11 implementation | 200-300 lines |
| Push | `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/lol-coach-product-push.md` | Continuation nudge between work sessions | 30-60 lines |
| Status | `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/status/lol-coach-product.yaml` | YAML pointer to all SOT docs + bead inventory | 30-50 lines |

---

## Step-by-Step Workflow

### Step 0: Read Source Documents (MANDATORY)

Read every doc listed above. Pay attention to:
- AGENTS.md "Riot Compliance Boundary" (line ~213-247) — the kickoff must reproduce these as non-negotiables
- AGENTS.md "Replay Rendering Protocol" (line ~286-300) — kickoff must reproduce the no-manual-conversion rule
- AGENTS.md "Required Source Labels" (line ~272-285) — kickoff must reproduce the canonical 6
- AGENTS.md "Beads Workflow Integration" (line ~707-755) — kickoff must reproduce the session protocol
- AGENTS.md "Landing the Plane" (line ~768-795) — kickoff must reproduce the session-completion checklist
- AGENTS.md "MCP Agent Mail" (line ~370-419) — kickoff must reproduce the coordination workflow

### Step 1: Invoke `/beads-to-execution`

**Inputs:**
- Spec: `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`
- TDD: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md`
- Strategy: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md`
- Bootstrap: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md`
- Manifest: `/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml`
- Output kickoff: `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/lol-coach-product-kickoff.md`
- Output push: `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/lol-coach-product-push.md`
- Output status: `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/status/lol-coach-product.yaml`

### Step 2: Kickoff Content Requirements (Feature-Specific)

The kickoff MUST include these sections in this order:

#### Section 1: Mission & Scope
- "You are implementing the AI League of Legends Coach: a web-first product whose first shippable loop is a reviewed-game coaching moment."
- Reference the wedge: "ranked ADC players, one painful match, one Coach Card, one habit"
- State whole-plan scope explicitly: "This pipeline covers L0-L11. The first external beta cuts at the END of L4."

#### Section 2: Read Order (MANDATORY before any work)
1. AGENTS.md (RULE 0, RULE 1, post-game boundary, replay protocol, beads workflow, landing-the-plane)
2. PLAN.md (full read, focus on Appendix A FR index)
3. docs/specs/lol-coach-product-tdd.md (test ID schema)
4. docs/specs/lol-coach-product-strategy.md (phase ordering)
5. docs/specs/lol-coach-product-bootstrap.md (env setup before first bead)

#### Section 3: Hard Constraints (Non-Negotiable)
List the FR-CC-001 through FR-CC-010 cross-cutting constraints. Each one must be re-stated in the kickoff body, not just referenced. Specifically:
- Riot post-game-only (FR-CC-001) — no live coaching, ever
- No Riot keys client-side (FR-CC-002)
- Tenant isolation enforced at DB/service layer (FR-CC-003)
- Source-deletion-aware retrieval is synchronous (FR-CC-004)
- Manual-preview never gets durable features (FR-CC-005)
- Active-match lockout is at service layer, not prompt (FR-CC-006)
- Evidence spine: every major claim has finding + claim + evidence (FR-CC-007)
- Canonical support labels only (no `confirmed_from_vod`, `supported_by_timeline`, `inferred_from_stats`) (FR-CC-008)
- Quality gates BLOCK publication, not soft-warn (FR-CC-009)
- replay-rendered VOD is NOT player-POV (FR-CC-010)

#### Section 4: Tech Stack & Repo Layout
Reproduce the proposed repo shape from AGENTS.md "Proposed Repository Shape" section:
```
LoL_Coach_Project/
  apps/web/                 # Next.js + TypeScript + pnpm
  services/api/             # FastAPI + SQLAlchemy + Alembic + Pydantic, uv
  services/workers/         # Python workers, uv
  services/replay-renderer/ # Server-side .rofl render orchestration, uv
  packages/shared/          # Shared TS types
  packages/ui/              # Shared UI components
  packages/coaching-schema/ # Report/finding/evidence/citation/quality schemas
  infra/docker/             # Local Postgres/Redis/MinIO Docker Compose
  docs/specs/               # Spec, TDD, strategy, bootstrap, architecture
  docs/plan-hub/            # Kickoff, push, status
  PLAN.md
  AGENTS.md
  .beads/                   # Bead state (br/bd)
```

State the package-manager rules:
- TS: `pnpm` (NEVER npm/yarn/bun)
- Python: `uv` (NEVER pip/poetry directly unless repo configures)
- One lockfile per ecosystem

#### Section 5: Bead Workflow

Reproduce from AGENTS.md "Beads Workflow Integration":
```bash
br ready              # Pick a ready bead
br update <id> --status=in_progress
# ... do the work ...
ubs <changed-files>   # bug scanner — exit 0 to commit
br close <id> --reason "Completed"
br sync --flush-only  # Export to JSONL
git add .beads/ <code-files>
git commit -m "<bead-id>: <summary>"
git push
```

Reference the specific bead prefix: `lolc`. The agent should `br list --status open --label layer-0 | head` to find their first work.

#### Section 6: AgentMail Coordination

Reproduce the AgentMail flow from AGENTS.md:
```
ensure_project(project_key="/Users/elias/Desktop/LoL_Coach_Project")
register_agent(...)
file_reservation_paths(..., paths=["packages/coaching-schema/**", ...], reason="lolc-task-L0-108")
list_contacts(...)  # NEVER broadcast — discover peers first
send_message(..., thread_id="lolc-task-L0-108", subject="[lolc-task-L0-108] Start: ...")
```

#### Section 7: Quality Gates Per Service

Reproduce from AGENTS.md "Quality Checks":
- TS: `pnpm install`, `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build`
- Python: `ruff check .`, `ruff format --check .`, `pyright`, `pytest`
- Per-file: `ubs <file.ts>` or `ubs <file.py>` before commit

#### Section 8: Phase-By-Phase Pointer

Direct agents to the strategy for current phase. Example:
> "Currently active lane: Batch 12 audit-fix. Next ready fixes: `br ready --label audit-fix --json`. Normal phase work resumes only after the follow-up completion audit returns `VERDICT: COMPLETE`."

#### Section 9: First External Beta Boundary

Reproduce the L4-end marker:
> "L0-L4 ship the first external beta. After L4, take a checkpoint, run completion audit, and confirm beta success criteria before L5."

#### Section 10: Session Protocol ("Landing the Plane")

Reproduce from AGENTS.md "Landing the Plane":
```
1. File issues for remaining work
2. Run quality gates
3. Update bead status
4. PUSH TO REMOTE (mandatory)
5. Clean up
6. Verify pushed
7. Hand off
```

State: "Work is NOT complete until `git push` succeeds."

#### Section 11: Forbidden Behaviors

- DO NOT delete files without permission (RULE 1)
- DO NOT run `git reset --hard`, `git clean -fd`, `rm -rf` without explicit user authorization
- DO NOT use script-based regex transformations on source files
- DO NOT create file variants (`*_V2.ts`, `*_improved.py`)
- DO NOT introduce backwards-compatibility shims (no users yet)
- DO NOT scaffold native/local capture before L8 entry criteria pass
- DO NOT generate or use legacy support-label names (`confirmed_from_vod`, etc.)
- DO NOT make live-coaching features at any layer
- DO NOT leak Riot API keys to client-side code
- DO NOT bypass tenant isolation in queries
- DO NOT label a claim `vod_confirmed` from replay-world VOD when the claim requires player-POV

### Step 3: Push Prompt Content

The push prompt is short — used between sessions to nudge an agent forward. Content:

```markdown
# AI LoL Coach — Continuation Push

You're working on the AI LoL Coach implementation. Here's how to resume.

## Read first (10 min)
1. `AGENTS.md` (skim "Beads Workflow", "Landing the Plane")
2. `docs/plan-hub/status/lol-coach-product.yaml` (current phase, completion stats)
3. `docs/plan-hub/prompts/lol-coach-product-kickoff.md` ONLY if you have not read it before

## Pick up next bead
```bash
br ready --label phase-{current} --json | jq '.[0]'
br update <id> --status=in_progress
```

## Reserve your edit surface
```
file_reservation_paths(project_key="/Users/elias/Desktop/LoL_Coach_Project",
  agent_name=<your-name>, paths=["..."], ttl_seconds=3600, reason="<bead-id>")
```

## Work the bead
- Read the bead description fully (it embeds spec + TDD verbatim)
- Make changes
- Run `ubs <changed-files>`
- Run quality gates per service (`pnpm test`, `pytest`, etc.)

## Land the plane
1. Update bead: `br close <id> --reason "..."`
2. `br sync --flush-only`
3. `git add .beads/ <files>`
4. `git commit -m "<bead-id>: <summary>"`
5. `git push`
6. Verify with `git status` (must show "up to date with origin")

## If blocked
- Read `docs/specs/lol-coach-product-strategy.md` to confirm phase predecessors
- Send AgentMail to thread `<bead-id>` requesting coordination
- File a SPEC_QUESTION bead if the spec is genuinely ambiguous (do NOT guess)

## Hard constraints (always)
- Riot post-game-only (FR-CC-001)
- Tenant isolation (FR-CC-003)
- Synchronous deletion-aware retrieval (FR-CC-004)
- No legacy support-label names (FR-CC-008)
- replay_world_vod ≠ uploaded_player_pov_vod (FR-CC-010)
```

### Step 4: Status File Content

```yaml
# /Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/status/lol-coach-product.yaml
feature: lol-coach-product
display_name: AI League of Legends Coach
created: "2026-05-03"
status: ready_for_execution

sources_of_truth:
  spec: /Users/elias/Desktop/LoL_Coach_Project/PLAN.md
  tdd: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md
  strategy: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md
  bootstrap: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md
  architecture: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-architecture.md
  agents_md: /Users/elias/Desktop/LoL_Coach_Project/AGENTS.md

prompts:
  kickoff: /Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/lol-coach-product-kickoff.md
  push: /Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/lol-coach-product-push.md

beads:
  prefix: lolc
  cli: br
  inventory_command: "br list --json"
  ready_command: "br ready --json"
  expected_total: 120-180  # L0-L4 detailed + L5-L6 skeleton + L7-L11 epic placeholders

current_phase: phase-0a-monorepo-scaffold
phases:
  - id: phase-0a
    name: Monorepo scaffold
    layer: L0
    status: ready
    expected_beads: 5-8
  - id: phase-0b
    name: Evidence spine schemas
    layer: L0
    status: blocked-by:phase-0a
    expected_beads: 12-20
  # ... (full phase list from strategy)

beta_boundaries:
  internal_prototype_end: phase-2c-coach-card-ui  # End of L2
  first_external_beta_end: phase-4-mistake-memory  # End of L4
  monetized_beta_end: phase-5-monetization        # End of L5

cross_cutting_constraints:
  - id: FR-CC-001
    label: post-game-only
    bead_count: 0  # filled in after step 09 audit
  - id: FR-CC-003
    label: tenant-isolation
  # ... (10 total)

last_completion_audit: null
fix_beads_outstanding: 0
```

### Step 5: Verify Output

- [ ] Kickoff is 200-300 lines, all 11 sections present
- [ ] Kickoff reproduces ALL 10 cross-cutting constraints in body, not just by reference
- [ ] Push is < 60 lines, stands alone, doesn't require reading kickoff
- [ ] Status YAML has all SOT pointers, current phase, phase list, beta boundaries
- [ ] All paths in kickoff/push/status are absolute or repo-relative (no "find the file")
- [ ] Hard constraints reference FR-CC IDs so audit can grep them

---

## NO sub-optimization — these ARE the deliverables.

After this step, the pipeline pauses for human authorization to begin execution.

---

## ⛔ MANDATORY STOP

After kickoff/push/status are produced and verified, **HALT**. Do not begin execution.

The user must:
1. Read the kickoff
2. Decide whether to launch agents (or further refine)
3. Explicitly authorize execution

When authorized, the user (or an agent) starts execution by reading the kickoff and picking up `br ready --json` beads. The push prompt is used between sessions during execution.
