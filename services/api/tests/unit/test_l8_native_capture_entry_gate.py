import unittest
from pathlib import Path

import pytest

from app.native_capture import (
    LAYER_8_ENTRY_CRITERIA_IDS,
    LAYER_8_READINESS_MANIFEST_VERSION,
    ActiveCaptureStatusSurface,
    DevicePairingTokenPolicy,
    DeviceRegistrationPolicy,
    Layer8CoreBoundaryReview,
    Layer8NativeCaptureError,
    Layer8ReadinessCriterion,
    LiveClientDataRecord,
    LocalEventLogBatch,
    LocalLogPrivacyPolicy,
    LocalLogReportEnrichment,
    MatchLinkSignal,
    NativeCaptureLayerPolicy,
    NativeUploadPolicy,
    NativeUploadToken,
    assert_l8_post_game_operation,
    assert_live_client_record_quarantined,
    build_layer_8_readiness_manifest,
    evaluate_native_upload_policy,
    local_log_idempotency_key,
    score_match_link,
    validate_active_capture_status_surface,
    validate_device_pairing_token_policy,
    validate_device_registration_policy,
    validate_layer_8_core_boundary_review,
    validate_layer_8_readiness_manifest,
    validate_local_event_log_batch,
    validate_local_log_privacy_policy,
    validate_local_log_report_enrichment,
    validate_native_capture_layer_policy,
    validate_native_upload_token,
)
from app.tenant import TenantScope

pytestmark = [pytest.mark.layer_8, pytest.mark.cc]

REPO_ROOT = Path(__file__).resolve().parents[4]
READINESS_MANIFEST_PATH = REPO_ROOT / "tests/shared/manifests/layer_8_readiness.yaml"


def passing_readiness_criteria() -> tuple[Layer8ReadinessCriterion, ...]:
    descriptions = {
        "FR-§16-L8-017": "Web app can import matches.",
        "FR-§16-L8-018": "Web app can generate evidence-backed Coach Cards.",
        "FR-§16-L8-019": "Replay-rendered reviewed-moment VOD has repeat demand.",
        "FR-§16-L8-020": "Users cite local evidence/capture friction as a blocker.",
        "FR-§16-L8-021": "Mistake memory is useful enough for better local timing.",
        "FR-§16-L8-022": "Local logging materially improves top findings.",
        "FR-§16-L8-023": "Native post-game state machine is implemented and tested.",
        "FR-§16-L8-024": "Backend rejects active or unfinalized coaching operations.",
        "FR-§16-L8-025": "Active-match UI reviewed for forbidden live UX.",
    }
    return tuple(
        Layer8ReadinessCriterion(
            criterion_id=criterion_id,
            test_id="T-L8-PERF-900",
            description=descriptions[criterion_id],
            passed=True,
            evidence=f"contract:{criterion_id}",
        )
        for criterion_id in LAYER_8_ENTRY_CRITERIA_IDS
    )


