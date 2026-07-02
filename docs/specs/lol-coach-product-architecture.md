# AI League of Legends Coach Architecture

Source spec: `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`
Generated: 2026-05-03

## Product Shape

The product is a web-first post-game coach. The first loop is: import one ranked match for top, jungle, mid, ADC, or support, select one reviewed moment, generate one evidence-backed and rank-calibrated Coach Card, commit one next-three-games habit, optionally render a selected-window `.rofl` replay into video evidence, and later classify habit attempts.

The MVP role decision is all-role depth, not ADC-first eligibility with thin labels. Top, jungle, mid, ADC, and support each need role-specific reviewed-moment taxonomy, VOD evidence rules, quality gates, and habit patterns. Coaching must also calibrate by rank band: lower ranks get one clear fundamental habit, while higher ranks can receive more intricate tempo, matchup, and decision-tree analysis when evidence supports it.

## System Context

| Boundary | Owner | Notes |
|---|---|---|
| Web app | `apps/web` | Next.js App Router, React, TypeScript, Tailwind/local UI primitives. Owns onboarding, report review, Current Habit, VOD/replay upload, privacy, billing, and chat UI. |
| API | `services/api` | FastAPI, SQLAlchemy 2.x, Alembic, Pydantic. Owns auth/session, tenant isolation, source lifecycle, reports, evidence APIs, render orchestration, deletion, entitlements, chat APIs. |
| Workers | `services/workers` | Python workers for Riot import, deterministic metrics, candidate claims, OpenAI Responses API calls, quality gates, VOD analysis, memory, chat chunking. |
| Replay renderer | `services/replay-renderer` | Host-portable Python orchestration plus specialized render environment. Leases jobs, launches compatible replay clients, records selected windows, uploads private WebM/MP4. |
| Shared schemas | `packages/coaching-schema` | TypeScript schemas plus generated JSON Schema for Python validation. Canonical support labels and evidence/finding/report/chat contracts live here. |
| Data stores | Supabase Postgres, Redis, R2/Supabase Storage | Postgres is durable truth; Redis is queue/cache only; object storage is private and deletion-aware. |
| Auth | Supabase Auth | MVP auth provider for login/session, with FastAPI verifying Supabase JWTs server-side before private report, memory, VOD, or chat access. |

## Provider Boundaries

Real provider credentials are available in the gitignored root `.env` for implementation. Services must consume these through env configuration, not committed files or hardcoded values:

| Provider | Env vars | Service boundary |
|---|---|---|
| Supabase | `SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_SERVICE_ROLE_KEY` | Web uses only `NEXT_PUBLIC_*`; API/workers may use server-only Supabase config. |
| Riot | `RIOT_API_KEY` | API/workers only; never browser-visible. Used for L1 real Riot ID, PUUID, match list, detail, and timeline import. |
| OpenAI | `OPENAI_API_KEY` | Workers/API only; used for Responses API calls and explicit cassette recording. |

`DATABASE_URL`, `SUPABASE_DB_DIRECT_URL`, and `SUPABASE_JWKS_URL` are expected runtime connection/auth values once DB connectivity and Supabase Auth verification are wired. Until those are provided, local Docker Postgres can satisfy migration/test work, but production-facing API code should keep the Supabase Postgres/Auth boundary intact.

Mock render workers, Riot fixtures, and OpenAI cassette replay are test media, not product behavior. Production code paths must fail closed on missing credentials or unsupported provider states rather than fabricating data.

## Evidence Spine

```text
raw source snapshots
  -> normalized match/player facts
  -> derived metrics
  -> evidence_items
  -> coaching_claims
  -> coaching_findings
  -> reports / mistake memory / chat chunks
```

A report may denormalize for rendering, but durable coaching truth lives in claims/findings/evidence. Chat and memory cite those objects; they do not become alternate truth stores. Source deletion synchronously disables retrieval before any async cleanup.

## State And Compliance Boundaries

All match-specific coaching requires a finalized, post-game-eligible source session. Active/unfinalized states reject report generation, model calls, evidence drawers, memory promotion, and chat retrieval at service and data layers. Optional native/local capture is later and may show only capture/logging status during a game.

## Layered Migration Strategy

L0 establishes monorepo, schemas, Postgres/Redis, privacy, source lifecycle, and evidence spine. L1 imports ranked Riot matches for all five roles. L2 publishes role/rank-calibrated timeline Coach Cards. L2.5 adds entitlement/Current Habit scaffolding. L3A defines VOD/replay storage and state machines. L3B proves narrow replay render canary. L3.5 adds honest evidence-gap copy. L4 persists memory/habit attempts. The role/rank VOD-depth track makes selected-window coaching genuinely deep for top, jungle, mid, ADC, and support before monetized beta hardening. L5 monetizes credits. L6 controls reviewed-moment chat. Later layers expand native capture, full-game VOD notebooks, full chat, and automation only after entry gates pass.

## Core Risks Controlled By Tests

- Riot compliance: post-game-only and no live tactical help.
- Tenant isolation and no cross-user retrieval.
- Manual-preview subjects cannot unlock durable/private/paid/history features.
- Replay-world VOD is not player POV.
- Quality gates block publication, memory, and chat instead of soft-warning.
- Source deletion immediately disables retrieval, sharing, memory, and model context.
