"""Report-upgrade (v9/v10 prompts / v6 input schema) synthesis contract tests."""

from __future__ import annotations

import re
import unittest
from typing import Any, Final

import pytest

from workers.coach_card_synthesis import (
    ADVICE_OUTPUT_SECTIONS,
    ADVICE_OUTPUT_SECTIONS_V8,
    COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V5,
    COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6,
    COACH_CARD_SYNTHESIS_PROMPT_VERSION_V7,
    COACH_CARD_SYNTHESIS_PROMPT_VERSION_V8,
    COACH_CARD_SYNTHESIS_PROMPT_VERSION_V9,
    COACH_CARD_SYNTHESIS_PROMPT_VERSION_V10,
    COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7,
    COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V8,
    COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V9,
    COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V10,
    COACHING_DEPTH_TIER_CONTRACTS,
    KNOWLEDGE_BASED_OUTPUT_SECTIONS,
    REQUIRED_SYNTHESIS_INPUT_FIELDS_V5,
    REQUIRED_SYNTHESIS_INPUT_FIELDS_V6,
    TERM_GATE_EXEMPT_OUTPUT_SECTIONS,
    TERM_GATE_EXEMPT_OUTPUT_SECTIONS_V8,
    TIMELINE_COACH_CARD_GENERATOR_VERSION_V5,
    TIMELINE_COACH_CARD_GENERATOR_VERSION_V6,
    TIMELINE_COACH_CARD_GENERATOR_VERSION_V7,
    TIMELINE_COACH_CARD_GENERATOR_VERSION_V8,
    TIMELINE_COACH_CARD_INPUT_SCHEMA_V5,
    TIMELINE_COACH_CARD_INPUT_SCHEMA_V6,
    CoachCardSynthesisInputError,
    build_coach_card_synthesis_envelope_v9,
    build_coach_card_synthesis_envelope_v10,
    coach_card_synthesis_output_schema_v5,
    coach_card_synthesis_output_schema_v6,
    validate_coach_card_synthesis_input_v5,
    validate_coach_card_synthesis_input_v6,
)

pytestmark = pytest.mark.openai_contract

NEW_REPORT_CONTEXT_FIELDS: Final[tuple[str, ...]] = (
    "coaching_depth_tier",
    "game_stats",
    "rank_benchmark_comparison",
    "impact_moments",
)

# The five coaching-depth-tier language contracts, verbatim as the API sends
# them in coaching_depth_tier.language_contract. Both new prompts must embed
# every one of them.
LANGUAGE_CONTRACTS: Final[dict[str, str]] = {
    "foundational": (
        "Coach a brand-new ranked player. Shortest sentences. One idea at a "
        "time. No jargon without a 3-6 word plain-language gloss. Focus on "
        "dying less, taking safe CS, and looking at the map before fights. "
        "Round numbers ('about 1,000 gold')."
    ),
    "core": (
        "Coach a developing player in plain language. Basic terms (freeze, "
        "tempo, prio) are allowed with a short gloss on first use. Link at "
        "most two ideas per note. Introduce simple if-then conditionals."
    ),
    "advanced": (
        "Coach a competent club player. Standard LoL vocabulary unglossed. "
        "Multi-step reasoning, wave states, recall and tempo math, "
        "matchup-conditioned advice."
    ),
    "expert": (
        "Coach a Diamond player. Dense, fluent coaching. Win-condition "
        "framing, timer arithmetic, lane-assignment logic, jungle-pathing "
        "inference. No hand-holding."
    ),
    "elite": (
        "Coach a Master+ player preparing to compete at the highest level. "
        "Maximum depth: spacing and micro detail, camera and APM habits, "
        "draft-context references, high-elo pattern comparisons. Flag even "
        "marginal optimizations worth single-digit gold or seconds. Never "
        "simplify."
    ),
}

V5_OUTPUT_PROPERTIES: Final[frozenset[str]] = frozenset(
    {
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
)


def _synthesis_input_v6() -> dict[str, Any]:
    """20-field synthesis input: the 16 v5 fields plus the 4 v6 report blocks."""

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
        "coaching_depth_tier": {
            "tier_id": "core",
            "rank_tier": "gold",
            "label": "Core (Silver–Gold)",
            "language_contract": LANGUAGE_CONTRACTS["core"],
        },
        "game_stats": {
            "stats_version": "game-stats-v1",
            "kills": 9,
            "deaths": 2,
            "assists": 11,
        },
        "rank_benchmark_comparison": {
            "benchmarks_version": "rank-benchmarks-2026-07-est1",
            "tier_used": "gold",
            "tier_source": "rank_tier",
            "role_used": "jungle",
            "entries": [],
        },
        "impact_moments": {
            "scoring_version": "impact-moments-v1",
            "positives": [],
            "negatives": [],
        },
    }


