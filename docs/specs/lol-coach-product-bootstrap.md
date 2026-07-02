# AI League of Legends Coach Test Bootstrap

Source TDD: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md`
Source spec: `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`
Generated: 2026-05-03

## Purpose

This bootstrap defines how agents set up and run the tests required by SOT #2. It is intentionally executable-oriented: environment, directories, fixtures, commands, and validation scripts.

## Provider Environment Contract

The root `.env` file is gitignored and already contains real provider credentials for implementation. Backend and worker code must read provider configuration from env vars and must not invent fake provider stubs when a layer requires real integration.

Available provider env vars:

| Env var | Owner | Use |
|---|---|---|
| `SUPABASE_URL` | API/workers | Backend Supabase project URL. |
| `NEXT_PUBLIC_SUPABASE_URL` | Web | Browser-safe Supabase project URL. |
| `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` | Web | Browser-safe Supabase publishable key. |
| `SUPABASE_SERVICE_ROLE_KEY` | API/workers only | Privileged server-side Supabase key; never expose to client bundles, logs, fixtures, cassettes, or AgentMail. |
| `RIOT_API_KEY` | API/workers only | Real Riot Web API access for P1 match import. Development keys expire; fail clearly on 401/403 rather than silently falling back to fake data. |
| `OPENAI_API_KEY` | Workers/API only | Real OpenAI Responses API access for P2+ synthesis and explicit cassette recording. |

Pending non-key connection config:

| Env var | Use |
|---|---|
| `DATABASE_URL` | Runtime DB URL for API/workers/tests. Local Docker may supply this until Supabase pooler/direct URLs are added. |
| `SUPABASE_DB_DIRECT_URL` | Direct Supabase Postgres URL for Alembic/migrations when available. |
| `SUPABASE_JWKS_URL` | Supabase Auth JWT verification endpoint, or equivalent JWT verification config. |

Allowed deterministic substitutes are test fixtures, OpenAI cassette replay, and the L3B mock render worker where this bootstrap explicitly calls for them. Product code paths should fail closed with a clear configuration error when required real env vars are absent; they should not return fake Riot matches, fake Coach Cards, fake Supabase users, or fake provider success.

## Required Local Services

Use Docker Compose from `infra/docker` once scaffolded. The first testable environment must include:

| Service | Local Target | Test Use |
|---|---|---|
| Postgres/Supabase-compatible Postgres | `localhost:54322` or project env | Real DB constraints, RLS/query filters, Alembic migrations, source deletion, evidence spine. |
| Redis | `localhost:6379` | Queue broker simulation and worker lease events; durable state still lives in Postgres. |
| MinIO | `localhost:9000` | S3-compatible object storage for replay/VOD/clip artifacts and signed URL tests. |
| Mock render worker | `localhost:9087` | Lease/heartbeat protocol, request/result contracts, render failure enum coverage. |
| Web app | `localhost:3000` | Playwright E2E for onboarding, Coach Card, Current Habit, VOD, billing, and chat surfaces. |
| API | `localhost:8000` | httpx/API integration tests and service-layer compliance gates. |

`infra/docker/docker-compose.yml` must define these service contracts before L0 can close:

| Service | Required Shape |
|---|---|
| `postgres` | Supabase-compatible Postgres or plain Postgres 16+ with named volume `lolcoach_postgres_data`, exposed test port, healthcheck using `pg_isready`, and init hook for extensions that are allowed in the active layer. `pgvector` is deferred until Layer 6 unless the scaffold explicitly enables it as inert metadata only. |
| `redis` | Redis 7+ with named volume or ephemeral test mode, exposed port, and healthcheck using `redis-cli ping`. |
| `minio` | S3-compatible storage with `MINIO_ROOT_USER`, `MINIO_ROOT_PASSWORD`, private buckets for replay/VOD/clip artifacts, and healthcheck at `/minio/health/live`. |
| `minio-init` | One-shot bucket/policy initializer that creates only private buckets and exits successfully when buckets already exist. |
| `mock-render-worker` | Optional local service profile for contract tests; may also be run directly with `uv run` from `services/replay-renderer`. It must not require a real Windows/macOS render host. |

## Clean Checkout Bootstrap

A fresh agent should be able to run the T1/T2 suite from a clean checkout with no hand-built services:

```bash
pnpm install
uv sync --directory services/api
uv sync --directory services/workers
uv sync --directory services/replay-renderer
docker compose -f infra/docker/docker-compose.yml up -d postgres redis minio
tests/shared/scripts/validate-prereqs.sh
```

Bring-up commands once the scaffold exists:

```bash
docker compose -f infra/docker/docker-compose.yml up -d postgres redis minio
uv run --directory services/api alembic upgrade head
uv run --directory services/replay-renderer python -m replay_renderer.mock_worker --port 9087
uv run --directory services/api uvicorn app.main:app --reload --port 8000
pnpm --filter web dev --port 3000
```

Layer-scoped migrations must be explicit. The scaffold should provide either Alembic labels or a project wrapper such as:

```bash
uv run --directory services/api python -m app.migrations.upgrade_to_layer L0
uv run --directory services/api python -m app.migrations.upgrade_to_layer L1
uv run --directory services/api python -m app.migrations.upgrade_to_layer L2
uv run --directory services/api python -m app.migrations.upgrade_to_layer L2.5
uv run --directory services/api python -m app.migrations.upgrade_to_layer L3A
uv run --directory services/api python -m app.migrations.upgrade_to_layer L3B
uv run --directory services/api python -m app.migrations.upgrade_to_layer L4
uv run --directory services/api python -m app.migrations.upgrade_to_layer L5
```

The migration wrapper must refuse unknown layer names and must not apply future-layer migrations when a lower layer is requested. Migration audit tests run after each layer command.

Layer tests run against the schema prefix required by that layer, not against `head`. For example, L2 tests require L0 + L1 + L2 schemas because L2 Coach Card generation depends on L1 match, participant, raw snapshot, derived metric, and review-window tables. The same L2 run must assert L3+ production tables are absent.

| Requested Test Layer | Apply These Schema Heads | Assert Future Tables Absent |
|---|---|---|
| L0 | L0 only | L1+ Riot/report/VOD/chat/memory/billing/native tables |
| L1 | L0 -> L1 | L2+ report/VOD/chat/memory/billing/native tables |
| L2 | L0 -> L1 -> L2 | L2.5+ entitlement, VOD/replay, chat, memory, billing, native tables |
| L2.5 | L0 -> L1 -> L2 -> L2.5 | L3+ VOD/replay, chat, memory, billing, native tables |
| L3A/L3B | L0 -> L1 -> L2 -> L2.5 -> active L3 head(s) | L4+ memory, billing, native/full-game tables |
| L4 | L0 -> L1 -> L2 -> L2.5 -> L3A -> L3B -> L4 | L5+ billing/native/full-game broad-chat tables |

Concrete example:

```bash
uv run --directory services/api python -m app.migrations.reset_test_db
uv run --directory services/api python -m app.migrations.upgrade_to_layer L2
pytest services/workers/tests/coaching services/api/tests/integration/reports -m layer_2
```

The L2 migration audit must pass both sides: L0/L1/L2 tables exist, and VOD/replay/memory/chat/billing/native production tables do not exist. If a lower-layer test needs shared future shapes, use `packages/coaching-schema` JSON Schema stubs, not production migrations.

Layer-to-head mapping must be explicit in code, fixtures, and docs. Use Alembic branch labels or a checked-in map similar to:

| Layer | Alembic Target Label | Must Exist After Upgrade | Must Not Exist Yet |
|---|---|---|---|
| L0 | `l0_head` | users/tenants, consent/deletion/export, source lifecycle, storage objects, analysis jobs, support-label enums, minimal model attempt artifacts | Riot import tables, report/finding/claim production tables, VOD/replay tables, chat, memory, billing, native capture |
| L1 | `l1_head` | Riot profiles/links, manual lookup sessions, matches, raw snapshots, participants, user match subjects, derived metrics, initial evidence/review windows | durable memory, private history chat, paid account history |
| L2 | `l2_head` | reports, reviewed moments, coaching findings/claims, claim evidence refs, report quality checks | VOD/replay production tables, chat production tables, memory production tables |
| L2.5 | `l2_5_head` | subscription entitlements, usage events, report entitlement snapshots | Stripe billing records, VOD credit ledger, private chat/share links unless explicitly shipped |
| L3A | `l3a_head` | selected-window VOD assets/jobs/segments and fallback upload contract | native capture, full-game VOD notebooks, broad chat chunks |
| L3B | `l3b_head` | replay assets/render jobs, render worker health/capability contract | broad old-patch/full-game replay automation |
| L4 | `l4_head` | practice habits, habit attempts, mistake patterns, occurrences, finding feedback | paid credits unless L5 active, native capture |
| L5 | `l5_head` | review credits, VOD credit ledger, Stripe/billing records | native capture, full-game VOD notebooks, full-history chat |

`T-L0-IT-900` is the empty-to-L0 migration gate. Later layer migration tests must repeat both presence and absence assertions so future tables cannot leak early.

Seed the minimal test graph before IT/E2E suites:

```bash
uv run --directory services/api python -m tests.fixtures.seed_minimal \
  --fixture verified_ranked_role_subject \
  --fixture manual_preview_subject \
  --fixture active_source_session \
  --fixture deleted_source_graph \
  --fixture renderable_replay_current_patch
