# AGENTS.md — AI League of Legends Coach

> Guidelines for AI coding agents working in this codebase.

---

## RULE 0 - THE FUNDAMENTAL OVERRIDE PREROGATIVE

If I tell you to do something, even if it goes against what follows below, YOU MUST LISTEN TO ME. I AM IN CHARGE, NOT YOU.

---

## RULE NUMBER 1: NO FILE DELETION

**YOU ARE NEVER ALLOWED TO DELETE A FILE WITHOUT EXPRESS PERMISSION.** Even a new file that you yourself created, such as a test code file. You have a horrible track record of deleting critically important files or otherwise throwing away tons of expensive work. As a result, you have permanently lost any and all rights to determine that a file or folder should be deleted.

**YOU MUST ALWAYS ASK AND RECEIVE CLEAR, WRITTEN PERMISSION BEFORE EVER DELETING A FILE OR FOLDER OF ANY KIND.**

---

## Irreversible Git & Filesystem Actions — DO NOT EVER BREAK GLASS

1. **Absolutely forbidden commands:** `git reset --hard`, `git clean -fd`, `rm -rf`, or any command that can delete or overwrite code/data must never be run unless the user explicitly provides the exact command and states, in the same message, that they understand and want the irreversible consequences.
2. **No guessing:** If there is any uncertainty about what a command might delete or overwrite, stop immediately and ask the user for specific approval. "I think it's safe" is never acceptable.
3. **Safer alternatives first:** When cleanup or rollbacks are needed, request permission to use non-destructive options (`git status`, `git diff`, `git stash`, copying to backups) before ever considering a destructive command.
4. **Mandatory explicit plan:** Even after explicit user authorization, restate the command verbatim, list exactly what will be affected, and wait for a confirmation that your understanding is correct. Only then may you execute it—if anything remains ambiguous, refuse and escalate.
5. **Document the confirmation:** When running any approved destructive command, record (in the session notes / final response) the exact user text that authorized it, the command actually run, and the execution time. If that record is absent, the operation did not happen.

---

## Git Branch: ONLY Use `main`

**The default branch is `main`.**

- **All work happens on `main`** — commits, PRs, feature branches all merge to `main`
- **Never reference legacy default branch names in code or docs** — if you see wording that implies a branch other than `main`, it's a bug that needs fixing

---

## Toolchain

This is an **implemented, web-first monorepo**. The repository now contains Next.js web code, shared TypeScript packages, FastAPI API modules, Python workers, replay-renderer orchestration, migrations, tests, and Beads state. `PLAN.md` remains the primary product/architecture source of truth when generated docs, stale code, or bead summaries disagree.

Current stack from `PLAN.md` and the live repository:

| Layer | Stack | Package Manager / Runtime |
|-------|-------|---------------------------|
| **Web** (`apps/web`) | Next.js App Router, React, TypeScript, Tailwind CSS, shadcn-style primitives or local UI components | **pnpm** |
| **Shared packages** (`packages/*`) | TypeScript schemas, shared UI, shared product types | **pnpm workspaces** |
| **API** (`services/api`) | Python FastAPI service with SQLAlchemy, Alembic, and Pydantic | **uv** preferred |
| **Workers** (`services/workers`) | Python AI/video/background jobs | **uv/pip** |
| **Replay renderer** (`services/replay-renderer`) | Server-side `.rofl` render orchestration/workers | **uv/pip** or service-specific runtime |
| **Data** (`infra/docker`) | Supabase Postgres target, Redis queue/cache, S3-compatible object storage for VODs/clips | Docker Compose locally |
| **Optional native capture** | Deferred local logging/auto-capture only after web replay review proves value | Later layer only |

### Package Manager Rules

- **TypeScript/Next.js packages:** use `pnpm`. Do not introduce npm, yarn, or Bun unless the plan is explicitly changed.
- **Python services/workers:** use `uv` unless the repo explicitly chooses otherwise.
- **Backend stack:** FastAPI, SQLAlchemy 2.x, Alembic, Pydantic, Redis-backed workers, Supabase Postgres, Railway deployment, OpenAI Responses API directly. Do not reopen Node/NestJS, Convex, SpacetimeDB, or Agents SDK as MVP defaults unless the user explicitly changes the plan.
- **Replay renderer:** Layer 3 replay rendering is server-side/cloud infrastructure, not a required desktop app. Users upload `.rofl` through the web app.
- **Native/local capture:** do not scaffold or implement local logging, auto-capture, live client polling, broad file detection, or native coaching surfaces until a later native-capture layer explicitly begins.
- **Lockfiles:** keep one lockfile strategy per ecosystem. Do not create competing lockfiles.