def _synthesis_input_v5_only() -> dict[str, Any]:
    payload = _synthesis_input_v6()
    for field in NEW_REPORT_CONTEXT_FIELDS:
        del payload[field]
    return payload


def _rule_numbers(prompt: str) -> list[int]:
    return [int(match.group(1)) for match in re.finditer(r"(?m)^(\d+)\. ", prompt)]


class VersionConstantTests(unittest.TestCase):
    def test_new_constants_pin_exact_strings(self) -> None:
        self.assertEqual(COACH_CARD_SYNTHESIS_PROMPT_VERSION_V9, "coach-card-synthesis-prompt-v9")
        self.assertEqual(
            COACH_CARD_SYNTHESIS_PROMPT_VERSION_V10, "coach-card-synthesis-prompt-v10"
        )
        self.assertEqual(TIMELINE_COACH_CARD_INPUT_SCHEMA_V6, "timeline-coach-card-input-v6")
        self.assertEqual(
            TIMELINE_COACH_CARD_GENERATOR_VERSION_V7, "timeline-coach-card-generator-v7"
        )
        self.assertEqual(
            TIMELINE_COACH_CARD_GENERATOR_VERSION_V8, "timeline-coach-card-generator-v8"
        )

    def test_old_constants_stay_pinned(self) -> None:
        self.assertEqual(COACH_CARD_SYNTHESIS_PROMPT_VERSION_V7, "coach-card-synthesis-prompt-v7")
        self.assertEqual(COACH_CARD_SYNTHESIS_PROMPT_VERSION_V8, "coach-card-synthesis-prompt-v8")
        self.assertEqual(TIMELINE_COACH_CARD_INPUT_SCHEMA_V5, "timeline-coach-card-input-v5")
        self.assertEqual(
            TIMELINE_COACH_CARD_GENERATOR_VERSION_V5, "timeline-coach-card-generator-v5"
        )
        self.assertEqual(
            TIMELINE_COACH_CARD_GENERATOR_VERSION_V6, "timeline-coach-card-generator-v6"
        )
        self.assertEqual(COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V5, "coach-card-synthesis-v5")
        self.assertEqual(COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6, "coach-card-synthesis-v6")


class EnvelopeV9Tests(unittest.TestCase):
    def test_envelope_pairs_v9_prompt_v7_generator_v6_input_v5_output(self) -> None:
        envelope = build_coach_card_synthesis_envelope_v9(
            synthesis_input=_synthesis_input_v6()
        )
        self.assertEqual(envelope.prompt_version, COACH_CARD_SYNTHESIS_PROMPT_VERSION_V9)
        self.assertEqual(
            envelope.generator_version, TIMELINE_COACH_CARD_GENERATOR_VERSION_V7
        )
        self.assertEqual(envelope.input_schema_version, TIMELINE_COACH_CARD_INPUT_SCHEMA_V6)
        self.assertEqual(
            envelope.structured_output_schema.schema_version,
            COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V5,
        )
        system_message = envelope.responses_input[0]
        self.assertEqual(system_message["role"], "system")
        self.assertEqual(system_message["content"], COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V9)

    def test_envelope_rejects_v5_only_input(self) -> None:
        with self.assertRaises(CoachCardSynthesisInputError):
            build_coach_card_synthesis_envelope_v9(
                synthesis_input=_synthesis_input_v5_only()
            )


class EnvelopeV10Tests(unittest.TestCase):
    def test_envelope_pairs_v10_prompt_v8_generator_v6_input_v6_output(self) -> None:
        envelope = build_coach_card_synthesis_envelope_v10(
            synthesis_input=_synthesis_input_v6()
        )
        self.assertEqual(envelope.prompt_version, COACH_CARD_SYNTHESIS_PROMPT_VERSION_V10)
        self.assertEqual(
            envelope.generator_version, TIMELINE_COACH_CARD_GENERATOR_VERSION_V8
        )
        self.assertEqual(envelope.input_schema_version, TIMELINE_COACH_CARD_INPUT_SCHEMA_V6)
        self.assertEqual(
            envelope.structured_output_schema.schema_version,
            COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6,
        )
        system_message = envelope.responses_input[0]
        self.assertEqual(system_message["role"], "system")
        self.assertEqual(system_message["content"], COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V10)

    def test_envelope_rejects_v5_only_input(self) -> None:
        with self.assertRaises(CoachCardSynthesisInputError):
            build_coach_card_synthesis_envelope_v10(
                synthesis_input=_synthesis_input_v5_only()
            )


