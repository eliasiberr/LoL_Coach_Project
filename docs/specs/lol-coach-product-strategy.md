# AI League of Legends Coach - Implementation Strategy

## Source Documents

| Document | Path | Role |
|---|---|---|
| Spec | `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` | SOT #1 - WHAT to build |
| TDD | `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md` | SOT #2 - HOW to verify |
| Bootstrap | `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md` | Test environment expectations |
| Manifest | `/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml` | Pipeline paths and layer graph |
| Agent rules | `/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md` | Repo conventions and quality checks |

This strategy is SOT #3. It defines ordering, dependencies, batches, gates, and expected bead sizing only. It does not redefine requirements, acceptance criteria, schema shape, UI behavior, prompts, or test assertions.

Phase IDs and names are stable downstream identifiers. Renumber only for a product-level phase rename.

Next-phase selection rule: choose the earliest phase whose predecessors are closed and whose gate criteria are not closed; split by the Agent Split column when multiple agents are available.

## Phase Order Table

| Phase | Layer | Name | Predecessor | Parallel With | Gate Criteria | Expected Beads | Agent Split |
|---|---|---|---|---|---|---:|---|
| P0a | L0 | Monorepo scaffold | None | None | `T-L0-CT-900`, `T-L0-CT-901`, `T-L0-IT-901`, `T-L0-IT-903`, `T-L0-E2E-001`, `T-L0-E2E-900` | 7 | 1-2 |
| P0b | L0 | Evidence spine schemas | P0a | None | `T-L0-IT-900`, `T-L0-IT-066..068`, `T-L0-CT-902`, `T-L0-CT-023..028`, `T-L0-UT-151`, `T-CC-IT-012`, `T-CC-CT-900` | 14 | 2-3 |
| P0c | L0 | Privacy and Riot disclaimer surfaces | P0b | Late P0a UI/API shell hardening | `T-L0-SEC-043..048`, `T-L0-CC-029..039`, `T-L0-UX-054..061`, `T-CC-CC-900`, `T-CC-SEC-034` | 5 | 1-2 |
| P1a | L1 | Riot read path and raw snapshots | P0b, P0c | None | `T-L1-IT-006..010`, `T-L1-IT-900`, `T-L1-SEC-010..011`, `T-L1-CC-008..019`, `T-L1-E2E-001` | 8 | 2 |
| P1b | L1 | Derived metrics and review windows | P1a | L2a contract preparation | `T-L1-UT-073..078`, `T-L1-IT-008..011`, `T-L1-UX-016..019`, `T-L1-PERF-001..003` | 10 | 2 |
| P2a | L2 | Timeline candidate claim generation | P1b | P2c UI skeletons without publication | `T-L2-UT-339..350`, `T-L2-CT-009..013`, `T-L2-CC-032..036`, `T-L2-CC-047`, `T-L2-UX-082` | 6 | 1-2 |
| P2b | L2 | Timeline Coach Card synthesis | P2a | None | `T-L2-IT-900..905`, `T-L2-CC-032..047`, `T-L2-PERF-900`, `T-L2-E2E-001`, `T-CC-IT-012`, `T-CC-CC-900` | 12 | 2-3 |
| P2c | L2 | Coach Card UI and habit handoff | P2b | None | `T-L2-UX-081..090`, `T-L2-UX-900..901`, `T-L2-IT-024`, `T-L2-E2E-001` | 7 | 1-2 |
| P2.5a | L2.5 | Internal entitlement scaffolding | P2c | Early L3A0 planning | `T-L2.5-E2E-001`, `T-L2.5-IT-006..008`, `T-L2.5-UT-014..020`, `T-L2.5-UX-014..027`, `T-L2.5-SEC-001..002` | 6 | 1-2 |
| P3A0 | L3A | VOD/replay shared contract slice | P2b, P2.5a | P3B0 | `T-L3A-IT-037..041`, `T-L3A-CT-017`, `T-L3A-CC-010`, `T-L3A-SEC-025` | 5 | 1 |
| P3A | L3A | VOD/replay fallback pipeline | P3A0 | P3B0, P3B | `T-L3A-E2E-001..002`, `T-L3A-IT-042..076`, `T-L3A-IT-900..905`, `T-L3A-CT-018`, `T-L3A-CT-900`, `T-L3A-PERF-900`, `T-L3A-SEC-026..029`, `T-L3A-CC-011..020` | 15 | 2-3 |
| P3B0 | L3B | Render-host readiness pre-phase | P3A0 | P3A | `T-L3B-CT-001..003`, `T-L3B-CT-007`, `T-L3B-IT-001..018`, `T-L3B-PERF-001..013` | 4 | 1 |
| P3B | L3B | Replay render canary | P3A0, P3B0 | P3A | `T-L3B-E2E-001..004`, `T-L3B-IT-019..039`, `T-L3B-IT-900`, `T-L3B-CT-008..044`, `T-L3B-CC-009..018`, `T-L3B-CC-900`, `T-L3B-PERF-014..017`, `T-L3B-UT-016..030`, `T-L3B-UX-023..028` | 14 | 2-3 |
| P3.5 | L3.5 | Evidence-gap packaging states | P2.5a, P3A, P3B | None | `T-L3.5-E2E-001`, `T-L3.5-UX-001..010`, `T-L3.5-UT-001..004`, `T-L3.5-IT-001`, `T-L3.5-SEC-001..002`, `T-L3.5-CC-001`, `T-L3.5-PERF-001` | 5 | 1-2 |
| P4 | L4 | Thin habit attempts and beta memory | P2c | P3A/P3B VOD enrichment only | `T-L4-E2E-001`, `T-L4-IT-009..014`, `T-L4-IT-900..901`, `T-L4-UT-126..142`, `T-L4-UX-022`, `T-L4-SEC-012..013`, `T-L4-CC-004..014` | 12 | 2-3 |
| P5 | L5 | Monetization and credits | P2.5a, P3.5, P4 | None | `T-L5-E2E-001..002`, `T-L5-IT-900`, `T-L5-UT-082..085`, `T-L5-UT-900..902`, `T-L5-UX-080..084`, `T-L5-SEC-010..013`, `T-L5-CC-005..015` | 8 | 2 |
| P6 | L6 | Controlled reviewed-moment follow-up | P4 | None | `T-L6-E2E-001`, `T-L6-IT-006`, `T-L6-PERF-900`, `T-L6-UT-066..072`, `T-L6-CT-007..008`, `T-L6-UX-027..029`, `T-L6-SEC-014..015`, `T-L6-CC-013..023` | 8 | 2 |
| P4.5 | L7 | Role/rank selected-window VOD-depth track | P2b, P3A/P3B evidence contracts, P4 habit shell | P5 planning only | `T-L7-E2E-001`, `T-L7-SEC-001`, `T-L7-UX-001..002`, `T-L7-UT-001..003` plus rank-calibration gates from feature spec | Featuremaxxer | 2-4 |
| PF8.0 | L8.0 | Future L8 entry-gate meta-phase | Live L0-L7 system | Future gate only | `T-L8-PERF-900` over `FR-§16-L8-017..025` | Defer | Later |
| PF8 | L8 | Future optional native capture | PF8.0 passed | Future only | `T-L8-E2E-001`, `T-L8-IT-006..009`, `T-L8-CC-014..027` | Defer | Later |
| PF9 | L9 | Future full VOD upload review | Mature P3A/P3B; P5 if sold | Future only | `T-L9-E2E-001..002`, `T-L9-UT-900`, `T-L9-CC-900`, `T-L9-IT-003..006` | Defer | Later |
| PF10 | L10 | Future full Ask-the-Coach chat | P6, P4; P9 for VOD-wide scope | Future only | `T-L10-E2E-001`, `T-L10-IT-001..002`, `T-L10-CC-001..011`, `T-L10-SEC-001..003` | Defer | Later |
| PF11 | L11 | Future auto-capture and replay automation | PF8, PF9, mature P3B | Future only | `T-L11-E2E-001`, `T-L11-IT-001..003`, `T-L11-PERF-001..002`, `T-L11-CC-001..010` | Defer | Later |

