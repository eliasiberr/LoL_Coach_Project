from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

import pytest

from workers.coach_card_synthesis import (
    COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V2,
    COACH_CARD_SYNTHESIS_PROMPT_VERSION_V2,
    COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V2,
    DEFAULT_COACH_CARD_MODEL_VERSION,
    KNOWLEDGE_BASED_OUTPUT_SECTIONS,
    TIMELINE_COACH_CARD_GENERATOR_VERSION_V2,
    TIMELINE_COACH_CARD_INPUT_SCHEMA_V2,
    CoachCardSynthesisInputError,
    build_coach_card_synthesis_envelope_v2,
    coach_card_synthesis_output_schema_v2,
)
from workers.openai_contract import (
    OpenAICassette,
    OpenAICassetteReplayProvider,
    cassette_path_for_envelope,
)

pytestmark = pytest.mark.openai_contract


def _jungle_synthesis_input() -> dict[str, Any]:
    return {
        "match_id": "NA1_777001",
        "review_window": "14:10-14:55 dragon setup",
        "role": "jungle",
        "rank_band": "diamond_master",
        "rank_context_source": "verified_riot_ranked_tier",
        "rank_tier": "diamond",
        "coaching_depth": "high_precision_tempo_information_execution",
        "coaching_depth_profile": {
            "profile_key": "high_precision_tempo_information_execution",
            "model_context": "Use precise League vocabulary only when the evidence supports it.",
            "final_prose": "Be specific about timing, alternative, and consequence.",
            "habit_generation": "One precise checkpoint that reduces repeat decision errors.",
        },
        "role_taxonomy_key": "jungle_objective_crossmap_farm_tradeoff",
        "habit_pattern_key": "jungle_reset_before_spawn_timer",
        "candidate_claims": [
            {
                "claim_id": "claim_timeline_jgl_001",
                "claim_role": "primary_improvement",
                "claim_text": "Jungler started raptors as dragon spawned with no lane priority.",
                "support_label": "timeline_supported",
                "known": ["Dragon spawned at 14:30 while the jungler was at raptors."],
                "inferred": ["Cross-map tempo was spent on farm instead of the objective."],
                "unknown": ["No VOD is available for vision state or enemy positions."],
                "evidence_refs": ["evidence_timeline_jgl_001"],
            },
            {
                "claim_id": "claim_timeline_jgl_002",
                "claim_role": "positive_behavior",
                "claim_text": "First clear reached level four before the first scuttle window.",
                "support_label": "timeline_supported",
                "known": ["Level four was reached at 3:24."],
                "inferred": [],
                "unknown": [],
                "evidence_refs": ["evidence_timeline_jgl_002"],
            },
        ],
        "evidence_items": [
            {
                "evidence_id": "evidence_timeline_jgl_001",
                "summary": (
                    "Timeline places the jungler in the raptor camp at the 14:30 dragon spawn."
                ),
                "support_label": "timeline_supported",
            },
            {
                "evidence_id": "evidence_timeline_jgl_002",
                "summary": "Timeline shows level four at 3:24 on the first clear.",
                "support_label": "timeline_supported",
            },
        ],
        "context_notes": [
            {
                "note_type": "matchup",
                "summary": (
                    "Subject jungler faced an opposing jungler with early skirmish pressure."
                ),
                "support_label": "stat_inferred",
            }
        ],
        "visible_limits": ["No VOD is available for this window; visual-only claims stay unknown."],
    }