class InputSchemaV6Tests(unittest.TestCase):
    def test_required_fields_v6_extend_v5_with_the_four_report_blocks(self) -> None:
        v5_length = len(REQUIRED_SYNTHESIS_INPUT_FIELDS_V5)
        self.assertEqual(
            REQUIRED_SYNTHESIS_INPUT_FIELDS_V6[:v5_length], REQUIRED_SYNTHESIS_INPUT_FIELDS_V5
        )
        self.assertEqual(
            REQUIRED_SYNTHESIS_INPUT_FIELDS_V6[v5_length:], NEW_REPORT_CONTEXT_FIELDS
        )

    def test_v5_required_fields_stay_pinned(self) -> None:
        self.assertEqual(
            REQUIRED_SYNTHESIS_INPUT_FIELDS_V5,
            (
                "match_id",
                "review_window",
                "role",
                "rank_band",
                "rank_context_source",
                "coaching_depth",
                "coaching_depth_profile",
                "role_taxonomy_key",
                "habit_pattern_key",
                "match_context",
                "minute_notebook",
                "timeline_windows",
                "candidate_claims",
                "evidence_items",
                "context_notes",
                "visible_limits",
            ),
        )

    def test_fixture_carries_exactly_the_twenty_v6_fields(self) -> None:
        payload = _synthesis_input_v6()
        self.assertEqual(len(payload), 20)
        self.assertEqual(set(payload), set(REQUIRED_SYNTHESIS_INPUT_FIELDS_V6))

    def test_empty_dict_values_pass(self) -> None:
        payload = _synthesis_input_v6()
        for field in NEW_REPORT_CONTEXT_FIELDS:
            payload[field] = {}
        validate_coach_card_synthesis_input_v6(payload)

    def test_each_missing_report_block_raises(self) -> None:
        for field in NEW_REPORT_CONTEXT_FIELDS:
            payload = _synthesis_input_v6()
            del payload[field]
            with self.assertRaises(CoachCardSynthesisInputError) as caught:
                validate_coach_card_synthesis_input_v6(payload)
            self.assertIn(field, str(caught.exception))

    def test_v6_keeps_v5_structural_checks(self) -> None:
        payload = _synthesis_input_v6()
        payload["candidate_claims"] = []
        with self.assertRaises(CoachCardSynthesisInputError):
            validate_coach_card_synthesis_input_v6(payload)

    def test_v5_validator_still_accepts_v5_only_input(self) -> None:
        validate_coach_card_synthesis_input_v5(_synthesis_input_v5_only())


class PromptReportUpgradeContentTests(unittest.TestCase):
    def test_all_five_language_contracts_present_in_both_prompts(self) -> None:
        for prompt in (
            COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V9,
            COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V10,
        ):
            for tier_id, contract in LANGUAGE_CONTRACTS.items():
                self.assertIn(f"{tier_id}: {contract}", prompt)

    def test_shared_contract_constant_matches_the_source_of_truth(self) -> None:
        # COACHING_DEPTH_TIER_CONTRACTS is what the API sends in the synthesis
        # input; LANGUAGE_CONTRACTS is asserted verbatim-in-prompt above, so
        # this equality transitively locks the module constant to both prompts.
        self.assertEqual(COACHING_DEPTH_TIER_CONTRACTS, LANGUAGE_CONTRACTS)

    def test_depth_tier_rule_present_in_both_prompts(self) -> None:
        for prompt in (
            COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V9,
            COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V10,
        ):
            self.assertIn("COACHING DEPTH TIER", prompt)
            self.assertIn(
                "The input field coaching_depth_tier tells you exactly who you are coaching.",
                prompt,
            )
            self.assertIn("Obey its language_contract in every section.", prompt)
            self.assertIn(
                "The coaching_depth_profile field still governs which patterns to "
                "prioritize; the tier contract governs how you write.",
                prompt,
            )

    def test_benchmark_rule_present_in_both_prompts(self) -> None:
        for prompt in (
            COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V9,
            COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V10,
        ):
            self.assertIn("RANK BENCHMARKS", prompt)
            self.assertIn(
                "rank_benchmark_comparison (when non-empty) is the ONLY authorized "
                "source of 'average player' numbers.",
                prompt,
            )
            self.assertIn("'typical for {tier_used} {role_used}'", prompt)
            self.assertIn(
                "Never invent any other average, percentile, or population claim.", prompt
            )
            self.assertIn("When it is empty, make no comparisons.", prompt)

    def test_game_stats_and_impact_rule_present_in_both_prompts(self) -> None:
        for prompt in (
            COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V9,
            COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V10,
        ):
            self.assertIn("GAME STATS AND IMPACT", prompt)
            self.assertIn(
                "game_stats carries the subject's final scoreboard; you may cite "
                "its numbers exactly.",
                prompt,
            )
            self.assertIn(
                "impact_moments lists the deterministically scored biggest swings", prompt
            )
            self.assertIn("never contradict a listed swing", prompt)

    def test_overview_duty_present_in_both_prompts(self) -> None:
        for prompt in (
            COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V9,
            COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V10,
        ):
            self.assertIn("OVERVIEW DUTY", prompt)
            self.assertIn(
                "game_summary is the report's overview paragraph: 3-5 sentences.", prompt
            )
            self.assertIn(
                "Open with the single most impactful thing the player did well; then "
                "the single most costly pattern; close with what to focus on next game.",
                prompt,
            )
            self.assertIn("Written at the coaching_depth_tier contract level.", prompt)
            self.assertIn(
                "Reference at most two exact numbers from game_stats or "
                "rank_benchmark_comparison.",
                prompt,
            )


