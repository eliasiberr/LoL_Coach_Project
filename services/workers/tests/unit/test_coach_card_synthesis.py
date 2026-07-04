from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

import pytest

from workers.coach_card_synthesis import (
    ADVICE_OUTPUT_SECTIONS,
    COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V5,
    COACH_CARD_SYNTHESIS_PROMPT_VERSION_V7,
    COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7,
    DEFAULT_COACH_CARD_MODEL_VERSION,
    KNOWLEDGE_BASED_OUTPUT_SECTIONS,
    MINUTE_NOTE_CATEGORIES,
    MINUTE_NOTE_SEVERITIES,
    TERM_GATE_EXEMPT_OUTPUT_SECTIONS,
    TIMELINE_COACH_CARD_GENERATOR_VERSION_V5,
    TIMELINE_COACH_CARD_INPUT_SCHEMA_V5,
    CoachCardSynthesisInputError,
    build_coach_card_synthesis_envelope_v5,
    coach_card_synthesis_output_schema_v5,
)
from workers.openai_contract import (
    OpenAICassette,
    OpenAICassetteReplayProvider,
    OpenAICostMetadata,
    cassette_path_for_envelope,
)

pytestmark = pytest.mark.openai_contract


def _support_minute_notebook() -> dict[str, Any]:
    return {
        "notebook_schema_version": "coach-minute-notebook-v1",
        "status": "built",
        "subject": {"participant_id": 5, "champion": "Thresh", "role": "support", "team_id": 100},
        "lane_opponent": {"participant_id": 10, "champion": "Blitzcrank", "role": "support"},
        "match_context": {
            "duration_seconds": 1471,
            "result": "loss",
            "queue_id": 420,
            "game_version": "15.12.1",
            "subject_team": [{"champion": "Thresh", "role": "support"}],
            "enemy_team": [{"champion": "Blitzcrank", "role": "support"}],
        },
        "minutes": [
            {
                "minute": 0,
                "label": "0:00–1:00",
                "start_ms": 0,
                "end_ms": 60_000,
                "snapshot": None,
                "facts": [],
            },
            {
                "minute": 7,
                "label": "7:00–8:00",
                "start_ms": 420_000,
                "end_ms": 480_000,
                "snapshot": {"at": "8:00", "gold_diff": -700},
                "facts": [
                    {
                        "ms": 473_000,
                        "timestamp": "7:53",
                        "category": "objective",
                        "basis": "event",
                        "text": (
                            "The enemy team took infernal dragon — your sampled position "
                            "was bot lane. No ward placed by you in the prior 90 seconds."
                        ),
                    }
                ],
            },
        ],
        "patterns": {
            "vision": {"summary": "3 wards placed, 1 control ward bought."},
        },
        "data_notes": ["Positions are sampled once per minute."],
    }


def _support_synthesis_input() -> dict[str, Any]:
    return {
        "match_id": "NA1_777005",
        "review_window": "07:00-08:00 objective_setup",
        "role": "support",
        "rank_band": "gold_platinum_emerald",
        "rank_context_source": "verified_riot_ranked_tier",
        "rank_tier": "gold",
        "coaching_depth": "moderate_role_pattern_specificity",
        "coaching_depth_profile": {
            "profile_key": "moderate_role_pattern_specificity",
            "model_context": "Use role-pattern vocabulary the evidence supports.",
            "final_prose": "Be concrete about the pattern and its cost.",
            "habit_generation": "One checkable pattern for the next three games.",
        },
        "role_taxonomy_key": "support_vision_objective_setup",
        "habit_pattern_key": "support_setup_vision_before_objective",
        "match_context": _support_minute_notebook()["match_context"],
        "minute_notebook": _support_minute_notebook(),
        "timeline_windows": [
            {
                "entry_id": "window-sup-dragon",
                "timestamp": "07:00-08:00",
                "window_type": "objective_setup",
                "evidence_summary": (
                    "Enemy infernal dragon at 7:53 with no subject ward events in the "
                    "prior 90 seconds."
                ),
                "support_label": "timeline_supported",
                "selected_reviewed_moment": True,
            }
        ],
        "candidate_claims": [
            {
                "claim_id": "claim_timeline_sup_001",
                "claim_role": "primary_improvement",
                "claim_text": "First dragon spawned with no support ward coverage in the river.",
                "support_label": "timeline_supported",
                "known": ["Enemy dragon at 7:53; last subject ward at 3:05."],
                "inferred": ["River vision had expired before the spawn."],
                "unknown": ["No VOD is available for enemy vision state."],
                "evidence_refs": ["evidence_timeline_sup_001"],
            },
            {
                "claim_id": "claim_timeline_sup_002",
                "claim_role": "positive_behavior",
                "claim_text": "First ward at 3:05 covered the level-three gank window.",
                "support_label": "timeline_supported",
                "known": ["Ward event at 3:05."],
                "inferred": [],
                "unknown": [],
                "evidence_refs": ["evidence_timeline_sup_002"],
            },
        ],
        "evidence_items": [
            {
                "evidence_id": "evidence_timeline_sup_001",
                "summary": (
                    "Enemy infernal dragon at 7:53 with no subject ward events in the "
                    "prior 90 seconds."
                ),
                "support_label": "timeline_supported",
            },
            {
                "evidence_id": "evidence_timeline_sup_002",
                "summary": "Subject ward event at 3:05 in the river entrance.",
                "support_label": "timeline_supported",
            },
        ],
        "context_notes": [
            {
                "note_type": "matchup",
                "summary": "Subject support faced a catch support with hook pressure.",
                "support_label": "stat_inferred",
            }
        ],
        "visible_limits": ["No VOD is available for this window; visual-only claims stay unknown."],
    }


