# AI LoL Coach - Fix Beads Continuation Push

## Current Reality - Historical Prompt

This prompt was written for the Batch 12 audit-fix lane. That lane is complete unless live Beads show new open `audit-fix` items.

Before using this prompt, check:

```bash
br list --status open --label audit-fix --json | jq 'length'
br ready --label audit-fix --json
```

If the count is `0`, do not execute this prompt; return to the normal current phase in `docs/plan-hub/status/lol-coach-product.yaml`.

If live Beads show open `audit-fix` work, execute those fix beads and pause normal phase work until fixes close and re-audit returns `COMPLETE`.

## Read first
1. `AGENTS.md` (skim rules, Agent Mail, Beads, UBS, quality gates)
2. `lol-coach-product-pipeline/audit-report-batch-12.md`
3. `lol-coach-product-pipeline/13-execute-fix-beads.md`
4. The live bead: `br show <id>`

## Pick up next fix bead
```bash
br ready --label audit-fix --json | jq '.[0]'
br list --status open --label audit-fix --json
br update <id> --status=in_progress
br show <id>
```

Prefer ready critical/compliance fixes first: `lolc-n1uv`, `lolc-urdq`, `lolc-zuno`. As of 2026-05-08, the open ready audit-fix set is `lolc-n1uv`, `lolc-urdq`, `lolc-mayu`, `lolc-ah9m`, `lolc-5ngr`, `lolc-r8uj`, `lolc-gcj1`, `lolc-25cy`, `lolc-k718`, `lolc-5p4z`, `lolc-puf9`, `lolc-zuno`, `lolc-rhj3`, and `lolc-oqvw`. Re-check live Beads before claiming because this list can change.

## Reserve your edit surface
```text
file_reservation_paths(project_key="/Users/elias/Desktop/LoL_Coach_Project",
  agent_name=<your-name>, paths=["..."], ttl_seconds=3600, reason="<bead-id>")
```

Discover peers with `list_contacts(...)`; never broadcast. Use thread `<bead-id>` and subject `[<bead-id>] Start: <title>`.

## Work the fix
- Read the bead description and notes fully; they contain file anchors, spec refs, TDD IDs, and acceptance criteria.
- Keep scope to the bead. File a separate `audit-fix` bead for any deeper gap.
- Add or repair the exact TDD IDs named by the bead as executable, searchable test literals.
- Use real provider/render paths where required; deterministic cassettes and mock renderer samples only satisfy tests that explicitly allow them.
- Run `ubs <changed-files>`.
- Run targeted tests first, then relevant gates: `pnpm lint && pnpm typecheck && pnpm test && pnpm build`, or `ruff check . && ruff format --check . && pyright && pytest`.

## Land the fix
1. `br close <id> --reason "Fix applied per audit-fix acceptance criteria; tests and ubs pass."`
2. `br sync --flush-only`
3. `git add .beads/ <changed-files>`
4. `git commit -m "<bead-id>: <summary>"`
5. `git push`
6. `git status` must show `main` up to date with `origin/main`

## When all fixes are closed
```bash
br list --status open --label audit-fix --json | jq 'length'
```
If the count is `0`, run step 12 again with `/bead-completion-audit`. If the re-audit creates more `audit-fix` beads, execute them. Only proceed to archive after the completion audit says `VERDICT: COMPLETE`.

## If blocked
- Re-check `PLAN.md`, TDD, strategy, bootstrap, and the Batch 12 audit report.
- File a `SPEC_QUESTION` bead if the spec is genuinely ambiguous.
- Block the current fix bead on the question, send Agent Mail on thread `<bead-id>`, and pick another ready `audit-fix` bead.

## Hard constraints
- No file deletion, destructive cleanup, or script-based code rewrites; use `main` only.
- No skipped, xfailed, weakened, or fake-success tests.
- Riot coaching remains post-game-only with canonical support labels only.
- Preserve tenant isolation, evidence spine citations, and synchronous deletion-aware retrieval.