## Domain Batch Catalog

| Batch | Name | Spans | Contributing FRs | Contributing Tests |
|---|---|---|---|---|
| B-SCAFFOLD | Repo and local services | P0a | `FR-§6.1-*`, `FR-§14.7-*`, `FR-§16-L0-002..006` | `T-L0-CT-900..901`, `T-L0-IT-901`, `T-L0-IT-903`, `T-L0-E2E-900` |
| B-MIGRATION | Layer migration boundary | P0b, P1a, P2b, P2.5a, P3A, P4, P5 | `FR-§8.1-056..061` | `T-L0-IT-066..068`, `T-L1-IT-008..011`, `T-L2-IT-025..027`, `T-L2.5-IT-006..008`, `T-L3A-IT-070..072`, `T-L4-IT-011..014`, `T-L5-IT-900` |
| B-EVIDENCE | Evidence spine | P0b, P2a, P2b, P3A, P3B, P4, P6 | `FR-CC-007`, `FR-§7.1-*`, `FR-§8.2-*`, `FR-§9.8-*`, layer FRs | `T-CC-IT-012`, `T-L0-CT-902`, `T-L2-CC-032..047`, `T-L3A-IT-903..905`, `T-L3B-CC-900`, `T-L4-IT-901`, `T-L6-IT-006` |
| B-LIFECYCLE | Source lifecycle and deletion cascade | P0b, P0c, P1a, P3A, P4, P6 | `FR-CC-004`, `FR-§3.6-008..009`, `FR-§4.6-*`, `FR-§7.1-*` | `T-CC-SEC-034`, `T-CC-IT-013`, `T-L0-IT-065..068`, `T-L3A-IT-904`, `T-L4-IT-901`, `T-L6-IT-006` |
| B-COMPLIANCE | Riot and active-match boundary | All phases | `FR-CC-001..010`, `FR-§3.*`, `FR-§16-L*` | `T-CC-CC-900`, `T-CC-CC-038`, each layer `T-L*-CC-*` gate |
| B-RIOT | Riot import and ranked role scope | P1a, P1b | `FR-§4.1-*`, `FR-§4.2-*`, `FR-§11.*`, `FR-§16-L1-*` | `T-L1-IT-006..011`, `T-L1-IT-900`, `T-L1-UT-073..078`, `T-L1-E2E-001` |
| B-ROLE-RANK | Role/rank selected-window coaching depth | P1b, P2a, P2b, P3B, P4, P4.5 | `FR-§1.0-043..045`, `FR-§2.0-026..033`, `FR-§2.1-017..021`, `FR-§16-L7-*` | `T-L2-CC-038`, `T-L2-IT-902`, `T-L7-*`, featuremaxxer-generated role/rank gates |
| B-QUALITY | Coach Card quality gates | P2a, P2b, P2c, P3B, P4, P6 | `FR-CC-009`, `FR-§9.8-*`, `FR-§19.*` | `T-L2-CC-032..047`, `T-L2-IT-900..905`, `T-L2-UX-086..090`, `T-L3B-CC-900`, `T-L4-UT-140..142`, `T-L6-IT-006` |
| B-VOD | Selected-window VOD contract | P3A0, P3A, P3B, P3.5, PF9 | `FR-§10.*`, `FR-§13.*`, `FR-§14.4*`, `FR-§16-L3A-*`, `FR-§16-L3B-*` | `T-L3A-IT-037..076`, `T-L3A-IT-900..905`, `T-L3B-IT-019..039`, `T-L3B-IT-900`, `T-L3B-CT-011..044`, `T-L9-*` |
| B-MEMORY | Mistake memory and habits | P2c, P4, P6 | `FR-§8.4-*`, `FR-§8.5-*`, `FR-§9.7-*`, `FR-§14.5-*`, `FR-§16-L4-*` | `T-L4-UT-126..142`, `T-L4-IT-009..014`, `T-L4-IT-900..901`, `T-L4-E2E-001` |
| B-BILLING | Entitlements, packaging, and credits | P2.5a, P3.5, P5 | `FR-§5.*`, `FR-§8.1-027`, `FR-§8.1-031`, `FR-§16-L2.5-*`, `FR-§16-L5-*` | `T-L2.5-*`, `T-L3.5-*`, `T-L5-E2E-001..002`, `T-L5-IT-900`, `T-L5-UT-900..902` |
| B-CHAT | Scoped reviewed-evidence chat | P6, PF10 | `FR-§2.4-*`, `FR-§8.6-*`, `FR-§9.9-*`, `FR-§14.6-*`, `FR-§16-L6-*` | `T-L6-E2E-001`, `T-L6-IT-006`, `T-L6-PERF-900`, `T-L10-*` |
| B-OPENAI | OpenAI Responses structured outputs | P2b, P3A, P3B, P4, P6, PF9, PF10 | `FR-§6.1-017`, `FR-§14.4.2-*`, `FR-ADR-013-010` | `T-L0-IT-009`, `T-L0-IT-042`, `T-L0-IT-054`, `T-L3A-CT-900`, dependent layer gates |
| B-VERSIONS | Schema and generator versioning | P0b, P2a, P2b, P3A, P3B, P4, P6, PF9, PF10 | `FR-§8.2.1-*`, `FR-§8.1-055`, `FR-ADR-012-*` | `T-L3A-IT-903`, `T-L3A-CT-900`, schema contract gates per layer |

