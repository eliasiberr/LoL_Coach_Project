"""Deep-tier model synthesis orchestration: vod-fact capping + v8 stamping."""

from __future__ import annotations

import unittest

import pytest
from workers.coach_card_synthesis import (
    COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6,
    COACH_CARD_SYNTHESIS_PROMPT_VERSION_V8,
    TERM_GATE_EXEMPT_OUTPUT_SECTIONS_V8,
)

from app.model_synthesis import (
    _MAX_VOD_FACTS_PER_MINUTE_FOR_MODEL,
    ModelSynthesisOutcome,
    _cap_notebook_vod_facts_for_model,
    build_model_synthesis_report_section,
)

pytestmark = pytest.mark.layer_2


def _fact(basis: str, ms: int) -> dict[str, object]:
    return {"ms": ms, "timestamp": "1:00", "category": "positioning", "basis": basis, "text": "x"}


class VodFactCappingTests(unittest.TestCase):
    def test_caps_only_vod_facts_and_keeps_event_facts(self) -> None:
        vod_facts = [_fact("vod_frame", index) for index in range(30)]
        event_facts = [_fact("event", 900 + index) for index in range(5)]
        notebook = {
            "minutes": [{"minute": 1, "facts": [*vod_facts, *event_facts]}],
        }
        capped = _cap_notebook_vod_facts_for_model(notebook)
        facts = capped["minutes"][0]["facts"]
        kept_vod = [fact for fact in facts if fact["basis"] == "vod_frame"]
        kept_events = [fact for fact in facts if fact["basis"] == "event"]
        self.assertEqual(len(kept_vod), _MAX_VOD_FACTS_PER_MINUTE_FOR_MODEL)
        self.assertEqual(len(kept_events), 5)
        # The source notebook is untouched — the report still shows every fact.
        self.assertEqual(len(notebook["minutes"][0]["facts"]), 35)

    def test_notebooks_without_vod_facts_pass_through(self) -> None:
        notebook = {"minutes": [{"minute": 0, "facts": [_fact("event", 10)]}]}
        capped = _cap_notebook_vod_facts_for_model(notebook)
        self.assertEqual(len(capped["minutes"][0]["facts"]), 1)


class DeepReportSectionTests(unittest.TestCase):
    def test_v8_outcome_stamps_v8_versions_and_labels_replay_review_as_advice(self) -> None:
        outcome = ModelSynthesisOutcome(
            status="model_synthesized",
            provider_kind="openai_responses",
            model_report_payload={
                "coach_verdict": "verdict",
                "replay_review": [
                    {
                        "timestamp": "16:59",
                        "title": "Isolated push",
                        "what_the_replay_shows": "Riven past the wave, allies absent.",
                        "why_it_matters": "why",
                        "better_play": "better",
                        "expected_outcome": "outcome",
                    }
                ],
            },
            fallback_reason=None,
            attempt={"prompt_version": COACH_CARD_SYNTHESIS_PROMPT_VERSION_V8},
            exempt_section_keys=TERM_GATE_EXEMPT_OUTPUT_SECTIONS_V8,
            prompt_version=COACH_CARD_SYNTHESIS_PROMPT_VERSION_V8,
            synthesis_schema_version=COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6,
        )
        section = build_model_synthesis_report_section(
            outcome=outcome,
            primary_support_label="timeline_supported",
            visible_limits=["limit"],
        )
        assert section is not None
        self.assertEqual(
            section["synthesis_schema_version"], COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6
        )
        self.assertEqual(section["prompt_version"], COACH_CARD_SYNTHESIS_PROMPT_VERSION_V8)
        support = section["section_support"]
        self.assertEqual(support["replay_review"]["support_label"], "knowledge_based")
        self.assertEqual(support["coach_verdict"]["support_label"], "timeline_supported")

    def test_default_outcome_still_stamps_v7_v5(self) -> None:
        outcome = ModelSynthesisOutcome(
            status="model_synthesized",
            provider_kind="openai_responses",
            model_report_payload={"coach_verdict": "verdict"},
            fallback_reason=None,
            attempt=None,
        )
        section = build_model_synthesis_report_section(
            outcome=outcome,
            primary_support_label="timeline_supported",
            visible_limits=[],
        )
        assert section is not None
        self.assertEqual(section["synthesis_schema_version"], "coach-card-synthesis-v5")
        self.assertEqual(section["prompt_version"], "coach-card-synthesis-prompt-v7")


if __name__ == "__main__":
    unittest.main()
