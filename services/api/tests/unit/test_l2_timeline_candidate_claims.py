import unittest
from collections.abc import Mapping
from dataclasses import replace
from typing import cast

import pytest

from app.riot import (
    DerivedMatchCandidate,
    RiotPlatformRoute,
    TimelineCandidateClaim,
    derive_l1_metrics_and_review_windows,
    generate_timeline_candidate_claims,
    l2_timeline_source_claim_compatibility_matrix,
    normalize_match_detail_subject_rows,
    select_candidate_review_windows,
    synthesize_timeline_coach_card_report,
    validate_timeline_candidate_claims,
    validate_timeline_report_schema,
)

pytestmark = pytest.mark.layer_2


def match_detail_payload() -> dict[str, object]:
    return {
        "metadata": {"matchId": "NA1_1"},
        "info": {
            "queueId": 420,
            "gameCreation": 1_766_000_000_000,
            "gameDuration": 1800,
            "gameVersion": "16.9.1",
            "participants": [
                {
                    "participantId": 1,
                    "puuid": "subject-puuid",
                    "teamId": 100,
                    "championId": 222,
                    "championName": "Jinx",
                    "teamPosition": "BOTTOM",
                    "individualPosition": "BOTTOM",
                    "win": False,
                    "kills": 4,
                    "deaths": 5,
                    "assists": 7,
                },
                {
                    "participantId": 2,
                    "puuid": "enemy-puuid",
                    "teamId": 200,
                    "championId": 145,
                    "championName": "KaiSa",
                    "teamPosition": "BOTTOM",
                    "individualPosition": "BOTTOM",
                    "win": True,
                    "kills": 9,
                    "deaths": 3,
                    "assists": 8,
                },
            ],
        },
    }


def timeline_payload() -> dict[str, object]:
    return {
        "metadata": {"matchId": "NA1_1"},
        "info": {
            "frames": [
                {
                    "timestamp": 0,
                    "participantFrames": {
                        "1": {"totalGold": 500, "minionsKilled": 0, "jungleMinionsKilled": 0},
                        "2": {"totalGold": 500, "minionsKilled": 0, "jungleMinionsKilled": 0},
                    },
                    "events": [],
                },
                {
                    "timestamp": 600_000,
                    "participantFrames": {
                        "1": {"totalGold": 5000, "minionsKilled": 70, "jungleMinionsKilled": 0},
                        "2": {"totalGold": 5000, "minionsKilled": 65, "jungleMinionsKilled": 0},
                    },
                    "events": [
                        {
                            "type": "ITEM_PURCHASED",
                            "timestamp": 300_000,
                            "participantId": 1,
                            "itemId": 6672,
                        }
                    ],
                },
                {
                    "timestamp": 900_000,
                    "participantFrames": {
                        "1": {"totalGold": 6000, "minionsKilled": 75, "jungleMinionsKilled": 0},
                        "2": {"totalGold": 8500, "minionsKilled": 92, "jungleMinionsKilled": 0},
                    },
                    "events": [
                        {
                            "type": "CHAMPION_KILL",
                            "timestamp": 620_000,
                            "victimId": 1,
                            "killerId": 2,
                        },
                        {
                            "type": "ELITE_MONSTER_KILL",
                            "timestamp": 670_000,
                            "killerId": 2,
                            "monsterType": "DRAGON",
                        },
                    ],
                },
            ]
        },
    }


def derived_candidate(
    *,
    tenant_id: str = "tenant-1",
    user_id: str = "user-1",
    rank_tier: str | None = None,
    rank_context_source: str | None = None,
) -> DerivedMatchCandidate:
    normalized = normalize_match_detail_subject_rows(
        tenant_id=tenant_id,
        user_id=user_id,
        match_detail_payload=match_detail_payload(),
        platform_route=RiotPlatformRoute.NA1,
        subject_puuid="subject-puuid",
        manual_lookup_session_id="manual-1",
        rank_tier=rank_tier,
        rank_context_source=rank_context_source,
    )
    derived_result = derive_l1_metrics_and_review_windows(
        tenant_id=tenant_id,
        user_id=user_id,
        match_row=normalized.match,
        participants=normalized.participants,
        user_match_subject=normalized.user_match_subject,
        timeline_payload=timeline_payload(),
        source_object_id="timeline-source-1",
    )
    return DerivedMatchCandidate(
        match=normalized.match,
        participants=normalized.participants,
        user_match_subject=normalized.user_match_subject,
        derived_result=derived_result,
    )


