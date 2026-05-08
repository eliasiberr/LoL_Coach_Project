# AI LoL Coach - Continuation Push

You're working on the AI LoL Coach implementation. Here's how to resume.

## Read first (10 min)
1. `AGENTS.md` (skim "Beads Workflow", "Landing the Plane")
2. `docs/plan-hub/status/lol-coach-product.yaml` (current phase, completion stats)
3. `docs/plan-hub/prompts/lol-coach-product-kickoff.md` ONLY if you have not read it before

## Pick up next bead

First check for active audit-fix work:

```bash
br list --status open --label audit-fix --json | jq 'length'
br ready --label audit-fix --json | jq '.[0]'
```

If any `audit-fix` bead is open, use `docs/plan-hub/prompts/lol-coach-product-fix-beads-push.md` and do not continue normal phase work.

Normal phase work resumes only after the follow-up completion audit returns `VERDICT: COMPLETE`.

```bash
br ready --label phase-{current} --json | jq '.[0]'
br update <id> --status=in_progress
br show <id>
```

Current normal phase before the audit pause was `phase-2b-meta-validator-chain`; historical `phase-0a` scaffold work is closed. Work only `lolc` beads.

## Provider envs
The gitignored root `.env` already contains real provider credentials for Supabase, Riot, and OpenAI:

```text
SUPABASE_URL
NEXT_PUBLIC_SUPABASE_URL
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY
SUPABASE_SERVICE_ROLE_KEY
RIOT_API_KEY
OPENAI_API_KEY
```

Use these env vars in backend/worker/web config. Do not create fake provider stubs when a bead calls for real Riot import, Supabase Auth/client wiring, or OpenAI Responses API integration. Deterministic fixtures, OpenAI cassette replay, and the L3B mock render worker remain valid only where the bootstrap explicitly requires them. `DATABASE_URL`, `SUPABASE_DB_DIRECT_URL`, and `SUPABASE_JWKS_URL` may still need to be supplied when DB/Auth verification work opens.

## Reserve your edit surface
```text
file_reservation_paths(project_key="/Users/elias/Desktop/LoL_Coach_Project",
  agent_name=<your-name>, paths=["..."], ttl_seconds=3600, reason="<bead-id>")
```

Discover peers with `list_contacts(...)`; never broadcast. Announce with thread `<bead-id>` and subject `[<bead-id>] Start: <title>`.

## Work the bead
- Read the bead description fully; it embeds spec + TDD context.
- Make changes in the current layer only.
- Run `ubs <changed-files>`.
- Run quality gates per service: `pnpm lint && pnpm typecheck && pnpm test && pnpm build`, or `ruff check . && ruff format --check . && pyright && pytest`.

## Land the plane
1. Update bead: `br close <id> --reason "..."`
2. `br sync --flush-only`
3. `git add .beads/ <files>`
4. `git commit -m "<bead-id>: <summary>"`
5. `git push`
6. Verify with `git status` (must show "up to date with origin")

## If blocked
- Read `docs/specs/lol-coach-product-strategy.md` to confirm phase predecessors.
- Send AgentMail to thread `<bead-id>` requesting coordination.
- File a `SPEC_QUESTION` bead if the spec is genuinely ambiguous; do not guess.

## Hard constraints (always)
- Riot post-game-only (FR-CC-001)
- Tenant isolation (FR-CC-003)
- Synchronous deletion-aware retrieval (FR-CC-004)
- No legacy support-label names (FR-CC-008)
- `replay_world_vod` is not `uploaded_player_pov_vod` (FR-CC-010)