def _v5_structured_output() -> dict[str, Any]:
    return {
        "minute_notes": [
            {
                "minute": 0,
                "timestamp": "0:25",
                "category": "general",
                "severity": "info",
                "observation": "Standard walk to lane with no invade.",
                "why_it_matters": "Quiet opening — decide the level-one plan on the walk down.",
                "better_play": "",
                "expected_outcome": "",
            },
            {
                "minute": 7,
                "timestamp": "7:53",
                "category": "objective",
                "severity": "critical",
                "observation": (
                    "Enemy infernal dragon at 7:53 with your last ward placed at 3:05."
                ),
                "why_it_matters": (
                    "An uncontested dragon into a dark river hands over tempo and tells "
                    "the enemy botlane they own the water."
                ),
                "better_play": (
                    "Treat the spawn timer as a ward deadline: wave first, river ward "
                    "with your jungler by 7:10."
                ),
                "expected_outcome": (
                    "The spawn becomes a contested setup instead of a free stat buff."
                ),
            },
        ],
        "game_deciding_moment": {
            "timestamp": "7:00–8:00",
            "title": "First dragon into a dark river",
            "what_happened": "Enemy dragon at 7:53 with no ward coverage from you.",
            "why_it_mattered": "Uncontested objectives hand over tempo and river control.",
            "better_play": "Wave first, then river with a control ward by 0:45 on the timer.",
        },
        "coach_verdict": "The ward deadline before the first dragon decided this stretch.",
        "game_summary": "Even lane, then the 7:53 dragon went uncontested and bot side went dark.",
        "top_priorities": [
            {
                "title": "Set a ward deadline before objectives",
                "why": "The 7:53 dragon spawned with no river ward from you.",
                "how_to_practice": (
                    "At timer 1:00, finish the wave; by 0:45 be moving with a control ward."
                ),
            }
        ],
        "laning_review": {
            "matchup_dynamic": (
                "Thresh vs Blitzcrank is a catch mirror: whoever lands the first grab "
                "controls the lane, and he spikes hardest at level three."
            ),
            "early_game_plan": (
                "Stand behind minions while his hook is up, hold Flay for the pull, and "
                "trade in the seconds after his hook misses."
            ),
            "how_you_played_it": (
                "Trades were even until vision lapsed ahead of the first spawn at 7:53."
            ),
            "biggest_laning_fix": (
                "Keep your feet behind the minion line whenever his hook is up — cross "
                "open ground only right after it misses."
            ),
        },
        "mid_late_review": "Objective setups define the rest of this game's pattern.",
        "role_specific_review": {
            "focus": "Roam timers, ward cadence, objective setup",
            "notes": ["Ward cadence beats ward count: refresh before every spawn."],
        },
        "matchup_guidance": "Hook-vs-hook lanes reward standing behind minions.",
        "build_guidance": "General guidance: keep a control ward slot stocked from minute five.",
        "positive_notes": ["First ward at 3:05 covered the level-three gank window."],
        "primary_improvement": "Set a ward deadline 45 seconds before every objective spawn.",
        "next_game_habit": (
            "When the dragon timer hits 1:00, finish the wave and be moving to the river "
            "with a control ward by 0:45."
        ),
        "knowledge_based_notes": ["A pre-placed pit ward forces the enemy to win twice."],
        "evidence_refs": ["evidence_timeline_sup_001", "evidence_timeline_sup_002"],
    }