class TestL2TimelineCandidateClaims(unittest.TestCase):
    def test_generates_deterministic_timeline_candidate_claims__T_L2_UT_341(self) -> None:
        candidate = derived_candidate()

        first_result = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
        )
        second_result = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
        )

        self.assertEqual("candidate_claims_validated", first_result.status)
        self.assertEqual((), first_result.quality_checks)
        self.assertFalse(first_result.model_synthesis_started)
        self.assertFalse(first_result.coach_card_published)
        self.assertFalse(first_result.report_generation_started)
        self.assertEqual((), first_result.future_surfaces_enabled)
        self.assertEqual(
            [claim.id for claim in first_result.candidate_claims],
            [claim.id for claim in second_result.candidate_claims],
        )
        claim_roles = {claim.claim_role for claim in first_result.candidate_claims}
        self.assertIn("primary_improvement", claim_roles)
        self.assertIn("positive_behavior", claim_roles)

    def test_candidate_claims_include_one_major_improvement__T_L2_UT_343(self) -> None:
        result = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        )
        primary_improvements = [
            claim for claim in result.candidate_claims if claim.claim_role == "primary_improvement"
        ]
        secondary_primary_like_claims = [
            claim
            for claim in result.candidate_claims
            if claim.claim_role != "primary_improvement"
            and claim.claim_type in {claim.claim_type for claim in primary_improvements}
        ]

        self.assertEqual(1, len(primary_improvements))
        self.assertEqual((), tuple(secondary_primary_like_claims))
        self.assertIsNotNone(primary_improvements[0].repeatable_cue)
        self.assertEqual("draft", primary_improvements[0].publication_status)
        self.assertFalse(result.model_synthesis_started)
        self.assertFalse(result.coach_card_published)
        self.assertFalse(result.report_generation_started)

    def test_primary_claim_references_selected_reviewed_moment__T_L2_CT_010(self) -> None:
        candidate = derived_candidate()
        selected_windows = select_candidate_review_windows(candidate.derived_result.review_windows)
        result = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
        )
        primary_claim = next(
            claim for claim in result.candidate_claims if claim.claim_role == "primary_improvement"
        )
        selected_window = selected_windows[0]

        self.assertEqual(selected_window.id, primary_claim.review_window_id)
        self.assertEqual(candidate.match.riot_match_id, primary_claim.riot_match_id)
        self.assertEqual(candidate.user_match_subject.id, primary_claim.user_match_subject_id)
        self.assertEqual("candidate", selected_window.status)
        self.assertIsNotNone(selected_window.primary_evidence_item_id)
        self.assertLess(selected_window.start_ms, selected_window.end_ms)
        self.assertTrue(selected_window.selection_reason)

    def test_candidate_claims_keep_evidence_spine_and_limits__T_L2_CT_012(self) -> None:
        result = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        )
        primary_claim = next(
            claim for claim in result.candidate_claims if claim.claim_role == "primary_improvement"
        )

        self.assertEqual("timeline_supported", primary_claim.support_label)
        self.assertGreater(primary_claim.confidence, 0.7)
        self.assertFalse(primary_claim.requires_vod)
        self.assertFalse(primary_claim.hidden_information_risk)
        self.assertTrue(primary_claim.evidence_refs)
        self.assertEqual("primary", primary_claim.evidence_refs[0].ref_role)
        self.assertEqual("riot_timeline", primary_claim.evidence_refs[0].evidence_scope)
        self.assertFalse(primary_claim.evidence_refs[0].compatibility["player_pov_required"])
        self.assertTrue(primary_claim.known)
        self.assertTrue(primary_claim.inferred)
        self.assertTrue(primary_claim.unknown)
        self.assertIn("Timeline data cannot prove", primary_claim.unknown[0])
        self.assertEqual("draft", primary_claim.publication_status)

    def test_candidate_claims_and_report_carry_role_rank_depth_context__T_L2_CT_012(
        self,
    ) -> None:
        candidate = derived_candidate(
            rank_tier="challenger",
            rank_context_source="user_declared_unverified",
        )
        result = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
        )

        self.assertTrue(result.candidate_claims)
        for claim in result.candidate_claims:
            self.assertEqual("adc", claim.role)
            self.assertEqual("grandmaster_challenger", claim.rank_band)
            self.assertEqual("user_declared_unverified", claim.rank_context_source)
            self.assertEqual("challenger", claim.rank_tier)
            self.assertEqual("intricate_evidence_backed_decision_tree", claim.coaching_depth)
            self.assertEqual("adc_farm_retention_cs_reset_item_spike", claim.role_taxonomy_key)
            self.assertEqual("adc_reset_before_objective", claim.habit_pattern_key)
            self.assertIn("user-declared", claim.visible_limits[0])
            for evidence_ref in claim.evidence_refs:
                self.assertEqual("adc", evidence_ref.compatibility["role"])
                self.assertEqual(
                    "grandmaster_challenger",
                    evidence_ref.compatibility["rank_band"],
                )
                self.assertEqual(
                    "intricate_evidence_backed_decision_tree",
                    evidence_ref.compatibility["coaching_depth"],
                )

        report_result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=result.candidate_claims,
        )

        report = report_result.player_match_report
        if report is None:
            raise AssertionError("expected published report")
        self.assertEqual("grandmaster_challenger", report.rank_band)
        self.assertEqual("intricate_evidence_backed_decision_tree", report.coaching_depth)
        self.assertEqual("user_declared_unverified", report.rank_context_source)
        self.assertEqual("adc_farm_retention_cs_reset_item_spike", report.role_taxonomy_key)
        self.assertEqual("adc_reset_before_objective", report.habit_pattern_key)
        coach_card_payload = cast(Mapping[str, object], report.report_payload["coach_card"])
        coach_card_context = cast(Mapping[str, object], coach_card_payload["role_rank_context"])
        habit_payload = cast(
            Mapping[str, object],
            report.report_payload["primary_next_game_habit"],
        )
        self.assertEqual("grandmaster_challenger", report.report_payload["rank_band"])
        self.assertEqual(
            "intricate_evidence_backed_decision_tree",
            coach_card_context["coaching_depth"],
        )
        self.assertEqual(
            "adc_reset_before_objective",
            habit_payload["habit_pattern_key"],
        )
        validation = validate_timeline_report_schema(report)
        self.assertTrue(validation.ok, validation.errors)

    def test_timeline_source_claim_compatibility_matrix__T_L2_UT_342(self) -> None:
        decisions = l2_timeline_source_claim_compatibility_matrix()
        by_family = {decision.claim_family: decision for decision in decisions}

        self.assertTrue(by_family["objective_timing"].compatible)
        self.assertEqual(
            "timeline_supported",
            by_family["objective_timing"].requested_support_label,
        )
        self.assertTrue(by_family["adc_win_condition"].compatible)
        self.assertEqual("knowledge_based", by_family["adc_win_condition"].requested_support_label)
        self.assertFalse(by_family["wave_state"].compatible)
        self.assertTrue(by_family["wave_state"].requires_vod)
        self.assertEqual("limited_data", by_family["wave_state"].downgraded_support_label)
        self.assertFalse(by_family["camera_awareness"].compatible)
        self.assertTrue(by_family["camera_awareness"].requires_player_pov)
        self.assertFalse(by_family["vod_confirmed_claim"].compatible)
        self.assertEqual(
            "timeline_supported",
            by_family["vod_confirmed_claim"].downgraded_support_label,
        )

    def test_claim_level_support_and_confidence_labels__T_L2_UT_345(self) -> None:
        result = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        )
        allowed_labels = {
            "timeline_supported",
            "stat_inferred",
            "knowledge_based",
            "limited_data",
            "vod_confirmed",
            "local_log_supported",
        }

        self.assertTrue(result.candidate_claims)
        for claim in result.candidate_claims:
            self.assertIn(claim.support_label, allowed_labels)
            self.assertGreaterEqual(claim.confidence, 0.0)
            self.assertLessEqual(claim.confidence, 1.0)
            self.assertTrue(claim.confidence_reason)
            for evidence_ref in claim.evidence_refs:
                self.assertIn(evidence_ref.support_label, allowed_labels)

    def test_positive_behavior_claim_section__T_L2_UT_344(self) -> None:
        result = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        )
        positive_claims = [
            claim for claim in result.candidate_claims if claim.claim_role == "positive_behavior"
        ]

        self.assertEqual(1, len(positive_claims))
        positive_claim = positive_claims[0]
        self.assertIn("positive", positive_claim.claim_text.lower())
        self.assertTrue(positive_claim.known)
        self.assertTrue(positive_claim.inferred)
        self.assertTrue(positive_claim.unknown)
        self.assertTrue(positive_claim.evidence_refs)
        self.assertIn(positive_claim.support_label, {"timeline_supported", "stat_inferred"})
        self.assertEqual("draft", positive_claim.publication_status)

    def test_validation_blocks_unsupported_timeline_claims__T_L2_CC_028_T_L2_CC_031(
        self,
    ) -> None:
        valid_claim = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        ).candidate_claims[0]
        invalid_claims: tuple[TimelineCandidateClaim, ...] = (
            replace(valid_claim, evidence_refs=()),
            replace(valid_claim, support_label="vod_confirmed"),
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
        self.assertIn("candidate_claim_without_primary_evidence", error_codes)
        self.assertIn("timeline_claim_cannot_be_vod_confirmed", error_codes)
        self.assertIn("timeline_candidate_requires_vod", error_codes)
        self.assertIn("timeline_candidate_hidden_information_risk", error_codes)
        self.assertIn("candidate_claim_live_advice_language", error_codes)

    def test_validation_blocks_cross_scope_and_deleted_evidence__T_L2_CC_024_T_L2_CC_025(
        self,
    ) -> None:
        valid_claim = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        ).candidate_claims[0]
        deleted_ref = replace(
            valid_claim.evidence_refs[0],
            retrieval_allowed=False,
            source_deleted_at="2026-05-04T00:00:00Z",
        )
        invalid_claim = replace(
            valid_claim,
            tenant_id="tenant-2",
            evidence_refs=(deleted_ref,),
            source_deleted_at="2026-05-04T00:00:00Z",
        )

        validation = validate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            claims=(invalid_claim,),
        )
        error_codes = {check.error_code for check in validation.quality_checks}

        self.assertFalse(validation.ok)
        self.assertIn("candidate_claim_scope_mismatch", error_codes)
        self.assertIn("candidate_claim_source_deleted", error_codes)
        self.assertIn("candidate_claim_evidence_disabled", error_codes)

    def test_source_eligibility_gate_blocks_downstream_surfaces__T_L2_CC_032(self) -> None:
        valid_claim = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        ).candidate_claims[0]
        disabled_ref = replace(valid_claim.evidence_refs[0], retrieval_allowed=False)
        invalid_claim = replace(valid_claim, evidence_refs=(disabled_ref,))

        validation = validate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            claims=(invalid_claim,),
        )

        self.assertFalse(validation.ok)
        self.assertEqual(1, len(validation.quality_checks))
        check = validation.quality_checks[0]
        self.assertEqual("source_eligibility", check.gate_class)
        self.assertEqual("blocked", check.status)
        self.assertTrue(check.blocking)
        self.assertEqual("candidate_claim_evidence_disabled", check.error_code)
        self.assertFalse(check.downstream_publication_allowed)
        self.assertFalse(check.downstream_memory_allowed)
        self.assertFalse(check.downstream_chat_allowed)

    def test_evidence_normalization_gate_blocks_downstream_surfaces__T_L2_CC_033(
        self,
    ) -> None:
        valid_claim = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        ).candidate_claims[0]
        invalid_claim = replace(valid_claim, support_label="unsupported_label")

        validation = validate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            claims=(invalid_claim,),
        )

        self.assertFalse(validation.ok)
        self.assertEqual(1, len(validation.quality_checks))
        check = validation.quality_checks[0]
        self.assertEqual("evidence_normalization", check.gate_class)
        self.assertEqual("blocked", check.status)
        self.assertTrue(check.blocking)
        self.assertEqual("invalid_support_label", check.error_code)
        self.assertFalse(check.downstream_publication_allowed)
        self.assertFalse(check.downstream_memory_allowed)
        self.assertFalse(check.downstream_chat_allowed)
