"""Deep-tier (v8 prompt / v6 schema) synthesis contract tests."""

from __future__ import annotations

import unittest
from typing import Any

import pytest

from workers.coach_card_synthesis import (
    ADVICE_OUTPUT_SECTIONS,
    ADVICE_OUTPUT_SECTIONS_V8,
    COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6,
    COACH_CARD_SYNTHESIS_PROMPT_VERSION_V8,
    COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V8,
    TERM_GATE_EXEMPT_OUTPUT_SECTIONS_V8,
    TIMELINE_COACH_CARD_GENERATOR_VERSION_V6,
    TIMELINE_COACH_CARD_INPUT_SCHEMA_V5,
    build_coach_card_synthesis_envelope_v8,
    coach_card_synthesis_output_schema_v5,
    coach_card_synthesis_output_schema_v6,
)

pytestmark = pytest.mark.openai_contract


def _minimal_synthesis_input() -> dict[str, Any]:
    return {
        "match_id": "EUW1_1",
        "review_window": "7:00-8:00 objective_setup",
        "role": "jungle",
        "rank_band": "gold_platinum_emerald",
        "rank_context_source": "verified_riot_ranked_tier",
        "coaching_depth": "moderate_role_pattern_specificity",
        "coaching_depth_profile": {},
        "role_taxonomy_key": "jungle_objective",
        "habit_pattern_key": "jungle_reset_before_spawn",
        "match_context": {"subject_team": [], "enemy_team": []},
        "minute_notebook": {
            "minutes": [
                {
                    "minute": 0,
                    "label": "0:00–1:00",
                    "facts": [
                        {
                            "ms": 30_000,
                            "timestamp": "0:30",
                            "category": "positioning",
                            "basis": "vod_frame",
                            "text": "Riven holds the red-side tri-brush. (seen on the replay)",
                        }
                    ],
                }
            ]
        },
        "timeline_windows": [],
        "candidate_claims": [{"claim_id": "claim-1"}],
        "evidence_items": [],
        "context_notes": [],
        "visible_limits": [],
    }


class SchemaV6Tests(unittest.TestCase):
    def test_v6_is_v5_plus_required_replay_review(self) -> None:
        v5 = coach_card_synthesis_output_schema_v5()
        v6 = coach_card_synthesis_output_schema_v6()
        self.assertEqual(v6.schema_version, COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6)
        self.assertTrue(v6.strict)
        v5_props = set(v5.json_schema["properties"])
        v6_props = set(v6.json_schema["properties"])
        self.assertEqual(v6_props - v5_props, {"replay_review"})
        self.assertIn("replay_review", v6.json_schema["required"])
        entry = v6.json_schema["properties"]["replay_review"]["items"]
        self.assertFalse(entry["additionalProperties"])
        self.assertEqual(
            set(entry["required"]),
            {
                "timestamp",
                "title",
                "what_the_replay_shows",
                "why_it_matters",
                "better_play",
                "expected_outcome",
            },
        )

    def test_v6_does_not_mutate_v5(self) -> None:
        coach_card_synthesis_output_schema_v6()
        v5 = coach_card_synthesis_output_schema_v5()
        self.assertNotIn("replay_review", v5.json_schema["properties"])
        self.assertNotIn("replay_review", v5.json_schema["required"])

    def test_v8_exempt_sections_extend_v5_with_replay_review(self) -> None:
        self.assertEqual(
            set(ADVICE_OUTPUT_SECTIONS_V8) - set(ADVICE_OUTPUT_SECTIONS),
            {"replay_review"},
        )
        self.assertIn("replay_review", TERM_GATE_EXEMPT_OUTPUT_SECTIONS_V8)


class EnvelopeV8Tests(unittest.TestCase):
    def test_envelope_carries_v8_prompt_and_v6_schema(self) -> None:
        envelope = build_coach_card_synthesis_envelope_v8(
            synthesis_input=_minimal_synthesis_input()
        )
        self.assertEqual(envelope.prompt_version, COACH_CARD_SYNTHESIS_PROMPT_VERSION_V8)
        self.assertEqual(
            envelope.generator_version, TIMELINE_COACH_CARD_GENERATOR_VERSION_V6
        )
        self.assertEqual(envelope.input_schema_version, TIMELINE_COACH_CARD_INPUT_SCHEMA_V5)
        self.assertEqual(
            envelope.structured_output_schema.schema_version,
            COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6,
        )
        system_message = envelope.responses_input[0]
        self.assertEqual(system_message["role"], "system")
        self.assertEqual(system_message["content"], COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V8)


class PromptV8ContentTests(unittest.TestCase):
    def test_prompt_keeps_the_subject_as_protagonist(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V8.lower()
        self.assertIn("subject focus", lowered)
        self.assertIn("protagonist", lowered)
        self.assertIn("never write a note whose main character is another player", lowered)
        self.assertIn("subject's best response", lowered)

    def test_prompt_defines_the_replay_review_section(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V8.lower()
        self.assertIn("replay_review", lowered)
        self.assertIn("vod_frame", lowered)
        self.assertIn("never invent a watched moment", lowered)
        self.assertIn("empty replay_review array", lowered)

    def test_prompt_keeps_v7_depth_and_honesty_rules(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V8.lower()
        self.assertIn("swap test", lowered)
        self.assertIn("post-game review", lowered)
        self.assertIn("absence of an observation is never evidence of absence", lowered)
        self.assertIn("exact timestamp", lowered)


if __name__ == "__main__":
    unittest.main()
