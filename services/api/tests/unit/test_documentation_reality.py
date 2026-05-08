from __future__ import annotations

from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]

PRIMARY_GUIDANCE_DOCS = (
    REPO_ROOT / "AGENTS.md",
    REPO_ROOT / "PLAN.md",
    REPO_ROOT / "docs/plan-hub/status/lol-coach-product.yaml",
    REPO_ROOT / "docs/plan-hub/prompts/lol-coach-product-kickoff.md",
    REPO_ROOT / "docs/plan-hub/prompts/lol-coach-product-push.md",
    REPO_ROOT / "docs/plan-hub/prompts/lol-coach-product-fix-beads-push.md",
)

STALE_CURRENT_STATE_PHRASES = (
    "this is a greenfield, web-first monorepo",
    "the project has no app code yet",
    "recommended stack from `plan.md`",
    "proposed repository shape",
    "current state: greenfield",
)


@pytest.mark.cc
def test_primary_guidance_docs_reflect_implemented_monorepo_reality__DOC_REALITY() -> None:
    for doc_path in PRIMARY_GUIDANCE_DOCS:
        text = doc_path.read_text(encoding="utf-8").lower()

        for stale_phrase in STALE_CURRENT_STATE_PHRASES:
            assert stale_phrase not in text, f"{doc_path} still contains {stale_phrase!r}"

    agents_text = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
    plan_text = (REPO_ROOT / "PLAN.md").read_text(encoding="utf-8")

    assert "implemented, web-first monorepo" in agents_text
    assert "Current Repository Shape" in agents_text
    assert "Current state: implemented web-first monorepo" in plan_text
    assert "Current monorepo split" in plan_text


@pytest.mark.cc
def test_completion_audit_flags_future_documentation_reality_drift__DOC_REALITY() -> None:
    audit_prompt = (REPO_ROOT / "lol-coach-product-pipeline/12-completion-audit.md").read_text(
        encoding="utf-8"
    )

    assert "Documentation Audit" in audit_prompt
    assert "stale greenfield/no-app-code language" in audit_prompt
    assert "intentional placeholders, mock-only paths, synthetic test helpers" in audit_prompt
