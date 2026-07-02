import unittest
from dataclasses import replace

import pytest

from app.riot import (
    DerivedMatchCandidate,
    RiotPlatformRoute,
    derive_l1_metrics_and_review_windows,
    generate_l2_adc_win_condition_note,
    l2_timeline_source_claim_compatibility_matrix,
    normalize_match_detail_subject_rows,
)

pytestmark = pytest.mark.layer_2


def match_detail_payload(*, subject_position: str = "BOTTOM") -> dict[str, object]:
    return {
        "metadata": {"matchId": "NA1_l2_win_condition"},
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
                    "teamPosition": subject_position,
                    "individualPosition": subject_position,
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


def timeline_payload(*, selected_window: bool = True) -> dict[str, object]:
    events: list[dict[str, object]] = []
    if selected_window:
        events = [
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
        ]
    return {
        "metadata": {"matchId": "NA1_l2_win_condition"},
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
                    "events": [],
                },
                {
                    "timestamp": 900_000,
                    "participantFrames": {
                        "1": {"totalGold": 7600, "minionsKilled": 100, "jungleMinionsKilled": 0},
                        "2": {"totalGold": 8500, "minionsKilled": 92, "jungleMinionsKilled": 0},
                    },
                    "events": events,
                },
            ]
        },
    }


def derived_candidate(
    *,
    tenant_id: str = "tenant-1",
    user_id: str = "user-1",
    selected_window: bool = True,
    subject_position: str = "BOTTOM",
) -> DerivedMatchCandidate:
    normalized = normalize_match_detail_subject_rows(
        tenant_id=tenant_id,
        user_id=user_id,
        match_detail_payload=match_detail_payload(subject_position=subject_position),
        platform_route=RiotPlatformRoute.NA1,
        subject_puuid="subject-puuid",
        manual_lookup_session_id="manual-1",
    )
    derived_result = derive_l1_metrics_and_review_windows(
        tenant_id=tenant_id,
        user_id=user_id,
        match_row=normalized.match,
        participants=normalized.participants,
        user_match_subject=normalized.user_match_subject,
        timeline_payload=timeline_payload(selected_window=selected_window),
        source_object_id="timeline-source-1",
    )
    return DerivedMatchCandidate(
        match=normalized.match,
        participants=normalized.participants,
        user_match_subject=normalized.user_match_subject,
        derived_result=derived_result,
    )


class TestL2AdcWinConditionNote(unittest.TestCase):
    def test_generates_short_confidence_labeled_note__T_L2_IT_023(self) -> None:
        result = generate_l2_adc_win_condition_note(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        )

        self.assertEqual("note_scoped", result.status)
        self.assertEqual("reviewed_moment_only", result.note_level)
        self.assertIsNotNone(result.note)
        if result.note is None:
            raise AssertionError("expected ADC win-condition note")
        self.assertEqual("knowledge_based", result.note.support_label)
        self.assertEqual("medium", result.note.confidence_label)
        self.assertGreater(result.note.confidence_score, 0.5)
        self.assertIn("Jinx as ADC", result.note.note_text)
        self.assertLessEqual(len(result.note.note_text), 220)
        self.assertTrue(result.note.evidence_item_id)
        self.assertEqual("death_before_objective", result.note.review_window_type)
        self.assertFalse(result.model_synthesis_started)
        self.assertFalse(result.candidate_claims_generated)
        self.assertFalse(result.coach_card_published)
        self.assertFalse(result.report_generation_started)
        self.assertFalse(result.broad_win_condition_module_enabled)
        self.assertEqual((), result.future_surfaces_enabled)

    def test_note_discloses_timeline_limits__T_L2_IT_023(self) -> None:
        result = generate_l2_adc_win_condition_note(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        )

        if result.note is None:
            raise AssertionError("expected ADC win-condition note")
        self.assertTrue(result.note.known)
        self.assertTrue(result.note.inferred)
        self.assertIn("Timeline-only data cannot prove", result.note.unknown[0])
        self.assertIn("VOD is needed", result.note.confidence_reason)
        self.assertFalse(result.note.hidden_information_risk)
        self.assertTrue(result.note.post_game_only)

    def test_timeline_source_compatibility_matrix__T_L2_UT_342(self) -> None:
        decisions = l2_timeline_source_claim_compatibility_matrix()
        by_family = {decision.claim_family: decision for decision in decisions}

        self.assertTrue(by_family["objective_timing"].compatible)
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

    def test_note_requires_reviewed_window_and_enabled_evidence__T_L2_IT_023(self) -> None:
        no_window_result = generate_l2_adc_win_condition_note(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(selected_window=False),
        )
        self.assertEqual("no_reviewed_moment", no_window_result.status)
        self.assertIsNone(no_window_result.note)

        candidate = derived_candidate()
        disabled_evidence = tuple(
            replace(evidence, retrieval_allowed=False)
            for evidence in candidate.derived_result.evidence_items
        )
        disabled_candidate = DerivedMatchCandidate(
            match=candidate.match,
            participants=candidate.participants,
            user_match_subject=candidate.user_match_subject,
            derived_result=replace(candidate.derived_result, evidence_items=disabled_evidence),
        )
        disabled_result = generate_l2_adc_win_condition_note(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=disabled_candidate,
        )
        self.assertEqual("evidence_unavailable", disabled_result.status)
        self.assertIsNone(disabled_result.note)

    def test_adc_win_condition_note_is_explicitly_adc_scoped__T_L2_IT_023(self) -> None:
        result = generate_l2_adc_win_condition_note(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(subject_position="TOP"),
        )

        self.assertEqual("non_adc_not_applicable", result.status)
        self.assertEqual("reviewed_moment_only", result.note_level)
        self.assertIsNone(result.note)
        self.assertFalse(result.broad_win_condition_module_enabled)
        self.assertFalse(result.candidate_claims_generated)

    def test_note_blocks_cross_tenant_candidates__T_L2_IT_023(self) -> None:
        with self.assertRaisesRegex(Exception, "crossed tenant scope"):
            generate_l2_adc_win_condition_note(
                tenant_id="tenant-1",
                user_id="user-1",
                candidate=derived_candidate(tenant_id="tenant-2"),
            )