## Cross-Layer Concerns

### Evidence Spine

| Arrival Point | Phase | Gate |
|---|---|---|
| Schema and support-label foundation | P0b | `T-L0-CT-902`, `T-CC-IT-012` |
| Timeline candidate claims and compatibility | P2a | `T-L2-UT-339..350`, `T-L2-CC-032..036` |
| Published findings, claims, evidence refs | P2b | `T-L2-IT-900..905`, `T-L2-CC-032..047` |
| VOD evidence compatibility | P3A, P3B | `T-L3A-IT-903..905`, `T-L3B-IT-038`, `T-L3B-CC-900` |
| Memory promotion | P4 | `T-L4-UT-140..142`, `T-L4-IT-901` |
| Chat retrieval | P6 | `T-L6-IT-006`, `T-L6-PERF-900` |

### Source Lifecycle and Deletion

| Arrival Point | Phase | Gate |
|---|---|---|
| Source object and lineage primitives | P0b | `T-L0-IT-065..068`, `T-CC-SEC-034` |
| Riot snapshot lineage | P1a | `T-L1-IT-006..010`, `T-L1-IT-900` |
| Report render deletion guard | P2b | `T-CC-IT-013`, `T-L2-IT-904` |
| VOD/replay source deletion | P3A | `T-L3A-IT-904`, `T-L3A-IT-905` |
| Memory recalculation after deletion | P4 | `T-L4-IT-901` |
| Chat exclusion after deletion | P6 | `T-L6-IT-006`, `T-L6-PERF-900` |

### Quality Gates

| Arrival Point | Phase | Gate |
|---|---|---|
| Skeleton quality gate | P0b | `T-L0-UT-151` |
| Candidate and compatibility gates | P2a | `T-L2-CC-032..036`, `T-L2-CC-047` |
| Publication gates | P2b | `T-L2-CC-032..047`, `T-L2-IT-900..905` |
| 90-second readability gates | P2c | `T-L2-UX-086..090`, `T-L2-UX-900..901` |
| VOD confirmation gates | P3B | `T-L3B-IT-038`, `T-L3B-CC-900` |
| Memory eligibility gates | P4 | `T-L4-UT-140..142`, `T-L4-IT-900..901` |
| Chat citation gates | P6 | `T-L6-IT-006`, `T-L6-PERF-900` |

