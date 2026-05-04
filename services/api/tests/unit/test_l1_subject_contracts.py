import unittest
from typing import cast

from app.riot import (
    L1EvidenceScope,
    ManualPreviewDurableFeatureSurface,
    RiotVerificationLevel,
    build_user_match_subject_policy,
    evaluate_l1_evidence_scope_boundary,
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

    def test_l1_readiness_exposes_manual_preview_gate__T_L1_UT_078(self) -> None:
        readiness = l1_riot_readiness()

        gate = cast(
            dict[str, object],
            readiness["manual_preview_durable_feature_gate"],
        )
        blocked_surfaces = cast(tuple[str, ...], gate["blocked_surfaces"])

        self.assertIn(
            ManualPreviewDurableFeatureSurface.MISTAKE_PATTERN_OCCURRENCE.value,
            blocked_surfaces,
        )
        self.assertIn(ManualPreviewDurableFeatureSurface.COACH_CHAT_THREAD.value, blocked_surfaces)
        self.assertIn(ManualPreviewDurableFeatureSurface.SHARE_LINK.value, blocked_surfaces)
        self.assertIn(
            ManualPreviewDurableFeatureSurface.PAID_ACCOUNT_HISTORY.value, blocked_surfaces
        )
        self.assertIn(
            ManualPreviewDurableFeatureSurface.ACCOUNT_OWNERSHIP_CLAIM.value,
            blocked_surfaces,
        )
        self.assertEqual("manual_preview_not_durable", gate["reason_code"])
        self.assertIs(gate["no_durable_row_written"], True)

    def test_l1_blocks_replay_world_vod_as_player_pov__T_L1_CC_019(self) -> None:
        replay_world_decision = evaluate_l1_evidence_scope_boundary(
            evidence_scope=L1EvidenceScope.REPLAY_WORLD_VOD,
            claim_requires_player_pov=True,
        )
        timeline_decision = evaluate_l1_evidence_scope_boundary(
            evidence_scope=L1EvidenceScope.RIOT_TIMELINE,
            claim_requires_player_pov=False,
        )

        self.assertFalse(replay_world_decision.allowed)
        self.assertEqual("replay_world_vod_not_player_pov", replay_world_decision.reason_code)
        self.assertEqual("limited_data", replay_world_decision.support_label_downgrade)
        self.assertTrue(replay_world_decision.post_game_only)
        self.assertEqual((), replay_world_decision.future_surfaces_enabled)
        self.assertTrue(timeline_decision.allowed)
        self.assertEqual("l1_riot_evidence_scope_allowed", timeline_decision.reason_code)
