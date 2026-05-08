# Reviewed Moment + Habit Beta - Generate Kickoff + Push

## First Action

Invoke the `/beads-to-execution` skill.

## Your Mission

Generate the implementation kickoff prompt, continuation push prompt, and status file that fresh agents will use to execute the bead graph. These files must be precise, self-contained, AgentMail-aware, and faithful to the 3-SOT artifacts.

## Source Documents

- `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md` - SOT #1
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md` - SOT #2
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-bootstrap.md` - environment setup
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-strategy.md` - SOT #3
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-architecture.md` - architecture
- Beads via `br ready --json`, `br list --json`, and `br show <id> --json`

Outputs:

- `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/reviewed-moment-habit-beta-kickoff.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/prompts/reviewed-moment-habit-beta-push.md`
- `/Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/status/reviewed-moment-habit-beta.yaml`

## Required Kickoff Content

Include:

- Mission and scope for Reviewed Moment + Habit Beta.
- Implementation boundary: what exists now, what agents are building, what must not be assumed.
- Core contracts: web-first, post-game-only, evidence spine, claim-level support labels, manual preview limits, server-side replay rendering, deletion propagation, current habit first, paid gates after useful habit/VOD states.
- Ordered source-of-truth loading.
- AgentMail setup and file reservation workflow.
- Bead completion policy: every bead must be fully completed before moving on.
- Work loop: pick -> claim -> reserve -> announce -> test first -> implement -> verify -> commit -> push -> close -> sync -> release -> loop.
- Exact commands and stack checks after scaffold.
- File surface map by phase/lane.
- Dependency spine and parallel execution guidance.
- No-deletion and no destructive git command reminders from `AGENTS.md`.
- `main` as the only branch name.

## Required Push Content

Include compact reminders:

- Re-read `AGENTS.md`.
- Load the spec/TDD/strategy/status paths.
- Work orders are beads: `br ready --json`.
- Core contracts.
- Bead completion policy.
- Work loop.
- Verification commands.
- File surfaces and dependency spine.
- AgentMail quick reference.

## Feature-Specific Guidance

The kickoff must tell agents:

- This repo was greenfield when pipemaxxer ran; verify current state before assuming no code exists.
- Use pnpm for TS/Next/packages and uv for Python.
- Use official docs for Riot, Next.js, Stripe, Supabase/Postgres/pgvector, Redis/queue, S3 storage, Railway, and OpenAI API when implementation depends on current API shape.
- Do not build native/local capture or browser-to-local League integration.
- Do not make users manually convert `.rofl`, record with OBS, trim clips, or manage codecs.
- Run `ubs <changed-files>` before every commit once code files exist.
- If `.beads/` exists, run `br sync --flush-only` before committing bead state.
- If git is still uninitialized, initialize according to `AGENTS.md` and use `main`.

## Verify Output

- [ ] Kickoff, push, and status files exist.
- [ ] Kickoff includes AgentMail setup and flat organization model.
- [ ] Kickoff includes file reservation workflow.
- [ ] Kickoff requires commit and push for completed beads.
- [ ] Kickoff and push prohibit partial bead completion.
- [ ] Status file points to all SOT docs and bead prefix.
- [ ] Verification commands match the project stack.

## Mandatory Stop

After these files are generated, stop. Human authorization is required before execution agents begin implementing beads.
