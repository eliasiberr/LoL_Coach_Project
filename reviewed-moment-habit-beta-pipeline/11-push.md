# Reviewed Moment + Habit Beta - Pipeline Push

Use this prompt when continuing the pipeline after handoff generation or during bead execution coordination.

## Re-Orient

1. Re-read `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md`.
2. Feature: Reviewed Moment + Habit Beta.
3. Source docs:
   - `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md`
   - `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md`
   - `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-strategy.md`
   - `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/status/reviewed-moment-habit-beta.yaml`
4. Work orders are beads: `br ready --json`.

## Core Contracts

- Web-first Reviewed Moment + Habit Beta.
- Post-game only; no live tactical help or active-match report/chat/model calls.
- First useful outcome: one reviewed moment, one Coach Card, one positive behavior, one next-game habit, Current Habit routing.
- Evidence spine is durable and auditable.
- Claims have support labels, confidence, evidence refs, and known/inferred/unknown limits.
- Replay rendering is server-side selected-window infrastructure.
- Replay-world VOD is not player POV.
- Manual Riot ID lookup is unverified and cannot unlock ownership-dependent durable features.
- Source deletion synchronously disables retrieval/share/model context.
- Paid gates follow useful Coach Card/habit and real VOD state semantics.

## Bead Completion Policy

Every bead you claim must be fully completed. Complete means code, tests, checks, commit, push, bead close/sync, AgentMail completion, and file reservation release. No partial work and no unfinished bead handoff unless genuinely blocked by another agent's conflicting change.

## Work Loop

1. Check AgentMail inbox and acknowledge relevant messages.
2. Run `br ready --json`.
3. Pick the highest-priority ready task bead.
4. Read the bead fully.
5. Reserve files through AgentMail before editing.
6. Announce the claim in a thread named for the bead ID.
7. Write tests first where the bead touches code.
8. Implement the full bead.
9. Verify with the bead's commands and relevant stack checks.
10. Run `ubs <changed-files>` for changed code files.
11. Stage specific files only.
12. Commit with the bead ID prefix.
13. Push.
14. Close the bead, run `br sync --flush-only`, announce completion, release reservations.
15. Loop to the next ready bead.

## Verification Baseline

After scaffold exists:

```bash
pnpm install
pnpm lint
pnpm typecheck
pnpm test
pnpm build
ruff check .
ruff format --check .
pyright
pytest
ubs <changed-files>
```

Scope commands to touched packages/services when appropriate.

## If Blocked

Diagnose first. Read the error and affected files. Fix the root cause when it is inside your bead scope. Escalate through AgentMail only when another agent's reserved or committed surface blocks you, and include file path, line number, command output summary, and exact needed decision.
