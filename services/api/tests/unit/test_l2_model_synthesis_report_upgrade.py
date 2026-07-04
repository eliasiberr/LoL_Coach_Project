"""Report-upgrade (v9/v10) API wiring: the four grounding blocks, the v6 input
builder, the tier→contract drift lock, and the general/deep runtime selection."""

from __future__ import annotations

import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest
from workers.coach_card_synthesis import (
    COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6,
    COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V9,
    COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V10,
    COACHING_DEPTH_TIER_CONTRACTS,
    REQUIRED_SYNTHESIS_INPUT_FIELDS_V6,
    build_coach_card_synthesis_envelope_v10,
    validate_coach_card_synthesis_input_v6,
)
from workers.openai_contract import (
    OpenAICassette,
    OpenAICostMetadata,
    cassette_path_for_envelope,
)

from app.model_synthesis import (
    GAME_STATS_VERSION,
    IMPACT_MOMENTS_SCORING_VERSION,
    RANK_BENCHMARKS_VERSION,
    build_impact_moments,
    build_rank_benchmark_comparison,
    build_subject_game_stats,
    build_timeline_synthesis_input_v5,
    build_timeline_synthesis_input_v6,
    generate_model_coach_card_payload,
    resolve_coaching_depth_tier,
)
from app.settings import ApiSettings

# Reuse the exact fixtures the sibling synthesis test uses so the two stay
# consistent (same candidate, claims, notebook, and cited payload shape).
from tests.unit.test_l2_model_synthesis import (
    _cited_model_payload,
    _context_notes,
    _minute_notebook,
    _validated_claims,
)
from tests.unit.test_l2_timeline_candidate_claims import derived_candidate

pytestmark = pytest.mark.layer_2


class CoachingDepthTierTests(unittest.TestCase):
    def test_each_rank_tier_maps_to_the_expected_contract(self) -> None:
        cases = {
            "iron": "foundational",
            "bronze": "foundational",
            "silver": "core",
            "gold": "core",
            "platinum": "advanced",
            "emerald": "advanced",
            "diamond": "expert",
            "master": "elite",
            "grandmaster": "elite",
            "challenger": "elite",
        }
        for rank_tier, expected_tier_id in cases.items():
            tier = resolve_coaching_depth_tier(rank_tier=rank_tier)
            self.assertEqual(tier["tier_id"], expected_tier_id, rank_tier)
            self.assertEqual(tier["rank_tier"], rank_tier)
            self.assertEqual(
                tier["language_contract"], COACHING_DEPTH_TIER_CONTRACTS[expected_tier_id]
            )
            self.assertTrue(cast(str, tier["label"]))

    def test_unknown_rank_falls_back_to_core(self) -> None:
        for rank_tier in (None, "", "   ", "unranked_mystery"):
            tier = resolve_coaching_depth_tier(rank_tier=rank_tier)
            self.assertEqual(tier["tier_id"], "core")
            self.assertEqual(
                tier["language_contract"], COACHING_DEPTH_TIER_CONTRACTS["core"]
            )
        self.assertEqual(
            resolve_coaching_depth_tier(rank_tier=None)["rank_tier"], "unknown"
        )

    def test_tier_normalizes_case_and_division_suffixes(self) -> None:
        for raw in ("GOLD", "Gold", "gold_iv", "gold i"):
            self.assertEqual(
                resolve_coaching_depth_tier(rank_tier=raw)["tier_id"], "core"
            )

    def test_every_produced_contract_is_verbatim_in_both_prompts(self) -> None:
        # API-side drift lock: whatever contract the input carries must already
        # be embedded in the prompt the model reads, for every tier.
        for rank_tier in ("bronze", "gold", "emerald", "diamond", "challenger"):
            contract = cast(
                str, resolve_coaching_depth_tier(rank_tier=rank_tier)["language_contract"]
            )
            self.assertIn(contract, COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V9)
            self.assertIn(contract, COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V10)