### Current Repository Shape

```text
LoL_Coach_Project/
  apps/
    web/                 # Primary Next.js product surface
  services/
    api/                 # HTTP API, auth, reports, Riot ingestion
    workers/             # AI/video/background jobs
    replay-renderer/     # Server-side .rofl rendering
  packages/
    shared/              # shared TypeScript types
    ui/                  # shared UI components
    coaching-schema/     # report, finding, evidence, citation, quality schemas
  docs/
    plan-hub/            # kickoff, push, and status handoffs
    specs/               # product/technical specs
  infra/
    docker/              # local Postgres/Redis/etc.
  PLAN.md
```

Do not create folders just because they appear above. Scaffold only the layer currently being built.

---

## Code Editing Discipline

### No Script-Based Changes

**NEVER** run a script that processes/changes code files in this repo. Brittle regex-based transformations create far more problems than they solve.

- **Always make code changes manually**, even when there are many instances
- For many simple changes: use parallel subagents
- For subtle/complex changes: do them methodically yourself

### No File Proliferation

If you want to change something or add a feature, **revise existing code files in place**.

**NEVER** create variations like:
- `mainV2.rs`
- `main_improved.rs`
- `main_enhanced.rs`

New files are reserved for **genuinely new functionality** that makes zero sense to include in any existing file. The bar for creating new files is **incredibly high**.

---

## Backwards Compatibility

We do not care about backwards compatibility—we're in early development with no users. We want to do things the **RIGHT** way with **NO TECH DEBT**.

- Never create "compatibility shims"
- Never create wrapper functions for deprecated APIs
- Just fix the code directly

---

## Quality Checks (CRITICAL)

**After any substantive code changes, you MUST verify no errors were introduced.** Use the checks for the stack you touched.

### TypeScript / Web / Packages

Run the repo's actual scripts once they exist. Expected baseline:

```bash
pnpm install
pnpm lint
pnpm typecheck
pnpm test
pnpm build
```

If a package-specific command is more appropriate, scope it instead of running the whole monorepo.

### Python API / Workers

Run the repo's actual checks once chosen. Expected baseline:

```bash
ruff check .
ruff format --check .
pyright
pytest
```

If the project selects `mypy` instead of `pyright`, follow the repo configuration.

### Native Capture, If Added Later

If a later layer adds native/local capture, follow the stack and checks chosen in that layer. Do not introduce Tauri/Electron/native code for the initial web `.rofl` replay review flow.

If you see errors, **carefully understand and resolve each issue**. Read sufficient context to fix them the RIGHT way.

---

## AI League of Legends Coach — This Project

**This is the project you're working on.**

A **web-first AI League of Legends coaching product** whose first shippable loop is a reviewed-game coaching moment, not a generic stats dashboard.

The initial wedge:

> A web-first Reviewed Moment Coach for ranked players in top, jungle, mid, ADC, and support: import one match, identify one decisive moment, render the user's downloaded `.rofl` replay into reviewable video when visual evidence is needed, receive one timestamped Coach Card, carry one habit into the next three games, and see whether that mistake repeats.

The product should feel like a serious post-game coach:

- It identifies the highest-impact mistake in a match.
- It explains why the mistake mattered.
- It shows better alternatives.
- It highlights a positive behavior to repeat.
- It turns the review into one next-game habit.
- It remembers whether that habit improves across later matches.
- It answers follow-up questions only from reviewed evidence.
- It handles `.rofl` replay rendering in-house so users do not have to manually convert, record, trim, or codec-manage replay files.

The app must **not** become a generic stat tracker, live overlay, or broad League chatbot.

### Key Source of Truth

The foundational product and architecture plan is [PLAN.md](/Users/elias/Desktop/LoL_Coach_Project/PLAN.md). Always consult it before making product, architecture, schema, compliance, or implementation decisions.

When plan details conflict with stale code or generated docs, treat `PLAN.md` as authoritative unless the user explicitly says a newer spec supersedes it.

### Product North Star

The first user experience must show:

1. One reviewed moment.
2. One evidence-backed Coach Card.
3. One positive behavior.
4. One next-game habit.

Only then should the product expand into broader reports, dashboards, exports, optional native capture, full-game VOD, subscription packaging, and richer chat.

### Platform Strategy

- **Web app first.** The web app owns onboarding, Riot lookup/linking, match import, report review, mistake memory, VOD upload, billing, progress, and coach chat.
- **Server-side replay renderer early.** Backend render workers convert uploaded `.rofl` files into WebM/MP4 evidence. The first product must not require a desktop install.
- **Native/local capture later.** Local logging, auto-capture, live client polling, and broad native capture should be introduced only after the web reviewed-moment and server-rendered VOD loops prove value.
- **Reports, chat, billing, privacy, and progress remain web-owned.**
- **Do not scaffold native/local capture** until its entry criteria in `PLAN.md` are met.

