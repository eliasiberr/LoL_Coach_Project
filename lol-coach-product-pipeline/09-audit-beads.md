# AI LoL Coach — Bead Audit (Spec Drift Detection)

## Freshness Guard - 2026-05-08

This is the historical pre-execution bead-audit handoff. It assumed a document-vs-bead audit before code existed. Do not use it as the current implementation audit prompt. Current execution is Batch 12 `audit-fix` after a `CRITICAL_GAPS` completion audit; use `12-completion-audit.md`, `13-execute-fix-beads.md`, `audit-report-batch-12.md`, and the live Beads state.

## First Action

Invoke the `/bead-plan-audit` skill.

---

## Your Mission

You are performing the **dedicated, systematic audit** of all beads for the AI League of Legends Coach implementation. This is the LAST GATE before execution. Your job is to verify **zero spec drift** — every spec requirement is covered, every TDD test is assigned, no silent scope cuts.

This is NOT step 08 (which was a fresh-eyes audit). This step uses `/bead-plan-audit` to perform a structured spec-drift audit with explicit fix-or-flag-or-defer disposition for every gap.

---

## Source Documents

### Beads (TARGET — audit EVERY bead)
```bash
br list --json          # Full inventory
br show $ID --json      # Individual bead detail
br ready --json         # Currently unblocked beads
```

### Verify Against
```
/Users/elias/Desktop/LoL_Coach_Project/PLAN.md                                  — SOT #1, every FR ID must have ≥1 owning bead
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md      — SOT #2, every test ID must be assigned to a bead
/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md — SOT #3, phase ordering must match bead dependencies
/Users/elias/Desktop/LoL_Coach_Project/AGENTS.md                                — Project conventions
```

### Codebase
Historical context: at the time of this pre-execution bead audit there was no implementation code, so the audit was document-vs-bead alignment. That is no longer the current state.

---

## Audit Methodology