```

Mock render worker setup for L3B contract tests:

```bash
uv run --directory services/replay-renderer python -m replay_renderer.mock_worker \
  --port 9087 \
  --capabilities services/replay-renderer/tests/fixtures/capabilities/current_patch_720p30.json \
  --failure-fixtures services/replay-renderer/tests/fixtures/failures/
```

The mock worker must support lease acquisition, heartbeat, phase status events, successful `replay_render_result`, and every required failure enum in §10.3.

L3B contract tests must run without a real render host by default:

```bash
pytest services/replay-renderer/tests/contract -m 'layer_3b and not real_render'
pytest services/api/tests/integration/replay -m 'layer_3b and not real_render'
```

Real render-host tests use `-m real_render` and are nightly/pre-release only.

## Proposed Test Layout

```text
apps/web/
  tests/unit/
  tests/e2e/
  tests/fixtures/
packages/coaching-schema/
  tests/
services/api/
  tests/unit/
  tests/integration/
  tests/migrations/
  tests/fixtures/ranked_roles/
    match_detail.json
    timeline.json
    expected_derived_metrics.json
services/workers/
  tests/unit/
  tests/integration/
  tests/cassettes/openai/
services/replay-renderer/
  tests/contract/
  tests/integration/
infra/docker/
  docker-compose.yml
  minio-init/