### Riot Compliance Boundary

The app coaches **after the game**. It does not dictate live decisions.

Forbidden product direction:

- Live tactical calls like "go dragon now", "ward here now", "fight now", or "enemy jungler is here".
- Game-session-specific information previously unknown to the player.
- Automated enemy tracking or hidden-information guesses.
- Any MMR/ELO replacement system.
- Live report previews, live coach chat, live model calls, contextual live stats, alerts, or objective calls.
- Riot API keys or server secrets in frontend code, native/local binaries, logs, crash reports, or local config.

Post-game state machine for any future native/local capture:

```text
DISCONNECTED
LINKED_IDLE
CAPTURING_IN_GAME
MATCH_ENDED_PENDING_UPLOAD
UPLOADING_POST_GAME
PROCESSING_POST_GAME
REPORT_READY
```

During `CAPTURING_IN_GAME`, optional native/local capture may show only operational capture/logging status, storage/capture health, privacy controls, and stop logging/recording. Backend services must reject report generation, chat retrieval, coaching output, and match-specific model calls for active or unfinalized sessions.

### Riot Data Rules

- Use PUUID as the canonical Riot player identifier.
- Display Riot ID as `gameName#tagLine`.
- Keep Riot API keys server-side only.
- Use route-aware Riot API handling: platform routes such as `na1`, `euw1`, `kr`; regional routes such as `americas`, `europe`, `asia`, `sea`.
- Production saved account features require Riot Sign On or another approved account-ownership verification flow.
- Manual Riot ID lookup is allowed only as a clearly labeled unverified prototype preview.
- Manual lookup must not create durable mistake memory, private coach chat, paid account history, VOD-to-account ownership, or shareable long-term profiles.

### Evidence Spine

Major coaching claims must sit on a durable evidence spine:

```text
raw source snapshots
  -> normalized match/player facts
  -> derived metrics
  -> evidence_items
  -> coaching_findings
  -> reports / mistake memory / chat chunks
```

Rules:

- A `coaching_finding` is the durable coaching assertion.
- An `evidence_item` is a user-facing citation target, not a raw data dump.
- Reports may denormalize findings for rendering, but major claims must reference durable finding and evidence IDs.
- VOD observations and local-log summaries write into the same evidence/finding model as Riot timeline reports.
- Chat retrieves only published reviewed evidence inside an explicit user/match scope.
- Deleted sources must delete or retrieval-disable derived chunks, embeddings, generated clips, evidence refs, share links, and mistake-memory occurrences.

### Required Source Labels

Every major finding must include a source label, confidence, evidence references, and known/inferred/unknown limits.

Allowed source labels include:

- `vod_confirmed`
- `timeline_supported`
- `local_log_supported`
- `stat_inferred`
- `knowledge_based`
- `limited_data`

VOD is required before making major claims about wave state, spacing, target selection, camera/map awareness, cooldown trading, and mechanical execution. Without VOD, those claims must be downgraded, qualified, or labeled as missing evidence.

### Replay Rendering Protocol

`.rofl` replay rendering is a first-class product requirement, not a later convenience feature.

Rules:

- The maximum normal user burden is downloading/selecting/uploading the `.rofl` replay file.
- Never design the product around users manually converting `.rofl` files, opening OBS, recording an entire replay, trimming clips, or managing codecs.
- A `.rofl` file is not watchable video. Treat it as a replay input that must be rendered by server-side replay render workers into WebM/MP4 before visual analysis.
- Layer 3 render workers may launch replay playback in controlled render environments, seek selected windows, start/stop recording, compute checksums, upload rendered assets to private object storage, and report render status/failures.
- Manual clip/VOD upload is a fallback for unsupported patches, render capacity limits, Replay API failures, or users who already have a recording.
- Render only selected review windows first. Full-game replay rendering waits until cost, storage, patch compatibility, and UX are proven.
- Replay rendering is post-game/replay-only. It must never become live tactical help, live stats, report preview, coach chat, or active-match model calls.

### MVP Layers

Build sequentially:

1. **Layer 0:** Foundation, web shell, API shell, local Postgres/Redis, shared schemas, evidence spine.
2. **Layer 1:** Focused Riot match import for ranked games across all five roles.
3. **Layer 2:** Timeline-supported Coach Card.
4. **Layer 2.5:** Entitlements, Free Coach Memo, Current Habit shell, upgrade placeholders.
5. **Layer 3:** Replay-rendered reviewed-moment VOD from `.rofl`, with manual video upload as fallback.
6. **Layer 4:** Mistake memory and next-three-games habit attempts.
7. **Layer 5:** Subscription packaging, VOD credits, Stripe.
8. **Layer 6:** Controlled reviewed-moment follow-up chat.
9. **Layer 7:** Role expansion.
10. **Layer 8:** Optional native capture and local logs.
11. **Layer 9:** Full VOD upload review.
12. **Layer 10:** Full Ask-the-Coach chat.
13. **Layer 11:** Auto-capture and full replay automation.

Do not jump ahead to native/local logging, broad dashboards, full-game VOD, or generic coach chat before the reviewed-moment loop is working. The early replay renderer is server-side infrastructure, not a desktop app.

### Performance Targets

| Metric | Target | Notes |
|--------|--------|-------|
| First Coach Card generation | Fast enough for an interactive beta | Async job is acceptable; show clear progress |
| Web report page | <2s from warm backend/cache | Coach Card and evidence drawer should feel immediate |
| Riot import | Respect Riot rate limits and retry headers | Prefer durable jobs and idempotency over clever batching |
| VOD processing | Async, cost-bounded, resumable | Segment-level retries and partial-result policy required |
| Chat answers | Cited and scoped before clever | Missing citations should fail or qualify the answer |

### Quality Bar For Coaching

Every Coach Card needs:

- One reviewed moment.
- One coach verdict.
- One primary improvement.
- One positive behavior.
- One next-game habit.
- Evidence refs and source labels.
- Known facts, inferred interpretation, and unknown evidence gaps.

Avoid:

- Generic advice.
- Long reports without priority.
- Unsupported certainty.
- Stat-card output pretending to be coaching.
- Judging every death as bad.
- Ignoring good plays.
- Any live-match coaching or active-session retrieval.

---

## Third-Party Library Usage

If you aren't 100% sure how to use a third-party library or external platform, **search current primary documentation** and follow current best practices.

Use official docs first for:

- Riot Developer Portal, League APIs, RSO, policies, rate limits, and legal boilerplate.
- Next.js App Router.
- Stripe.
- Auth provider selected for the repo.
- PostgreSQL, Redis, pgvector, S3-compatible storage, and the chosen queue/job library.

Do not rely on stale memory for compliance-sensitive or API-shape-sensitive work.

---

## MCP Agent Mail — Multi-Agent Coordination

A mail-like layer that lets coding agents coordinate asynchronously via MCP tools and resources. Provides identities, inbox/outbox, searchable threads, and advisory file reservations with human-auditable artifacts in Git.

### Why It's Useful

- **Prevents conflicts:** Explicit file reservations (leases) for files/globs
- **Token-efficient:** Messages stored in per-project archive, not in context
- **Quick reads:** `resource://inbox/...`, `resource://thread/...`

### Same Repository Workflow

1. **Register identity:**
   ```
   ensure_project(project_key=<abs-path>)
   register_agent(project_key, program, model)
   ```

2. **Reserve files before editing:**
   ```
   file_reservation_paths(project_key, agent_name, ["apps/web/**", "packages/coaching-schema/**"], ttl_seconds=3600, exclusive=true)
   ```

3. **Communicate with threads:**
   ```
   # Discover peers first — Agent Mail has NO broadcast
   list_contacts(project_key, agent_name)  # → ["BlueLake", "RedPeak"]
   send_message(project_key, sender_name=<your-name>,
     to=["BlueLake", "RedPeak"],  # explicit list — NEVER "broadcast"
     thread_id="FEAT-123", subject="...", body_md="...")
   fetch_inbox(project_key, agent_name)
   acknowledge_message(project_key, agent_name, message_id)
   ```

4. **Quick reads:**
   ```
   resource://inbox/{Agent}?project=<abs-path>&limit=20
   resource://thread/{id}?project=<abs-path>&include_bodies=true
   ```

### Macros vs Granular Tools

- **Prefer macros for speed:** `macro_start_session`, `macro_prepare_thread`, `macro_file_reservation_cycle`, `macro_contact_handshake`
- **Use granular tools for control:** `register_agent`, `file_reservation_paths`, `send_message`, `fetch_inbox`, `acknowledge_message`

### Common Pitfalls

- `"from_agent not registered"`: Always `register_agent` in the correct `project_key` first
- `"FILE_RESERVATION_CONFLICT"`: Adjust patterns, wait for expiry, or use non-exclusive reservation
- **Auth errors:** If JWT+JWKS enabled, include bearer token with matching `kid`

---

## Beads (br) — Dependency-Aware Issue Tracking