The shared validator chain evolves in place. P2 builds the deterministic-before-LLM-before-publication order. P3B extends it for VOD confirmation and replay-world-vs-player-POV compatibility. P4 extends it for memory eligibility. P6 extends it for chat retrieval and chat answer citations. Later beads route changes through that order.

### Compliance Boundary

`T-CC-CC-900` is a standing gate from P0c onward. Run it whenever a phase adds or changes an endpoint, worker, scheduler, renderer, retrieval path, report path, memory path, share/export path, or model-context path that can emit or retrieve coaching content. `T-CC-CC-038` is the recurring active-source-session API/worker lockout companion. Every layer-specific `T-L*-CC-*` range is part of that phase gate.

### Layer 0-5 Coherence and Isolation

Every P0a through P5 phase closes with a layer-isolation checkpoint for `FR-§16.0-025..028`: run the phase's migration-boundary tests plus the relevant `T-L*-CC-*` range and `T-CC-CC-900`/`T-CC-CC-038` where applicable. For L0-L5, the checkpoint verifies no production surface for later-layer capabilities has leaked into the active layer. P5 also runs `T-L5-IT-900` as the coherence capstone.

### Manual Preview to RSO Transition

Manual preview is tracked as a standing gate: P1 seeds preview fixtures, P4 runs `T-L4-IT-900` before durable memory, and P5/P6 inherit the same ownership boundary.

### OpenAI Horizontal Dependency

OpenAI Responses API integration is a horizontal dependency. P2 owns the first prompt/model/generator versioning, structured-output, cassette, and budget-tracking envelope. P3A/P3B, P4, P6, PF9, and PF10 reuse that envelope through their phase gates; provider-contract changes reopen dependent gates starting with `T-L3A-CT-900`.

### Schema Versioning

Persisted or shared schema changes route through the version names in §8.2.1. Shape changes use schema-version gates; regeneration changes use generator/prompt/model-version gates.

## Phase Gate Criteria

### P0a - Monorepo Scaffold

Prerequisites: none.

Ordering:
- Sequential: workspace setup -> local service contracts -> web/API smoke -> scaffold checks.
- Parallel: TypeScript workspace and Python service shells can split after the repo root exists.

Gate Criteria:
- `T-L0-CT-900`, `T-L0-CT-901` pass.
- `T-L0-IT-901`, `T-L0-IT-903` pass.
- `T-L0-E2E-001`, `T-L0-E2E-900` pass.
- Layer-isolation checkpoint: no L1+ production tables or L6+ surfaces exist.

Roll Back If:
- A second package-manager or lockfile strategy appears.
- Local services cannot support the bootstrap medium expected by SOT #2.

### P0b - Evidence Spine Schemas

Prerequisites: P0a gate passed.

Ordering:
- Sequential: migration boundary -> shared schemas -> support-label gates -> evidence-spine invariant.
- Parallel: schema package contracts and DB migration audits can split by table family.

Gate Criteria:
- `T-L0-IT-900`, `T-L0-IT-066..068` pass.
- `T-L0-CT-902`, `T-L0-CT-023..028`, `T-L0-UT-151` pass.
- `T-CC-IT-012`, `T-CC-CT-900` pass.
- Layer-isolation checkpoint: L0 production migrations only; future-layer schemas remain stubs only.

Roll Back If:
- L1+ production tables appear in the L0 head.
- A legacy support label persists in generated schemas or fixtures.

### P0c - Privacy and Riot Disclaimer Surfaces

Prerequisites: P0b gate passed.

Ordering:
- Sequential: consent/privacy shells -> deletion/export shells -> Riot boilerplate surfaces -> active-match lockout matrix.
- Parallel: API shells and web settings surfaces may split after lifecycle primitives exist.

Gate Criteria:
- `T-L0-SEC-043..048`, `T-L0-CC-029..039`, `T-L0-UX-054..061` pass.
- `T-CC-CC-900`, `T-CC-SEC-034` pass for the L0 surface.
- Layer-isolation checkpoint: privacy/export/delete shells do not expose sharing polish, chat, memory, VOD, billing, or native capture.

Roll Back If:
- A privacy/delete/export surface can bypass source lifecycle state.
- Riot disclaimer coverage depends on later paid or VOD layers.

### P1a - Riot Read Path and Raw Snapshots

Prerequisites: P0b and P0c gates passed.

Ordering:
- Sequential: account/preview path -> match list -> raw snapshots -> normalized subject rows.
- Parallel: RSO/manual-preview tests and Riot importer idempotency can split after the identity boundary lands.

Gate Criteria:
- `T-L1-IT-006..010`, `T-L1-IT-900` pass.
- `T-L1-SEC-010..011`, `T-L1-CC-008..019`, `T-L1-E2E-001` pass.
- Layer-isolation checkpoint: `T-L1-IT-008..011` confirm no memory, chat, paid account history, or ownership durability from manual preview.

Roll Back If:
- Manual preview creates durable ownership-dependent state.
- Raw snapshots can be overwritten instead of versioned by hash.