tests/shared/
  fixtures/
  manifests/
  scripts/
```

## Toolchain

| Area | Commands |
|---|---|
| TypeScript install | `pnpm install` |
| TypeScript tests | `pnpm lint && pnpm typecheck && pnpm test && pnpm build` |
| Web E2E | `pnpm --filter web test:e2e` |
| Python install | `uv sync` in each Python service workspace once scaffolded |
| Python checks | `ruff check . && ruff format --check . && pyright && pytest` |
| Bug scan | `ubs <changed-files>` before every commit |

## Pytest Markers

```ini
markers =
  layer_0: foundation and evidence schema
  layer_1: Riot import
  layer_2: timeline Coach Card
  layer_2_5: entitlements and Current Habit shell
  layer_3a: selected-window VOD contract
  layer_3b: replay render canary
  layer_3_5: evidence-gap upgrade copy
  layer_4: mistake memory and habit attempts
  layer_5: billing and credits
  layer_6: controlled follow-up chat
  layer_7: role/rank selected-window coaching depth
  layer_8: optional native/local capture
  layer_9: full VOD upload review
  layer_10: full Ask-the-Coach chat
  layer_11: auto-capture and replay automation
  cc: cross-cutting compliance
  real_render: requires an approved render host
  soak: longer deletion or durability test
```

Run examples:

```bash
pytest -m layer_2
pytest -m 'cc and not real_render'
pytest -m 'layer_3b and not real_render'
pytest -m real_render   # gated/nightly/pre-release only
pnpm --filter web test:e2e -- --project=chromium
```

## Prerequisite Validation Script

Create `tests/shared/scripts/validate-prereqs.sh` during scaffold:

```bash
#!/usr/bin/env bash
set -euo pipefail

need() { command -v "$1" >/dev/null || { echo "[FAIL] missing $1"; exit 1; }; echo "[PASS] $1"; }
need pnpm
need uv
need docker
need psql
need redis-cli
need node
need python3
need ffmpeg
need ubs

