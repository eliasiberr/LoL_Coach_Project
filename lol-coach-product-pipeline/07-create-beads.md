# AI LoL Coach — Create Beads From Sources

## First Action

Invoke the `/beads-from-sources` skill.

---

## Your Mission

Generate executable beads for the AI League of Legends Coach implementation. Beads are **self-contained execution units** — each bead embeds the relevant Spec and TDD content **verbatim** so an agent picking up the bead doesn't need to re-read PLAN.md.

The Strategy (SOT #3) provides ordering only. The Spec (SOT #1, PLAN.md) and TDD (SOT #2) provide content. Beads weave both together.

For this whole-plan-scope pipeline, expect **120-180 beads** spanning Layers 0-4 in detail, plus skeleton beads for L5-L6, plus epic placeholders for L7-L11.

---

## Source Documents (Read In This Order)

```
/Users/elias/Desktop/LoL_Coach_Project/PLAN.md                                  — SOT #1 (FR IDs, ACs, Appendix A)
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md      — SOT #2 (test IDs and coverage matrix)
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md — SOT #3 (phases, gate criteria, parallelization)
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-architecture.md — Architecture (if produced separately)
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md    — Bootstrap (env setup expectations)
/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml — Tech stack, conventions
/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md                                — Project conventions, quality checks, beads workflow
```

---

## Key Context From Codebase Research

**Bead CLI**: `br` (preferred per AGENTS.md). Fallback to `bd` if `br` not available.
**Bead prefix**: `lolc` (LoL Coach)

**Bead categories needed**:
- `epic` — entire layers, e.g., `lolc-epic-L0`, `lolc-epic-L1`
- `feature` — sub-phase deliverables (Phase 0b: evidence spine schemas)
- `task` — concrete implementation work (one Alembic migration; one validator class; one UI page)
- `bug` — for fix-bead pass (created by completion audit)

**Bead labels**:
- `layer-0` through `layer-11` for layer scope
- `domain-schema`, `domain-api`, `domain-worker`, `domain-render`, `domain-ui`, `domain-coaching`, `domain-chat`, `domain-billing`, `domain-privacy` for domain batches
- `compliance` for FR-CC-bound tasks (post-game, tenant, deletion, manual-preview, vod-pov)
- `cross-layer` for shared validators / schemas / OpenAI integration
- `infra` for build/deploy/CI/render-host work

**Bead dependencies (`br dep add`)**:
- A bead depends on its predecessor bead per the strategy's dependency graph
- A bead depends on the bead that produces a schema/type it imports
- Cross-layer concerns: every bead modifying the validator chain depends on the bead that established the chain (L2)

---

## Step-by-Step Workflow

### Step 0: Read Source Documents (MANDATORY)

1. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md` — **READ FULLY** — phase order is the bead skeleton
2. `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` — **READ FULLY** for FR-IDs to embed verbatim
3. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md` — **READ FULLY** for test IDs to embed verbatim
4. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md` — **READ FULLY** for env setup steps
5. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` — **READ FULLY** for beads workflow and quality checks

### Step 1: Initialize Beads Workspace

If `.beads/` does not exist, create it. Run:
```bash
br create --title "lolc-epic-L0: Foundation and evidence spine" --type epic --priority 1
```

This creates the first epic. The slug `lolc-epic-L0` is the bead's stable name. (If using `bd`, replace `br` with `bd`.)

### Step 2: Invoke `/beads-from-sources`

**Inputs:**
- Spec: `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`
- TDD: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md`
- Strategy: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md`
- Bootstrap: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md`
- Bead prefix: `lolc`
- Bead CLI: `br`

**Beads-from-sources discipline:**
- Embed Spec and TDD content **verbatim** into each bead description. Do NOT paraphrase.
- Strategy provides the order ONLY. Strategy content is NOT embedded in beads (beads point to phase IDs but don't quote phase descriptions).
- Each bead has a single clear deliverable.
- Each bead has explicit acceptance criteria that match TDD test IDs.
- Each bead has a "How to verify" section that is a runnable command sequence.

### Step 3: Bead Generation Per Phase

Generate beads in strict phase order from the strategy. For each phase:

**Phase 0a — Monorepo scaffold** (estimated 5-8 beads)
Examples:
- `lolc-task-L0-001: Initialize pnpm workspace at repo root`
  - Embeds: §6.1 (greenfield stack), AGENTS.md "Toolchain" section, ADR-013 stack choices
  - Verifies: `T-L0-UT-001` (pnpm workspace integrity), `T-L0-UT-002` (workspace package list)
  - Files: `package.json`, `pnpm-workspace.yaml`
- `lolc-task-L0-002: Initialize uv workspace for services/api`
- `lolc-task-L0-003: Initialize uv workspace for services/workers`
- `lolc-task-L0-004: Add infra/docker/docker-compose.yml (Postgres + Redis + MinIO)`
- `lolc-task-L0-005: Bootstrap empty Next.js app at apps/web`
- `lolc-task-L0-006: Bootstrap empty FastAPI app at services/api with /health endpoint`
- `lolc-task-L0-007: Add packages/coaching-schema with Zod + JSON Schema generation`
- `lolc-task-L0-008: Add packages/shared TypeScript types`

**Phase 0b — Evidence spine schemas** (estimated 12-20 beads)
One bead per migration table. Embed §8.1 schema verbatim. Examples:
- `lolc-task-L0-101: Migration: users + tenants tables`
- `lolc-task-L0-102: Migration: consent_records + privacy_deletion_requests + export_requests`
- `lolc-task-L0-103: Migration: source_sessions table with state machine columns`
- `lolc-task-L0-104: Migration: source_objects + source_lineage_edges`
- `lolc-task-L0-105: Migration: storage_objects with signed-URL revocation columns`
- `lolc-task-L0-106: Migration: analysis_jobs with idempotency_key`
- `lolc-task-L0-107: Migration: model_attempt_artifacts with content-bearing redaction columns`
- `lolc-task-L0-108: Schema (TS+JSON): EvidenceItem, ClaimEvidenceRef`
- `lolc-task-L0-109: Schema (TS+JSON): CoachingClaim, CoachingFinding`
- `lolc-task-L0-110: Schema (TS+JSON): ReportEnvelope, QualityCheck`
- `lolc-task-L0-111: Canonical support_label enum (6 values) + lint rule against legacy names`
- `lolc-task-L0-112: First Coach Card quality gate skeleton (validator chain stubs)`
- ... (more for sub-tables and shared schema stubs)

**Phase 0c — Privacy + Riot disclaimer surfaces** (estimated 4-6 beads)
- `lolc-task-L0-201: Riot disclaimer copy in product surfaces`
- `lolc-task-L0-202: Privacy/delete control endpoint shells`
- `lolc-task-L0-203: Export request shell endpoint`
- `lolc-task-L0-204: Tenant isolation primitives (middleware + tenant_id column constraints)`

Continue similarly for each phase through L4. Skeleton beads for L5-L6. Epic placeholders for L7-L11.

### Step 4: Embed Spec and TDD Content Verbatim Per Bead

Every bead's description must include:

```markdown
## Spec Source (verbatim from PLAN.md)
> {Quote the exact bullet(s) the bead implements. Include the FR-ID prefix.}
> Example:
> **[FR-§16-L0-007]** EvidenceItem, ClaimEvidenceRef, CoachingClaim, CoachingFinding, ReportEnvelope, and QualityCheck schemas in `packages/coaching-schema`.

## TDD Source (verbatim from TDD)
> {Quote the relevant test ID(s) and their pass criteria. Example:}
> ### T-L0-UT-042: EvidenceItem TypeScript type matches JSON Schema
> Asserts: `import { EvidenceItem } from '@lolc/coaching-schema'` produces a type whose Zod parser accepts the same payload that the emitted JSON Schema validates.

## Acceptance Criteria
- [ ] T-L0-UT-042 passes
- [ ] T-L0-UT-043 passes (ClaimEvidenceRef)
- [ ] T-L0-UT-044 passes (CoachingFinding inheritance)
- [ ] Emitted JSON Schema is committed to packages/coaching-schema/dist/

## How to Verify
```bash
cd packages/coaching-schema
pnpm build           # builds TS + emits JSON Schema
pnpm test            # runs Vitest, expect T-L0-UT-042..044 to pass
ubs packages/coaching-schema/src/index.ts   # bug scanner
```

## Phase
Phase 0b (Evidence spine schemas)

## Predecessors
- lolc-task-L0-101 (users/tenants)

## Cross-layer concerns
- Evidence spine (this bead establishes the foundation)
- Source lifecycle (depends on source_objects from lolc-task-L0-104)
```

### Step 5: Set Up Bead Dependencies

Use `br dep add` (or `bd dep add`) to wire dependencies:

```bash
# Example: Phase 0b beads depend on Phase 0a scaffold
br dep add lolc-task-L0-101 lolc-task-L0-006   # migration depends on FastAPI app
br dep add lolc-task-L0-108 lolc-task-L0-007   # schema bead depends on packages/coaching-schema scaffold
br dep add lolc-task-L0-111 lolc-task-L0-108   # support_label enum depends on EvidenceItem schema
```

For cross-layer concerns:
```bash
# L4 mistake-memory beads depend on L2 evidence-spine + finding/claim beads
br dep add lolc-feat-L4-memory-promotion lolc-feat-L2-finding-publication
```

### Step 6: Verify Bead Inventory

After all beads are generated:
```bash
br list --json | jq 'length'                    # total bead count
br list --label layer-0 --json | jq 'length'    # L0 bead count
br list --label compliance --json | jq 'length' # cross-cutting compliance bead count
br ready --json | jq 'length'                   # currently-unblocked beads
```

Expected:
- Total: 120-180 beads (L0-L4 in detail + L5-L6 skeleton + L7-L11 epic placeholders)
- L0: 20-30 beads
- L1: 15-20 beads
- L2: 30-40 beads
- L2.5a: 5-8 beads
- L3A: 20-30 beads
- L3B: 15-25 beads
- L3.5: 5-10 beads
- L4: 15-20 beads
- L5-L6: 5-8 skeleton beads each
- L7-L11: epic placeholder per layer (5 epics)
- Compliance label: ≥30 beads (FR-CC-NNN gets coverage at multiple layers)

If the count is far outside these ranges, granularity is wrong. Re-decompose.

### Step 7: Sync to JSONL

```bash
br sync --flush-only
git add .beads/
# DO NOT git commit yet — that happens at session end per AGENTS.md
```

### Step 8: Follow-Up Pass (Sub-Optimization)

> Send this as a follow-up message in the same session.

ULTRATHINK these:

1. **Did every bead embed Spec content VERBATIM?** Sample 5 random beads and check the `## Spec Source` block. If you see paraphrased content (e.g., "this implements the evidence spine" instead of the literal FR text), drift will leak in. Fix by replacing with verbatim quotes.

2. **Did every bead reference at least one TDD test ID?** Run `br list --json | jq '.[].description' | grep -c "T-L"`. The count should be ≥ total bead count (each bead has ≥1 test). If less, find the bead without tests and add them.

3. **Cross-layer concern beads**: L2's evidence-spine validator chain bead is referenced by L3B's vod_confirmed bead, L4's memory-eligibility bead, L6's chat-retrieval bead. Verify the chain via `br show lolc-feat-L2-validator-chain --json | jq '.dependents'`. The dependents should include L3B, L4, L6 beads.

4. **The 9 L8 entry criteria as a meta-bead**: open the L8 epic. Does it have a meta-bead `lolc-task-L8-000-entry-criteria-check` that runs the 9 entry-criteria tests and gates L8 work? If not, add it.

5. **Render worker host pre-bead**: open the L3B epic. Is there a pre-bead `lolc-task-L3B-000-procure-render-host` for infrastructure? It should depend on no other bead and gate all subsequent L3B work.

6. **Schema-version-bump beads**: each layer that changes a schema needs a bead that bumps the schema version. Check L2 (changes report/finding/claim schemas) and L3B (adds VOD evidence to evidence_items). If schema-bump beads are missing, retroactive version bumps will be done in random PRs.

7. **Manual-preview gate beads**: there should be at least 5 beads (one in L1, L2, L4, L6, L9) that explicitly enforce manual-preview restrictions (`memory_allowed = false`, etc.). Search by label `compliance` + `manual-preview`.

8. **Source-deletion cascade beads**: there should be at least 4 beads testing deletion cascades at L0 (lineage), L2 (finding deletion), L3A (VOD deletion revoking signed URLs), L4 (memory occurrence deletion). Verify.

9. **No bead has a "TODO" or "tbd"**: `br list --json | jq '.[].description' | grep -ci "TODO\|TBD\|to be determined\|placeholder"`. Should be 0. If non-zero, beads are incomplete.

10. **Idempotency**: re-running `/beads-from-sources` after a partial pass should NOT duplicate beads. Verify by running it again with a flag like `--dry-run` and confirming no new beads would be created. If duplicates appear, the bead-generation logic isn't checking existing IDs.