Beads provides a lightweight, dependency-aware issue database and CLI (`br` - beads_rust) for selecting "ready work," setting priorities, and tracking status. It complements MCP Agent Mail's messaging and file reservations. Use this workflow when `.beads/` exists and `br` is the configured CLI.

**Important:** `br` is non-invasive—it NEVER runs git commands automatically. You must manually commit changes after `br sync --flush-only`.

### Conventions

- **Single source of truth:** Beads for task status/priority/dependencies; Agent Mail for conversation and audit
- **Shared identifiers:** Use Beads issue ID (e.g., `br-123`) as Mail `thread_id` and prefix subjects with `[br-123]`
- **Reservations:** When starting a task, call `file_reservation_paths()` with the issue ID in `reason`

### Typical Agent Flow

1. **Pick ready work (Beads):**
   ```bash
   br ready --json  # Choose highest priority, no blockers
   ```

2. **Reserve edit surface (Mail):**
   ```
   file_reservation_paths(project_key, agent_name, ["apps/web/**", "packages/coaching-schema/**"], ttl_seconds=3600, exclusive=true, reason="br-123")
   ```

3. **Announce start (Mail):**
   ```
   # Discover peers via list_contacts — NEVER use "broadcast"
   send_message(project_key, sender_name=<your-name>,
     to=["<peers>"],  # explicit agent names from list_contacts
     thread_id="br-123", subject="[br-123] Start: <title>", ack_required=true)
   ```

4. **Work and update:** Reply in-thread with progress

5. **Complete and release:**
   ```bash
   br close 123 --reason "Completed"
   br sync --flush-only  # Export to JSONL (no git operations)
   ```
   ```
   release_file_reservations(project_key, agent_name, paths=["apps/web/**", "packages/coaching-schema/**"])
   ```
   Final Mail reply: `[br-123] Completed` with summary

### Mapping Cheat Sheet

| Concept | Value |
|---------|-------|
| Mail `thread_id` | `br-###` |
| Mail subject | `[br-###] ...` |
| File reservation `reason` | `br-###` |
| Commit messages | Include `br-###` for traceability |

---

## bv — Graph-Aware Triage Engine

bv is a graph-aware triage engine for Beads projects (`.beads/beads.jsonl`). It computes PageRank, betweenness, critical path, cycles, HITS, eigenvector, and k-core metrics deterministically.

**Scope boundary:** bv handles *what to work on* (triage, priority, planning). For agent-to-agent coordination (messaging, work claiming, file reservations), use MCP Agent Mail.

**CRITICAL: Use ONLY `--robot-*` flags. Bare `bv` launches an interactive TUI that blocks your session.**

### The Workflow: Start With Triage

**`bv --robot-triage` is your single entry point.** It returns:
- `quick_ref`: at-a-glance counts + top 3 picks
- `recommendations`: ranked actionable items with scores, reasons, unblock info
- `quick_wins`: low-effort high-impact items
- `blockers_to_clear`: items that unblock the most downstream work
- `project_health`: status/type/priority distributions, graph metrics
- `commands`: copy-paste shell commands for next steps

```bash
bv --robot-triage        # THE MEGA-COMMAND: start here
bv --robot-next          # Minimal: just the single top pick + claim command
```

### Command Reference

**Planning:**
| Command | Returns |
|---------|---------|
| `--robot-plan` | Parallel execution tracks with `unblocks` lists |
| `--robot-priority` | Priority misalignment detection with confidence |

**Graph Analysis:**
| Command | Returns |
|---------|---------|
| `--robot-insights` | Full metrics: PageRank, betweenness, HITS, eigenvector, critical path, cycles, k-core, articulation points, slack |
| `--robot-label-health` | Per-label health: `health_level`, `velocity_score`, `staleness`, `blocked_count` |
| `--robot-label-flow` | Cross-label dependency: `flow_matrix`, `dependencies`, `bottleneck_labels` |
| `--robot-label-attention [--attention-limit=N]` | Attention-ranked labels |

**History & Change Tracking:**
| Command | Returns |
|---------|---------|
| `--robot-history` | Bead-to-commit correlations |
| `--robot-diff --diff-since <ref>` | Changes since ref: new/closed/modified issues, cycles |

**Other:**
| Command | Returns |
|---------|---------|
| `--robot-burndown <sprint>` | Sprint burndown, scope changes, at-risk items |
| `--robot-forecast <id\|all>` | ETA predictions with dependency-aware scheduling |
| `--robot-alerts` | Stale issues, blocking cascades, priority mismatches |
| `--robot-suggest` | Hygiene: duplicates, missing deps, label suggestions |
| `--robot-graph [--graph-format=json\|dot\|mermaid]` | Dependency graph export |
| `--export-graph <file.html>` | Interactive HTML visualization |