class CoachCardSynthesisEnvelopeTests(unittest.TestCase):
    def test_envelope_carries_v5_contract_versions(self) -> None:
        envelope = build_coach_card_synthesis_envelope_v5(
            synthesis_input=_support_synthesis_input()
        )
        self.assertEqual(envelope.purpose, "synthesis")
        self.assertEqual(envelope.model_version, DEFAULT_COACH_CARD_MODEL_VERSION)
        self.assertEqual(envelope.prompt_version, COACH_CARD_SYNTHESIS_PROMPT_VERSION_V7)
        self.assertEqual(envelope.generator_version, TIMELINE_COACH_CARD_GENERATOR_VERSION_V5)
        self.assertEqual(envelope.input_schema_version, TIMELINE_COACH_CARD_INPUT_SCHEMA_V5)
        self.assertEqual(
            envelope.structured_output_schema.schema_version,
            COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V5,
        )

    def test_envelope_digest_is_deterministic_for_same_input(self) -> None:
        first = build_coach_card_synthesis_envelope_v5(synthesis_input=_support_synthesis_input())
        second = build_coach_card_synthesis_envelope_v5(synthesis_input=_support_synthesis_input())
        self.assertEqual(first.input_digest, second.input_digest)

    def test_envelope_digest_changes_when_rank_band_changes(self) -> None:
        low_rank_input = _support_synthesis_input()
        low_rank_input["rank_band"] = "iron_bronze_silver"
        first = build_coach_card_synthesis_envelope_v5(synthesis_input=_support_synthesis_input())
        second = build_coach_card_synthesis_envelope_v5(synthesis_input=low_rank_input)
        self.assertNotEqual(first.input_digest, second.input_digest)

    def test_user_message_serializes_notebook_and_match_context(self) -> None:
        envelope = build_coach_card_synthesis_envelope_v5(
            synthesis_input=_support_synthesis_input()
        )
        user_message = envelope.responses_input[1]
        try:
            payload = json.loads(user_message["content"])
        except json.JSONDecodeError as exc:  # pragma: no cover - fails the test loudly
            self.fail(f"user message content must be valid JSON: {exc}")
        self.assertEqual(payload["role"], "support")
        self.assertEqual(payload["rank_band"], "gold_platinum_emerald")
        self.assertEqual(payload["match_context"]["result"], "loss")
        notebook = payload["minute_notebook"]
        self.assertEqual(notebook["subject"]["champion"], "Thresh")
        self.assertEqual(len(notebook["minutes"]), 2)
        self.assertEqual(notebook["minutes"][1]["facts"][0]["timestamp"], "7:53")
        self.assertIn("vision", notebook["patterns"])

    def test_responses_api_request_uses_strict_v5_schema(self) -> None:
        envelope = build_coach_card_synthesis_envelope_v5(
            synthesis_input=_support_synthesis_input()
        )
        request = envelope.as_responses_api_request()
        text_format = request["text"]["format"]
        self.assertEqual(text_format["type"], "json_schema")
        self.assertEqual(text_format["name"], "coach_card_synthesis_v5")
        self.assertTrue(text_format["strict"])
        required = set(text_format["schema"]["required"])
        self.assertIn("minute_notes", required)
        self.assertIn("game_deciding_moment", required)
        self.assertIn("top_priorities", required)
        self.assertIn("role_specific_review", required)
        self.assertIn("laning_review", required)

    def test_missing_required_fields_fail_closed(self) -> None:
        broken_input = _support_synthesis_input()
        del broken_input["minute_notebook"]
        with self.assertRaises(CoachCardSynthesisInputError):
            build_coach_card_synthesis_envelope_v5(synthesis_input=broken_input)

    def test_empty_candidate_claims_fail_closed(self) -> None:
        broken_input = _support_synthesis_input()
        broken_input["candidate_claims"] = []
        with self.assertRaises(CoachCardSynthesisInputError):
            build_coach_card_synthesis_envelope_v5(synthesis_input=broken_input)

    def test_empty_notebook_minutes_fail_closed(self) -> None:
        broken_input = _support_synthesis_input()
        broken_input["minute_notebook"] = {
            **_support_minute_notebook(),
            "minutes": [],
        }
        with self.assertRaises(CoachCardSynthesisInputError):
            build_coach_card_synthesis_envelope_v5(synthesis_input=broken_input)


