import unittest
from dataclasses import replace

import pytest

from app.riot import (
    DerivedMatchCandidate,
    RiotPlatformRoute,
    derive_l1_metrics_and_review_windows,
    normalize_match_detail_subject_rows,
    track_l2_cs_min_phases,
)

pytestmark = pytest.mark.layer_2


def match_detail_payload() -> dict[str, object]:
    return {
        "metadata": {"matchId": "NA1_l2_cs_tracker"},
        "info": {
            "queueId": 420,
            "gameCreation": 1_766_000_000_000,
            "gameDuration": 1500,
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
        "metadata": {"matchId": "NA1_l2_cs_tracker"},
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
                        "1": {"totalGold": 6000, "minionsKilled": 75, "jungleMinionsKilled": 0},
                        "2": {"totalGold": 8500, "minionsKilled": 92, "jungleMinionsKilled": 0},
                    },
                    "events": [],
                },
                {
                    "timestamp": 1_200_000,
                    "participantFrames": {
                        "1": {
                            "totalGold": 9_000,
                            "minionsKilled": 120,
                            "jungleMinionsKilled": 0,
                        },
                        "2": {
                            "totalGold": 10_000,
                            "minionsKilled": 125,
                            "jungleMinionsKilled": 0,
                        },
                    },
                    "events": [],
                },
                {
                    "timestamp": 1_500_000,
                    "participantFrames": {
                        "1": {
                            "totalGold": 11_000,
                            "minionsKilled": 138,
                            "jungleMinionsKilled": 0,
                        },
                        "2": {
                            "totalGold": 12_500,
                            "minionsKilled": 158,
                            "jungleMinionsKilled": 0,
                        },
                    },
                    "events": [],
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


class TestL2CsMinPhaseTracker(unittest.TestCase):
    def test_tracks_cs_min_by_phase__T_L2_UT_340(self) -> None:
        result = track_l2_cs_min_phases(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        )

        self.assertEqual("tracked", result.status)
        self.assertEqual("timeline_stat_only", result.tracker_level)
        self.assertFalse(result.model_synthesis_started)
        self.assertFalse(result.candidate_claims_generated)
        self.assertFalse(result.coach_card_published)
        self.assertFalse(result.report_generation_started)
        self.assertEqual((), result.future_surfaces_enabled)
        phase_by_key = {phase.phase_key: phase for phase in result.phases}
        self.assertEqual(
            {"lane_0_10", "post_lane_10_15", "mid_game_15_20", "late_game_20_end"},
            set(phase_by_key),
        )
        self.assertEqual(7.0, phase_by_key["lane_0_10"].cs_per_min)
        self.assertEqual(1.0, phase_by_key["post_lane_10_15"].cs_per_min)
        self.assertEqual(9.0, phase_by_key["mid_game_15_20"].cs_per_min)
        self.assertEqual(3.6, phase_by_key["late_game_20_end"].cs_per_min)
        self.assertEqual(phase_by_key["post_lane_10_15"].id, result.weakest_phase_id)

    def test_phase_segments_carry_evidence_and_limits__T_L2_UT_340(self) -> None:
        result = track_l2_cs_min_phases(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        )
        weakest_phase = next(
            phase for phase in result.phases if phase.id == result.weakest_phase_id
        )

        self.assertEqual("stat_inferred", weakest_phase.support_label)
        self.assertTrue(weakest_phase.evidence_item_id)
        self.assertTrue(weakest_phase.metric_ids)
        self.assertEqual("tracked", weakest_phase.status)
        self.assertTrue(weakest_phase.known)
        self.assertIn("cs_per_min=1.0", weakest_phase.known)
        self.assertIn("Farm retention dropped sharply", weakest_phase.inferred[0])
        self.assertIn("cannot prove wave state", weakest_phase.unknown[0])
        self.assertFalse(weakest_phase.needs_vod_for_upgrade)
        self.assertFalse(weakest_phase.hidden_information_risk)

    def test_tracker_filters_disabled_evidence__T_L2_UT_340(self) -> None:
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

        result = track_l2_cs_min_phases(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=disabled_candidate,
        )

        self.assertEqual((), result.phases)
        self.assertIsNone(result.weakest_phase_id)

    def test_tracker_blocks_cross_tenant_candidates__T_L2_UT_340(self) -> None:
        with self.assertRaisesRegex(Exception, "crossed tenant scope"):
            track_l2_cs_min_phases(
                tenant_id="tenant-1",
                user_id="user-1",
                candidate=derived_candidate(tenant_id="tenant-2"),
            )