class TestLayer8NativeCaptureEntryGate(unittest.TestCase):
    def test_readiness_manifest_requires_all_nine_entry_criteria__T_L8_PERF_900(
        self,
    ) -> None:
        manifest = build_layer_8_readiness_manifest(passing_readiness_criteria())
        self.assertEqual(LAYER_8_READINESS_MANIFEST_VERSION, manifest.schema_version)
        self.assertTrue(manifest.ready_for_layer_8)
        self.assertEqual((), validate_layer_8_readiness_manifest(manifest))
        self.assertEqual(9, len(manifest.criteria))

        blocked_manifest = build_layer_8_readiness_manifest(
            (
                *passing_readiness_criteria()[:3],
                Layer8ReadinessCriterion(
                    criterion_id="FR-§16-L8-020",
                    test_id="T-L8-UX-004",
                    description="Users cite local evidence/capture friction as a blocker.",
                    passed=False,
                    evidence="operator_review_missing",
                ),
                *passing_readiness_criteria()[4:],
            )
        )
        errors = validate_layer_8_readiness_manifest(blocked_manifest)
        self.assertFalse(blocked_manifest.ready_for_layer_8)
        self.assertEqual("T-L8-PERF-900", errors[0].check_id)
        self.assertEqual("FR-§16-L8-020", blocked_manifest.blocking_criteria[0])

    def test_readiness_manifest_file_records_the_meta_gate__T_L8_PERF_900(
        self,
    ) -> None:
        manifest_text = READINESS_MANIFEST_PATH.read_text(encoding="utf-8")

        self.assertIn("schema_version: l8.readiness.v1", manifest_text)
        self.assertIn("ready_for_layer_8: true", manifest_text)
        for criterion_id in LAYER_8_ENTRY_CRITERIA_IDS:
            self.assertIn(f"criterion_id: {criterion_id}", manifest_text)

    def test_active_capture_ui_is_operational_status_only__T_L8_CC_001_to_010(
        self,
    ) -> None:
        allowed = ActiveCaptureStatusSurface(
            game_detected=True,
            logging_active=True,
            recording_active=False,
            local_storage_state="healthy",
            upload_pending=True,
            privacy_controls_available=True,
            stop_capture_available=True,
            analysis_after_match_message="Analysis will be ready after match.",
        )
        forbidden = ActiveCaptureStatusSurface(
            game_detected=True,
            logging_active=True,
            recording_active=True,
            local_storage_state="healthy",
            upload_pending=True,
            privacy_controls_available=False,
            stop_capture_available=False,
            analysis_after_match_message="Go dragon now.",
            extra_fields=("live_stats", "coach_chat", "objective_timer", "experimental_meter"),
        )

        self.assertEqual((), validate_active_capture_status_surface(allowed))
        errors = validate_active_capture_status_surface(forbidden)
        error_codes = {error.error_code for error in errors}
        self.assertIn("forbidden_live_capture_ui_field", error_codes)
        self.assertIn("unreviewed_live_capture_ui_field", error_codes)
        self.assertIn("missing_post_game_analysis_copy", error_codes)
        self.assertIn("missing_privacy_or_stop_controls", error_codes)

    def test_live_client_data_stays_quarantined_until_post_game__T_L8_CC_003(
        self,
    ) -> None:
        active_record = LiveClientDataRecord(
            tenant_id="tenant-1",
            user_id="user-1",
            client_session_id="client-session-1",
            source_session_state="capturing_in_game",
            payload_fields=("game_clock", "items", "events"),
            quarantined=True,
        )
        assert_live_client_record_quarantined(active_record)

        with self.assertRaises(Layer8NativeCaptureError) as error:
            assert_live_client_record_quarantined(
                LiveClientDataRecord(
                    tenant_id="tenant-1",
                    user_id="user-1",
                    client_session_id="client-session-1",
                    source_session_state="active",
                    payload_fields=("game_clock",),
                    quarantined=False,
                )
            )
        self.assertEqual("live_client_data_not_quarantined", error.exception.violation.error_code)

    def test_l8_backend_rejects_active_or_unfinalized_operations__T_L8_UT_024(
        self,
    ) -> None:
        assert_l8_post_game_operation("post_game_eligible", operation="local_log_report_revision")
        assert_l8_post_game_operation("published", operation="local_log_report_revision")

        with self.assertRaises(Layer8NativeCaptureError) as error:
            assert_l8_post_game_operation("capturing_in_game", operation="chat_retrieval")
        self.assertEqual("not_yet_post_game", error.exception.violation.error_code)
        self.assertEqual("chat_retrieval", error.exception.violation.blocked_resource)

    def test_local_log_privacy_controls_and_configured_folder_only_access__T_L8_SEC_001_to_004(
        self,
    ) -> None:
        allowed = LocalLogPrivacyPolicy(
            collected_fields=("game_clock", "items", "abilities", "scores", "events"),
            configured_folder_refs=("configured-replay-folder",),
            broad_filesystem_scanning=False,
            encrypted_at_rest=True,
            local_delete_controls=True,
            uninstall_delete_local_data=True,
        )
        forbidden = LocalLogPrivacyPolicy(
            collected_fields=("game_clock", "chat_logs", "keystrokes", "riot_api_key"),
            configured_folder_refs=(),
            broad_filesystem_scanning=True,
            encrypted_at_rest=False,
            local_delete_controls=False,
            uninstall_delete_local_data=False,
        )

        self.assertEqual((), validate_local_log_privacy_policy(allowed))
        error_codes = {error.error_code for error in validate_local_log_privacy_policy(forbidden)}
        self.assertIn("prohibited_local_log_field", error_codes)
        self.assertIn("broad_file_scanning_forbidden", error_codes)
        self.assertIn("local_log_protection_missing", error_codes)
        self.assertIn("uninstall_delete_local_data_missing", error_codes)

    def test_local_log_upload_is_post_game_opt_in_idempotent_and_revision_safe__T_L8_IT_001_to_005(
        self,
    ) -> None:
        scope = TenantScope(tenant_id="tenant-1", user_id="user-1")
        active_decision = evaluate_native_upload_policy(
            scope=scope,
            resource_tenant_id="tenant-1",
            resource_user_id="user-1",
            policy=NativeUploadPolicy(
                auto_record_enabled=True,
                auto_upload_enabled=True,
                upload_opt_in=True,
                source_session_state="active",
                client_session_id="client-session-1",
                batch_index=1,
                checksum_sha256="a" * 64,
            ),
        )
        self.assertEqual("queued_locally", active_decision.upload_state)
        self.assertFalse(active_decision.enqueue_report_revision)

        late_decision = evaluate_native_upload_policy(
            scope=scope,
            resource_tenant_id="tenant-1",
            resource_user_id="user-1",
            policy=NativeUploadPolicy(
                auto_record_enabled=True,
                auto_upload_enabled=True,
                upload_opt_in=True,
                source_session_state="published",
                client_session_id="client-session-1",
                batch_index=1,
                checksum_sha256="a" * 64,
            ),
            late_matched=True,
        )
        self.assertEqual("late_matched", late_decision.upload_state)
        self.assertTrue(late_decision.enqueue_report_revision)
        self.assertEqual("local_log_supported", late_decision.support_label)
        self.assertFalse(late_decision.mutate_published_report)
        self.assertEqual(
            local_log_idempotency_key(
                tenant_id="tenant-1",
                user_id="user-1",
                client_session_id="client-session-1",
                batch_index=1,
                checksum_sha256="a" * 64,
            ),
            late_decision.idempotency_key,
        )

        with self.assertRaises(Layer8NativeCaptureError):
            evaluate_native_upload_policy(
                scope=scope,
                resource_tenant_id="tenant-1",
                resource_user_id="user-1",
                policy=NativeUploadPolicy(
                    auto_record_enabled=False,
                    auto_upload_enabled=True,
                    upload_opt_in=True,
                    source_session_state="published",
                    client_session_id="client-session-1",
                    batch_index=1,
                    checksum_sha256="a" * 64,
                ),
            )

    def test_native_tokens_are_short_lived_scoped_revocable_and_secret_free__T_L8_CC_011_to_013(
        self,
    ) -> None:
        upload_token = NativeUploadToken(
            tenant_id="tenant-1",
            user_id="user-1",
            device_id="device-1",
            ttl_seconds=300,
            scopes=("local_log_upload",),
        )
        pairing_policy = DevicePairingTokenPolicy(
            device_id="device-1",
            scopes=("device_pairing",),
            revocable=True,
            rotated_at_login=True,
            ttl_seconds=3600,
            signed_update_required=True,
        )
        self.assertEqual((), validate_native_upload_token(upload_token))
        self.assertEqual((), validate_device_pairing_token_policy(pairing_policy))

        bad_token_errors = validate_native_upload_token(
            NativeUploadToken(
                tenant_id="tenant-1",
                user_id="user-1",
                device_id="device-1",
                ttl_seconds=3600,
                scopes=(),
                contains_riot_api_key=True,
                contains_server_secret=True,
            )
        )
        self.assertIn(
            "native_token_secret_exposure",
            {error.error_code for error in bad_token_errors},
        )

        bad_pairing_errors = validate_device_pairing_token_policy(
            DevicePairingTokenPolicy(
                device_id="device-1",
                scopes=(),
                revocable=False,
                rotated_at_login=False,
                ttl_seconds=0,
                signed_update_required=False,
            )
        )
        self.assertIn(
            "device_pairing_token_not_revocable_scoped_rotated",
            {error.error_code for error in bad_pairing_errors},
        )
        self.assertIn(
            "signed_native_update_required",
            {error.error_code for error in bad_pairing_errors},
        )

    def test_match_linking_is_confidence_scored__T_L8_UX_001(self) -> None:
        strong = score_match_link(
            MatchLinkSignal(
                puuid_match=True,
                observed_start_end_match=True,
                duration_match=True,
                champion_match=True,
                role_match=True,
                platform_region_match=True,
            )
        )
        weak = score_match_link(
            MatchLinkSignal(
                puuid_match=False,
                observed_start_end_match=True,
                duration_match=False,
                champion_match=False,
                role_match=False,
                platform_region_match=True,
            )
        )

        self.assertTrue(strong.matched)
        self.assertGreaterEqual(strong.confidence, 0.75)
        self.assertFalse(weak.matched)
        self.assertLess(weak.confidence, 0.75)

    def test_native_capture_stays_optional_and_entry_justified__T_L8_UX_002(
        self,
    ) -> None:
        allowed = NativeCaptureLayerPolicy(
            web_replay_flow_supported_without_native=True,
            entry_criteria_ready=True,
            local_capture_justified=True,
        )
        forbidden = NativeCaptureLayerPolicy(
            web_replay_flow_supported_without_native=False,
            entry_criteria_ready=False,
            local_capture_justified=False,
            enables_later_layer_capabilities=True,
        )

        self.assertEqual((), validate_native_capture_layer_policy(allowed))
        error_codes = {
            error.error_code for error in validate_native_capture_layer_policy(forbidden)
        }
        self.assertIn("native_capture_required_for_web_replay_flow", error_codes)
        self.assertIn("native_capture_not_justified_by_entry_criteria", error_codes)
        self.assertIn("later_layer_capability_enabled_at_l8", error_codes)

    def test_device_registration_requires_web_login_and_scoped_tokens__T_L8_PERF_006(
        self,
    ) -> None:
        policy = DeviceRegistrationPolicy(
            web_login_verified=True,
            device_id="device-1",
            pairing_policy=DevicePairingTokenPolicy(
                device_id="device-1",
                scopes=("device_pairing",),
                revocable=True,
                rotated_at_login=True,
                ttl_seconds=3600,
                signed_update_required=True,
            ),
            upload_token=NativeUploadToken(
                tenant_id="tenant-1",
                user_id="user-1",
                device_id="device-1",
                ttl_seconds=300,
                scopes=("local_log_upload",),
            ),
        )
        self.assertEqual((), validate_device_registration_policy(policy))

        invalid = DeviceRegistrationPolicy(
            web_login_verified=False,
            device_id="device-1",
            pairing_policy=DevicePairingTokenPolicy(
                device_id="other-device",
                scopes=("device_pairing",),
                revocable=True,
                rotated_at_login=True,
                ttl_seconds=3600,
                signed_update_required=True,
            ),
            upload_token=NativeUploadToken(
                tenant_id="tenant-1",
                user_id="user-1",
                device_id="other-device",
                ttl_seconds=300,
                scopes=("local_log_upload",),
            ),
        )
        error_codes = {error.error_code for error in validate_device_registration_policy(invalid)}
        self.assertIn("device_registration_requires_web_login", error_codes)
        self.assertIn("device_pairing_token_device_mismatch", error_codes)
        self.assertIn("upload_token_device_mismatch", error_codes)

    def test_local_event_log_and_enrichment_contract__T_L8_UT_016_to_018(
        self,
    ) -> None:
        allowed_batch = LocalEventLogBatch(
            source_session_state="capturing_in_game",
            game_detected=True,
            live_client_polling_enabled=True,
            client_session_id="client-session-1",
            batch_index=1,
            checksum_sha256="a" * 64,
            event_fields=(
                "game_clock",
                "active_player_stats",
                "items",
                "abilities",
                "scores",
                "events",
            ),
        )
        self.assertEqual((), validate_local_event_log_batch(allowed_batch))

        invalid_batch = LocalEventLogBatch(
            source_session_state="published",
            game_detected=False,
            live_client_polling_enabled=False,
            client_session_id="",
            batch_index=1,
            checksum_sha256="a" * 64,
            event_fields=("game_clock", "chat_logs"),
            includes_tactical_prompt=True,
            contains_secret=True,
        )
        error_codes = {error.error_code for error in validate_local_event_log_batch(invalid_batch)}
        self.assertIn("local_game_detection_missing", error_codes)
        self.assertIn("live_client_polling_contract_missing", error_codes)
        self.assertIn("local_event_log_field_not_allowed", error_codes)
        self.assertIn("local_event_log_contains_live_prompt", error_codes)
        self.assertIn("native_local_event_secret_exposure", error_codes)

        enrichment = LocalLogReportEnrichment(
            source_session_state="published",
            support_label="local_log_supported",
            uses_evidence_spine=True,
            enqueue_report_revision=True,
        )
        self.assertEqual((), validate_local_log_report_enrichment(enrichment))

        invalid_enrichment = LocalLogReportEnrichment(
            source_session_state="capturing_in_game",
            support_label="timeline_supported",
            uses_evidence_spine=False,
            enqueue_report_revision=False,
            mutates_published_report=True,
        )
        error_codes = {
            error.error_code for error in validate_local_log_report_enrichment(invalid_enrichment)
        }
        self.assertIn("not_yet_post_game", error_codes)
        self.assertIn("local_log_enrichment_support_label_invalid", error_codes)
        self.assertIn("local_log_enrichment_missing_evidence_spine", error_codes)
        self.assertIn("local_log_enrichment_revision_policy_invalid", error_codes)

    def test_l8_core_boundaries_emit_quality_rows__T_L8_CC_018_to_027(
        self,
    ) -> None:
        passing = Layer8CoreBoundaryReview(
            post_game_only=True,
            secrets_server_side_only=True,
            tenant_scoped=True,
            deletion_aware=True,
            manual_preview_durable_features_blocked=True,
            active_match_service_lockout=True,
            evidence_spine_required=True,
            canonical_support_labels_only=True,
            quality_gates_block_publication=True,
            replay_world_vod_not_player_pov=True,
        )
        self.assertEqual((), validate_layer_8_core_boundary_review(passing))

        failing = Layer8CoreBoundaryReview(
            post_game_only=False,
            secrets_server_side_only=False,
            tenant_scoped=False,
            deletion_aware=False,
            manual_preview_durable_features_blocked=False,
            active_match_service_lockout=False,
            evidence_spine_required=False,
            canonical_support_labels_only=False,
            quality_gates_block_publication=False,
            replay_world_vod_not_player_pov=False,
        )
        errors = validate_layer_8_core_boundary_review(failing)
        self.assertEqual(10, len(errors))
        self.assertEqual(
            {
                "T-L8-CC-018",
                "T-L8-CC-019",
                "T-L8-CC-020",
                "T-L8-CC-021",
                "T-L8-CC-022",
                "T-L8-CC-023",
                "T-L8-CC-024",
                "T-L8-CC-025",
                "T-L8-CC-026",
                "T-L8-CC-027",
            },
            {error.check_id for error in errors},
        )
        self.assertTrue(
            all(error.as_quality_check_row()["status"] == "blocked" for error in errors)
        )

    def test_l8_vertical_contract_covers_entry_criteria_without_live_coaching__T_L8_E2E_001(
        self,
    ) -> None:
        manifest = build_layer_8_readiness_manifest(passing_readiness_criteria())
        surface = ActiveCaptureStatusSurface(
            game_detected=True,
            logging_active=True,
            recording_active=True,
            local_storage_state="healthy",
            upload_pending=False,
            privacy_controls_available=True,
            stop_capture_available=True,
            analysis_after_match_message="Analysis will be ready after match.",
        )
        assert_l8_post_game_operation("published", operation="report_generation")

        self.assertTrue(manifest.ready_for_layer_8)
        self.assertEqual((), validate_active_capture_status_surface(surface))
