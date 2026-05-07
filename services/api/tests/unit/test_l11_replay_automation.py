import unittest

import pytest

from app.replay_automation import (
    Layer11ComplianceBoundary,
    Layer11EntryProof,
    MatchVodLinkSignal,
    NativeCaptureAutomationSettings,
    ReplayPostGameFeatureFlag,
    ReplaySegmentWindow,
    SegmentRecordingPlan,
    UploadQueueItem,
    enqueue_automation_upload,
    score_match_to_vod_link,
    validate_full_game_replay_automation,
    validate_layer_11_compliance_boundary,
    validate_layer_11_entry_proof,
    validate_native_capture_automation_settings,
    validate_replay_post_game_feature_flag,
    validate_segment_recording_plan,
)
from app.tenant import TenantScope

pytestmark = [pytest.mark.layer_11, pytest.mark.cc]


class TestLayer11ReplayAutomation(unittest.TestCase):
    def test_entry_proof_requires_prior_render_vod_native_and_pro__T_L11_PERF_001(
        self,
    ) -> None:
        self.assertEqual((), validate_layer_11_entry_proof(valid_entry_proof()))

        errors = validate_layer_11_entry_proof(
            Layer11EntryProof(
                selected_window_rendering_proven=False,
                layer_9_vod_depth_proven=False,
                native_capture_entry_passed=False,
                pro_or_vod_tier=False,
                cost_reliable=True,
                storage_reliable=True,
                patch_compatibility_proven=True,
                alignment_reliable=True,
                policy_approved=True,
                deletion_semantics_proven=True,
                ux_proven=True,
            )
        )

        self.assertEqual("T-L11-PERF-001", errors[0].check_id)
        self.assertEqual("layer_11_entry_proof_incomplete", errors[0].error_code)

    def test_full_game_replay_automation_requires_proven_cost_storage_policy__T_L11_SEC_001(
        self,
    ) -> None:
        self.assertEqual((), validate_full_game_replay_automation(valid_entry_proof()))

        errors = validate_full_game_replay_automation(
            Layer11EntryProof(
                selected_window_rendering_proven=True,
                layer_9_vod_depth_proven=True,
                native_capture_entry_passed=True,
                pro_or_vod_tier=True,
                cost_reliable=False,
                storage_reliable=False,
                patch_compatibility_proven=False,
                alignment_reliable=False,
                policy_approved=False,
                deletion_semantics_proven=False,
                ux_proven=False,
            )
        )

        self.assertEqual("T-L11-SEC-001", errors[0].check_id)
        self.assertEqual("full_game_replay_render", errors[0].blocked_resource)

    def test_native_capture_settings_and_replay_folder_consent__T_L11_PERF_002_SEC_002(
        self,
    ) -> None:
        settings = valid_settings()

        self.assertEqual((), validate_native_capture_automation_settings(settings))

        errors = validate_native_capture_automation_settings(
            NativeCaptureAutomationSettings(
                tier="pro",
                replay_folder_detection_enabled=True,
                configured_replay_folders=(),
                explicit_replay_folder_consent=False,
                auto_record_enabled=True,
                auto_upload_enabled=True,
                auto_record_consent=True,
                auto_upload_consent=True,
                post_game_feature_flag_enabled=True,
                broad_folder_scan_enabled=True,
            )
        )
        error_codes = {error.error_code for error in errors}
        self.assertIn("replay_folder_detection_requires_explicit_consent", error_codes)
        self.assertIn("broad_replay_folder_scan_forbidden", error_codes)

    def test_segment_recording_requires_post_game_windows__T_L11_UT_001(self) -> None:
        plan = valid_segment_plan()

        self.assertEqual((), validate_segment_recording_plan(plan, valid_entry_proof()))

        errors = validate_segment_recording_plan(
            SegmentRecordingPlan(
                source_session_state="capturing_in_game",
                match_id="match-1",
                full_game_replay=False,
                windows=(ReplaySegmentWindow("seg-1", 100, 140, "dragon fight"),),
                render_worker_profile="standard",
                cost_budget_minutes=5,
            ),
            valid_entry_proof(),
        )
        self.assertEqual("not_yet_post_game", errors[0].error_code)

    def test_upload_queue_is_idempotent_tenant_scoped_and_post_game__T_L11_IT_001_003(
        self,
    ) -> None:
        item = valid_upload_item()
        decision = enqueue_automation_upload(
            tenant_scope=TenantScope("tenant-1", "user-1"),
            item=item,
        )
        duplicate = enqueue_automation_upload(
            tenant_scope=TenantScope("tenant-1", "user-1"),
            item=item,
            duplicate=True,
        )
        active = enqueue_automation_upload(
            tenant_scope=TenantScope("tenant-1", "user-1"),
            item=valid_upload_item(source_session_state="active"),
        )

        self.assertEqual("accepted_post_game", decision.upload_state)
        self.assertTrue(decision.analysis_enqueued)
        self.assertEqual(decision.idempotency_key, duplicate.idempotency_key)
        self.assertEqual("duplicate", duplicate.upload_state)
        self.assertEqual("queued_locally", active.upload_state)
        self.assertFalse(active.analysis_enqueued)

    def test_upload_queue_blocks_deleted_sources_and_secret_payloads__T_L11_CC_002_004(
        self,
    ) -> None:
        decision = enqueue_automation_upload(
            tenant_scope=TenantScope("tenant-1", "user-1"),
            item=valid_upload_item(
                source_deleted_at="2026-05-07T00:00:00Z",
                contains_secret=True,
            ),
        )

        self.assertEqual("blocked", decision.upload_state)
        self.assertEqual(
            {"deleted_source_upload_blocked", "upload_item_contains_secret"},
            {row["error_code"] for row in decision.quality_checks},
        )

    def test_match_to_vod_linking_scores_match_evidence__T_L11_UT_002(self) -> None:
        linked = score_match_to_vod_link(
            MatchVodLinkSignal(
                puuid_match=True,
                match_id_match=True,
                observed_start_end_match=True,
                duration_match=True,
                patch_match=True,
                replay_checksum_match=True,
            )
        )
        weak = score_match_to_vod_link(
            MatchVodLinkSignal(
                puuid_match=True,
                match_id_match=False,
                observed_start_end_match=False,
                duration_match=False,
                patch_match=False,
                replay_checksum_match=False,
            )
        )

        self.assertTrue(linked.matched)
        self.assertFalse(weak.matched)

    def test_post_game_replay_feature_flag__T_L11_IT_002(self) -> None:
        flag = ReplayPostGameFeatureFlag(
            flag_key="full_replay_automation",
            enabled=True,
            pro_only=True,
            post_game_only=True,
        )

        self.assertEqual((), validate_replay_post_game_feature_flag(flag))

        with self.assertRaises(ValueError):
            ReplayPostGameFeatureFlag(
                flag_key="bad",
                enabled=True,
                pro_only=False,
                post_game_only=True,
            )

    def test_auto_record_and_auto_upload_require_separate_consent__T_L11_SEC_003(
        self,
    ) -> None:
        errors = validate_native_capture_automation_settings(
            NativeCaptureAutomationSettings(
                tier="pro",
                replay_folder_detection_enabled=True,
                configured_replay_folders=("/Users/player/Replays",),
                explicit_replay_folder_consent=True,
                auto_record_enabled=True,
                auto_upload_enabled=True,
                auto_record_consent=False,
                auto_upload_consent=False,
                post_game_feature_flag_enabled=True,
            )
        )

        self.assertEqual(
            {"auto_record_consent_missing", "auto_upload_consent_missing"},
            {error.error_code for error in errors},
        )

    def test_l11_compliance_boundary_rows__T_L11_CC_001_to_010(self) -> None:
        self.assertEqual((), validate_layer_11_compliance_boundary(Layer11ComplianceBoundary()))

        broken = Layer11ComplianceBoundary(
            post_game_only=False,
            no_client_side_secrets=False,
            tenant_isolation_before_queueing=False,
            deletion_aware_before_upload_analysis=False,
            manual_preview_durable_features_blocked=False,
            active_match_lockout_before_analysis=False,
            evidence_spine_required=False,
            canonical_support_labels_only=False,
            quality_gates_block_publication=False,
            replay_world_vod_not_player_pov=False,
        )
        rows = validate_layer_11_compliance_boundary(broken)

        self.assertEqual(
            {
                "T-L11-CC-001",
                "T-L11-CC-002",
                "T-L11-CC-003",
                "T-L11-CC-004",
                "T-L11-CC-005",
                "T-L11-CC-006",
                "T-L11-CC-007",
                "T-L11-CC-008",
                "T-L11-CC-009",
                "T-L11-CC-010",
            },
            {row.check_id for row in rows},
        )

    def test_l11_vertical_slice_smoke__T_L11_E2E_001(self) -> None:
        proof = valid_entry_proof()
        settings = valid_settings()
        segment_plan = valid_segment_plan(full_game_replay=True)
        upload_decision = enqueue_automation_upload(
            tenant_scope=TenantScope("tenant-1", "user-1"),
            item=valid_upload_item(),
        )
        link = score_match_to_vod_link(
            MatchVodLinkSignal(
                puuid_match=True,
                match_id_match=True,
                observed_start_end_match=True,
                duration_match=True,
                patch_match=True,
                replay_checksum_match=True,
            )
        )

        self.assertEqual((), validate_layer_11_entry_proof(proof))
        self.assertEqual((), validate_native_capture_automation_settings(settings))
        self.assertEqual((), validate_segment_recording_plan(segment_plan, proof))
        self.assertEqual("accepted_post_game", upload_decision.upload_state)
        self.assertTrue(link.matched)