### P1b - Derived Metrics and Review Windows

Prerequisites: P1a gate passed.

Ordering:
- Sequential: normalized inputs -> derived metrics -> evidence items -> ranked role review-window selector.
- Parallel: metric families can split by citation family after normalized snapshots are stable.

Gate Criteria:
- `T-L1-UT-073..078`, `T-L1-IT-008..011` pass.
- `T-L1-UX-016..019`, `T-L1-PERF-001..003` pass.
- Layer-isolation checkpoint: review-window and metric work does not open report publication, memory, chat, VOD, billing, native capture, or full-game review. Basic all-role eligibility is in scope; deep role/rank coaching waits for the dedicated P4.5 feature track.

Roll Back If:
- Review-window selection needs visual or hidden-information inputs before L3.
- L1 creates memory, chat, or paid account-history state.

### P2a - Timeline Candidate Claim Generation

Prerequisites: P1b gate passed.

Ordering:
- Sequential: report/review schemas -> candidate claims -> compatibility matrix -> source receipt assembly.
- Parallel: deterministic claim families can split by timeline/metric source after schema contracts pass.

Gate Criteria:
- `T-L2-UT-339..350`, `T-L2-CT-009..013` pass.
- `T-L2-CC-032..036`, `T-L2-CC-047`, `T-L2-UX-082` pass.
- Layer-isolation checkpoint: candidate claims do not publish reports, promote memory, schedule VOD, or expose chat.

Roll Back If:
- Timeline-only candidates require VOD, player-POV, or hidden-information evidence to be truthful.
- Candidate claims cannot be traced to evidence items and claim refs.

### P2b - Timeline Coach Card Synthesis

Prerequisites: P2a gate passed.

Ordering:
- Sequential: model contract -> validator chain -> persistence -> publication gate.
- Parallel: quality-gate fixtures and synthesis cassettes can split after candidate claim contracts are stable.

Gate Criteria:
- `T-L2-IT-900..905`, `T-L2-CC-032..047` pass.
- `T-L2-PERF-900`, `T-L2-E2E-001` pass.
- `T-CC-IT-012`, `T-CC-CC-900` pass.
- OpenAI horizontal checkpoint: `T-L0-IT-009`, `T-L0-IT-042`, and `T-L0-IT-054` are still green; `T-L3A-CT-900` becomes the reusable structured-output regression gate when VOD/multimodal work opens.
- Layer-isolation checkpoint: `T-L2-IT-025..027` confirm no L2.5+, VOD, memory, or chat production tables.

Roll Back If:
- Publication can succeed with unsupported claims, missing positive behavior, or zero/multiple primary habits.
- The validator order becomes non-deterministic.

### P2c - Coach Card UI and Habit Handoff

Prerequisites: P2b gate passed.

Ordering:
- Sequential: report page -> evidence drawer -> habit handoff -> readability gates.
- Parallel: UI composition and accessibility checks can split after report payload contracts are stable.

Gate Criteria:
- `T-L2-UX-081..090`, `T-L2-UX-900..901` pass.
- `T-L2-IT-024`, `T-L2-E2E-001` pass.
- Layer-isolation checkpoint: Current Habit remains report-embedded only; persistent habit attempts wait for P4.

Roll Back If:
- First-screen order makes charts, tabs, locked states, or secondary material compete with the reviewed moment.
- Current Habit needs persistent habit tables before L4.

### P2.5a - Internal Entitlement Scaffolding

Prerequisites: P2c gate passed.

Ordering:
- Sequential: internal entitlements -> usage events -> report snapshots -> Free/Core formats -> missing-evidence copy primitives.
- Parallel: internal API and web shell work can split after report entitlement snapshots exist.

Gate Criteria:
- `T-L2.5-E2E-001`, `T-L2.5-IT-006..008` pass.
- `T-L2.5-UT-014..020`, `T-L2.5-UX-014..027`, `T-L2.5-SEC-001..002` pass.
- Layer-isolation checkpoint: no Stripe records, VOD credit ledger, chat tables, share links, native capture, full-game VOD, or visible over-promise.

Roll Back If:
- Visible upgrade prompts appear before P3B has real VOD success/failure states.
- Stripe billing or VOD credit ledger production state appears before P5.

### P3A0 - VOD/Replay Shared Contract Slice

Prerequisites: P2b gate passed; P2.5a gate passed for entitlement-linked review-unit states.

Ordering:
- Sequential: asset/job contracts -> status APIs -> storage contract -> state-machine boundary.
- Parallel: P3B0 can start after this phase closes.

Gate Criteria:
- `T-L3A-IT-037..041`, `T-L3A-CT-017` pass.
- `T-L3A-CC-010`, `T-L3A-SEC-025` pass.

Roll Back If:
- P3B0/P3B cannot depend on a concrete contract phase.
- The contract assumes render-host success before fallback processing exists.

### P3A - VOD/Replay Fallback Pipeline

Prerequisites: P3A0 gate passed.

Ordering:
- Sequential: upload/storage -> state machines -> segment evidence -> deletion and partial-result gates.
- Parallel: upload/storage, state-machine tests, and fallback video UI can split after P3A0.

