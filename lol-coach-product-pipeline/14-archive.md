# AI LoL Coach — Archive Pipeline

## Your Mission

The AI LoL Coach implementation pipeline (or this iteration of it) is complete. Archive all pipeline artifacts and clean up for the next pipemaxxer run.

This is appropriate when:
- All L0-L4 first-external-beta beads are closed AND completion audit returned COMPLETE
- OR a layer milestone is reached and you want to checkpoint before the next batch
- OR the user explicitly wants to archive and start a fresh pipeline iteration

## Steps

### 1. Verify Completion

```bash
# Beads at scope
br list --status open --label layer-0 --json | jq 'length'    # should be 0
br list --status open --label layer-1 --json | jq 'length'    # should be 0
br list --status open --label layer-2 --json | jq 'length'    # should be 0
br list --status open --label layer-2.5 --json | jq 'length'  # should be 0
br list --status open --label layer-3a --json | jq 'length'   # should be 0
br list --status open --label layer-3b --json | jq 'length'   # should be 0
br list --status open --label layer-3.5 --json | jq 'length'  # should be 0
br list --status open --label layer-4 --json | jq 'length'    # should be 0
br list --status open --label audit-fix --json | jq 'length'  # should be 0

# Quality gates
cd /Users/elias/Desktop/LoL_Coach_Project
pnpm test                  # all TS tests pass
cd services/api && pytest  # all Python tests pass
cd /Users/elias/Desktop/LoL_Coach_Project
pnpm build                 # build succeeds

# Audit verdict
cat lol-coach-product-pipeline/audit-report-batch-12.md | tail -5  # VERDICT: COMPLETE
```

If any check fails, **STOP** — do not archive. Return to step 12 (re-audit) or step 13 (fix execution).

### 2. Determine Archive Target

```bash
# Use date-based naming convention
DATE=$(date +%Y%m%d)
SCOPE="L0-L4-first-external-beta"  # or "L5", "L6-controlled-chat", etc.
ARCHIVE_DIR="/Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/archived/${DATE}-${SCOPE}"
```

### 3. Archive Pipeline Handoffs

```bash
mkdir -p "${ARCHIVE_DIR}"

# Move all current pipeline handoffs
mv /Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/*.md "${ARCHIVE_DIR}/"
mv /Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/manifest.yaml "${ARCHIVE_DIR}/"

# Verify
ls -la "${ARCHIVE_DIR}/"
```

⚠️ **DO NOT DELETE** any of these files (per RULE 1 in AGENTS.md). Use `mv` only. If a target file already exists in the archive, STOP and ask the user.

### 4. Update Status

```bash
cat > /Users/elias/Desktop/LoL_Coach_Project/docs/plan-hub/status/lol-coach-product.yaml << 'EOF'
feature: lol-coach-product
display_name: AI League of Legends Coach
status: complete
completed: "$(date +%Y-%m-%d)"
scope_completed: L0-L4 (first external beta)

sources_of_truth:
  spec: /Users/elias/Desktop/LoL_Coach_Project/PLAN.md
  tdd: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md
  strategy: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md
  bootstrap: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md

beads:
  prefix: lolc
  total_closed: <fill in from `br list --status closed --json | jq 'length'`>
  fix_beads_closed: <fill in from `br list --status closed --label audit-fix --json | jq 'length'`>
  audit_iterations: <fill in from count of audit-report-batch-*.md files in archive>

beta_status:
  internal_prototype: complete  # L0-L2
  first_external_beta: complete  # L0-L4
  monetized_beta: pending        # L5
  chat_beta: pending             # L6
  later_layers: pending          # L7-L11

archive_path: /Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/archived/<dated-scope>/

next_steps:
  - Decide whether to start L5 monetization next, or pause for beta validation
  - If L5 next: run /pipemaxxer with scope "Layer 5 only" or "Layers 5-6"
  - If pause: validate first-beta success criteria with users before next implementation pipeline
EOF
```

### 5. Report Deliverables

```text
✅ AI LoL Coach — L0-L4 First External Beta — COMPLETE

📦 Deliverables:
  - Spec: /Users/elias/Desktop/LoL_Coach_Project/PLAN.md (validated, FR IDs, Appendix A)
  - TDD: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-tdd.md
  - Strategy: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-strategy.md
  - Bootstrap: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md
  - Architecture: /Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-architecture.md
  - Implementation: <N> beads executed
  - Fix beads: <N> created and resolved across <M> audit iterations
  - Audit verdict: COMPLETE

📁 Archived: /Users/elias/Desktop/LoL_Coach_Project/lol-coach-product-pipeline/archived/<dated-scope>/

🚦 Beta status:
  - Internal prototype (L0-L2): complete
  - First external beta (L0-L4): complete
  - Monetized beta (L5): pending — needs explicit decision

🔄 Ready for next pipeline run.
```

### 6. Clean Up (Optional)

- Remove any temporary working files (NOT source files)
- Verify `git status` is clean (no uncommitted changes)
- Verify `git log --oneline -5` shows recent fix-bead commits
- Verify `git push` was run (per Landing the Plane in AGENTS.md)

---

## Next Pipeline Run

To start the next layer/scope:

```
/pipemaxxer /Users/elias/Desktop/LoL_Coach_Project/PLAN.md
```

Pipemaxxer will detect:
- PLAN.md exists with FR IDs (skips spec validation)
- TDD/strategy/architecture exist (asks: "TDD found, start from where?")
- Beads exist for L0-L4 closed scope (asks: "Pick up at L5? L6? Different scope?")

The pipeline is stateless per-iteration. Each run generates fresh handoffs targeting the new scope. Prior pipeline artifacts are archived, not overwritten.

---

## Important Notes

- **DO NOT delete `PLAN.md` ever** — it's the master spec
- **DO NOT delete the `docs/specs/` files** — they're the project's operational SOTs
- **DO NOT delete archived pipeline iterations** — they're audit trail
- The `lol-coach-product-pipeline/` working directory should be EMPTY after archive (just the `archived/` subdir)
- The next pipemaxxer run repopulates `lol-coach-product-pipeline/` with fresh handoffs

---

## If Archive Cannot Complete

If verification fails (some beads still open, tests failing, audit verdict not COMPLETE):

1. **Do NOT archive prematurely.** The archive should reflect a real completion checkpoint.
2. Return to step 13 (execute fix beads) or step 12 (re-audit).
3. Send AgentMail to project owner explaining what's outstanding.
4. Document the blocker in `audit-report-batch-12.md`.

Archiving an incomplete pipeline causes downstream confusion — the next pipemaxxer run will assume L0-L4 is done and start at L5, missing critical fix beads.
