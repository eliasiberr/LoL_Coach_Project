# AI League of Legends Coach

A web-first, evidence-grounded post-game coaching platform for League of Legends. The product identifies one high-impact reviewed moment, explains why it mattered, assigns one next-game habit, and tracks whether that habit improves across later matches.

## Product principles

- Post-game coaching only; no live-match decision assistance.
- Reviewed moments and Coach Cards before broad dashboards.
- Claims are tied to timeline, replay, VOD, or explicitly limited evidence.
- Coaching is calibrated by role and rank rather than applying generic advice.
- Replay-world evidence is kept distinct from player point-of-view evidence.

## Architecture

- `apps/web`: Next.js user experience and review workflow.
- `packages/shared`: Shared TypeScript contracts.
- `services/api`: FastAPI application and persistence modules.
- `services/workers`: Analysis and coaching workers.
- `services/replay-renderer`: Replay-render job orchestration.
- `infra`: Local service and database infrastructure.
- `docs/specs`: Product, TDD, bootstrap, and implementation strategy documents.

## Development

```bash
pnpm install
pnpm lint
pnpm typecheck
pnpm test
pnpm build
```

Python service-specific setup and test commands are documented in `docs/specs/lol-coach-product-bootstrap.md`. Copy `.env.example` to `.env` and provide local credentials; never commit `.env`.

## Status

Implemented monorepo prototype with the reviewed-moment workflow, role/rank contracts, API and worker modules, replay-render orchestration, migrations, and automated tests. Replay infrastructure and external beta readiness remain gated by the validation requirements in `PLAN.md`.

## Riot policy boundary

This is an independent project and is not endorsed by Riot Games. League of Legends and Riot Games are trademarks or registered trademarks of Riot Games, Inc. The product must remain within applicable Riot policies and API terms.