class GameStatsBlockTests(unittest.TestCase):
    def test_game_stats_carry_the_subject_scoreboard(self) -> None:
        candidate = derived_candidate()
        stats = build_subject_game_stats(candidate=candidate)
        self.assertEqual(stats["stats_version"], GAME_STATS_VERSION)
        for key in ("kills", "deaths", "assists", "champion", "win", "kda"):
            self.assertIn(key, stats)
        self.assertIsInstance(stats["kills"], int)
        self.assertIsInstance(stats["duration_seconds"], int)
        # kda = (kills + assists) / max(deaths, ...) — a real derived ratio.
        self.assertIsInstance(stats["kda"], float)

    def test_zero_deaths_do_not_divide_by_zero(self) -> None:
        candidate = derived_candidate()
        subject_id = candidate.user_match_subject.participant_id
        patched = [
            (
                participant.__class__(
                    **{**participant.as_dict(), "deaths": 0, "kills": 4, "assists": 2}
                )
                if participant.participant_id == subject_id
                else participant
            )
            for participant in candidate.participants
        ]
        candidate = candidate.__class__(
            match=candidate.match,
            participants=tuple(patched),
            user_match_subject=candidate.user_match_subject,
            derived_result=candidate.derived_result,
        )
        stats = build_subject_game_stats(candidate=candidate)
        self.assertEqual(stats["deaths"], 0)
        self.assertEqual(stats["kda"], 6.0)

    def test_game_stats_fail_soft_when_subject_absent(self) -> None:
        # If the subject participant cannot be located, the block still exists
        # (version + duration only) so the v6 input never fails validation and
        # a whole class of games does not silently fall back to deterministic.
        candidate = derived_candidate()
        candidate = replace(
            candidate,
            user_match_subject=replace(candidate.user_match_subject, participant_id=9999),
        )
        stats = build_subject_game_stats(candidate=candidate)
        self.assertEqual(set(stats), {"stats_version", "duration_seconds"})
        self.assertEqual(stats["stats_version"], GAME_STATS_VERSION)


class RankBenchmarkBlockTests(unittest.TestCase):
    def test_verified_rank_sets_tier_provenance_and_empty_entries(self) -> None:
        block = build_rank_benchmark_comparison(
            rank_tier="platinum",
            rank_context_source="verified_riot_ranked_tier",
            role="jungle",
        )
        self.assertEqual(block["benchmarks_version"], RANK_BENCHMARKS_VERSION)
        self.assertEqual(block["tier_used"], "platinum")
        self.assertEqual(block["tier_source"], "rank_tier")
        self.assertEqual(block["role_used"], "jungle")
        # No verified population dataset yet: the prompt makes no comparison.
        self.assertEqual(block["entries"], [])

    def test_self_declared_rank_is_not_stamped_as_verified(self) -> None:
        # A user-typed rank must not claim verified-Riot provenance, so a future
        # dataset never cites it as a 'typical for tier' population fact.
        block = build_rank_benchmark_comparison(
            rank_tier="challenger",
            rank_context_source="user_declared_unverified",
            role="mid",
        )
        self.assertEqual(block["tier_used"], "challenger")
        self.assertEqual(block["tier_source"], "user_declared_unverified")

    def test_unknown_rank_marks_tier_source_unknown(self) -> None:
        block = build_rank_benchmark_comparison(
            rank_tier=None, rank_context_source="unknown", role="support"
        )
        self.assertEqual(block["tier_used"], "unknown")
        self.assertEqual(block["tier_source"], "unknown")
        self.assertEqual(block["role_used"], "support")


class ImpactMomentsBlockTests(unittest.TestCase):
    def test_positives_and_negatives_split_by_claim_role(self) -> None:
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        block = build_impact_moments(candidate=candidate, claims=claims)
        self.assertEqual(block["scoring_version"], IMPACT_MOMENTS_SCORING_VERSION)
        positives = cast(list[dict[str, object]], block["positives"])
        negatives = cast(list[dict[str, object]], block["negatives"])
        # Every claim lands in exactly one bucket.
        self.assertEqual(len(positives) + len(negatives), len(claims))
        self.assertTrue(negatives, "the reviewed game has at least one improvement")
        for bucket in (positives, negatives):
            for entry in bucket:
                self.assertTrue(cast(str, entry["summary"]))
                self.assertIsInstance(entry["confidence"], float)

    def test_positive_moments_are_unanchored_negatives_keep_real_clock(self) -> None:
        # Regression lock for the honesty fix: positive_behavior claims reuse the
        # primary mistake window as a placeholder id, so anchoring them would
        # stamp a strength with the mistake's clock (a fabricated time). Positives
        # must be unanchored; negatives (real mistake windows) keep their clock.
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        block = build_impact_moments(candidate=candidate, claims=claims)
        positives = cast(list[dict[str, object]], block["positives"])
        negatives = cast(list[dict[str, object]], block["negatives"])
        self.assertTrue(positives, "the fixture surfaces at least one strength")
        for entry in positives:
            self.assertEqual(entry["timestamp"], "")
        for entry in negatives:
            self.assertRegex(cast(str, entry["timestamp"]), r"^\d{1,2}:\d{2}-\d{1,2}:\d{2}$")

    def test_entries_sort_by_confidence_descending(self) -> None:
        # The single-claim fixture cannot exercise the sort, so synthesize three
        # same-role claims with out-of-order confidences and lock the ordering.
        candidate = derived_candidate()
        base = next(
            claim
            for claim in _validated_claims(candidate)
            if claim.claim_role != "positive_behavior"
        )
        claims = [
            replace(base, id=f"claim-{index}", claim_text=f"mistake {index}", confidence=conf)
            for index, conf in enumerate((0.41, 0.92, 0.63))
        ]
        block = build_impact_moments(candidate=candidate, claims=claims)
        negatives = cast(list[dict[str, object]], block["negatives"])
        self.assertEqual(
            [cast(float, entry["confidence"]) for entry in negatives], [0.92, 0.63, 0.41]
        )

    def test_positive_entries_come_only_from_positive_behavior_claims(self) -> None:
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        positive_texts = {
            claim.claim_text
            for claim in claims
            if claim.claim_role == "positive_behavior"
        }
        block = build_impact_moments(candidate=candidate, claims=claims)
        for entry in cast(list[dict[str, object]], block["positives"]):
            self.assertIn(entry["summary"], positive_texts)


