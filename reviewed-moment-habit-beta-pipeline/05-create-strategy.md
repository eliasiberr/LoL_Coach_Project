# Reviewed Moment + Habit Beta - Create Strategy

## Freshness Guard - 2026-05-08

This is a historical pipeline handoff. The repo now has implemented monorepo code and an active Batch 12 `audit-fix` lane; do not treat its greenfield assumptions as current state.

## First Action

Invoke the `/spec-to-strategy` skill.

## Your Mission

Create Source of Truth #3: a lightweight implementation strategy that orders work without duplicating or weakening the spec. The strategy must convert the Reviewed Moment + Habit Beta spec and TDD into dependency-aware layers and validation gates.

## Source Documents

- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md` - SOT #1 - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md` - SOT #2 - READ FULLY
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-bootstrap.md` - setup/testing - SKIM
- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-architecture.md` - architecture - SKIM
- `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md` - original layer order - REFERENCE

Output:

- `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-strategy.md`

## Cardinal Rule: Zero Scope Drift

The strategy orders implementation. It does not reduce scope. Phases are execution order, not importance tiers. Later phases get the same depth as early phases. Every phase ships.

## Key Context From Codebase Research

- Historical note: when this handoff was generated, the repo had no scaffold. Current agents must verify live state before assuming repo initialization work remains.
- The plan's beta path should cover Layer 0, Layer 1, Layer 2, Layer 2.5a, Layer 3A, Layer 3B, Layer 3.5, Layer 4, and Layer 5.
- Layer 3A selected-window VOD contract must be buildable before render-host success; Layer 3B canary proves actual `.rofl` rendering later.
- Native/local capture, full-game VOD, broad chat, role expansion, and full automation stay outside this beta execution path except as explicit future-gated interfaces.

## Step-by-Step Workflow

### Step 0: Read SOTs

Read the spec and TDD fully. Extract requirement groups, test groups, and hard dependencies.

### Step 1: Invoke the Skill

Run `/spec-to-strategy` with:

- Spec: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-spec.md`
- TDD: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-tdd.md`
- Output: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/reviewed-moment-habit-beta-strategy.md`

### Step 2: Feature-Specific Guidance

Use phases similar to:

1. Repo foundation and local development substrate.
2. Shared schema and database evidence spine.
3. Web shell, auth posture, privacy/settings, and first-run UX.
4. Riot manual preview/import and ranked ADC match selection.
5. Timeline Coach Card generation, quality gates, and report rendering.
6. Current Habit and internal entitlement scaffolding.
7. Selected-window VOD/replay contract and fallback video path.
8. Replay render canary orchestration and worker lease protocol.
9. Evidence-gap packaging copy and review-unit hold semantics.
10. Mistake memory and next-three-games habit attempts.
11. Subscription packaging, Stripe, credits, refund/restoration policy.
12. Beta hardening, launch gates, compliance/privacy verification.

The final strategy may group or rename phases, but it must preserve all required capabilities.

### Step 3: Verify Output

- [ ] Every spec requirement ID appears in exactly one primary implementation phase and any relevant dependent validation phase.
- [ ] Every TDD test group maps to a phase gate.
- [ ] Layer 3A and Layer 3B are separate enough that VOD contract work is not blocked by render-host uncertainty.
- [ ] No work phase starts native/local capture or full-game replay automation.
- [ ] Database/source lifecycle, deletion, and privacy work land before chat/retrieval/memory can use derived evidence.
- [ ] Billing/credits land after useful Coach Card/habit and VOD states exist.

### Step 4: Follow-Up Pass

Re-open `PLAN.md` Section 16 and Section 17. Compare each strategy phase against the plan's layer order. Then check:

- Does the strategy put evidence spine tables before reports, memory, and chat chunks?
- Does it put Coach Card + habit before visible paid packaging?
- Does it split selected-window VOD contract from replay rendering canary?
- Does it delay Stripe until credit restoration semantics and VOD states are real?
- Does it reserve native/local capture for later entry criteria?

### Step 5: Scope-Preservation Check

Build a table: spec requirement ID -> TDD test IDs -> strategy phase -> phase gate. Any missing row is a blocking failure. Search for language implying a phase does not ship; replace with concrete order and gates.