Gate Criteria:
- `T-L3A-E2E-001..002`, `T-L3A-IT-042..076`, `T-L3A-IT-900..905` pass.
- `T-L3A-CT-018`, `T-L3A-CT-900`, `T-L3A-PERF-900` pass.
- `T-L3A-SEC-026..029`, `T-L3A-CC-011..020` pass.
- Layer-isolation checkpoint: selected-window contract only; no persistent memory writes, broad chat chunks, full-game rendering, native capture, or public sharing polish.

Roll Back If:
- VOD/replay states cannot be driven through the TDD transition manifest.
- Source deletion cannot synchronously disable URLs, worker leases, and derived evidence writes.

### P3B0 - Render-Host Readiness Pre-Phase

Prerequisites: P3A0 gate passed.

Ordering:
- Sequential: host class decision -> capability proof -> policy/capacity proof -> real-render eligibility marker.
- Parallel: can run while P3A storage/state-machine work continues.

Gate Criteria:
- `T-L3B-CT-001..003`, `T-L3B-CT-007` pass.
- `T-L3B-IT-001..018`, `T-L3B-PERF-001..013` pass or produce a documented not-ready gate artifact.
- Cost checkpoint: low-concurrency canary host only; operational scale waits for P3B success metrics and P3.5 entry.

Roll Back If:
- The selected host cannot satisfy League client OS/GPU/display/client-version, Replay API, object-storage, isolation, or policy requirements.
- Real-render work would block ordinary CI instead of being isolated behind contract/mock tests and gated `real_render` runs.

### P3B - Replay Render Canary

Prerequisites: P3A0 gate passed; P3B0 ready or explicitly mocked scope recorded.

Ordering:
- Sequential: worker contract -> capability/lease -> render control -> output upload -> canary metrics -> patch rollover gate.
- Parallel: failure enum mapping and lease/heartbeat contracts can split from real-render canary preparation.

Gate Criteria:
- `T-L3B-E2E-001..004`, `T-L3B-IT-019..039`, `T-L3B-IT-900` pass.
- `T-L3B-CT-008..044`, `T-L3B-CC-009..018`, `T-L3B-CC-900` pass.
- `T-L3B-PERF-014..017`, `T-L3B-UT-016..030`, `T-L3B-UX-023..028` pass.
- Layer-isolation checkpoint: selected-window current-patch canary only; no old-patch archive, multi-window bundles, full-game render, native capture, or full chat.

Roll Back If:
- Render failures fabricate VOD evidence or consume credits/review units incorrectly.
- Replay-world VOD can confirm player-POV-only claims.
- Patch rollover cannot fail safely.

=== VISIBLE PACKAGING UNLOCK: P3.5 STARTS ONLY AFTER P3B CANARY GATES PASS ===

### P3.5 - Evidence-Gap Packaging States

Prerequisites: P2.5a, P3A, and P3B gates passed.

Ordering:
- Sequential: real VOD states -> missing-evidence CTAs -> locked previews -> upgrade-copy gate.
- Parallel: copy state mapping and locked preview UI can split after P3B exposes trustworthy states.

Gate Criteria:
- `T-L3.5-E2E-001`, `T-L3.5-UX-001..010` pass.
- `T-L3.5-UT-001..004`, `T-L3.5-IT-001`, `T-L3.5-SEC-001..002`, `T-L3.5-CC-001`, `T-L3.5-PERF-001` pass.
- Layer-isolation checkpoint: visible packaging only points to real L2.5/P3 states and does not sell P6+ or PF8+ capabilities.

Roll Back If:
- Upgrade copy references unavailable VOD, chat, memory, or billing capabilities.
- Locked previews appear before a useful Coach Card is already delivered.

### P4 - Thin Habit Attempts and Beta Memory

Prerequisites: P2c gate passed. VOD-sourced promotion inputs join after P3A/P3B.

Ordering:
- Sequential: beta memory tables -> pattern normalization -> promotion scoring -> habit attempts -> feedback/recalculation gates.
- Parallel: pattern normalization, feedback, and habit attempt UI can split after memory eligibility contracts pass.

Gate Criteria:
- `T-L4-E2E-001`, `T-L4-IT-009..014`, `T-L4-IT-900..901` pass.
- `T-L4-UT-126..142`, `T-L4-UX-022`, `T-L4-SEC-012..013`, `T-L4-CC-004..014` pass.
- Layer-isolation checkpoint: `T-L4-IT-900` confirms manual-preview is not memory/chat/share/paid eligible; no L5+ billing, P6 chat, native capture, or full-game VOD notebooks. The P4.5 role/rank depth track may use the same habit shell after P4 contracts are stable.

Roll Back If:
- Manual-preview subjects can become memory eligible.
- Pattern scoring can cite deleted, disputed, or limited-data evidence beyond TDD gates.

=== FIRST EXTERNAL BETA SCOPE ENDS HERE - L4 PHASE END ===
=== MONETIZED BETA SCOPE BEGINS - L5 ===

### P5 - Monetization and Credits

Prerequisites: P2.5a gate passed; P3.5 gate passed; P4 beta loop stable.

Ordering:
- Sequential: credit/ledger contracts -> billing records -> Stripe contracts -> billing UI -> L0-L5 coherence gate.
- Parallel: billing service contracts and UI disclosures can split after entitlement snapshots are stable.