class CoachCardSynthesisEnvelopeTests(unittest.TestCase):
    def test_envelope_carries_v2_contract_versions(self) -> None:
        envelope = build_coach_card_synthesis_envelope_v2(synthesis_input=_jungle_synthesis_input())
        self.assertEqual(envelope.purpose, "synthesis")
        self.assertEqual(envelope.model_version, DEFAULT_COACH_CARD_MODEL_VERSION)
        self.assertEqual(envelope.prompt_version, COACH_CARD_SYNTHESIS_PROMPT_VERSION_V2)
        self.assertEqual(envelope.generator_version, TIMELINE_COACH_CARD_GENERATOR_VERSION_V2)
        self.assertEqual(envelope.input_schema_version, TIMELINE_COACH_CARD_INPUT_SCHEMA_V2)
        self.assertEqual(
            envelope.structured_output_schema.schema_version,
            COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V2,
        )

    def test_envelope_digest_is_deterministic_for_same_input(self) -> None:
        first = build_coach_card_synthesis_envelope_v2(synthesis_input=_jungle_synthesis_input())
        second = build_coach_card_synthesis_envelope_v2(synthesis_input=_jungle_synthesis_input())
        self.assertEqual(first.input_digest, second.input_digest)

    def test_envelope_digest_changes_when_rank_band_changes(self) -> None:
        low_rank_input = _jungle_synthesis_input()
        low_rank_input["rank_band"] = "iron_bronze_silver"
        first = build_coach_card_synthesis_envelope_v2(synthesis_input=_jungle_synthesis_input())
        second = build_coach_card_synthesis_envelope_v2(synthesis_input=low_rank_input)
        self.assertNotEqual(first.input_digest, second.input_digest)

    def test_user_message_serializes_role_rank_and_depth_context(self) -> None:
        envelope = build_coach_card_synthesis_envelope_v2(synthesis_input=_jungle_synthesis_input())
        user_message = envelope.responses_input[1]
        try:
            payload = json.loads(user_message["content"])
        except json.JSONDecodeError as exc:  # pragma: no cover - fails the test loudly
            self.fail(f"user message content must be valid JSON: {exc}")
        self.assertEqual(payload["role"], "jungle")
        self.assertEqual(payload["rank_band"], "diamond_master")
        self.assertEqual(payload["rank_context_source"], "verified_riot_ranked_tier")
        self.assertEqual(payload["coaching_depth"], "high_precision_tempo_information_execution")
        self.assertEqual(payload["role_taxonomy_key"], "jungle_objective_crossmap_farm_tradeoff")
        self.assertEqual(len(payload["candidate_claims"]), 2)
        self.assertEqual(len(payload["context_notes"]), 1)

    def test_responses_api_request_uses_strict_v2_schema(self) -> None:
        envelope = build_coach_card_synthesis_envelope_v2(synthesis_input=_jungle_synthesis_input())
        request = envelope.as_responses_api_request()
        text_format = request["text"]["format"]
        self.assertEqual(text_format["type"], "json_schema")
        self.assertEqual(text_format["name"], "coach_card_synthesis_v2")
        self.assertTrue(text_format["strict"])
        required = set(text_format["schema"]["required"])
        self.assertIn("why_it_mattered", required)
        self.assertIn("phase_guidance", required)
        self.assertIn("knowledge_based_notes", required)

    def test_missing_required_fields_fail_closed(self) -> None:
        broken_input = _jungle_synthesis_input()
        del broken_input["coaching_depth_profile"]
        with self.assertRaises(CoachCardSynthesisInputError):
            build_coach_card_synthesis_envelope_v2(synthesis_input=broken_input)

    def test_empty_candidate_claims_fail_closed(self) -> None:
        broken_input = _jungle_synthesis_input()
        broken_input["candidate_claims"] = []
        with self.assertRaises(CoachCardSynthesisInputError):
            build_coach_card_synthesis_envelope_v2(synthesis_input=broken_input)


class CoachCardSynthesisSchemaTests(unittest.TestCase):
    def test_output_schema_requires_every_depth_section(self) -> None:
        schema = coach_card_synthesis_output_schema_v2()
        required = set(schema.json_schema["required"])
        expected_sections = {
            "reviewed_moment",
            "coach_verdict",
            "what_happened",
            "why_it_mattered",
            "better_play",
            "primary_improvement",
            "positive_behavior",
            "next_game_habit",
            "matchup_guidance",
            "build_guidance",
            "phase_guidance",
            "knowledge_based_notes",
            "evidence_refs",
        }
        self.assertEqual(required, expected_sections)
        self.assertFalse(schema.json_schema["additionalProperties"])

    def test_phase_guidance_covers_early_mid_late_game(self) -> None:
        schema = coach_card_synthesis_output_schema_v2()
        phase_schema = schema.json_schema["properties"]["phase_guidance"]
        self.assertEqual(set(phase_schema["required"]), {"early_game", "mid_game", "late_game"})

    def test_knowledge_sections_constant_matches_schema(self) -> None:
        schema = coach_card_synthesis_output_schema_v2()
        for section in KNOWLEDGE_BASED_OUTPUT_SECTIONS:
            self.assertIn(section, schema.json_schema["properties"])


