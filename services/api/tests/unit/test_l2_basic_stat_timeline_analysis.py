import unittest
from dataclasses import replace

import pytest

from app.riot import (
    DerivedMatchCandidate,
    RiotPlatformRoute,
    analyze_l2_basic_stat_timeline,
    derive_l1_metrics_and_review_windows,
    normalize_match_detail_subject_rows,
)

pytestmark = pytest.mark.layer_2


def match_detail_payload() -> dict[str, object]:
    return {
        "metadata": {"matchId": "NA1_l2_stats"},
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
        "metadata": {"matchId": "NA1_l2_stats"},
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
) -> DerivedMatchCandidate:
    normalized = normalize_match_detail_subject_rows(
        tenant_id=tenant_id,
        user_id=user_id,
        match_detail_payload=match_detail_payload(),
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
        timeline_payload=timeline_payload(),
        source_object_id="timeline-source-1",
    )
    return DerivedMatchCandidate(
        match=normalized.match,
        participants=normalized.participants,
        user_match_subject=normalized.user_match_subject,
        derived_result=derived_result,
    )


class TestL2BasicStatTimelineAnalysis(unittest.TestCase):
    def test_analyzes_basic_stat_timeline_signals__T_L2_UT_339(self) -> None:
        result = analyze_l2_basic_stat_timeline(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        )

        self.assertEqual("analyzed", result.status)
        self.assertEqual("timeline_only", result.analysis_level)
        self.assertFalse(result.model_synthesis_started)
        self.assertFalse(result.candidate_claims_generated)
        self.assertFalse(result.coach_card_published)
        self.assertFalse(result.report_generation_started)
        self.assertEqual((), result.future_surfaces_enabled)
        self.assertTrue(result.signals)
        signal_types = {signal.signal_type for signal in result.signals}
        self.assertIn("death_before_objective", signal_types)
        self.assertIn("objective_setup", signal_types)
        self.assertIn("cs_phase", signal_types)
        self.assertEqual(result.signals[0].id, result.top_signal_id)
        self.assertEqual("death_before_objective", result.signals[0].signal_type)

    def test_analysis_signals_carry_evidence_windows_and_limits__T_L2_UT_339(self) -> None:
        result = analyze_l2_basic_stat_timeline(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        )
        primary_signal = result.signals[0]

        self.assertEqual("timeline_supported", primary_signal.support_label)
        self.assertGreaterEqual(primary_signal.priority_score, 90)
        self.assertIsNotNone(primary_signal.review_window_id)
        self.assertTrue(primary_signal.evidence_item_id)
        self.assertTrue(primary_signal.metric_ids)
        self.assertTrue(primary_signal.known)
        self.assertTrue(primary_signal.inferred)
        self.assertTrue(primary_signal.unknown)
        self.assertIn("Timeline/stat analysis cannot prove", primary_signal.unknown[0])
        self.assertTrue(primary_signal.needs_vod_for_upgrade)
        self.assertFalse(primary_signal.hidden_information_risk)

    def test_analysis_filters_disabled_evidence__T_L2_UT_339(self) -> None:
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

        result = analyze_l2_basic_stat_timeline(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=disabled_candidate,
        )

        self.assertEqual((), result.signals)
        self.assertIsNone(result.top_signal_id)

    def test_analysis_blocks_cross_tenant_candidates__T_L2_UT_339(self) -> None:
        with self.assertRaisesRegex(Exception, "crossed tenant scope"):
            analyze_l2_basic_stat_timeline(
                tenant_id="tenant-1",
                user_id="user-1",
                candidate=derived_candidate(tenant_id="tenant-2"),
            )