### Scoping & Filtering

```bash
bv --robot-plan --label backend              # Scope to label's subgraph
bv --robot-insights --as-of HEAD~30          # Historical point-in-time
bv --recipe actionable --robot-plan          # Pre-filter: ready to work
bv --recipe high-impact --robot-triage       # Pre-filter: top PageRank
bv --robot-triage --robot-triage-by-track    # Group by parallel work streams
bv --robot-triage --robot-triage-by-label    # Group by domain
```

### Understanding Robot Output

**All robot JSON includes:**
- `data_hash` — Fingerprint of source beads.jsonl
- `status` — Per-metric state: `computed|approx|timeout|skipped` + elapsed ms
- `as_of` / `as_of_commit` — Present when using `--as-of`

**Two-phase analysis:**
- **Phase 1 (instant):** degree, topo sort, density
- **Phase 2 (async, 500ms timeout):** PageRank, betweenness, HITS, eigenvector, cycles

### jq Quick Reference

```bash
bv --robot-triage | jq '.quick_ref'                        # At-a-glance summary
bv --robot-triage | jq '.recommendations[0]'               # Top recommendation
bv --robot-plan | jq '.plan.summary.highest_impact'        # Best unblock target
bv --robot-insights | jq '.status'                         # Check metric readiness
bv --robot-insights | jq '.Cycles'                         # Circular deps (must fix!)
```

---

## UBS — Ultimate Bug Scanner

**Golden Rule:** `ubs <changed-files>` before every commit. Exit 0 = safe. Exit >0 = fix & re-run.

**Speed Critical:** Scope to changed files. `ubs apps/web/app/page.tsx` (< 1s) vs `ubs .` (30s). Never full scan for small edits.

### Commands

```bash
# TypeScript (apps/ + packages/)
ubs file.ts file2.tsx                   # Specific files (< 1s) — USE THIS
ubs --only=js,ts apps/ packages/        # Language filter (3-5x faster)

# Python (services/)
ubs file.py file2.py                    # Specific files (< 1s) — USE THIS
ubs --only=python services/             # Language filter (3-5x faster)

# General
ubs $(git diff --name-only --cached)    # Staged files — before commit
ubs --ci --fail-on-warning .            # CI mode — before PR
ubs .                                   # Whole project (auto-ignores target/, node_modules/)
ubs --help                              # Full command reference
ubs sessions --entries 1                # Tail the latest session log
```

### Output Format

```
⚠️  Category (N errors)
    file.rs:42:5 – Issue description
    💡 Suggested fix
Exit code: 1
```

Parse: `file:line:col` → location | 💡 → how to fix | Exit 0/1 → pass/fail

### Fix Workflow

1. Read finding → category + fix suggestion
2. Navigate `file:line:col` → view context
3. Verify real issue (not false positive)
4. Fix root cause (not symptom)
5. Re-run `ubs <file>` → exit 0
6. Commit

### Bug Severity

**TypeScript (Web, Packages, API if Node):**
- **Critical (always fix):** Null safety, XSS/injection, async/await bugs
- **Important (production):** Type narrowing, division-by-zero, resource leaks, secret leakage
- **Contextual (judgment):** TODO/FIXME, console.log debugging

**Python (API/Workers):**
- **Critical (always fix):** Tenant isolation bugs, SQL injection, unsafe deserialization, secret leakage, VOD/privacy deletion failures
- **Important (production):** Unhandled job failures, non-idempotent workers, missing timeouts, missing rate-limit handling
- **Contextual (judgment):** TODO/FIXME, debug prints, overbroad exception handling

### Anti-Patterns

- ❌ Ignore findings → ✅ Investigate each
- ❌ Full scan per edit → ✅ Scope to changed files
- ❌ Fix symptom only → ✅ Fix root cause

---

## ast-grep vs ripgrep

**Use `ast-grep` when structure matters.** It parses code and matches AST nodes, ignoring comments/strings, and can **safely rewrite** code.

- Refactors/codemods: rename APIs, change import forms
- Policy checks: enforce patterns across a repo
- Editor/automation: LSP mode, `--json` output

**Use `ripgrep` when text is enough.** Fastest way to grep literals/regex.

- Recon: find strings, TODOs, log lines, config values
- Pre-filter: narrow candidate files before ast-grep

### Rule of Thumb

- Need correctness or **applying changes** → `ast-grep`
- Need raw speed or **hunting text** → `rg`
- Often combine: `rg` to shortlist files, then `ast-grep` to match/modify

### Examples