curl -fsS http://localhost:9000/minio/health/live >/dev/null && echo "[PASS] MinIO" || echo "[WARN] MinIO not running yet"
redis-cli ping >/dev/null && echo "[PASS] Redis" || echo "[WARN] Redis not running yet"
psql "$DATABASE_URL" -c 'select 1' >/dev/null && echo "[PASS] Postgres" || echo "[WARN] Postgres unavailable"
```

## Minimal Fixture Set

| Fixture | Required Fields | Used By |
|---|---|---|
| verified_ranked_role_subject | tenant, user, PUUID, Riot ID, ranked match, subject role, rank band, rso_verified link | L1/L2/L4/L6/L7 |
| manual_preview_subject | manual lookup session, short retention, memory/chat/share flags false | FR-CC-005 |
| active_source_session | states created/ingesting/unfinalized plus active_match_detected | FR-CC-001/006 |
| deleted_source_graph | source -> snapshot -> metric -> evidence -> claim -> finding -> report -> chat chunk -> memory occurrence | FR-CC-004 |
| timeline_candidate_match | deaths/objectives/items/CS windows, no VOD | L2 Coach Card |
| renderable_replay_current_patch | replay asset metadata, selected window, compatible environment | L3B contract/real render |
| unsupported_patch_replay | stale patch/client mismatch | render failure enum and patch rollover |
| low_alignment_vod | clip with alignment >7s error | timestamp alignment and support-label downgrade |
| chat_scope_fixture | published chunks plus cross-user/deleted/active distractors | L6/L10 retrieval |

Ranked role Riot payload fixtures live under `services/api/tests/fixtures/ranked_roles/`. They must cover top, jungle, mid, ADC, and support; include low/mid/high rank-band examples; include at least one death-before-objective case, one bad reset/unspent-gold case, one farm-drop case, one positive disciplined fight-entry case, and one ineligible non-ranked distractor. Legacy `ranked_adc` fixtures may remain only as transitional source data until migrated; new tests should target `ranked_roles`.

OpenAI cassette tapes live under `services/workers/tests/cassettes/openai/` and are keyed by `prompt_version`, `model_version`, `generator_version`, input schema version, and `input_digest`. Cassettes must never contain raw signed URLs, Riot API keys, private video URLs, chat secrets, or unredacted user content.

Default AI test mode is cassette replay:

```bash
AI_CASSETTE_MODE=replay pytest services/workers/tests -m 'layer_2 or layer_3a or layer_6'
```

New cassette recording is an explicit maintainer action:

```bash
AI_CASSETTE_MODE=record OPENAI_API_KEY=... pytest services/workers/tests/coaching/test_openai_contract.py -k T-L3A-CT-900 --rewrite-cassettes
```

Cassette rewrites require a version bump protocol:

1. Increment `responses_api_contract_version` when the OpenAI Responses API request/response envelope changes.
2. Increment `cassette_schema_version` when local cassette metadata/redaction structure changes.
3. Persist `prompt_version`, `model_version`, `generator_version`, `responses_api_contract_version`, `cassette_schema_version`, and `input_digest` in every cassette and model attempt artifact.
4. Run the rewrite only with `--rewrite-cassettes`; tests must refuse record mode without the flag.
5. Run the redaction audit and `T-L3A-CT-900` before commit.
6. CI must set `AI_CASSETTE_MODE=replay`, must reject `--rewrite-cassettes`, and must fail closed if a cassette is missing or has stale version metadata.

Recorded cassettes must be redacted before commit and reviewed by `T-L3A-CT-900`; tests must fail closed if a cassette is missing in replay mode.

## Test Skeletons

Python integration tests should use this structure:

```python
def test_active_source_session_blocks_report_generation(api_client, db_session, active_source_session):
    print("[TEST_START] T-CC-CC-900 not-yet-post-game lockout")
    response = api_client.post(f"/reports/{active_source_session.id}/generate")
    assert response.status_code == 409
    assert response.json()["error_code"] == "not_yet_post_game"
    assert db_session.query(AnalysisJob).filter_by(source_session_id=active_source_session.id).count() == 0
    print("[TEST_END] PASS")
