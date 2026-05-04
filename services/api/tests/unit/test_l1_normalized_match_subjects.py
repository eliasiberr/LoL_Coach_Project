import unittest
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import cast

from app.riot import (
    ManualPreviewDurableFeatureSurface,
    MatchQueueScope,
    RiotApiError,
    RiotPlatformRoute,
    RiotVerificationLevel,
    UserMatchSubjectScope,
    assert_manual_preview_durable_feature_blocked,
    evaluate_manual_preview_durable_feature_gate,
    normalize_match_detail_subject_rows,
    normalize_queue_scope,
)


def ranked_match_payload() -> dict[str, object]:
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
                    "riotIdGameName": "Carry",
                    "riotIdTagline": "NA1",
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
                    "puuid": "support-puuid",
                    "riotIdGameName": "Helper",
                    "riotIdTagline": "NA1",
                    "teamId": 100,
                    "championId": 412,
                    "championName": "Thresh",
                    "teamPosition": "UTILITY",
                    "individualPosition": "UTILITY",
                    "win": False,
                    "kills": 1,
                    "deaths": 4,
                    "assists": 11,
                },
            ],
        },
    }


class TestL1NormalizedMatchSubjects(unittest.TestCase):
    def test_queue_scope_accepts_ranked_queues_only__T_L1_UT_074(self) -> None:
        self.assertEqual(MatchQueueScope.RANKED_SOLO_DUO, normalize_queue_scope(420))
        self.assertEqual(MatchQueueScope.RANKED_FLEX, normalize_queue_scope(440))

        with self.assertRaises(RiotApiError):
            normalize_queue_scope(450)

    def test_normalizes_match_and_participant_rows__T_L1_UT_074(self) -> None:
        result = normalize_match_detail_subject_rows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_detail_payload=ranked_match_payload(),
            platform_route=RiotPlatformRoute.NA1,
            subject_puuid="subject-puuid",
            requested_at=datetime(2026, 5, 4, 12, 0, tzinfo=UTC),
        ).as_dict()

        match = cast(Mapping[str, object], result["match"])
        participants = cast(tuple[Mapping[str, object], ...], result["participants"])
        subject = cast(Mapping[str, object], result["user_match_subject"])

        self.assertEqual("normalized", result["status"])
        self.assertEqual("NA1_1", match["riot_match_id"])
        self.assertEqual("na1", match["platform_route"])
        self.assertEqual("americas", match["regional_route"])
        self.assertEqual("ranked_solo_duo", match["queue_scope"])
        self.assertEqual(1800, match["game_duration_seconds"])
        self.assertEqual(2, len(participants))
        self.assertEqual("subject-puuid", participants[0]["puuid"])
        self.assertEqual("Jinx", participants[0]["champion_name"])
        self.assertEqual("BOTTOM", participants[0]["team_position"])
        self.assertEqual("subject-puuid", subject["puuid"])
        self.assertEqual(1, subject["participant_id"])
        self.assertEqual((), result["future_surfaces_enabled"])
        self.assertFalse(result["report_generation_started"])

    def test_manual_preview_subject_cannot_unlock_durable_features__T_L1_SEC_011(
        self,
    ) -> None:
        result = normalize_match_detail_subject_rows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_detail_payload=ranked_match_payload(),
            platform_route=RiotPlatformRoute.NA1,
            subject_puuid="subject-puuid",
            verification_level=RiotVerificationLevel.MANUAL_PREVIEW,
            manual_lookup_session_id="manual-1",
            riot_account_link_id="link-should-not-stick",
            requested_at=datetime(2026, 5, 4, 12, 0, tzinfo=UTC),
        )
        subject = result.user_match_subject

        self.assertEqual(UserMatchSubjectScope.MANUAL_PREVIEW_TARGET.value, subject.subject_scope)
        self.assertEqual(RiotVerificationLevel.MANUAL_PREVIEW.value, subject.verification_level)
        self.assertEqual("manual-1", subject.manual_lookup_session_id)
        self.assertIsNone(subject.riot_account_link_id)
        self.assertFalse(subject.ownership_verified)
        self.assertFalse(subject.ownership_claim_allowed)
        self.assertFalse(subject.durable_features_allowed)
        self.assertFalse(subject.memory_allowed)
        self.assertFalse(subject.private_chat_allowed)
        self.assertFalse(subject.paid_history_allowed)
        self.assertFalse(subject.share_profile_allowed)
        self.assertIsNotNone(subject.retention_expires_at)

    def test_manual_preview_durable_feature_gate_rejects_private_surfaces__T_L1_UT_078(
        self,
    ) -> None:
        result = normalize_match_detail_subject_rows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_detail_payload=ranked_match_payload(),
            platform_route=RiotPlatformRoute.NA1,
            subject_puuid="subject-puuid",
            verification_level=RiotVerificationLevel.MANUAL_PREVIEW,
            manual_lookup_session_id="manual-1",
            requested_at=datetime(2026, 5, 4, 12, 0, tzinfo=UTC),
        )
        subject = result.user_match_subject

        for surface in ManualPreviewDurableFeatureSurface:
            decision = evaluate_manual_preview_durable_feature_gate(
                user_match_subject=subject,
                requested_surface=surface,
            )
            self.assertFalse(decision.allowed)
            self.assertEqual("manual_preview_not_durable", decision.reason_code)
            self.assertTrue(decision.no_durable_row_written)
            self.assertTrue(decision.post_game_only)
            self.assertEqual((), decision.future_surfaces_enabled)

        with self.assertRaises(RiotApiError) as exc:
            assert_manual_preview_durable_feature_blocked(
                user_match_subject=subject,
                requested_surface=ManualPreviewDurableFeatureSurface.COACH_CHAT_THREAD,
            )
        self.assertEqual(403, exc.exception.status_code)

    def test_verified_subject_keeps_account_link_and_durable_flags__T_L1_SEC_011(
        self,
    ) -> None:
        result = normalize_match_detail_subject_rows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_detail_payload=ranked_match_payload(),
            platform_route=RiotPlatformRoute.NA1,
            subject_puuid="subject-puuid",
            verification_level=RiotVerificationLevel.RSO_VERIFIED,
            riot_account_profile_id="profile-1",
            riot_account_link_id="link-1",
        )
        subject = result.user_match_subject

        self.assertEqual(UserMatchSubjectScope.VERIFIED_USER.value, subject.subject_scope)
        self.assertEqual("profile-1", subject.riot_account_profile_id)
        self.assertEqual("link-1", subject.riot_account_link_id)
        self.assertTrue(subject.ownership_verified)
        self.assertTrue(subject.ownership_claim_allowed)
        self.assertTrue(subject.durable_features_allowed)
        self.assertTrue(subject.memory_allowed)
        self.assertTrue(subject.private_chat_allowed)
        self.assertTrue(subject.paid_history_allowed)
        self.assertTrue(subject.share_profile_allowed)
        self.assertIsNone(subject.retention_expires_at)

        decision = evaluate_manual_preview_durable_feature_gate(
            user_match_subject=subject,
            requested_surface=ManualPreviewDurableFeatureSurface.ACCOUNT_OWNERSHIP_CLAIM,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual("subject_durable_surface_allowed", decision.reason_code)

    def test_subject_puuid_must_exist_in_match_detail__T_L1_UT_074(self) -> None:
        with self.assertRaises(RiotApiError):
            normalize_match_detail_subject_rows(
                tenant_id="tenant-1",
                user_id="user-1",
                match_detail_payload=ranked_match_payload(),
                platform_route=RiotPlatformRoute.NA1,
                subject_puuid="missing-puuid",
            )
