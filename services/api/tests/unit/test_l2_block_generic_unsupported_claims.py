import unittest
from dataclasses import replace
from typing import cast

import pytest

from app.riot import (
    TimelineCandidateClaim,
    generate_timeline_candidate_claims,
    synthesize_timeline_coach_card_report,
    validate_timeline_candidate_claims,
    validate_timeline_report_schema,
)
from tests.unit.test_l2_timeline_candidate_claims import derived_candidate
from tests.unit.test_l2_timeline_coach_card_synthesis import published_result

pytestmark = pytest.mark.layer_2


class TestL2BlockGenericUnsupportedClaims(unittest.TestCase):
    def test_structured_role_rank_fit_allows_matching_all_role_metadata__T_L2_CC_021(
        self,
    ) -> None:
        valid_claim = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        ).candidate_claims[0]
        role_contexts = {
            "top": (
                "top_side_lane_pressure_objective_timing",
                "top_reset_or_hover_before_objective",
            ),
            "jungle": (
                "jungle_objective_crossmap_farm_tradeoff",
                "jungle_reset_before_spawn_timer",
            ),
            "mid": (
                "mid_river_objective_jungle_entrance_skirmish",
                "mid_reset_before_objective_timer",
            ),
            "adc": (
                "adc_farm_retention_cs_reset_item_spike",
                "adc_reset_before_objective",
            ),
            "support": (
                "support_vision_denial_objective_ward_timing",
                "support_setup_vision_before_objective",
            ),
        }
        claims: list[TimelineCandidateClaim] = []
        for role, (taxonomy_key, habit_key) in role_contexts.items():
            evidence_refs = tuple(
                replace(
                    evidence_ref,
                    compatibility={
                        **evidence_ref.compatibility,
                        "role": role,
                        "rank_band": valid_claim.rank_band,
                        "coaching_depth": valid_claim.coaching_depth,
                    },
                )
                for evidence_ref in valid_claim.evidence_refs
            )
            claims.append(
                replace(
                    valid_claim,
                    id=f"{valid_claim.id}-{role}",
                    role=role,
                    role_taxonomy_key=taxonomy_key,
                    habit_pattern_key=habit_key,
                    evidence_refs=evidence_refs,
                )
            )

        validation = validate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            claims=tuple(claims),
        )

        self.assertTrue(validation.ok, validation.quality_checks)

    def test_structured_role_rank_fit_allows_supported_rank_depth_states__T_L2_CC_021(
        self,
    ) -> None:
        valid_claim = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        ).candidate_claims[0]
        rank_contexts = (
            (
                "iron",
                "iron_bronze_silver",
                "single_fundamental_plain_language",
                "verified_riot_ranked_tier",
                (),
            ),
            (
                "gold",
                "gold_platinum_emerald",
                "moderate_role_pattern_specificity",
                "verified_riot_ranked_tier",
                (),
            ),
            (
                "diamond",
                "diamond_master",
                "high_precision_tempo_information_execution",
                "verified_riot_ranked_tier",
                (),
            ),
            (
                "challenger",
                "grandmaster_challenger",
                "intricate_evidence_backed_decision_tree",
                "user_declared_unverified",
                ("Rank tier was user-declared and unverified.",),
            ),
            (
                None,
                "gold_platinum_emerald",
                "moderate_role_pattern_specificity",
                "unknown",
                ("Rank context is unknown.",),
            ),
        )
        claims: list[TimelineCandidateClaim] = []
        for rank_tier, rank_band, coaching_depth, rank_context_source, limits in rank_contexts:
            evidence_refs = tuple(
                replace(
                    evidence_ref,
                    compatibility={
                        **evidence_ref.compatibility,
                        "role": valid_claim.role,
                        "rank_band": rank_band,
                        "coaching_depth": coaching_depth,
                    },
                )
                for evidence_ref in valid_claim.evidence_refs
            )
            claims.append(
                replace(
                    valid_claim,
                    id=f"{valid_claim.id}-{rank_context_source}-{rank_band}",
                    rank_tier=rank_tier,
                    rank_band=rank_band,
                    rank_context_source=rank_context_source,
                    coaching_depth=coaching_depth,
                    coaching_depth_profile={
                        **valid_claim.coaching_depth_profile,
                        "rank_band": rank_band,
                        "profile_key": coaching_depth,
                    },
                    visible_limits=limits,
                    evidence_refs=evidence_refs,
                )
            )

        validation = validate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            claims=tuple(claims),
        )

        self.assertTrue(validation.ok, validation.quality_checks)

    def test_blocks_generic_visual_hidden_live_and_role_mismatch_claims__T_L2_CC_021(
        self,
    ) -> None:
        valid_claim = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        ).candidate_claims[0]
        invalid_claims: tuple[TimelineCandidateClaim, ...] = (
            replace(valid_claim, claim_text="Improve your positioning and play better."),
            replace(
                valid_claim,
                claim_text="As the top laner in this Bronze player review, you should split.",
            ),
            replace(valid_claim, requires_vod=True),
            replace(valid_claim, hidden_information_risk=True),
            replace(valid_claim, claim_text="Go dragon now."),
        )

        validation = validate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            claims=invalid_claims,
        )
        error_codes = {check.error_code for check in validation.quality_checks}

        self.assertFalse(validation.ok)
        self.assertIn("candidate_claim_generic_prose", error_codes)
        self.assertIn("candidate_claim_role_rank_mismatch", error_codes)
        self.assertIn("timeline_candidate_requires_vod", error_codes)
        self.assertIn("timeline_candidate_hidden_information_risk", error_codes)
        self.assertIn("candidate_claim_live_advice_language", error_codes)
        for check in validation.quality_checks:
            self.assertTrue(check.blocking)
            self.assertFalse(check.downstream_publication_allowed)
            self.assertFalse(check.downstream_memory_allowed)
            self.assertFalse(check.downstream_chat_allowed)

    def test_structured_role_rank_fit_blocks_metadata_mismatches__T_L2_CC_021(
        self,
    ) -> None:
        valid_claim = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(rank_tier="gold"),
        ).candidate_claims[0]
        invalid_claims: tuple[TimelineCandidateClaim, ...] = (
            replace(valid_claim, role="top"),
            replace(valid_claim, rank_band="grandmaster_challenger"),
            replace(valid_claim, coaching_depth="intricate_evidence_backed_decision_tree"),
            replace(valid_claim, role_taxonomy_key="jungle_objective_crossmap_farm_tradeoff"),
            replace(valid_claim, habit_pattern_key="support_setup_vision_before_objective"),
        )

        validation = validate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            claims=invalid_claims,
        )
        role_rank_checks = [
            check
            for check in validation.quality_checks
            if check.error_code == "candidate_claim_role_rank_mismatch"
        ]

        self.assertFalse(validation.ok)
        self.assertGreaterEqual(len(role_rank_checks), len(invalid_claims))
        self.assertTrue(
            any("structured role" in check.reason.lower() for check in role_rank_checks)
        )
        self.assertTrue(any("rank-band" in check.reason.lower() for check in role_rank_checks))
        self.assertTrue(any("coaching depth" in check.reason.lower() for check in role_rank_checks))
        self.assertTrue(any("role taxonomy" in check.reason.lower() for check in role_rank_checks))
        self.assertTrue(any("habit pattern" in check.reason.lower() for check in role_rank_checks))

    def test_blocks_timeline_only_visual_pov_and_hidden_information_text(
        self,
    ) -> None:
        valid_claim = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        ).candidate_claims[0]
        invalid_claims: tuple[TimelineCandidateClaim, ...] = (
            replace(valid_claim, claim_text="Your wave state and spacing were bad here."),
            replace(valid_claim, claim_text="You missed this because of camera awareness."),
            replace(valid_claim, claim_text="The enemy jungler pathing was hidden from you."),
        )

        validation = validate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            claims=invalid_claims,
        )
        error_codes = {check.error_code for check in validation.quality_checks}

        self.assertFalse(validation.ok)
        self.assertIn("timeline_claim_requires_visual_evidence", error_codes)
        self.assertIn("timeline_claim_requires_player_pov", error_codes)
        self.assertIn("timeline_claim_hidden_information_text", error_codes)
        for check in validation.quality_checks:
            self.assertTrue(check.blocking)
            self.assertFalse(check.downstream_publication_allowed)
            self.assertFalse(check.downstream_memory_allowed)
            self.assertFalse(check.downstream_chat_allowed)

    def test_blocks_missing_positive_behavior_and_next_game_habit__T_L2_CC_021(
        self,
    ) -> None:
        candidate = derived_candidate()
        generated = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
        )
        primary_claim = next(
            claim
            for claim in generated.candidate_claims
            if claim.claim_role == "primary_improvement"
        )
        positive_claim = next(
            claim for claim in generated.candidate_claims if claim.claim_role == "positive_behavior"
        )
        limited_positive = replace(positive_claim, support_label="limited_data")

        limited_result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=(primary_claim, limited_positive),
        )

        self.assertEqual("coach_card_blocked", limited_result.status)
        self.assertFalse(limited_result.coach_card_published)
        self.assertIsNone(limited_result.player_match_report)
        self.assertTrue(
            any(
                check.error_code == "positive_behavior_limited_data"
                for check in limited_result.quality_checks
            )
        )

        published_report = published_result().player_match_report
        if published_report is None:
            raise AssertionError("published Coach Card synthesis must include a report row")
        coach_card = published_report.report_payload["coach_card"]
        if not isinstance(coach_card, dict):
            raise AssertionError("Coach Card payload must be an object")
        coach_card = cast(dict[str, object], coach_card)
        missing_habit_card = dict(coach_card)
        missing_habit_card.pop("primary_next_game_habit")
        missing_habit_report = replace(
            published_report,
            report_payload={
                **published_report.report_payload,
                "coach_card": missing_habit_card,
            },
        )

        validation = validate_timeline_report_schema(missing_habit_report)

        self.assertFalse(validation.ok)
        self.assertIn("missing_primary_next_game_habit", validation.errors)