def valid_entry_proof() -> Layer11EntryProof:
    return Layer11EntryProof(
        selected_window_rendering_proven=True,
        layer_9_vod_depth_proven=True,
        native_capture_entry_passed=True,
        pro_or_vod_tier=True,
        cost_reliable=True,
        storage_reliable=True,
        patch_compatibility_proven=True,
        alignment_reliable=True,
        policy_approved=True,
        deletion_semantics_proven=True,
        ux_proven=True,
    )


def valid_settings() -> NativeCaptureAutomationSettings:
    return NativeCaptureAutomationSettings(
        tier="pro",
        replay_folder_detection_enabled=True,
        configured_replay_folders=("/Users/player/Replays",),
        explicit_replay_folder_consent=True,
        auto_record_enabled=True,
        auto_upload_enabled=True,
        auto_record_consent=True,
        auto_upload_consent=True,
        post_game_feature_flag_enabled=True,
    )


def valid_segment_plan(*, full_game_replay: bool = False) -> SegmentRecordingPlan:
    return SegmentRecordingPlan(
        source_session_state="published",
        match_id="match-1",
        full_game_replay=full_game_replay,
        windows=(ReplaySegmentWindow("seg-1", 100, 140, "dragon fight"),),
        render_worker_profile="standard",
        cost_budget_minutes=10,
    )


def valid_upload_item(
    *,
    source_session_state: str = "published",
    source_deleted_at: str | None = None,
    contains_secret: bool = False,
) -> UploadQueueItem:
    return UploadQueueItem(
        tenant_id="tenant-1",
        user_id="user-1",
        resource_tenant_id="tenant-1",
        resource_user_id="user-1",
        source_session_state=source_session_state,
        client_session_id="client-1",
        match_id="match-1",
        checksum_sha256="abc123",
        auto_upload_consent=True,
        source_deleted_at=source_deleted_at,
        contains_secret=contains_secret,
    )