Gate Criteria:
- `T-L5-E2E-001..002`, `T-L5-IT-900` pass.
- `T-L5-UT-082..085`, `T-L5-UT-900..902`, `T-L5-UX-080..084`, `T-L5-SEC-010..013`, `T-L5-CC-005..015` pass.
- Layer-isolation checkpoint: `T-L5-IT-900` confirms no native/local capture, full-game VOD/replay automation, full-history chat, or broad dashboard production paths are present; role/rank selected-window depth is represented by P4.5 and may be packaged only when implemented and quality-gated.

Roll Back If:
- Credits sell future native capture, full-game VOD, full chat, or unimplemented role/rank depth as available.
- Failed or limited VOD jobs can consume credit contrary to the TDD gate.

### P6 - Controlled Reviewed-Moment Follow-Up

Prerequisites: P4 gate passed; 10 occurrence-history fixture cases from `T-L4-UT-141`/`T-L4-UT-142` available.

Ordering:
- Sequential: chat schema -> scope resolver -> reviewed-evidence retrieval -> citation verifier -> UI entry points -> active-match lockout.
- Parallel: retrieval filters and UI entry points can split after scope resolution contracts pass.

Gate Criteria:
- `T-L6-E2E-001`, `T-L6-IT-006`, `T-L6-PERF-900` pass.
- `T-L6-UT-066..072`, `T-L6-CT-007..008`, `T-L6-UX-027..029`, `T-L6-SEC-014..015`, `T-L6-CC-013..023` pass.

Roll Back If:
- Chat can answer without cited reviewed evidence inside the resolved scope.
- Active/unfinalized sessions or deleted sources can enter retrieval/model context.

## Future Phase Entry Criteria

| Future Phase | Entry Criteria | Strategy Rule |
|---|---|---|
| P4.5 L7 | P2/P3/P4 evidence, VOD, and habit contracts are stable enough to attach role/rank depth | Use featuremaxxer on `docs/specs/lol-coach-role-rank-vod-mvp.md`; enumerate all role/rank depth beads before L5 coherence is considered complete. |
| PF8.0 L8.0 | `T-L8-PERF-900` verifies all nine `FR-§16-L8-017..025` records against the live L0-L7 system | If any record fails, L8 work cannot start. |
| PF8 L8 | `T-L8-PERF-900` passes all nine Layer 8 readiness records; P3B and P4 outcomes justify local capture | Do not scaffold native/local capture before this gate. |
| PF9 L9 | P3A/P3B mature selected-window VOD; P5 if full-VOD credits are exposed | Do not enumerate full-game VOD beads until selected-window economics and quality are proven. |
| PF10 L10 | P6 controlled chat stable; P4 memory stable; P9 if VOD-wide chat scope is included | Do not broaden retrieval until controlled reviewed-evidence chat is gated. |
| PF11 L11 | PF8, PF9, and mature P3B automation | Do not enumerate auto-capture/replay automation beads before L8/L9 gates. |

## Parallelization Map

| Phase | Safe Parallel Batches | Sequential Constraint |
|---|---|---|
| P0a | TS workspace, Python shells, Docker contracts | Repo root before package/service work |
| P0b | DB migration families, schema package exports, support-label tests | L0 migration boundary before later-layer absence audits |
| P0c | Web privacy settings, API shell controls, Riot boilerplate checks | Source lifecycle before delete/export shells |
| P1a | Identity/manual-preview gates, Riot importer idempotency | PUUID/profile boundary before durable subject rows |
| P1b | Metric families by source type | Raw snapshots before derived metrics |
| P2a | Candidate claim families | Compatibility matrix before synthesis |
| P2b | Validator fixtures, model cassette contract, persistence tests | Candidate claims before publication |
| P2c | Evidence drawer UI, report layout, habit CTA | Published report payload before UI E2E |
| P2.5a | Entitlement API, usage events, Current Habit shell | Internal scaffolding before visible packaging |
| P3A0 | Shared contract and render status API | Contract closes before P3A/P3B integration |
| P3A | Upload/storage, state machines, segment contracts, fallback UI | P3A0 before worker integration |
| P3B0 | Host procurement/proof, capability checks, policy/capacity checks | Real-render coding waits for ready or explicitly mocked scope |
| P3B | Failure enums, lease/heartbeat, render metrics | Capability registration before render control |
| P3.5 | Copy state map, locked-preview UI | Real P3B states before upgrade surfaces |
| P4 | Pattern normalization, habit attempts, feedback recalculation | Thin beta loop before fuller memory expansion |
| P5 | Stripe contracts, credit ledger, billing UI | Existing review scopes before paid packaging |
| P6 | Scope filters, citation verifier, chat UI | Scope resolver before retrieval |

## Dependency Graph

