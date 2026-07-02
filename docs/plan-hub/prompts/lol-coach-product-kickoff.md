# AI LoL Coach - Implementation Kickoff

## Current Reality Override - Read First

This kickoff predates the role/rank VOD-depth featuremaxxer run and still contains some historical phase notes below. The live state as of 2026-06-22 is:

- The role/rank selected-window VOD-depth featuremaxxer lane is complete.
- `lolc-ofbg.1` through `lolc-ofbg.9` and parent feature `lolc-ofbg` are closed.
- Batch 12 audit-fix work is historical; do not resume it unless live Beads show new open `audit-fix` items.
- Current normal continuation lane is Layer 5 monetized beta hardening (`phase-5`).
- Live ready command: `br ready --label phase-5 --json`.
- Current ready beads observed: `lolc-zlxr.2` and `lolc-zlxr.4`.

Always trust live Beads and `docs/plan-hub/status/lol-coach-product.yaml` over older historical paragraphs in this file.

## Section 1: Mission & Scope

You are implementing the AI League of Legends Coach: a web-first product whose first shippable loop is a reviewed-game coaching moment.

The wedge is ranked players across top, jungle, mid, ADC, and support: one painful match, one Coach Card, one positive behavior, one next-game habit. The product imports a ranked match, identifies one decisive reviewed moment, produces an evidence-backed Coach Card, asks the player to carry one next-game habit into the next three games, and then remembers whether that mistake repeated, improved, or could not be judged.

This pipeline covers L0-L11. The first external beta cuts at the END of L4. L0-L4 must prove the Reviewed Moment + Habit Beta before monetization, broad dashboards, generic chat, native capture, full-game VOD, or full replay automation expand the surface.

The repository is no longer greenfield. It now contains Next.js web pages, shared TypeScript packages, FastAPI API modules, Python workers, replay-renderer contract code, migrations, tests, Beads, and AgentMail history. `PLAN.md` is SOT #1 and remains authoritative when generated docs, stale code, or bead summaries disagree, but every new agent must also inspect the live code and current Beads before acting.

Source-of-truth hierarchy: `PLAN.md` and the TDD are primary; the strategy is ordering only; beads are self-contained execution units with embedded FR and test context.

Current execution reality as of 2026-06-22: Batch 12 and the role/rank VOD-depth featuremaxxer lane are complete. Normal phase work resumes from the live Beads queue; at the time of this handoff, that is Layer 5 monetized beta hardening (`phase-5`).

## Section 2: Read Order (MANDATORY before any work)

1. `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - read first. Pay special attention to RULE 0, RULE 1, post-game boundary, replay protocol, AgentMail, Beads, `ubs`, quality checks, and "Landing the Plane".
2. `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - read fully. Focus on Appendix A, FR-CC-001 through FR-CC-010, Section 16 layers, Section 8 data model, Section 9 quality gates, Section 10 VOD state model, and Section 14 services.
3. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md` - read the coverage summary and critical compliance spine, then reference the exact test IDs for your bead.
4. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md` - read for phase ordering, dependencies, safe parallel batches, and phase gates. Do not treat it as a requirements document.
5. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md` - read before the first bead in any service. It defines local services, migrations, fixtures, commands, pytest markers, and CI expectations.
6. `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-architecture.md` - skim for system boundaries and evidence-spine shape.
7. `/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml` - reference for stack, paths, bead prefix, key entities, support labels, evidence scopes, and hard constraints.

## Section 3: Hard Constraints (Non-Negotiable)

FR-CC-001: Riot post-game-only. The app coaches after the match ends. No live coaching, live tactical calls, live report previews, live coach chat, active-match model calls, contextual live stats, alerts, objective calls, hidden-information guesses, or MMR/ELO replacement features are allowed at any layer.

FR-CC-002: No Riot keys client-side. Riot API keys and server secrets stay in backend services only. Never put them in `apps/web`, native/local binaries, logs, crash reports, local config, committed fixtures, cassettes, or client-visible payloads.

FR-CC-003: Tenant isolation is enforced at the DB/service layer. Every API, worker, report path, memory path, chat path, evidence query, storage lookup, and model-context builder must filter by tenant/user/source scope before ranking or rendering.

FR-CC-004: Source-deletion-aware retrieval is synchronous. Deleting a source must immediately disable retrieval, signed URLs, share links, model context, derived chunks, clips, evidence refs, and memory occurrences before async cleanup finishes.

FR-CC-005: Manual-preview subjects never get durable features. Manual Riot ID lookup is only an unverified prototype preview and must not create durable mistake memory, private coach chat, paid account history, VOD-to-account ownership, or shareable long-term profiles.

FR-CC-006: Active-match lockout is at service/data layer, not prompt text. Active or unfinalized source sessions must be rejected by APIs, workers, schedulers, retrieval, report generation, and model-context assembly before a model or UI can leak coaching.

FR-CC-007: Evidence spine is mandatory. Every major claim has durable `coaching_findings`, claim-level `coaching_claims`, primary evidence refs, confidence, support labels, and known/inferred/unknown limits. Reports may denormalize, but they cannot become the truth store.

FR-CC-008: Canonical support labels only. Persist and expose only `vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, and `limited_data`. Reject legacy names such as `confirmed_from_vod`, `supported_by_timeline`, and `inferred_from_stats`.