class BuildTimelineSynthesisInputV6Tests(unittest.TestCase):
    def test_v6_input_extends_v5_with_exactly_the_four_blocks(self) -> None:
        candidate = derived_candidate(
            rank_tier="diamond", rank_context_source="verified_riot_ranked_tier"
        )
        claims = _validated_claims(candidate)
        notebook = _minute_notebook()
        notes = _context_notes(candidate)
        v5_input = build_timeline_synthesis_input_v5(
            candidate=candidate, claims=claims, minute_notebook=notebook, context_notes=notes
        )
        v6_input = build_timeline_synthesis_input_v6(
            candidate=candidate, claims=claims, minute_notebook=notebook, context_notes=notes
        )
        # Presence-valid against the worker contract, and a strict superset of v5
        # adding exactly the four grounding blocks.
        validate_coach_card_synthesis_input_v6(v6_input)
        self.assertEqual(
            set(v6_input) - set(v5_input),
            {
                "coaching_depth_tier",
                "game_stats",
                "rank_benchmark_comparison",
                "impact_moments",
            },
        )
        self.assertTrue(set(REQUIRED_SYNTHESIS_INPUT_FIELDS_V6).issubset(v6_input))
        # The v5 spine fields are carried through untouched.
        for key, value in v5_input.items():
            self.assertEqual(v6_input[key], value)
        tier = cast(dict[str, object], v6_input["coaching_depth_tier"])
        self.assertEqual(tier["tier_id"], "expert")


class DeepRuntimeSelectionTests(unittest.TestCase):
    def test_deep_analysis_depth_stamps_v10_and_v6_schema(self) -> None:
        candidate = derived_candidate(
            rank_tier="platinum", rank_context_source="verified_riot_ranked_tier"
        )
        claims = _validated_claims(candidate)
        notes = _context_notes(candidate)
        synthesis_input = build_timeline_synthesis_input_v6(
            candidate=candidate,
            claims=claims,
            minute_notebook=_minute_notebook(),
            context_notes=notes,
        )
        envelope = build_coach_card_synthesis_envelope_v10(synthesis_input=synthesis_input)
        structured_output = dict(_cited_model_payload(claims))
        structured_output["replay_review"] = [
            {
                "timestamp": "16:59",
                "title": "Isolated push",
                "what_the_replay_shows": "Past the wave with allies absent.",
                "why_it_matters": "No cover for the fight that followed.",
                "better_play": "Reset the wave and group before contesting.",
                "expected_outcome": "The pick that flipped the game never happens.",
            }
        ]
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
                input_tokens=1200,
                output_tokens=500,
                total_tokens=1700,
                estimated_cost_usd="0.0140",
            ),
            latency_ms=900,
            raw_attempt_artifact_ref="storage://model-attempts/redacted/test-v10.json",
            quality_gate_result_ids=envelope.quality_gate_result_ids,
        )
        with tempfile.TemporaryDirectory() as cassette_dir:
            cassette_path = cassette_path_for_envelope(Path(cassette_dir), envelope)
            cassette_path.write_text(
                json.dumps(cassette.model_dump(by_alias=True), indent=1, sort_keys=True)
            )
            outcome = generate_model_coach_card_payload(
                candidate=candidate,
                claims=claims,
                minute_notebook=_minute_notebook(),
                context_notes=notes,
                analysis_depth="deep",
                settings=ApiSettings(
                    openai_cassette_dir=cassette_dir,
                    openai_api_key=None,
                ),
            )
        self.assertEqual(outcome.status, "model_synthesized")
        self.assertEqual(outcome.prompt_version, "coach-card-synthesis-prompt-v10")
        self.assertEqual(
            outcome.synthesis_schema_version, COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6
        )
        assert outcome.model_report_payload is not None
        self.assertIn("replay_review", outcome.model_report_payload)
        assert outcome.attempt is not None
        self.assertEqual(
            outcome.attempt["prompt_version"], "coach-card-synthesis-prompt-v10"
        )


if __name__ == "__main__":
    unittest.main()