```text
P0a -> P0b -> P0c -> P1a -> P1b -> P2a -> P2b -> P2c -> P2.5a

P2b + P2.5a -> P3A0
P3A0 -> P3A -> P3.5 -> P5
P3A0 -> P3B0 -> P3B -> P3.5

P2c -> P4 -> P5
P4 -> P6

P4.5 waits on P2 evidence-backed Coach Cards, P3 selected-window VOD contracts, and P4 habit shells; P5 monetized hardening should not close until P4.5 all-role/rank selected-window depth is represented in specs, tests, and beads.
PF8.0 is the L8 readiness gate; PF8 waits on PF8.0 and proven P3B/P4 demand.
PF9 waits on mature P3A/P3B, plus P5 when sold.
PF10 waits on P6 and P4, plus PF9 for VOD-wide scope.
PF11 waits on PF8, PF9, and mature P3B automation.
```

## Completeness Mapping

| Spec Section | Strategy Home |
|---|---|
| §1 Product North Star | P2a-P2c, P4; standing context for all phases |
| §2 Core Product Sections | P2a-P2c, P3A-P4, P6, PF9-PF10 |
| §3 Riot Compliance Guardrails | P0c and B-COMPLIANCE across all phases |
| §4 Data Sources | P1a, P3A, P3B, PF8 |
| §5 Subscription Tiers And Credit Packaging | P2.5a, P3.5, P5 |
| §6 Recommended Technical Architecture | P0a; layer bootstrap gates throughout |
| §7 System Architecture | P0b and B-EVIDENCE |
| §8 Data Model Draft | P0b, P1a, P2b, P2.5a, P3A, P4, P5, P6, future phases |
| §9 Coaching Engine Design | P2a-P2c, P3B, P4, P6, PF10 |
| §10 VOD Review Pipeline | P3A, P3B, P3.5, PF9 |
| §11 Match Analysis Pipeline | P1a, P1b, P2a |
| §12 Web App UX Plan | P0a, P0c, P1b, P2c, P2.5a, P3A, P3.5, P4, P5, P6 |
| §13 Web Replay Rendering UX Plan | P3A, P3B, PF8 |
| §14 Backend Services | P0a-P6 by service domain; PF8-PF11 deferred |
| §15 ADRs | Reflected through phase gates and cross-layer batches |
| §16 MVP Build Layers | P0a-P6 in detail; P4.5 role/rank depth as MVP feature track; PF8-PF11 as entry-gated future phases |
| §17 Initial Implementation Checklist | P0a-P6 gate checklist anchor |
| §18 Settled Decisions And Open Questions | Guardrail context; no independent phase |
| §19 Quality Bar | B-QUALITY across P2-P6 |
| §20 Product Value Thesis | Guardrail context; no independent phase |
| Appendix A | Traceability source for phase FR ranges and standing constraints |

## Section 17 Checklist Routing

| §17 Checklist Group | Phase Home |
|---|---|
| Planning: auth/Riot app/login/demo/legal/privacy/retention/lifecycle/RSO/coherence/SOT boundaries | P0a, P0b, P0c, P1a |
| Planning: replay policy, service-account/session model, render OS/runtime, Replay API, metadata safety, patch rollover, failure enum, alignment, VOD privacy | P3A0, P3A, P3B0, P3B |
| Planning: post-game source state machine and chat hidden-information refusal | P0b, P3A0, P6 |
| Scaffold | P0a, P0b; replay renderer opens at P3A0; native waits for PF8.0/PF8 |
| UX and internal entitlements MVP | P2c, P2.5a, P3.5, P5 |
| Riot MVP | P1a, P1b |
| Coaching MVP | P0b, P1b, P2a, P2b, P2c |
| Mistake Memory MVP | P4 |
| Selected-window VOD and replay render MVP | P3A0, P3A, P3B0, P3B |
| Controlled Follow-Up MVP | P6 |

## Phase Gates Summary

| Phase | Opens When | Closes When |
|---|---|---|
| P0a | Work begins | Scaffold, local services, and shell smoke tests pass |
| P0b | P0a closed | L0 migration/schema/evidence-spine gates pass |
| P0c | P0b closed | Privacy, deletion/export shells, Riot disclaimers, and active-match lockout pass |
| P1a | P0b/P0c closed | Riot read path, raw snapshot, and manual-preview gates pass |
| P1b | P1a closed | Derived metrics and ranked role review-window gates pass |
| P2a | P1b closed | Candidate claim and compatibility gates pass |
| P2b | P2a closed | Coach Card synthesis, persistence, quality, and publication gates pass |
| P2c | P2b closed | Report UI, evidence drawer, readability, and habit handoff gates pass |
| P2.5a | P2c closed | Internal entitlement and habit-shell gates pass without visible paywall drift |
| P3A0 | P2b plus P2.5a closed | VOD/replay shared contract gates pass |
| P3A | P3A0 closed | VOD/replay storage, state-machine, fallback, and deletion gates pass |
| P3B0 | P3A0 closed | Render host readiness or explicitly mocked scope is recorded |
| P3B | P3A0 plus P3B0 closed | Render canary, failure enum, VOD compatibility, and patch rollover gates pass |
| P3.5 | P2.5a/P3A/P3B closed | Evidence-gap and locked-preview UX gates pass |
| P4 | P2c closed | Thin beta memory, habit attempt, deletion recalculation, and manual-preview gates pass |
| P5 | P2.5a/P3.5/P4 closed | Billing/credit gates and L0-L5 coherence gate pass |
| P6 | P4 closed plus 10 L4 occurrence-history fixtures available | Scoped chat retrieval, citation, active-match, and latency gates pass |