```

TypeScript schema tests should use this structure:

```ts
it('rejects legacy support labels before persistence', () => {
  console.info('[TEST_START] support-label canonical enum');
  const result = CoachingClaimSchema.safeParse({ support_label: 'confirmed_from_vod' });
  expect(result.success).toBe(false);
  console.info('[TEST_END] PASS');
});
```

Playwright tests should capture before/after screenshots and accessibility state:

```ts
test('Coach Card readability at 320px', async ({ page }) => {
  console.info('[TEST_START] 90-second readability 320');
  await page.setViewportSize({ width: 320, height: 800 });
  await page.goto('/reports/fixture-timeline-coach-card');
  await expect(page.getByTestId('coach-verdict')).toBeInViewport();
  await expect(page.getByTestId('primary-habit')).toBeInViewport();
  await expect(page.getByTestId('positive-behavior')).toBeInViewport();
  await page.screenshot({ path: 'test-results/readability-320.png', fullPage: false });
  console.info('[TEST_END] PASS');
});
```

## Coverage Drift Checks

Run after editing PLAN.md or the TDD:

```bash
plan_frs=$(mktemp)
tdd_frs=$(mktemp)
awk 'BEGIN{in_app=0} /^## Appendix A:/{in_app=1} !in_app { while (match($0,/\[FR-[^]]+\]/)) { id=substr($0,RSTART+1,RLENGTH-2); print id; $0=substr($0,RSTART+RLENGTH) } }' PLAN.md | sort -u > "$plan_frs"
rg -o 'FR-CC-[0-9]{3}' PLAN.md | sort -u >> "$plan_frs"
sort -u "$plan_frs" -o "$plan_frs"
rg -o 'FR-(§[^ |,]+|ADR-[0-9.]+-[0-9]+|CC-[0-9]{3})' docs/specs/lol-coach-product-tdd.md | sort -u > "$tdd_frs"
comm -23 "$plan_frs" "$tdd_frs"

# Should print nothing.
```

Test-ID trace check:

```bash
node - <<'CHECK'
const fs = require('fs');
const tdd = fs.readFileSync('docs/specs/lol-coach-product-tdd.md', 'utf8');
const ids = [...new Set(tdd.match(/T-[A-Z0-9.]+-(?:UT|IT|E2E|CT|CC|UX|PERF|SEC)-\d+/g) || [])];
const rows = tdd.split(/\n/).filter(l => l.startsWith('| T-'));
const traced = new Set(rows.filter(l => /FR-(§|ADR-|CC-)/.test(l)).flatMap(l => l.match(/T-[A-Z0-9.]+-(?:UT|IT|E2E|CT|CC|UX|PERF|SEC)-\d+/g) || []));
const missing = ids.filter(id => !traced.has(id));
if (missing.length) { console.error(missing.join('\n')); process.exit(1); }
console.log('[PASS] all test IDs have FR traces');
CHECK
```

## CI Policy

Every PR runs T1/T2 tests for touched areas plus coverage drift checks. Nightly runs T3 plus all cross-cutting compliance suites. Pre-release runs T4, including Playwright viewport/a11y, deletion soak, storage privacy checks, and real render-host canary if an approved environment exists.

Layer 8 entry criteria are gated by `T-L8-PERF-900`. The test writes:

```text
tests/shared/manifests/layer_8_readiness.yaml
```

The YAML must contain one key per FR `FR-§16-L8-017` through `FR-§16-L8-025`, with `status`, `evidence_artifact`, `checked_at`, and `blocking_reason`. L8 beads may start only when every status is `pass`.

## Success Criteria Coverage Summary

| Subsystem | Required Tests | Status |
|---|---:|---|
| FR coverage matrix | 2433 FR rows | Covered |
| Cross-cutting constraints | 10 constraints across >=3 layers | Covered |
| State machines | 45 transition and alternate-path tests | Covered |
| Quality gates | 15 gate classes plus order test | Covered |
| Migration boundaries | 20 presence/absence tests | Covered |
| Render failure enum | 34 enum tests | Covered |
| Layer E2E gates | 15 vertical slices | Covered |
| Sub-optimization fail modes | 40 append-only 900-range tests plus 1 L4 parametric threshold matrix | Covered |
