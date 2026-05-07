import unittest

import pytest

from app.chat_contract import (
    ManualPreviewFeatureGateError,
    ReviewedSubjectAuthorization,
)
from app.full_vod_review import (
    FullVodExpansionPolicy,
    FullVodGateError,
    assert_full_vod_history_feature_allowed,
    validate_full_vod_expansion_policy,
)

pytestmark = [pytest.mark.layer_9, pytest.mark.cc]


class TestLayer9ManualPreviewVodHistoryGate(unittest.TestCase):
    def test_manual_preview_subject_flags_stay_false__T_L0_CC_010(self) -> None:
        subject = ReviewedSubjectAuthorization.manual_preview(subject_id="subject-1")

        self.assertFalse(subject.ownership_verified)
        self.assertFalse(subject.memory_allowed)
        self.assertFalse(subject.private_chat_allowed)
        self.assertFalse(subject.share_profile_allowed)
        self.assertFalse(subject.durable_features_allowed)

        with self.assertRaises(ManualPreviewFeatureGateError) as error:
            ReviewedSubjectAuthorization(
                subject_id="subject-1",
                verification_level="manual_preview",
                ownership_verified=True,
                memory_allowed=True,
                private_chat_allowed=True,
                share_profile_allowed=True,
                durable_features_allowed=True,
            )
        self.assertEqual(
            "manual_preview_flags_must_remain_false",
            error.exception.violation.error_code,
        )

    def test_manual_preview_blocks_full_vod_account_history__T_L2_CC_009(
        self,
    ) -> None:
        subject = ReviewedSubjectAuthorization.manual_preview(subject_id="subject-1")

        for feature in (
            "durable_memory",
            "private_history_chat",
            "paid_account_history",
            "vod_to_account_ownership",
            "shareable_profile",
        ):
            with self.subTest(feature=feature):
                with self.assertRaises(FullVodGateError) as error:
                    assert_full_vod_history_feature_allowed(subject, feature)
                row = error.exception.violation.as_quality_check_row()
                self.assertEqual("T-L9-SEC-001", row["check_id"])
                self.assertEqual("blocked", row["status"])
                self.assertEqual("manual_preview_full_vod_history_blocked", row["error_code"])

    def test_verified_subject_can_unlock_full_vod_history__T_L4_IT_900(
        self,
    ) -> None:
        subject = ReviewedSubjectAuthorization.verified_account(subject_id="subject-1")

        for feature in (
            "durable_memory",
            "private_history_chat",
            "paid_account_history",
            "vod_to_account_ownership",
            "shareable_profile",
        ):
            with self.subTest(feature=feature):
                assert_full_vod_history_feature_allowed(subject, feature)

    def test_full_vod_expansion_requires_reliable_selected_window_gates__T_L9_SEC_001(
        self,
    ) -> None:
        blocked = FullVodExpansionPolicy(
            selected_window_cost_reliable=False,
            storage_reliable=False,
            alignment_reliable=False,
            privacy_deletion_reliable=False,
            quality_gates_reliable=False,
        )
        errors = validate_full_vod_expansion_policy(blocked)
        self.assertEqual(1, len(errors))
        self.assertEqual("T-L9-SEC-001", errors[0].check_id)
        self.assertEqual("full_vod_expansion_prerequisites_missing", errors[0].error_code)
        self.assertEqual("full_game_vod_notebook", errors[0].blocked_feature)

        ready = FullVodExpansionPolicy(
            selected_window_cost_reliable=True,
            storage_reliable=True,
            alignment_reliable=True,
            privacy_deletion_reliable=True,
            quality_gates_reliable=True,
        )
        self.assertEqual((), validate_full_vod_expansion_policy(ready))

    def test_l9_vertical_slice_blocks_manual_preview_without_later_chat__T_L9_E2E_002(
        self,
    ) -> None:
        ready = FullVodExpansionPolicy(
            selected_window_cost_reliable=True,
            storage_reliable=True,
            alignment_reliable=True,
            privacy_deletion_reliable=True,
            quality_gates_reliable=True,
        )
        manual_preview = ReviewedSubjectAuthorization.manual_preview(subject_id="subject-1")
        verified = ReviewedSubjectAuthorization.verified_account(subject_id="subject-2")

        self.assertEqual((), validate_full_vod_expansion_policy(ready))
        with self.assertRaises(FullVodGateError):
            assert_full_vod_history_feature_allowed(manual_preview, "paid_account_history")
        assert_full_vod_history_feature_allowed(verified, "paid_account_history")
