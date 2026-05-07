import unittest

import pytest

from app.role_expansion import (
    FIRST_EXPANSION_ROLE,
    Layer7RoleExpansionError,
    RoleEvidenceSupport,
    RoleExpansionReadinessSignals,
    build_role_analysis_context,
    evaluate_role_expansion_readiness,
    habit_patterns_for_role,
    taxonomy_for_role,
    validate_role_specific_claim,
)
from app.tenant import TenantScope

pytestmark = [pytest.mark.layer_7, pytest.mark.cc]


class TestLayer7RoleExpansion(unittest.TestCase):
    def test_readiness_gate_requires_adc_proof_or_audited_mvp_override__T_L7_SEC_001(
        self,
    ) -> None:
        blocked = evaluate_role_expansion_readiness(
            target_role=FIRST_EXPANSION_ROLE,
            signals=RoleExpansionReadinessSignals(
                adc_loop_quality_passed=False,
                adc_retention_signal_passed=False,
                adc_willingness_to_pay_signal_passed=False,
            ),
        )
        self.assertFalse(blocked.allowed)
        self.assertEqual("T-L7-SEC-001", blocked.check_id)
        self.assertIn("adc_loop_quality_not_proven", blocked.blocking_reasons)

        allowed = evaluate_role_expansion_readiness(
            target_role=FIRST_EXPANSION_ROLE,
            signals=RoleExpansionReadinessSignals(
                adc_loop_quality_passed=False,
                adc_retention_signal_passed=False,
                adc_willingness_to_pay_signal_passed=False,
                mvp_scope_override=True,
                override_reason=(
                    "Elias resolved PF7-PF11 on 2026-05-07: execute as current MVP scope."
                ),
            ),
        )
        self.assertTrue(allowed.allowed)
        self.assertEqual((), allowed.blocking_reasons)

    def test_jungle_reviewed_moment_taxonomy_is_available__T_L7_UX_001(self) -> None:
        jungle_taxonomy = taxonomy_for_role("jungle")
        taxonomy_keys = {item.taxonomy_key for item in jungle_taxonomy}
        module_keys = {item.module_key for item in jungle_taxonomy}

        self.assertIn("jungle_first_clear_quality", taxonomy_keys)
        self.assertIn("jungle_wrong_side_pathing", taxonomy_keys)
        self.assertIn("jungle_lane_priority_mismatch", taxonomy_keys)
        self.assertIn("jungle_reset_before_objective", taxonomy_keys)
        self.assertIn("pathing_choice", module_keys)
        self.assertIn("objective_sequencing", module_keys)
        for item in jungle_taxonomy:
            self.assertEqual("jungle", item.role)
            self.assertGreater(len(item.primary_evidence_scopes), 0)
            self.assertGreater(len(item.supported_habit_pattern_keys), 0)

    def test_role_specific_quality_gates_block_mismatched_or_weak_claims__T_L7_UT_001(
        self,
    ) -> None:
        valid = validate_role_specific_claim(
            target_role="jungle",
            participant_role="jungle",
            module_key="pathing_choice",
            habit_pattern_key="jungle_path_toward_win_condition",
            evidence=RoleEvidenceSupport(
                support_label="timeline_supported",
                evidence_scope="timeline",
                confidence=0.78,
            ),
        )
        self.assertTrue(valid.ok)

        mismatched = validate_role_specific_claim(
            target_role="adc",
            participant_role="adc",
            module_key="pathing_choice",
            habit_pattern_key="jungle_path_toward_win_condition",
            evidence=RoleEvidenceSupport(
                support_label="limited_data",
                evidence_scope="knowledge",
                confidence=0.4,
            ),
            hidden_information_risk=True,
        )
        self.assertFalse(mismatched.ok)
        error_codes = {error.error_code for error in mismatched.errors}
        self.assertIn("role_module_mismatch", error_codes)
        self.assertIn("role_habit_pattern_mismatch", error_codes)
        self.assertIn("weak_evidence_for_decisive_role_claim", error_codes)
        self.assertIn("role_claim_confidence_too_low", error_codes)
        self.assertIn("hidden_information_risk_claim", error_codes)

    def test_role_specific_habit_patterns_are_role_scoped__T_L7_UT_002(self) -> None:
        jungle_patterns = habit_patterns_for_role("jungle")
        pattern_keys = {pattern.pattern_key for pattern in jungle_patterns}

        self.assertIn("jungle_path_toward_win_condition", pattern_keys)
        self.assertIn("jungle_check_lane_priority_before_crossing_river", pattern_keys)
        self.assertNotIn("adc_reset_before_objective", pattern_keys)
        for pattern in jungle_patterns:
            self.assertEqual("jungle", pattern.role)
            self.assertTrue(pattern.cue)
            self.assertTrue(pattern.action)
            self.assertTrue(pattern.success_metric)
            self.assertIn("ranked jungle", pattern.future_evidence_requirement)

    def test_role_champion_analysis_context_is_post_game_and_tenant_scoped__T_L7_UT_003(
        self,
    ) -> None:
        readiness = evaluate_role_expansion_readiness(
            target_role="jungle",
            signals=RoleExpansionReadinessSignals(
                adc_loop_quality_passed=True,
                adc_retention_signal_passed=True,
                adc_willingness_to_pay_signal_passed=True,
            ),
        )
        context = build_role_analysis_context(
            scope=TenantScope(tenant_id="tenant-1", user_id="user-1"),
            source_session_state="published",
            target_role="jungle",
            champion_name="Vi",
            rank_tier="gold",
            requested_modules=("pathing_choice", "win_condition_alignment", "build_rune_fit"),
            readiness_decision=readiness,
            resource_tenant_id="tenant-1",
            resource_user_id="user-1",
        )

        self.assertEqual("jungle", context.target_role)
        self.assertEqual("Vi", context.champion_name)
        self.assertTrue(context.post_game_only)
        self.assertFalse(context.live_coaching_enabled)
        self.assertFalse(context.native_capture_required)
        self.assertIn("jungle_wrong_side_pathing", context.taxonomy_keys)
        self.assertIn("jungle_path_toward_win_condition", context.habit_pattern_keys)

        with self.assertRaises(Layer7RoleExpansionError) as active_error:
            build_role_analysis_context(
                scope=TenantScope(tenant_id="tenant-1", user_id="user-1"),
                source_session_state="active",
                target_role="jungle",
                champion_name="Vi",
                rank_tier="gold",
                requested_modules=("pathing_choice",),
                readiness_decision=readiness,
                resource_tenant_id="tenant-1",
                resource_user_id="user-1",
            )
        self.assertEqual("not_yet_post_game", active_error.exception.violation.error_code)

        with self.assertRaises(Layer7RoleExpansionError) as tenant_error:
            build_role_analysis_context(
                scope=TenantScope(tenant_id="tenant-1", user_id="user-1"),
                source_session_state="published",
                target_role="jungle",
                champion_name="Vi",
                rank_tier="gold",
                requested_modules=("pathing_choice",),
                readiness_decision=readiness,
                resource_tenant_id="tenant-2",
                resource_user_id="user-1",
            )
        self.assertEqual(
            "cross_tenant_access_blocked",
            tenant_error.exception.violation.error_code,
        )

    def test_broader_modules_require_matching_evidence_quality__T_L7_UX_002(self) -> None:
        supported_pathing = validate_role_specific_claim(
            target_role="jungle",
            participant_role="jungle",
            module_key="pathing_choice",
            habit_pattern_key="jungle_path_toward_win_condition",
            evidence=RoleEvidenceSupport(
                support_label="vod_confirmed",
                evidence_scope="replay_world_vod",
                confidence=0.82,
            ),
        )
        unsupported_pathing = validate_role_specific_claim(
            target_role="jungle",
            participant_role="jungle",
            module_key="pathing_choice",
            habit_pattern_key="jungle_path_toward_win_condition",
            evidence=RoleEvidenceSupport(
                support_label="knowledge_based",
                evidence_scope="knowledge",
                confidence=0.9,
            ),
        )
        player_pov_missing = validate_role_specific_claim(
            target_role="adc",
            participant_role="adc",
            module_key="teamfight_positioning",
            habit_pattern_key="adc_reset_before_objective",
            evidence=RoleEvidenceSupport(
                support_label="vod_confirmed",
                evidence_scope="replay_world_vod",
                confidence=0.9,
                player_pov_available=False,
            ),
        )

        self.assertTrue(supported_pathing.ok)
        self.assertFalse(unsupported_pathing.ok)
        self.assertIn(
            "module_evidence_scope_mismatch",
            {error.error_code for error in unsupported_pathing.errors},
        )
        self.assertFalse(player_pov_missing.ok)
        self.assertIn(
            "player_pov_required_for_positioning_claim",
            {error.error_code for error in player_pov_missing.errors},
        )

    def test_l7_vertical_slice_smoke_does_not_enable_later_surfaces__T_L7_E2E_001(
        self,
    ) -> None:
        readiness = evaluate_role_expansion_readiness(
            target_role="jungle",
            signals=RoleExpansionReadinessSignals(
                adc_loop_quality_passed=False,
                adc_retention_signal_passed=False,
                adc_willingness_to_pay_signal_passed=False,
                mvp_scope_override=True,
                override_reason=(
                    "Elias resolved PF7-PF11 on 2026-05-07: execute as current MVP scope."
                ),
            ),
        )
        context = build_role_analysis_context(
            scope=TenantScope(tenant_id="tenant-1", user_id="user-1"),
            source_session_state="post_game_eligible",
            target_role="jungle",
            champion_name="Lee Sin",
            rank_tier="platinum",
            requested_modules=("clear_quality", "pathing_choice", "objective_sequencing"),
            readiness_decision=readiness,
            resource_tenant_id="tenant-1",
            resource_user_id="user-1",
        )
        claim_result = validate_role_specific_claim(
            target_role=context.target_role,
            participant_role="jungle",
            module_key="objective_sequencing",
            habit_pattern_key="jungle_reset_before_spawn_timer",
            evidence=RoleEvidenceSupport(
                support_label="timeline_supported",
                evidence_scope="timeline",
                confidence=0.74,
            ),
        )

        self.assertTrue(claim_result.ok)
        self.assertTrue(context.post_game_only)
        self.assertFalse(context.live_coaching_enabled)
        self.assertFalse(context.native_capture_required)
        self.assertIn("jungle_reset_before_objective", context.taxonomy_keys)