class PromptIntegrityTests(unittest.TestCase):
    def test_rule_numbering_stays_continuous(self) -> None:
        self.assertEqual(
            _rule_numbers(COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V9), list(range(1, 31))
        )
        self.assertEqual(
            _rule_numbers(COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V10), list(range(1, 33))
        )

    def test_v9_keeps_v7_substance_and_renumbers_the_tail(self) -> None:
        prompt = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V9
        self.assertIn("swap test", prompt)
        self.assertIn("Riven beats Nasus", prompt)
        self.assertIn("WHERE the ward went", prompt)
        self.assertIn("absence of an observation is never evidence of absence", prompt)
        self.assertIn("POST-GAME BOUNDARY\n29. This is a post-game review.", prompt)
        self.assertIn("OUTPUT RULES\n30. Fill every schema field.", prompt)
        self.assertNotIn("replay_review", prompt)

    def test_v10_keeps_subject_focus_rule_one_and_replay_rules(self) -> None:
        prompt = COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V10
        self.assertIn(
            "SUBJECT FOCUS\n1. Every sentence you write exists to improve the subject.",
            prompt,
        )
        self.assertIn("replay_review is the in-depth tier's signature section", prompt)
        self.assertIn("never invent a watched moment", prompt)
        self.assertIn("empty replay_review array", prompt)
        self.assertIn("POST-GAME BOUNDARY\n31. This is a post-game review.", prompt)
        self.assertIn("OUTPUT RULES\n32. Fill every schema field.", prompt)

    def test_old_prompts_do_not_gain_report_upgrade_sections(self) -> None:
        for prompt in (
            COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V7,
            COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V8,
        ):
            self.assertNotIn("coaching_depth_tier", prompt)
            self.assertNotIn("rank_benchmark_comparison", prompt)
            self.assertNotIn("impact_moments", prompt)
            self.assertNotIn("OVERVIEW DUTY", prompt)


class OutputContractNonMutationTests(unittest.TestCase):
    def test_new_envelopes_leave_v5_and_v6_output_schemas_untouched(self) -> None:
        build_coach_card_synthesis_envelope_v9(synthesis_input=_synthesis_input_v6())
        build_coach_card_synthesis_envelope_v10(synthesis_input=_synthesis_input_v6())
        v5 = coach_card_synthesis_output_schema_v5()
        v6 = coach_card_synthesis_output_schema_v6()
        self.assertEqual(set(v5.json_schema["properties"]), set(V5_OUTPUT_PROPERTIES))
        self.assertNotIn("replay_review", v5.json_schema["properties"])
        self.assertNotIn("replay_review", v5.json_schema["required"])
        self.assertEqual(
            set(v6.json_schema["properties"]) - set(v5.json_schema["properties"]),
            {"replay_review"},
        )
        self.assertEqual(v5.schema_version, COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V5)
        self.assertEqual(v6.schema_version, COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6)

    def test_output_section_tuples_stay_pinned(self) -> None:
        self.assertEqual(
            KNOWLEDGE_BASED_OUTPUT_SECTIONS,
            ("matchup_guidance", "build_guidance", "knowledge_based_notes"),
        )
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
        self.assertEqual(ADVICE_OUTPUT_SECTIONS_V8, ADVICE_OUTPUT_SECTIONS + ("replay_review",))
        self.assertEqual(
            TERM_GATE_EXEMPT_OUTPUT_SECTIONS,
            KNOWLEDGE_BASED_OUTPUT_SECTIONS + ADVICE_OUTPUT_SECTIONS,
        )
        self.assertEqual(
            TERM_GATE_EXEMPT_OUTPUT_SECTIONS_V8,
            KNOWLEDGE_BASED_OUTPUT_SECTIONS + ADVICE_OUTPUT_SECTIONS_V8,
        )


if __name__ == "__main__":
    unittest.main()