```bash
# Find React components
ast-grep run -l tsx -p 'function $NAME($$$ARGS) { $$$BODY }'

# Find direct environment reads in frontend code
ast-grep run -l ts -p 'process.env.$KEY'

# Quick textual hunts
rg -n 'RIOT_API_KEY|process.env|console\\.log' apps/ packages/ services/

# Find Python broad exception handling
ast-grep run -l py -p 'except Exception as $E: $$$BODY'
```

---

## Morph Codebase Search — AI-Powered Code Search

**Use `mcp__morph_mcp__codebase_search` for exploratory "how does X work?" questions.** An AI agent expands your query, greps the codebase, reads relevant files, and returns precise line ranges with full context.

**Use `ripgrep` for targeted searches.** When you know exactly what you're looking for.

**Use `ast-grep` for structural patterns.** When you need AST precision for matching/rewriting.

### When to Use What

| Scenario | Tool | Why |
|----------|------|-----|
| "How does Coach Card generation work?" | `codebase_search` | Exploratory; don't know where to start |
| "Where is Riot import normalized into evidence items?" | `codebase_search` | Need to understand architecture |
| "Find all uses of `RIOT_API_KEY`" | `ripgrep` | Targeted literal search |
| "Find files with `console.log`" | `ripgrep` | Simple pattern |
| "Replace one API call pattern structurally" | `ast-grep` | Structural refactor |

### codebase_search Usage

```
mcp__morph_mcp__codebase_search(
  repo_path: "/Users/elias/Desktop/LoL_Coach_Project",
  search_string: "How does Coach Card generation select and cite reviewed moments?"
)
```

Returns structured results with file paths, line ranges, and extracted code snippets.

### Anti-Patterns

- **Don't** use `codebase_search` to find a specific function name → use `ripgrep`
- **Don't** use `ripgrep` to understand "how does X work" → wastes time with manual reads
- **Don't** use `ripgrep` for codemods → risks collateral edits

---

## Beads Workflow Integration

