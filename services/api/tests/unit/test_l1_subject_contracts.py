import unittest
from typing import cast

from app.riot import (
    RiotVerificationLevel,
    build_user_match_subject_policy,
    l1_riot_readiness,
)


class TestL1SubjectContracts(unittest.TestCase):
    def test_riot_profile_and_link_tables_are_separated__T_L1_CC_009(self) -> None:
        readiness = l1_riot_readiness()

        tables = cast(dict[str, str | bool], readiness["account_ownership_tables"])

        self.assertEqual("riot_account_profiles", tables["profile_table"])
        self.assertEqual("user_riot_account_links", tables["account_link_table"])
        self.assertTrue(tables["profile_is_global_riot_identity"])
        self.assertFalse(tables["profile_contains_tenant_scope"])
        self.assertFalse(tables["profile_contains_ownership_claim"])
        self.assertTrue(tables["account_link_contains_tenant_scope"])
        self.assertTrue(tables["account_link_contains_ownership_verification"])

    def test_manual_preview_subject_blocks_durable_eligibility__T_L1_SEC_010(self) -> None:
        policy = build_user_match_subject_policy(RiotVerificationLevel.MANUAL_PREVIEW)

        self.assertEqual("selected_participant", policy.subject_label)
        self.assertEqual("manual_preview", policy.verification_level)
        self.assertFalse(policy.ownership_claim_allowed)
        self.assertFalse(policy.durable_features_allowed)
        self.assertFalse(policy.memory_promotion_allowed)
        self.assertFalse(policy.private_chat_allowed)
        self.assertFalse(policy.paid_history_allowed)
        self.assertFalse(policy.share_link_allowed)
        self.assertFalse(policy.later_layer_surfaces_enabled)

    def test_verified_subject_carries_explicit_eligibility_flags__T_L1_SEC_011(self) -> None:
        policy = build_user_match_subject_policy(RiotVerificationLevel.RSO_VERIFIED)

        self.assertEqual("verified_user", policy.subject_label)
        self.assertEqual("rso_verified", policy.verification_level)
        self.assertTrue(policy.ownership_claim_allowed)
        self.assertTrue(policy.durable_features_allowed)
        self.assertTrue(policy.memory_promotion_allowed)
        self.assertTrue(policy.private_chat_allowed)
        self.assertTrue(policy.paid_history_allowed)
        self.assertTrue(policy.share_link_allowed)
        self.assertFalse(policy.later_layer_surfaces_enabled)

    def test_l1_readiness_exposes_subject_policies_without_enabling_future_surfaces(self) -> None:
        readiness = l1_riot_readiness()

        subject_policies = cast(
            dict[str, dict[str, str | bool]], readiness["user_match_subject_policies"]
        )

        self.assertEqual(
            {"manual_preview", "rso_verified", "approved_verified"},
            set(subject_policies),
        )
        self.assertFalse(subject_policies["manual_preview"]["ownership_claim_allowed"])
        self.assertFalse(subject_policies["manual_preview"]["memory_promotion_allowed"])
        self.assertEqual("verified_user", subject_policies["approved_verified"]["subject_label"])
        self.assertEqual((), readiness["future_surfaces_enabled"])