class CoachCardSynthesisSchemaTests(unittest.TestCase):
    def test_output_schema_requires_every_section(self) -> None:
        schema = coach_card_synthesis_output_schema_v5()
        required = set(schema.json_schema["required"])
        expected_sections = {
            "minute_notes",
            "game_deciding_moment",
            "coach_verdict",
            "game_summary",
            "top_priorities",
            "laning_review",
            "mid_late_review",
            "role_specific_review",
            "matchup_guidance",
            "build_guidance",
            "positive_notes",
            "primary_improvement",
            "next_game_habit",
            "knowledge_based_notes",
            "evidence_refs",
        }
        self.assertEqual(required, expected_sections)
        self.assertFalse(schema.json_schema["additionalProperties"])

    def test_minute_notes_items_require_deep_coaching_shape(self) -> None:
        schema = coach_card_synthesis_output_schema_v5()
        notes_schema = schema.json_schema["properties"]["minute_notes"]
        self.assertEqual(notes_schema["type"], "array")
        item_schema = notes_schema["items"]
        self.assertEqual(
            set(item_schema["required"]),
            {
                "minute",
                "timestamp",
                "category",
                "severity",
                "observation",
                "why_it_matters",
                "better_play",
                "expected_outcome",
            },
        )
        self.assertFalse(item_schema["additionalProperties"])
        self.assertEqual(
            tuple(item_schema["properties"]["category"]["enum"]),
            MINUTE_NOTE_CATEGORIES,
        )
        self.assertEqual(
            tuple(item_schema["properties"]["severity"]["enum"]),
            MINUTE_NOTE_SEVERITIES,
        )

    def test_laning_review_requires_matchup_breakdown(self) -> None:
        schema = coach_card_synthesis_output_schema_v5()
        laning_schema = schema.json_schema["properties"]["laning_review"]
        self.assertEqual(laning_schema["type"], "object")
        self.assertFalse(laning_schema["additionalProperties"])
        self.assertEqual(
            set(laning_schema["required"]),
            {
                "matchup_dynamic",
                "early_game_plan",
                "how_you_played_it",
                "biggest_laning_fix",
            },
        )

    def test_game_deciding_moment_requires_full_breakdown(self) -> None:
        schema = coach_card_synthesis_output_schema_v5()
        moment_schema = schema.json_schema["properties"]["game_deciding_moment"]
        self.assertEqual(
            set(moment_schema["required"]),
            {"timestamp", "title", "what_happened", "why_it_mattered", "better_play"},
        )

    def test_top_priorities_require_actionable_fields(self) -> None:
        schema = coach_card_synthesis_output_schema_v5()
        item_schema = schema.json_schema["properties"]["top_priorities"]["items"]
        self.assertEqual(set(item_schema["required"]), {"title", "why", "how_to_practice"})

    def test_knowledge_sections_constant_matches_schema(self) -> None:
        schema = coach_card_synthesis_output_schema_v5()
        for section in KNOWLEDGE_BASED_OUTPUT_SECTIONS:
            self.assertIn(section, schema.json_schema["properties"])
        self.assertNotIn("minute_notes", KNOWLEDGE_BASED_OUTPUT_SECTIONS)

    def test_advice_sections_share_term_gate_exemption(self) -> None:
        schema = coach_card_synthesis_output_schema_v5()
        self.assertEqual(
            ADVICE_OUTPUT_SECTIONS,
            (
                "minute_notes",
                "top_priorities",
                "laning_review",
                "mid_late_review",
                "role_specific_review",
                "next_game_habit",
            ),
        )
        for section in ADVICE_OUTPUT_SECTIONS:
            self.assertIn(section, schema.json_schema["properties"])
            self.assertIn(section, TERM_GATE_EXEMPT_OUTPUT_SECTIONS)
        for section in KNOWLEDGE_BASED_OUTPUT_SECTIONS:
            self.assertIn(section, TERM_GATE_EXEMPT_OUTPUT_SECTIONS)
        # The match-fact spine must never be exempt from the term gate.
        for section in (
            "game_deciding_moment",
            "coach_verdict",
            "game_summary",
            "positive_notes",
            "primary_improvement",
        ):
            self.assertNotIn(section, TERM_GATE_EXEMPT_OUTPUT_SECTIONS)