`/bead-plan-audit` will provide the canonical methodology. The skill detects:
- FR coverage gaps (FRs not owned by any bead)
- Test coverage gaps (test IDs not assigned to any bead)
- Strategy phase gaps (phases without enough beads to ship)
- Dependency drift (bead deps disagree with strategy phase predecessors)
- AC drift (bead ACs are weaker than the spec's AC bullets)
- Silent scope cuts (PLAN.md says "X must Y" but no bead asserts Y)

For each finding, the audit produces a disposition: FIX (modify bead), CREATE (new bead), or DEFER (with explicit reason).

### Feature-Specific Checks (Beyond Generic Audit)

The audit must specifically verify these LoL-Coach concerns:

#### A. The 13-stage validator chain (§9.8)

Open §9.8 lines 3343-3361 and the strategy's "validator chain" cross-layer concern. The 13 stages are:

1. source_eligibility — deterministic gate, blocks active match / unfinalized capture / deleted source / wrong user / missing consent / non-post-game source
2. evidence_normalization — deterministic validator, blocks evidence missing source IDs / raw snapshot lineage / privacy/deletion metadata
3. candidate_claim_generation — programmatic heuristics, blocks claims not derivable from Riot timeline/stat evidence in Layer 2
4. model_structured_output — JSON Schema/Pydantic, blocks missing fields / invalid enums / malformed evidence refs / unknown support labels
5. claim/evidence_compatibility — deterministic matrix, blocks timeline-only wave/spacing/camera/target-selection/mechanics/intent/hidden-information/POV claims
6. timestamp_alignment — programmatic validator, blocks VOD evidence with low alignment confidence
7. role/rank_fit — programmatic + evaluator, blocks ADC report using jungle-specific advice / Master+ specificity without evidence / low-rank overload
8. actionability — programmatic + evaluator, blocks vague advice without cue / action / future success metric
9. positive_evidence — programmatic + evaluator, blocks hollow praise / unsupported strengths
10. prioritization — programmatic validator, blocks more than one primary habit / too many above-fold findings / low-impact finding promoted
11. final_prose — LLM evaluator + lint, blocks generic advice / unsupported certainty / shaming / live advice / uncited match-specific claims
12. publication — deterministic DB transaction, blocks any blocking quality check fails
13. memory_eligibility — deterministic validator, blocks limited-data / disputed / weak / deleted / low-confidence findings promoting active patterns

For each stage, verify:
- A bead OWNS the stage (creates the validator)
- A bead OWNS extending the stage at later layers (e.g., L3B extends candidate_claim_generation to include vod-derived candidates)
- A test ID covers the stage's blocking behavior
- A test ID covers the ORDER (stages must run in sequence)

#### B. The 5 state machines (§10.0)

For replay_assets, replay_render_jobs, vod_assets, vod_analysis_jobs, segments — verify:
- Each state has a corresponding bead that lands the state-transition logic
- Each terminal/error state has a bead that handles failure cleanup
- Each state machine has a parametric test bead

#### C. The 6 canonical support_label values

`vod_confirmed`, `timeline_supported`, `local_log_supported`, `stat_inferred`, `knowledge_based`, `limited_data`. Verify:
- L0 bead defines the enum
- L0 bead lands the lint rule that prevents legacy values from re-entering
- L2 bead implements the support-label-enforcement gate (which support labels require what evidence)
- L3B bead extends to vod_confirmed
- L8 bead extends to local_log_supported (when local capture begins)

#### D. The 7 evidence scopes

`timeline`, `derived_metric`, `replay_world_vod`, `replay_player_fog_vod`, `uploaded_player_pov_vod`, `local_log`, `knowledge`. Verify:
- L0 bead defines the enum
- L1 bead writes evidence with `timeline` and `derived_metric` scopes
- L3B bead writes evidence with `replay_world_vod` scope (canonical for replay-rendered)
- L9 bead writes evidence with `uploaded_player_pov_vod` scope when player POV is uploaded
- A test bead verifies the compatibility matrix per evidence scope (which claim types each scope can support)

#### E. The 9 L8 entry criteria

Open §16-L8 lines 5617-5628. Verify:
- A meta-bead `lolc-task-L8-000-entry-criteria-check` exists
- The meta-bead description embeds all 9 criteria verbatim
- The meta-bead is the only bead with no predecessor and is the predecessor of all other L8 beads
- A test ID exists that runs the 9 criteria check

#### F. The Layer 0-5 coherence gate

Per PLAN.md line 5207: L0-5 may define schema stubs but must NOT migrate L8/L9/L10/L11 production tables. Verify:
- A bead `lolc-task-L0-cross-layer-isolation-test` exists
- The bead lands a CI test that introspects Postgres and asserts forbidden tables don't exist
- The bead is included in every L0-5 phase's gate criteria

#### G. The 10 cross-cutting FR-CC constraints

For each FR-CC-NNN, verify ≥3 beads cover it across at least 3 layers. Specifically:
- FR-CC-001 (post-game only) — beads in L0, L1, L2, L3A, L3B, L4, L6, L9, L10
- FR-CC-002 (no Riot keys client-side) — bead in L0 (config) + L0 (lint rule that blocks env var leakage to client) + L0 (CI check)
- FR-CC-003 (tenant isolation) — middleware bead in L0 + per-table tenant_id constraint beads + service-layer enforcement bead
- FR-CC-004 (deletion sync) — beads in L0 (lineage), L2 (finding deletion), L3A (VOD deletion), L4 (memory deletion), L6 (chat deletion)
- FR-CC-005 (manual-preview no durable) — beads in L1 (link gate), L4 (memory gate), L5 (paid history gate), L6 (chat gate), L9 (share gate)
- FR-CC-007 (evidence spine universal) — beads in L2, L3B, L4, L9, L10
- FR-CC-008 (canonical labels only) — bead in L0 (enum + lint) referenced by every coaching bead
- FR-CC-009 (gates block, not warn) — explicit DB transaction bead per layer
- FR-CC-010 (replay-world ≠ POV) — bead in L3B (claim compatibility) + L9 (POV uploads)

If any FR-CC has gaps, file fix beads.

#### H. The "First External Beta" boundary

L4 phase end is the first external beta. Verify:
- All L0-4 beads collectively satisfy PLAN.md line 5165-5202 first-external-beta deliverables
- The bead audit produces a "first beta readiness" report listing what's ready / partial / missing

---

## Follow-Up Pass

> After the audit is complete and all fixes applied, send this as a follow-up message.

ULTRATHINK these:

1. **Did fixing one bead break another's dependencies?** When you added a new bead or changed a bead's deliverable, downstream beads may now have stale predecessors. Re-run `bv --robot-insights | jq '.Cycles'` and `br ready --json | jq 'length'`.

2. **Re-run the coverage matrix.** Is it still 100% FR coverage and 100% test coverage? If you DEFERRED any FR (legitimately scoped out of pipeline), it should be marked in a `deferred_frs.yaml` file with the reason; not silently absent.

3. **Verify bead count matches strategy expectations.** Strategy estimated 110-180 beads for L0-L4. Actual count should be in that range. If 200+, granularity drifted; if 80-, consolidation may have lost coverage. Investigate.

4. **The single most catastrophic spec drift candidate**: the `replay_world_vod` ≠ `uploaded_player_pov_vod` distinction (FR-CC-010). If a bead inadvertently allows `vod_confirmed` for camera-awareness claims using replay-world VOD, the product silently violates ADR-007. Re-grep:
   ```bash
   br list --json | jq -r '.[].description' | grep -i "vod_confirmed.*camera\|camera.*vod_confirmed"
   ```
   Spot-check any matches and verify the bead correctly enforces the boundary.

5. **Render canary cost-control beads**: L3B has explicit cost controls (concurrency cap, low-cost render profile, no audio by default). Verify beads exist for each cost control. If "concurrency cap" is fluffy ("limit concurrency"), it should be specific ("max 4 concurrent renders, configurable env var, alert on saturation").

6. **OpenAI integration beads**: there should be ONE bead in L2 establishing the prompt-versioning + cassette-replay infrastructure. All subsequent layers using OpenAI depend on this bead. Verify the dependency graph reflects this single-source-of-truth structure.

7. **Audit must not introduce drift**: did your audit ADD new requirements that weren't in PLAN.md? The audit can only fix gaps in coverage of EXISTING requirements. If you found yourself "improving" the spec, stop — that's harmonymaxer territory, not bead-plan-audit.

8. **Audit-fix bead labels**: every bead created or modified by this audit should be labeled `audit-fix` so the completion-audit step can find them later. Verify labels.

9. **Final report**: produce a markdown file `lol-coach-product-pipeline/audit-report-batch-5.md` listing:
   - FRs found uncovered → beads created (count)
   - Tests found unassigned → beads updated (count)
   - Dependency drift → beads re-wired (count)
   - DEFERRED items → list with reasons
   - Total beads added/modified
   - Coverage matrix BEFORE / AFTER

10. **Pre-execution gate**: after the audit, run:
    ```bash
    br ready --json | jq 'length'             # initial ready set for execution
    br list --status open --json | jq 'length' # total work
    bv --robot-triage                          # graph-aware triage to confirm no critical surprises
    ```
    
    The `ready` count should be ~10-15 (these are the first beads execution will pick up). If 0, the graph is broken. If 50+, dependencies are too sparse and execution will lack focus.