FR-CC-009: Quality gates BLOCK publication. Missing evidence, unsupported claims, live advice, hidden-information claims, zero/multiple primary habits, missing positive behavior, deleted-source evidence, cross-user evidence, and invalid enums must fail, retry, downgrade, or retract before publication. They are not soft warnings.

FR-CC-010: replay-rendered VOD is NOT player-POV. `replay_world_vod` can support visible world state and actions when the clip shows them, but camera awareness, screen attention, cursor-visible mechanics, original player POV UI, comms, and intent require `uploaded_player_pov_vod` or a future camera-state source.

## Section 4: Tech Stack & Repo Layout

Build only the current layer's needed folders. The target shape is:

```text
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

TypeScript uses `pnpm` only: no npm, yarn, or Bun. Python uses `uv` only unless the repo later explicitly configures otherwise: no direct pip/poetry workflow. Keep one lockfile strategy per ecosystem.

Web: Next.js App Router, React, TypeScript, Tailwind CSS, shadcn-style primitives or local UI components. Web owns onboarding, Riot lookup/linking, report review, Current Habit, VOD/replay upload, privacy, billing, and chat UI.

API: FastAPI, SQLAlchemy 2.x, Alembic, Pydantic. API owns auth/session, tenant isolation, source lifecycle, evidence/report APIs, render orchestration, deletion, entitlements, and chat APIs.

Workers: Python workers for Riot import, deterministic metrics, candidate claims, OpenAI Responses API calls, quality gates, VOD analysis, memory, and chat chunking. Redis is queue/cache only; Postgres is durable truth.

Replay renderer: server-side `.rofl` render orchestration in `services/replay-renderer`. Users upload `.rofl` through the web app. This is not a desktop app and not native/local capture.

Data: Supabase-compatible Postgres, Redis, and private S3-compatible object storage such as MinIO locally and R2/Supabase Storage in production. Object storage must be private and deletion-aware.

Auth: Supabase Auth is the MVP provider. Web code uses Supabase SSR/browser helpers with `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`; backend/API code verifies Supabase Auth tokens server-side and may use `SUPABASE_SERVICE_ROLE_KEY` only in backend contexts.

Core entities to preserve across layers: `source_sessions`, `source_objects`, `source_lineage_edges`, `evidence_items`, `coaching_claims`, `coaching_findings`, `claim_evidence_refs`, `player_match_reports`, `review_windows`, `reviewed_moments`, `report_quality_checks`, `replay_assets`, `replay_render_jobs`, `vod_assets`, `vod_analysis_jobs`, `vod_segments`, `practice_habits`, `habit_attempts`, `mistake_patterns`, and `mistake_pattern_occurrences`.

## Section 4.5: Provider Environment Availability

The project root `.env` is intentionally gitignored and already contains real provider credentials for implementation. Agents must read these env vars instead of hardcoding fake provider clients or creating placeholder secrets:

```text
SUPABASE_URL
NEXT_PUBLIC_SUPABASE_URL
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY
SUPABASE_SERVICE_ROLE_KEY
RIOT_API_KEY
OPENAI_API_KEY
```

Pending non-key Supabase connection values may still be needed when the API/Alembic layer reaches real DB connectivity: `DATABASE_URL`, `SUPABASE_DB_DIRECT_URL`, and `SUPABASE_JWKS_URL` or equivalent JWT verification config.

Provider behavior by layer:

- P0a/P0b may use local Docker Postgres/Redis/MinIO and do not need external network calls to pass scaffold/schema gates.
- P1 Riot import work should wire the real Riot client against `RIOT_API_KEY`; tests may still use committed fixtures for deterministic cases and rate-limit safety.
- P2+ OpenAI work should wire the real Responses API through `OPENAI_API_KEY`; default tests use cassette replay, while cassette recording is an explicit maintainer action.
- Supabase Auth/client helpers should use the publishable key only in web-safe `NEXT_PUBLIC_*` envs and the service key only in backend/server contexts.
- The L3B mock render worker remains intentional for contract tests. Do not replace the required mock worker with fake product behavior; real render-host tests stay gated behind `real_render`.

## Section 5: Bead Workflow

Use `br`, not `bd`, unless `br` is unavailable and you have confirmed both CLIs point at the same `.beads/` data. The feature prefix is `lolc`.

Start by checking whether the audit-fix lane is open:

```bash
br list --status open --label audit-fix --json | jq 'length'
br ready --label audit-fix --json | jq '.[0]'
br show <id>
```

If the open audit-fix count is greater than zero, execute those fixes before returning to normal phase work. Use `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/lol-coach-product-fix-beads-push.md` for the continuation prompt.

If the audit-fix count is zero, continue from the current phase in `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/status/lol-coach-product.yaml`. As of this handoff:

```bash
br ready --label phase-5 --json
```

Normal work loop:

```bash
br ready              # Pick a ready bead
br update <id> --status=in_progress
# ... do the work ...
ubs <changed-files>   # bug scanner - exit 0 to commit
br close <id> --reason "Completed"
br sync --flush-only  # Export to JSONL
git add .beads/ <code-files>
git commit -m "<bead-id>: <summary>"
git push
```

Historical Phase 0a entry bead was `lolc-feat-P0a-monorepo-scaffold`; that is no longer the current starting point. Historical Batch 12 audit-fix work is complete. Do not skip live dependency ordering just because a later task is ready; use `br ready` and the current status handoff.

Use `bv --robot-triage`, `bv --robot-next`, and `bv --robot-plan` for graph-aware triage. Never run bare `bv`; it opens a blocking TUI.

If you discover missing implementation work, create a bead with `br create --title="..." --type=task --priority=2`, add dependencies with `br dep add <issue> <depends-on>`, and include the relevant FR/test IDs.

## Section 6: AgentMail Coordination

AgentMail is mandatory for multi-agent work. Project key:

```text
/Users/elias/Desktop/LoL_Coach_Project
```

Register before editing:

```text
ensure_project(project_key="/Users/elias/Desktop/LoL_Coach_Project")
register_agent(project_key="/Users/elias/Desktop/LoL_Coach_Project", program="<your-program>", model="<your-model>")
```

Reserve files before editing, using the bead ID as `reason`:

```text
file_reservation_paths(
  project_key="/Users/elias/Desktop/LoL_Coach_Project",
  agent_name="<your-agent-name>",
  paths=["packages/coaching-schema/**", "services/api/**", "apps/web/**"],
  ttl_seconds=3600,
  exclusive=true,
  reason="lolc-task-L0-108"
)
```

Discover peers first. AgentMail has no broadcast:

```text
list_contacts(project_key="/Users/elias/Desktop/LoL_Coach_Project", agent_name="<your-agent-name>")
send_message(
  project_key="/Users/elias/Desktop/LoL_Coach_Project",
  sender_name="<your-agent-name>",
  to=["<peer-agent-name>"],
  thread_id="lolc-task-L0-108",
  subject="[lolc-task-L0-108] Start: <title>",
  body_md="Starting <bead>. Reserved <paths>. Gate/tests: <ids>."
)
fetch_inbox(project_key="/Users/elias/Desktop/LoL_Coach_Project", agent_name="<your-agent-name>")
acknowledge_message(project_key="/Users/elias/Desktop/LoL_Coach_Project", agent_name="<your-agent-name>", message_id="<id>")
```

On completion, release reservations and send a `[<bead-id>] Completed` thread reply with files changed, tests run, residual risks, and next likely bead.

## Section 7: Quality Gates Per Service

Run checks for the stack you touched. After substantive code changes, do not stop until checks pass or the blocker is documented in the bead and handoff.

TypeScript/Web/Packages expected baseline:

```bash
pnpm install
pnpm lint
pnpm typecheck
pnpm test
pnpm build
```

Python API/Workers/Renderer expected baseline:

```bash
ruff check .
ruff format --check .
pyright
pytest
```

Bootstrap/local service commands after scaffolding:

```bash
docker compose -f infra/docker/docker-compose.yml up -d postgres redis minio
uv run --directory services/api alembic upgrade head
uv run --directory services/replay-renderer python -m replay_renderer.mock_worker --port 9087
uv run --directory services/api uvicorn app.main:app --reload --port 8000
pnpm --filter web dev --port 3000
```

Layer-scoped gates from bootstrap include `uv run --directory services/api python -m app.migrations.upgrade_to_layer L0`, then L1, L2, L2.5, L3A, L3B, L4, and L5 as phases open. A lower-layer test must assert future-layer production tables are absent.

Always run `ubs <changed-files>` before commit. Use scoped bug scans such as `ubs apps/web/app/page.tsx`, `ubs packages/coaching-schema/src/index.ts`, or `ubs services/api/app/main.py`.

Critical tests to keep visible: `T-CC-CC-900` not-yet-post-game compliance, `T-CC-SEC-034` source-deletion cascade, `T-CC-IT-012` evidence-spine universality, `T-CC-CC-038` active source-session lockout, and `T-L3B-CC-900` replay-world VOD is not player POV.

## Section 8: Phase-By-Phase Pointer

Currently active lane: Layer 5 monetized beta hardening (`phase-5`), unless live Beads show a new audit-fix lane. Use `br ready --label phase-5 --json`.

Recently completed featuremaxxer lane: `phase-4-5` role/rank selected-window VOD-depth track. Its Beads `lolc-ofbg.1` through `lolc-ofbg.9` and parent `lolc-ofbg` are closed. Do not reopen role/rank work unless a new defect or audit-fix bead exists.

P0a/L0: Scaffold repo root, pnpm workspace, uv service shells, local service contracts, web/API smoke tests. Gates: `T-L0-CT-900`, `T-L0-CT-901`, `T-L0-IT-901`, `T-L0-IT-903`, `T-L0-E2E-001`, `T-L0-E2E-900`.

P0b/L0: Evidence spine schemas, migration boundary, support-label gates, evidence-spine invariant. Gates include `T-L0-IT-900`, `T-L0-CT-902`, `T-CC-IT-012`, `T-CC-CT-900`.

P0c/L0: Privacy controls, deletion/export shells, Riot boilerplate, active-match lockout matrix. Gates include `T-CC-CC-900` and `T-CC-SEC-034`.

P1a-P1b/L1: Riot read path, raw snapshots, PUUID subject boundary, derived metrics, ranked role review-window selector. No durable memory or private chat from manual preview.

P2a-P2c/L2: Timeline candidates, Coach Card synthesis, publication quality gates, evidence drawer, report UI, and immediate habit handoff. Timeline-only cards must not claim VOD-required states.

P2.5a/L2.5: Internal entitlements, usage events, Free/Core formats, Current Habit shell, and missing-evidence copy primitives without Stripe or visible over-promise.

P3A0-P3A/L3A and P3B0-P3B/L3B: Selected-window VOD/replay contracts, fallback upload, state machines, render host readiness, replay render canary, failure enums, patch rollover, and replay-world-vs-player-POV gates.

P3.5: Evidence-gap packaging states and honest locked-preview copy only after real P3B success/failure states.

P4: Thin habit attempts and beta memory. This is the first external beta boundary.

P5-P6: Monetization/credits and controlled reviewed-moment follow-up. These start only after their predecessors and gates close.

PF7-PF11: Future role expansion, optional native capture, full VOD upload review, full Ask-the-Coach chat, and auto-capture/full replay automation. Do not scaffold them until their entry criteria pass.

## Section 9: First External Beta Boundary

L0-L4 ship the first external beta. After L4, take a checkpoint, run completion audit, and confirm beta success criteria before L5.

The L4-end beta must show one reviewed moment, one evidence-backed Coach Card, one positive behavior, one next-game habit, and thin next-three-games habit attempt memory. It must remain post-game-only, evidence-grounded, tenant-isolated, deletion-aware, and honest about missing VOD or player-POV evidence.

Do not start L5 monetization until the L4 completion audit confirms no spec gaps, no open fix beads, and no future-layer production surfaces leaked into L0-L4.

## Section 10: Session Protocol ("Landing the Plane")

Work is NOT complete until `git push` succeeds.

1. File issues for remaining work.
2. Run quality gates.
3. Update bead status.
4. PUSH TO REMOTE (mandatory).
5. Clean up.
6. Verify pushed.
7. Hand off.

Mandatory landing commands:

```bash
git status
git pull --rebase
br sync --flush-only
git add .beads/
git add <other files>
git commit -m "<bead-id>: <summary>"
git push
git status  # must show up to date with origin
```

Never stop with "ready to push". If push fails, resolve and retry. Do not revert, stash, overwrite, or disturb other agents' work. If the worktree contains files you did not touch, treat them as concurrent agent work and leave them alone unless your bead directly needs to integrate with them.

## Section 11: Forbidden Behaviors

DO NOT delete files without clear written permission. RULE 1 applies to every file and folder, including files you created.

DO NOT run `git reset --hard`, `git clean -fd`, `rm -rf`, or any destructive command unless the user provides the exact command and confirms they understand the irreversible consequences.

DO NOT use script-based regex transformations on source files. Make code changes manually, or split simple repeated edits across coordinated agents.

DO NOT create file variants such as `mainV2.ts`, `main_improved.py`, or `main_enhanced.rs`. Revise existing code in place unless a genuinely new module is required by the layer.

DO NOT introduce backwards-compatibility shims. This is early development with no users; fix the code directly.

DO NOT scaffold native/local capture before L8 entry criteria pass.

DO NOT generate or persist legacy support-label names such as `confirmed_from_vod`, `supported_by_timeline`, or `inferred_from_stats`.

DO NOT make live-coaching features at any layer.

DO NOT leak Riot API keys or server secrets to client-side code, logs, fixtures, cassettes, crash reports, or local config.

DO NOT bypass tenant isolation in queries, workers, storage lookups, report rendering, chat retrieval, memory, or model context.

DO NOT label a claim `vod_confirmed` from replay-world VOD when the claim requires player-POV evidence.

DO NOT build broad dashboards, full-game VOD review, generic League chat, full-history chat, role expansion, local logging, auto-capture, or full replay automation before the reviewed-moment loop and phase gates prove they are ready.
