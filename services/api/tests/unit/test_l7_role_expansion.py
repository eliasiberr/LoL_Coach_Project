import unittest

import pytest

from app.role_expansion import (
    COACHING_DEPTH_BY_RANK_BAND,
    SUPPORTED_LAYER_7_ROLES,
    Layer7RoleExpansionError,
    RoleEvidenceSupport,
    RoleExpansionReadinessSignals,
    RoleKey,
    build_role_analysis_context,
    evaluate_role_expansion_readiness,
    habit_patterns_for_role,
    taxonomy_for_role,
    validate_role_specific_claim,
)
from app.tenant import TenantScope

pytestmark = [pytest.mark.layer_7, pytest.mark.cc]


class TestLayer7RoleExpansion(unittest.TestCase):
    def test_readiness_gate_allows_authorized_mvp_roles__T_L7_SEC_001(
        self,
    ) -> None:
        for role in SUPPORTED_LAYER_7_ROLES:
            allowed = evaluate_role_expansion_readiness(
                target_role=role,
                signals=RoleExpansionReadinessSignals(),
            )
            self.assertTrue(allowed.allowed)
            self.assertEqual("T-L7-SEC-001", allowed.check_id)
            self.assertEqual((), allowed.blocking_reasons)
            self.assertIn("top, jungle, mid, ADC, and support", allowed.audit_reason)

    def test_readiness_gate_requires_auditable_all_role_authorization__T_L7_SEC_001(
        self,
    ) -> None:
        blocked = evaluate_role_expansion_readiness(
            target_role="support",
            signals=RoleExpansionReadinessSignals(
                role_rank_mvp_authorized=True,
                authorization_reason=" ",
            ),
        )
        self.assertFalse(blocked.allowed)
        self.assertEqual("T-L7-SEC-001", blocked.check_id)
        self.assertIn("role_rank_mvp_authorization_missing", blocked.blocking_reasons)

    def test_all_role_reviewed_moment_taxonomies_are_available__T_L7_UX_001(self) -> None:
        expected_keys_by_role: dict[RoleKey, set[str]] = {
            "top": {
                "top_wave_crash_freeze_bounce_reset_tempo",
                "top_matchup_trade_cooldown_window",
                "top_side_lane_pressure_objective_timing",
                "top_teleport_flank_frontline_peel_responsibility",
            },
            "jungle": {
                "jungle_clear_camp_tempo_recall",
                "jungle_lane_state_gank_cover_dive_countergank_invade",
                "jungle_objective_crossmap_farm_tradeoff",
                "jungle_vision_tracking_hidden_information_boundary",
            },
            "mid": {
                "mid_wave_priority_crash_roam_or_hold",
                "mid_river_objective_jungle_entrance_skirmish",
                "mid_matchup_cooldown_trade_punish",
                "mid_recall_side_lane_information_responsibility",
            },
            "adc": {
                "adc_farm_retention_cs_reset_item_spike",
                "adc_lane_trade_support_sync_threat_respect",
                "adc_teamfight_spacing_damage_target_threat",
                "adc_front_to_back_angle_survival_patience",
            },
            "support": {
                "support_lane_pressure_trading_recall_sync",
                "support_roam_hover_shadow_cost",
                "support_vision_denial_objective_ward_timing",
                "support_engage_disengage_peel_spacing_target",
            },
        }
        for role, expected_keys in expected_keys_by_role.items():
            taxonomy = taxonomy_for_role(role)
            taxonomy_keys = {item.taxonomy_key for item in taxonomy}

            self.assertGreaterEqual(len(taxonomy), 4)
            self.assertGreaterEqual(taxonomy_keys, expected_keys)
            for item in taxonomy:
                self.assertEqual(role, item.role)
                self.assertGreater(len(item.primary_evidence_scopes), 0)
                self.assertGreater(len(item.supported_habit_pattern_keys), 0)
                self.assertGreater(len(item.rank_calibration_notes), 0)
                self.assertGreater(len(item.positive_behavior_patterns), 0)

    def test_jungle_reviewed_moment_taxonomy_is_available__T_L7_UX_001(self) -> None:
        jungle_taxonomy = taxonomy_for_role("jungle")
        taxonomy_keys = {item.taxonomy_key for item in jungle_taxonomy}
        module_keys = {item.module_key for item in jungle_taxonomy}

        self.assertIn("jungle_clear_camp_tempo_recall", taxonomy_keys)
        self.assertIn("jungle_objective_crossmap_farm_tradeoff", taxonomy_keys)
        self.assertIn("jungle_vision_tracking_hidden_information_boundary", taxonomy_keys)
        self.assertIn("pathing_choice", module_keys)
        self.assertIn("objective_sequencing", module_keys)
        for item in jungle_taxonomy:
            self.assertEqual("jungle", item.role)
            self.assertGreater(len(item.primary_evidence_scopes), 0)
            self.assertGreater(len(item.supported_habit_pattern_keys), 0)
            self.assertGreater(len(item.rank_calibration_notes), 0)
            self.assertGreater(len(item.positive_behavior_patterns), 0)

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
        expected_role_fragments: dict[RoleKey, str] = {
            "top": "ranked top",
            "jungle": "ranked jungle",
            "mid": "ranked mid",
            "adc": "ranked ADC",
            "support": "ranked support",
        }
        for role, expected_fragment in expected_role_fragments.items():
            patterns = habit_patterns_for_role(role)

            self.assertGreater(len(patterns), 0)
            for pattern in patterns:
                self.assertEqual(role, pattern.role)
                self.assertTrue(pattern.cue)
                self.assertTrue(pattern.action)
                self.assertTrue(pattern.success_metric)
                self.assertIn(expected_fragment, pattern.future_evidence_requirement)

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
            signals=RoleExpansionReadinessSignals(),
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
        self.assertEqual("gold_platinum_emerald", context.rank_band)
        self.assertEqual("moderate_role_pattern_specificity", context.coaching_depth)
        self.assertEqual("verified_riot_ranked_tier", context.rank_context_source)
        self.assertTrue(context.verified_account_features_allowed)
        self.assertEqual(
            COACHING_DEPTH_BY_RANK_BAND["gold_platinum_emerald"].model_context,
            context.coaching_depth_profile.model_context,
        )
        self.assertTrue(context.post_game_only)
        self.assertFalse(context.live_coaching_enabled)
        self.assertFalse(context.native_capture_required)
        self.assertIn("jungle_lane_state_gank_cover_dive_countergank_invade", context.taxonomy_keys)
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
            signals=RoleExpansionReadinessSignals(),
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
        self.assertEqual("gold_platinum_emerald", context.rank_band)
        self.assertIn("jungle_objective_crossmap_farm_tradeoff", context.taxonomy_keys)

    def test_rank_band_calibration_covers_low_mid_high_and_elite__T_L7_UT_004(self) -> None:
        expected = {
            "bronze": ("iron_bronze_silver", "single_fundamental_plain_language"),
            "emerald": ("gold_platinum_emerald", "moderate_role_pattern_specificity"),
            "master": ("diamond_master", "high_precision_tempo_information_execution"),
            "challenger": (
                "grandmaster_challenger",
                "intricate_evidence_backed_decision_tree",
            ),
        }
        for rank_tier, (rank_band, coaching_depth) in expected.items():
            readiness = evaluate_role_expansion_readiness(
                target_role="top",
                signals=RoleExpansionReadinessSignals(),
            )
            context = build_role_analysis_context(
                scope=TenantScope(tenant_id="tenant-1", user_id="user-1"),
                source_session_state="post_game_eligible",
                target_role="top",
                champion_name="Ornn",
                rank_tier=rank_tier,
                requested_modules=("objective_sequencing", "build_rune_fit"),
                readiness_decision=readiness,
                resource_tenant_id="tenant-1",
                resource_user_id="user-1",
            )

            self.assertEqual(rank_band, context.rank_band)
            self.assertEqual(coaching_depth, context.coaching_depth)
            self.assertEqual(coaching_depth, context.coaching_depth_profile.profile_key)
            self.assertTrue(context.coaching_depth_profile.candidate_selection)
            self.assertTrue(context.coaching_depth_profile.validation)
            self.assertTrue(context.coaching_depth_profile.final_prose)
            self.assertTrue(context.coaching_depth_profile.habit_matching)

        with self.assertRaises(Layer7RoleExpansionError) as rank_error:
            build_role_analysis_context(
                scope=TenantScope(tenant_id="tenant-1", user_id="user-1"),
                source_session_state="post_game_eligible",
                target_role="top",
                champion_name="Ornn",
                rank_tier="unranked",
                requested_modules=("objective_sequencing",),
                readiness_decision=evaluate_role_expansion_readiness(
                    target_role="top",
                    signals=RoleExpansionReadinessSignals(),
                ),
                resource_tenant_id="tenant-1",
                resource_user_id="user-1",
            )
        self.assertEqual("unsupported_rank_tier", rank_error.exception.violation.error_code)

    def test_unknown_and_user_declared_rank_contexts_are_limited__T_L7_UT_004(self) -> None:
        readiness = evaluate_role_expansion_readiness(
            target_role="support",
            signals=RoleExpansionReadinessSignals(),
        )
        unknown = build_role_analysis_context(
            scope=TenantScope(tenant_id="tenant-1", user_id="user-1"),
            source_session_state="post_game_eligible",
            target_role="support",
            champion_name="Rakan",
            rank_tier=None,
            rank_context_source="unknown",
            requested_modules=("objective_sequencing", "lane_priority_read"),
            readiness_decision=readiness,
            resource_tenant_id="tenant-1",
            resource_user_id="user-1",
        )
        user_declared = build_role_analysis_context(
            scope=TenantScope(tenant_id="tenant-1", user_id="user-1"),
            source_session_state="post_game_eligible",
            target_role="support",
            champion_name="Rakan",
            rank_tier="diamond",
            rank_context_source="user_declared_unverified",
            requested_modules=("objective_sequencing", "lane_priority_read"),
            readiness_decision=readiness,
            resource_tenant_id="tenant-1",
            resource_user_id="user-1",
        )

        self.assertEqual("unknown", unknown.rank_context_source)
        self.assertEqual("gold_platinum_emerald", unknown.rank_band)
        self.assertEqual("moderate_role_pattern_specificity", unknown.coaching_depth)
        self.assertFalse(unknown.verified_account_features_allowed)
        unknown_rank_source_limit = unknown.rank_source_limit
        if unknown_rank_source_limit is None:
            self.fail("Unknown rank context must carry a visible source limit.")
        self.assertIn("Rank is unknown", unknown_rank_source_limit)
        self.assertEqual("user_declared_unverified", user_declared.rank_context_source)
        self.assertEqual("diamond_master", user_declared.rank_band)
        self.assertFalse(user_declared.verified_account_features_allowed)
        user_declared_rank_source_limit = user_declared.rank_source_limit
        if user_declared_rank_source_limit is None:
            self.fail("User-declared rank context must carry a visible source limit.")
        self.assertIn("user-declared", user_declared_rank_source_limit)