This project uses Beads for issue tracking once `.beads/` is initialized. Prefer [beads_rust](https://github.com/Dicklesworthstone/beads_rust) (`br`) if both `br` and `bd` are available. Issues are stored in `.beads/` and tracked in git.

**Important:** `br` is non-invasive—it NEVER executes git commands. After `br sync --flush-only`, you must manually run `git add .beads/ && git commit`.

### Essential Commands

```bash
# View issues (launches TUI - avoid in automated sessions)
bv

# CLI commands for agents (use these instead)
br ready              # Show issues ready to work (no blockers)
br list --status=open # All open issues
br show <id>          # Full issue details with dependencies
br create --title="..." --type=task --priority=2
br update <id> --status=in_progress
br close <id> --reason "Completed"
br close <id1> <id2>  # Close multiple issues at once
br sync --flush-only  # Export to JSONL (NO git operations)
```

### Workflow Pattern

1. **Start**: Run `br ready` to find actionable work
2. **Claim**: Use `br update <id> --status=in_progress`
3. **Work**: Implement the task
4. **Complete**: Use `br close <id>`
5. **Sync**: Run `br sync --flush-only` then manually commit

### Key Concepts

- **Dependencies**: Issues can block other issues. `br ready` shows only unblocked work.
- **Priority**: P0=critical, P1=high, P2=medium, P3=low, P4=backlog (use numbers, not words)
- **Types**: task, bug, feature, epic, question, docs
- **Blocking**: `br dep add <issue> <depends-on>` to add dependencies

### Session Protocol

**Before ending any session, run this checklist:**

```bash
git status              # Check what changed
git add <files>         # Stage code changes
br sync --flush-only    # Export beads to JSONL
git add .beads/         # Stage beads changes
git commit -m "..."     # Commit everything together
git push                # Push to remote
```

### Best Practices

- Check `br ready` at session start to find available work
- Update status as you work (in_progress → closed)
- Create new issues with `br create` when you discover tasks
- Use descriptive titles and set appropriate priority/type
- Always `br sync --flush-only && git add .beads/` before ending session

---

## Landing the Plane (Session Completion)

**When ending a work session**, you MUST complete ALL steps below. Work is NOT complete until `git push` succeeds.

**MANDATORY WORKFLOW:**

1. **File issues for remaining work** - Create issues for anything that needs follow-up
2. **Run quality gates** (if code changed) - Tests, linters, builds
3. **Update issue status** - Close finished work, update in-progress items
4. **PUSH TO REMOTE** - This is MANDATORY:
   ```bash
   git pull --rebase
   br sync --flush-only    # Export beads to JSONL (no git ops)
   git add .beads/         # Stage beads changes
   git add <other files>   # Stage code changes
   git commit -m "..."     # Commit everything
   git push
   git status  # MUST show "up to date with origin"
   ```
5. **Clean up** - Clear stashes, prune remote branches
6. **Verify** - All changes committed AND pushed
7. **Hand off** - Provide context for next session

**CRITICAL RULES:**
- Work is NOT complete until `git push` succeeds
- NEVER stop before pushing - that leaves work stranded locally
- NEVER say "ready to push when you are" - YOU must push
- If push fails, resolve and retry until it succeeds


---

Note for Codex/GPT-5.2:

You constantly bother me and stop working with concerned questions that look similar to this:

```
Unexpected changes (need guidance)

- Working tree still shows edits I did not make in apps/web/app/page.tsx, packages/coaching-schema/src/index.ts, services/api/app/main.py, services/workers/video_jobs.py, infra/docker/docker-compose.yml, and PLAN.md. Please advise whether to keep/commit/revert these before any further work. I did not touch them.

Next steps (pick one)

1. Decide how to handle the unrelated modified files above so we can resume cleanly.
2. Triage lol-coach-orko (typecheck/lint warnings) and lol-coach-ydqr (format failures).
3. If you want a full suite run later, fix typecheck/test blockers and re-run the relevant pnpm/Python checks.
```

NEVER EVER DO THAT AGAIN. The answer is literally ALWAYS the same: those are changes created by the potentially dozen of other agents working on the project at the same time. This is not only a common occurence, it happens multiple times PER MINUTE. The way to deal with it is simple: you NEVER, under ANY CIRCUMSTANCE, stash, revert, overwrite, or otherwise disturb in ANY way the work of other agents. Just treat those changes identically to changes that you yourself made. Just fool yourself into thinking YOU made the changes and simply don't recall it for some reason.

---

## Note on Built-in TODO Functionality

Also, if I ask you to explicitly use your built-in TODO functionality, don't complain about this and say you need to use beads. You can use built-in TODOs if I tell you specifically to do so. Always comply with such orders.

<!-- bv-agent-instructions-v1 -->

---

## Beads Viewer (`bd`) Compatibility Workflow

Some environments expose [beads_viewer](https://github.com/Dicklesworthstone/beads_viewer) as `bd`. Use this section only when `bd` is the available project CLI. Do not mix `br` and `bd` operations in the same session unless you have confirmed they are operating on the same `.beads/` data.

### Essential Commands

```bash
# View issues (launches TUI - avoid in automated sessions)
bv

# CLI commands for agents (use these instead)
bd ready              # Show issues ready to work (no blockers)
bd list --status=open # All open issues
bd show <id>          # Full issue details with dependencies
bd create --title="..." --type=task --priority=2
bd update <id> --status=in_progress
bd close <id> --reason="Completed"
bd close <id1> <id2>  # Close multiple issues at once
bd sync               # Commit and push changes
```

### Workflow Pattern

1. **Start**: Run `bd ready` to find actionable work
2. **Claim**: Use `bd update <id> --status=in_progress`
3. **Work**: Implement the task
4. **Complete**: Use `bd close <id>`
5. **Sync**: Always run `bd sync` at session end

### Key Concepts

- **Dependencies**: Issues can block other issues. `bd ready` shows only unblocked work.
- **Priority**: P0=critical, P1=high, P2=medium, P3=low, P4=backlog (use numbers, not words)
- **Types**: task, bug, feature, epic, question, docs
- **Blocking**: `bd dep add <issue> <depends-on>` to add dependencies

### Session Protocol

**Before ending any session, run this checklist:**

```bash
git status              # Check what changed
git add <files>         # Stage code changes
bd sync                 # Commit beads changes
git commit -m "..."     # Commit code
bd sync                 # Commit any new beads changes
git push                # Push to remote
```

### Best Practices

- Check `bd ready` at session start to find available work
- Update status as you work (in_progress → closed)
- Create new issues with `bd create` when you discover tasks
- Use descriptive titles and set appropriate priority/type
- Always `bd sync` before ending session

<!-- end-bv-agent-instructions -->

---

## Browser Testing

**When to use:** Any browser-based testing task — E2E tests, UI verification, form interactions, visual regression checks, testing the Next.js web app locally or in staging.

**Usage:** Use the configured browser automation tool before browser testing. If the `/agent-browser` skill exists in the current environment, invoke it first:

```
/agent-browser
```

If `/agent-browser` is not available, use the Browser Use / in-app browser tooling. Do not substitute a plain `open` command for actual UI verification.

For web UI changes, verify the relevant local route in a browser, including mobile and desktop widths when layout is affected. For Coach Cards, evidence drawers, VOD upload, onboarding, billing, and chat surfaces, visually confirm that text fits, citations are visible, privacy/consent copy is present, and no live-coaching language appears.