class CoachCardSynthesisPromptTests(unittest.TestCase):
    def test_prompt_enforces_post_game_boundary(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V2.lower()
        self.assertIn("post-game", lowered)
        self.assertIn("never produce live tactical calls", lowered)

    def test_prompt_requires_knowledge_labeling(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V2.lower()
        self.assertIn("knowledge_based_notes", lowered)
        self.assertIn("never as an observed fact", lowered)

    def test_prompt_requires_rank_calibration(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V2.lower()
        self.assertIn("coaching_depth", lowered)
        self.assertIn("rank band", lowered)


class CoachCardSynthesisCassetteReplayTests(unittest.TestCase):
    def test_cassette_replay_round_trips_v2_envelope(self) -> None:
        envelope = build_coach_card_synthesis_envelope_v2(synthesis_input=_jungle_synthesis_input())
        structured_output = {
            "reviewed_moment": "14:10-14:55 dragon setup",
            "coach_verdict": "Farming raptors through the dragon spawn gave away the objective.",
            "what_happened": (
                "Timeline places the jungler in the raptor camp at the 14:30 dragon spawn."
            ),
            "why_it_mattered": {
                "macro_reasoning": ("Cross-map tempo was spent on farm instead of the objective."),
                "micro_reasoning": ("Dragon spawned at 14:30 while the jungler was at raptors."),
            },
            "better_play": "Path toward the dragon side before the spawn timer.",
            "primary_improvement": "Convert farm tempo into objective setup before spawns.",
            "positive_behavior": "First clear reached level four before the first scuttle window.",
            "next_game_habit": "Check the objective timer before committing to a far-side camp.",
            "matchup_guidance": (
                "Against early skirmish junglers, hold tempo for objective windows."
            ),
            "build_guidance": "General guidance only; no build facts were reviewed.",
            "phase_guidance": {
                "early_game": "Full-clear toward the first objective side.",
                "mid_game": "Trade camps only when the next objective is secured or conceded.",
                "late_game": "Hover the win-condition carry before elder and baron timers.",
            },
            "knowledge_based_notes": [
                "Objective setup usually starts 45-60 seconds before the spawn timer."
            ],
            "evidence_refs": ["evidence_timeline_jgl_001", "evidence_timeline_jgl_002"],
        }
        cassette = OpenAICassette(
            cassette_schema_version=envelope.cassette_schema_version,
            responses_api_contract_version=envelope.responses_api_contract_version,
            prompt_version=envelope.prompt_version,
            generator_version=envelope.generator_version,
            input_schema_version=envelope.input_schema_version,
            model_version=envelope.model_version,
            input_digest=envelope.input_digest or "",
            request=envelope.as_responses_api_request(),
            structured_output=structured_output,
            output_schema_version=envelope.structured_output_schema.schema_version,
            cost_metadata={
                "input_tokens": 1200,
                "output_tokens": 420,
                "total_tokens": 1620,
                "estimated_cost_usd": "0.0110",
            },
            latency_ms=950,
            raw_attempt_artifact_ref="storage://model-attempts/redacted/coach-card-v2.json",
            quality_gate_result_ids=list(envelope.quality_gate_result_ids),
        )
        with tempfile.TemporaryDirectory() as cassette_dir:
            cassette_path = cassette_path_for_envelope(Path(cassette_dir), envelope)
            cassette_path.parent.mkdir(parents=True, exist_ok=True)
            cassette_path.write_text(
                json.dumps(cassette.model_dump(by_alias=True), indent=1, sort_keys=True)
            )
            provider = OpenAICassetteReplayProvider(cassette_dir=Path(cassette_dir))
            response = provider.create_response(envelope)
        self.assertEqual(response.status, "completed")
        self.assertEqual(
            response.structured_output["why_it_mattered"]["macro_reasoning"],
            "Cross-map tempo was spent on farm instead of the objective.",
        )
        self.assertEqual(
            response.attempt_artifact.output_schema_version,
            COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V2,
        )


if __name__ == "__main__":
    unittest.main()