class CoachCardSynthesisPromptTests(unittest.TestCase):
    def test_prompt_enforces_post_game_boundary(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7.lower()
        self.assertIn("post-game", lowered)
        self.assertIn("never produce live tactical calls", lowered)

    def test_prompt_requires_knowledge_labeling(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7.lower()
        self.assertIn("knowledge_based_notes", lowered)
        self.assertIn("never as an observed fact", lowered)

    def test_prompt_requires_rank_calibration(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7.lower()
        self.assertIn("coaching_depth", lowered)
        self.assertIn("rank band", lowered)

    def test_prompt_requires_full_minute_coverage_from_zero(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7.lower()
        self.assertIn("0:00", lowered)
        self.assertIn("every notebook minute", lowered)
        self.assertIn("first 10 minutes are never skipped", lowered)

    def test_prompt_requires_deep_explanations_not_one_liners(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7.lower()
        self.assertIn("write for the player", lowered)
        self.assertIn("depth is the product", lowered)
        self.assertIn("why it is wrong", lowered)
        self.assertIn("never a bare one-liner", lowered)

    def test_prompt_requires_exact_timestamps(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7.lower()
        self.assertIn("exact timestamp", lowered)
        self.assertIn("never a vague minute reference", lowered)

    def test_prompt_requires_matchup_and_wave_plan_laning_coaching(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7.lower()
        self.assertIn("lane matchup game plan", lowered)
        self.assertIn("who wins short trades", lowered)
        self.assertIn("crash, freeze, bounce", lowered)
        self.assertIn("matchup_dynamic", lowered)
        self.assertIn("early_game_plan", lowered)
        self.assertIn("biggest_laning_fix", lowered)
        self.assertIn(
            "laning coaching that only mentions level-up timers is not acceptable",
            lowered,
        )

    def test_prompt_requires_swap_test_champion_conditioning(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7.lower()
        self.assertIn("league is conditional", lowered)
        self.assertIn("swap test", lowered)
        self.assertIn("name the champions", lowered)

    def test_prompt_requires_matchup_conditioned_vision_coaching(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7.lower()
        self.assertIn("vision and map awareness rules", lowered)
        self.assertIn("ward events carry no coordinates", lowered)
        self.assertIn("bypass", lowered)
        self.assertIn("where the higher-value ward", lowered)
        self.assertIn("invade-coverage wards", lowered)

    def test_prompt_keeps_wave_reads_as_inference(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7.lower()
        self.assertIn("wave states are never directly recorded", lowered)
        self.assertIn("as an inference", lowered)

    def test_prompt_requires_role_depth_and_sampled_position_honesty(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7.lower()
        self.assertIn("roam and recall timing", lowered)
        self.assertIn("once-per-minute samples", lowered)

    def test_prompt_requires_general_role_habit(self) -> None:
        lowered = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7.lower()
        self.assertIn("one general, repeatable practice pattern", lowered)


class CoachCardSynthesisCassetteReplayTests(unittest.TestCase):
    def test_cassette_replay_round_trips_v5_envelope(self) -> None:
        envelope = build_coach_card_synthesis_envelope_v5(
            synthesis_input=_support_synthesis_input()
        )
        structured_output = _v5_structured_output()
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
            cost_metadata=OpenAICostMetadata(
                input_tokens=2400,
                output_tokens=980,
                total_tokens=3380,
                estimated_cost_usd="0.0210",
            ),
            latency_ms=1240,
            raw_attempt_artifact_ref="storage://model-attempts/redacted/coach-card-v5.json",
            quality_gate_result_ids=envelope.quality_gate_result_ids,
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
        notes = response.structured_output["minute_notes"]
        self.assertEqual(len(notes), 2)
        self.assertEqual(notes[0]["minute"], 0)
        self.assertEqual(notes[1]["severity"], "critical")
        self.assertIn("ward deadline", notes[1]["better_play"])
        self.assertEqual(
            response.structured_output["game_deciding_moment"]["title"],
            "First dragon into a dark river",
        )
        self.assertEqual(
            response.structured_output["laning_review"]["matchup_dynamic"].split(" ")[0],
            "Thresh",
        )
        self.assertEqual(
            response.attempt_artifact.output_schema_version,
            COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V5,
        )


if __name__ == "__main__":
    unittest.main()
