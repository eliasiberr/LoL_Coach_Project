from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from replay_renderer.mock_worker import app
from replay_renderer.render_host import (
    ACTIVE_RENDER_ENVIRONMENT_IMAGE,
    ACTIVE_RENDER_ENVIRONMENT_VERSION,
    CURRENT_PATCH_LINE,
    RENDER_HOST_STANDING_CONSTRAINTS,
    REQUIRED_RENDER_FAILURE_CODES,
    SUPPORTED_PLATFORM_ROUTE,
    SUPPORTED_REGIONAL_ROUTE,
    FallbackOption,
    RenderFailureCode,
    RenderHostHealth,
    RenderJobMetricSample,
    RenderPhase,
    ReplayControlOperation,
    build_alignment_confidence_metrics,
    build_lease_expiry_decision,
    build_redacted_diagnostic_log,
    build_render_environment_readiness_artifact,
    build_render_failure_report,
    build_render_queue_age_metrics,
    build_render_success_rate_metrics,
    build_rendered_output_upload_plan,
    build_selected_window_render_control_plan,
    default_render_host_capabilities,
    evaluate_patch_rollover_canary_gate,
    evaluate_private_render_canary_eligibility,
    preview_lease,
)

RENDER_HOST_PREFLIGHT_TDD_ID = "T-L3B-CT-001"
RENDER_HOST_PER_ENVIRONMENT_TDD_ID = "T-L3B-CT-002"


def test_mock_worker_health_and_capabilities__T_L0_IT_903() -> None:
    client = TestClient(app)

    assert client.get("/health").json() == {  # nosec B101
        "status": "ok",
        "service": "mock-render-worker",
    }

    capabilities = client.get("/capabilities").json()
    if capabilities["render_contract_ready"] is not True:
        raise AssertionError("mock render worker must advertise a ready contract")
    if capabilities["real_render_host_required"] is not False:
        raise AssertionError("mock render worker must not require a real render host")
    assert capabilities["supported_profiles"] == ["current_patch_720p30"]  # nosec B101


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_render_host_capabilities_gate_job_leases__T_L3B_CT_001_T_L3B_CT_002() -> None:
    capabilities = default_render_host_capabilities()

    if RENDER_HOST_PREFLIGHT_TDD_ID != "T-L3B-CT-001":
        raise AssertionError("render host preflight coverage must keep exact TDD ID searchable")
    if RENDER_HOST_PER_ENVIRONMENT_TDD_ID != "T-L3B-CT-002":
        raise AssertionError(
            "per-environment capability coverage must keep exact TDD ID searchable"
        )
    if RENDER_HOST_STANDING_CONSTRAINTS != (
        "FR-CC-001",
        "FR-CC-003",
        "FR-CC-004",
        "FR-CC-008",
        "FR-CC-010",
    ):
        raise AssertionError(
            "render host readiness must keep standing compliance constraints visible"
        )
    if capabilities.layer != "L3B":
        raise AssertionError("render host capabilities must be scoped to L3B")
    if capabilities.health != RenderHostHealth.READY:
        raise AssertionError("render host must advertise ready health before leases")
    if not capabilities.preflight.ready_for_lease:
        raise AssertionError("render host preflight must pass before leases")
    if capabilities.environment_family != "mock_replay_control":
        raise AssertionError("render host must expose an environment family")
    if capabilities.max_concurrency != 1:
        raise AssertionError("mock render host should be single-concurrency")
    if not capabilities.can_accept_lease_for(
        required_client_version="current_patch",
        render_profile_id="current_patch_720p30",
    ):
        raise AssertionError("compatible current-patch jobs should be leaseable")


@pytest.mark.layer_3b
@pytest.mark.l3b
@pytest.mark.parametrize(
    "preflight_field",
    (
        "replay_control_enabled",
        "replay_api_reachable",
        "replay_api_schema_compatible",
        "playback_state_detection_supported",
        "seek_to_timestamp_supported",
        "camera_render_settings_supported",
        "recording_path_writable",
    ),
)
def test_render_host_preflight_blocks_leases_when_required_readiness_fails__T_L3B_CT_001(
    preflight_field: str,
) -> None:
    capabilities = default_render_host_capabilities()
    unready_preflight = capabilities.preflight.model_copy(update={preflight_field: False})
    unready_capabilities = capabilities.model_copy(update={"preflight": unready_preflight})

    if unready_capabilities.preflight.ready_for_lease:
        raise AssertionError(f"{preflight_field} must be required for lease readiness")
    if unready_capabilities.can_accept_lease_for(
        required_client_version=CURRENT_PATCH_LINE,
        render_profile_id="current_patch_720p30",
    ):
        raise AssertionError(f"{preflight_field} failure must block direct lease acceptance")

    lease = preview_lease(
        unready_capabilities,
        job_id=f"job-unready-{preflight_field}",
        required_client_version=CURRENT_PATCH_LINE,
        render_profile_id="current_patch_720p30",
    )
    if lease.accepted or lease.lease_id is not None:
        raise AssertionError(f"{preflight_field} failure must not create a lease preview")
    if lease.blocked_reason not in lease.preflight_not_ready_reasons:
        raise AssertionError("lease rejection must expose the exact preflight blocker")
    if lease.failure_code is None:
        raise AssertionError("lease rejection must map preflight failure to a render code")
    if lease.status != "worker_preflight_blocked":
        raise AssertionError("preflight failures must block before worker lease acceptance")
    if lease.retry_on_different_worker is not True:
        raise AssertionError("preflight failures should route to a compatible retry worker")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_replay_control_preflight_exposes_typed_not_ready_reasons__T_L3B_CT_001() -> None:
    capabilities = default_render_host_capabilities()
    unready_preflight = capabilities.preflight.model_copy(
        update={
            "replay_api_reachable": False,
            "replay_api_schema_compatible": False,
            "recording_path_writable": False,
        }
    )
    unready_capabilities = capabilities.model_copy(update={"preflight": unready_preflight})

    if unready_preflight.not_ready_reasons != (
        "replay_api_unreachable",
        "replay_api_schema_changed",
        "recording_path_not_writable",
    ):
        raise AssertionError("preflight should preserve exact not-ready reasons")

    readiness = build_render_environment_readiness_artifact(unready_capabilities)
    for reason in unready_preflight.not_ready_reasons:
        if reason not in readiness.readiness_blockers:
            raise AssertionError(f"readiness artifact must include {reason}")

    lease = preview_lease(
        unready_capabilities,
        job_id="job-unready-replay-control",
        required_client_version=CURRENT_PATCH_LINE,
        render_profile_id="current_patch_720p30",
    )
    if lease.accepted:
        raise AssertionError("unready Replay API control must not accept a lease")
    if lease.failure_code != RenderFailureCode.REPLAY_API_UNAVAILABLE:
        raise AssertionError("Replay API reachability should be the primary failure code")
    if lease.preflight_not_ready_reasons != unready_preflight.not_ready_reasons:
        raise AssertionError("lease preview must carry full preflight reason detail")
    if lease.status != "worker_preflight_blocked":
        raise AssertionError("preflight failures must report worker_preflight_blocked")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_render_host_lease_preview_uses_per_environment_capabilities__T_L3B_CT_002() -> None:
    capabilities = default_render_host_capabilities()

    incompatible_environment = preview_lease(
        capabilities,
        job_id="job-wrong-environment",
        required_client_version=CURRENT_PATCH_LINE,
        required_patch_line=CURRENT_PATCH_LINE,
        platform_route=SUPPORTED_PLATFORM_ROUTE,
        regional_route=SUPPORTED_REGIONAL_ROUTE,
        environment_family="global_assumption_not_registered",
        render_profile_id="current_patch_720p30",
    )
    if incompatible_environment.accepted:
        raise AssertionError("unregistered environment family must not be treated as global")

    incompatible_profile = preview_lease(
        capabilities,
        job_id="job-wrong-profile",
        required_client_version=CURRENT_PATCH_LINE,
        required_patch_line=CURRENT_PATCH_LINE,
        platform_route=SUPPORTED_PLATFORM_ROUTE,
        regional_route=SUPPORTED_REGIONAL_ROUTE,
        environment_family=capabilities.environment_family,
        render_profile_id="global_default_profile",
    )
    if incompatible_profile.accepted:
        raise AssertionError("render profiles must be per-environment capabilities")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_render_environment_is_single_region_current_patch__T_L3B_UT_016_017_019_020() -> None:
    capabilities = default_render_host_capabilities()

    if capabilities.supported_platform_routes != (SUPPORTED_PLATFORM_ROUTE,):
        raise AssertionError("L3B canary must support exactly one platform route")
    if capabilities.supported_regional_routes != (SUPPORTED_REGIONAL_ROUTE,):
        raise AssertionError("L3B canary must support exactly one regional route")
    if capabilities.supported_patch_lines != (CURRENT_PATCH_LINE,):
        raise AssertionError("L3B canary must support only the current patch line")
    if capabilities.supported_client_versions != (CURRENT_PATCH_LINE,):
        raise AssertionError("L3B canary must support only the current client version")
    if capabilities.supported_environment_families != (capabilities.environment_family,):
        raise AssertionError("L3B canary must expose one supported environment family")
    if capabilities.can_accept_lease_for(
        required_client_version=CURRENT_PATCH_LINE,
        required_patch_line="13.24",
        platform_route=SUPPORTED_PLATFORM_ROUTE,
        regional_route=SUPPORTED_REGIONAL_ROUTE,
        render_profile_id="current_patch_720p30",
    ):
        raise AssertionError("non-current patch lines must not be leaseable")
    if capabilities.can_accept_lease_for(
        required_client_version=CURRENT_PATCH_LINE,
        required_patch_line=CURRENT_PATCH_LINE,
        platform_route="euw1",
        regional_route=SUPPORTED_REGIONAL_ROUTE,
        render_profile_id="current_patch_720p30",
    ):
        raise AssertionError("unsupported platform routes must not be leaseable")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_active_environment_has_one_image_version__T_L3B_CT_008() -> None:
    capabilities = default_render_host_capabilities()

    if capabilities.active_environment_slots != 1:
        raise AssertionError("only one render environment image/version may be active")
    if capabilities.active_environment_image != "lol-coach-replay-renderer:current-patch-na1":
        raise AssertionError("active environment image must be explicit")
    if capabilities.active_environment_version != "current-patch-na1-v1":
        raise AssertionError("active environment version must be explicit")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_render_environment_readiness_records_single_current_patch_scope() -> None:
    capabilities = default_render_host_capabilities()
    readiness = build_render_environment_readiness_artifact(capabilities)

    if readiness.tdd_ids != (
        "T-L3B-CT-001",
        "T-L3B-CT-002",
        "T-L3B-CT-003",
        "T-L3B-CT-007",
        "T-L3B-PERF-001",
        "T-L3B-PERF-002",
    ):
        raise AssertionError("P3B0 readiness must keep exact TDD IDs searchable")
    if readiness.compliance_constraints != RENDER_HOST_STANDING_CONSTRAINTS:
        raise AssertionError("P3B0 readiness must keep standing constraints explicit")
    if not readiness.readiness_gate_passed or readiness.readiness_blockers:
        raise AssertionError("default mock readiness artifact should pass the narrow gate")
    if readiness.supported_environment_families != (readiness.active_environment_family,):
        raise AssertionError("P3B0 must record exactly one supported environment family")
    if readiness.active_environment_slots != 1:
        raise AssertionError("P3B0 must record exactly one active image/version slot")
    if readiness.active_environment_image != ACTIVE_RENDER_ENVIRONMENT_IMAGE:
        raise AssertionError("active render environment image must be explicit")
    if readiness.active_environment_version != ACTIVE_RENDER_ENVIRONMENT_VERSION:
        raise AssertionError("active render environment version must be explicit")
    if readiness.hard_concurrency_cap != 1:
        raise AssertionError("P3B0 must record the single-host concurrency cap")
    if readiness.render_profile_id != "current_patch_720p30":
        raise AssertionError("P3B0 must record exactly one active render profile")
    if readiness.render_profile_resolution != "1280x720":
        raise AssertionError("P3B0 must record the 720p selected-window profile")
    if readiness.render_profile_fps != 30:
        raise AssertionError("P3B0 must record the 30fps selected-window profile")
    if readiness.render_profile_codec != "webm_vp9":
        raise AssertionError("P3B0 must record the first WebM codec profile")
    if readiness.render_profile_audio_enabled:
        raise AssertionError("P3B0 render profile must keep audio disabled by default")
    if readiness.supported_platform_routes != ("na1",):
        raise AssertionError("P3B0 must support only the first platform route")
    if readiness.supported_regional_routes != ("americas",):
        raise AssertionError("P3B0 must support only the first regional route")
    if readiness.patch_policy != "current_patch_only":
        raise AssertionError("P3B0 readiness must be current-patch only")
    if readiness.supported_patch_lines != (CURRENT_PATCH_LINE,):
        raise AssertionError("P3B0 readiness must not claim old-patch support")
    if readiness.compatibility_matrix_basis != "actual_replay_client_compatibility":
        raise AssertionError("patch compatibility must be based on replay/client proof")
    if readiness.replay_api_model != "local_running_replay_client_api":
        raise AssertionError("Replay API must remain local to a running replay client")
    if readiness.rofl_input_model != "requires_compatible_replay_client":
        raise AssertionError(".rofl must not be treated as standalone cloud video")
    if readiness.fallback_options != (
        FallbackOption.TIMELINE_ONLY_REVIEW,
        FallbackOption.MANUAL_VIDEO_UPLOAD,
        FallbackOption.RETRY_COMPATIBLE_ENVIRONMENT,
    ):
        raise AssertionError("unsupported patches must expose honest fallback options")
    if not readiness.post_game_only or not readiness.selected_window_only:
        raise AssertionError("render readiness must stay post-game and selected-window scoped")
    if readiness.full_game_rendering_allowed or readiness.multi_window_bundles_allowed:
        raise AssertionError("P3B0 must not unlock full-game or multi-window rendering")
    if readiness.old_patch_archive_allowed or readiness.public_sla_promised:
        raise AssertionError("P3B0 must not promise old-patch archives or a public SLA")
    if readiness.live_client_control_allowed or readiness.native_capture_required:
        raise AssertionError("P3B0 readiness must not imply live or native capture")
    if readiness.player_pov_claims_supported:
        raise AssertionError("replay-world VOD must not support player-POV claims")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_render_environment_readiness_records_blockers_for_broader_scope() -> None:
    capabilities = default_render_host_capabilities()
    broader_capabilities = capabilities.model_copy(
        update={
            "supported_environment_families": (
                capabilities.environment_family,
                "second_environment_family",
            ),
            "supported_patch_lines": (CURRENT_PATCH_LINE, "old_patch"),
            "max_concurrency": 2,
        }
    )

    readiness = build_render_environment_readiness_artifact(broader_capabilities)

    if readiness.readiness_gate_passed:
        raise AssertionError("broader-than-P3B0 environment scope must not pass readiness")
    if "not_exactly_one_supported_environment_family" not in readiness.readiness_blockers:
        raise AssertionError("multiple environment families must be a readiness blocker")
    if "not_current_patch_only" not in readiness.readiness_blockers:
        raise AssertionError("old-patch support must be a readiness blocker")
    if "not_single_concurrency_cap" not in readiness.readiness_blockers:
        raise AssertionError("multiple concurrent render leases must be a readiness blocker")
    if readiness.fallback_options != (
        FallbackOption.TIMELINE_ONLY_REVIEW,
        FallbackOption.MANUAL_VIDEO_UPLOAD,
        FallbackOption.RETRY_COMPATIBLE_ENVIRONMENT,
    ):
        raise AssertionError("blocked readiness must still expose fallback options")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_private_render_canary_eligibility_records_policy_capacity_and_host_blockers__T_L3B_IT_011_012_013_014_015_016_017_018_T_L3B_PERF_009_010_011_012_013() -> (  # noqa: E501
    None
):
    capabilities = default_render_host_capabilities()
    eligibility = evaluate_private_render_canary_eligibility(
        capabilities=capabilities,
        riot_policy_reviewed=False,
        account_session_model_verified=False,
        host_os_gpu_display_ready=False,
        tpm_requirement_satisfied=False,
        codec_recording_ready=False,
        camera_targeting_ready=False,
        private_storage_ready=False,
        active_render_jobs=capabilities.max_concurrency,
    )

    if eligibility.eligible:
        raise AssertionError("unproven policy/host/capacity gates must block real canary")
    for blocker in (
        "riot_policy_not_reviewed",
        "account_session_model_not_verified",
        "host_os_gpu_display_not_ready",
        "tpm_requirement_not_satisfied",
        "codec_recording_not_ready",
        "camera_targeting_not_ready",
        "private_storage_not_ready",
        "capacity_unavailable",
    ):
        if blocker not in eligibility.blocking_reasons:
            raise AssertionError(f"eligibility artifact must expose {blocker}")
    if eligibility.ordinary_ci_blocked:
        raise AssertionError("not-ready real canary gates must not block ordinary CI")
    if eligibility.review_unit_consumed or not eligibility.review_unit_restored:
        raise AssertionError("blocked technical canaries must restore rather than consume units")
    if eligibility.fallback_options != (
        FallbackOption.TIMELINE_ONLY_REVIEW,
        FallbackOption.MANUAL_VIDEO_UPLOAD,
        FallbackOption.RETRY_COMPATIBLE_ENVIRONMENT,
    ):
        raise AssertionError("blocked canary must keep timeline/video/retry fallbacks")
    if eligibility.render_profile_id != "current_patch_720p30":
        raise AssertionError("eligibility must record the single private render profile")
    if eligibility.max_selected_window_seconds != 75:
        raise AssertionError("private beta must cap selected-window duration narrowly")
    if eligibility.target_participant_count != 1:
        raise AssertionError("private canary must be one target participant")
    if eligibility.full_game_rendering_allowed or eligibility.native_capture_required:
        raise AssertionError("eligibility must not open full-game or native capture")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_private_render_canary_eligibility_endpoint_exposes_not_ready_without_fake_success() -> (
    None
):
    client = TestClient(app)
    payload = client.get("/render-host/canary/eligibility").json()

    if payload["schema_version"] != "private_render_canary_eligibility.v1":
        raise AssertionError("mock worker must expose the eligibility artifact")
    if payload["eligible"]:
        raise AssertionError("mock worker must not fake real canary eligibility")
    if payload["real_render_canary_allowed"]:
        raise AssertionError("mock worker must not allow real canary execution")
    if "real_render_host_not_configured" not in payload["blocking_reasons"]:
        raise AssertionError("mock worker eligibility must explain missing real render host")
    if payload["ordinary_ci_blocked"]:
        raise AssertionError("explicit canary-not-ready artifact should not fail normal CI")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_replay_control_preflight_covers_selected_window_operations__T_L3B_IT_001_002_003() -> None:
    capabilities = default_render_host_capabilities()

    if capabilities.preflight.replay_api_base_url != "https://127.0.0.1:2999/replay":
        raise AssertionError("Replay API base URL must point at the replay-control endpoint")
    if capabilities.preflight.supported_operations != (
        ReplayControlOperation.GET_PLAYBACK_STATE,
        ReplayControlOperation.SEEK_TO_TIMESTAMP,
        ReplayControlOperation.SET_CAMERA_RENDER_SETTINGS,
    ):
        raise AssertionError(
            "selected-window render leases require state, seek, and camera control"
        )
    if not capabilities.preflight.ready_for_lease:
        raise AssertionError("state detection, seek, and camera settings must pass preflight")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_lease_preview_falls_back_for_incompatible_patch__T_L3B_CT_003() -> None:
    lease = preview_lease(
        default_render_host_capabilities(),
        job_id="job-1",
        required_client_version="unsupported_patch",
        render_profile_id="current_patch_720p30",
    )

    if lease.accepted:
        raise AssertionError("incompatible patch must not be leaseable")
    if lease.lease_id is not None:
        raise AssertionError("rejected leases must not receive a lease id")
    if lease.fallback_options != (
        FallbackOption.TIMELINE_ONLY_REVIEW,
        FallbackOption.MANUAL_VIDEO_UPLOAD,
        FallbackOption.RETRY_COMPATIBLE_ENVIRONMENT,
    ):
        raise AssertionError("incompatible replays must expose all fallback options")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_render_host_contract_endpoints__T_L3B_IT_024_T_L3B_UX_027() -> None:
    client = TestClient(app)

    capabilities = client.get("/render-host/capabilities").json()
    if capabilities["layer"] != "L3B":
        raise AssertionError("render host endpoint must expose L3B capabilities")
    if capabilities["preflight"]["replay_control_enabled"] is not True:
        raise AssertionError("preflight must verify replay control is enabled")
    if capabilities["preflight"]["replay_api_reachable"] is not True:
        raise AssertionError("preflight must verify Replay API reachability")
    if capabilities["preflight"]["recording_path_writable"] is not True:
        raise AssertionError("preflight must verify local recording path writability")
    if capabilities["supported_platform_routes"] != ["na1"]:
        raise AssertionError("endpoint must expose the one supported platform route")
    if capabilities["supported_patch_lines"] != ["current_patch"]:
        raise AssertionError("endpoint must expose only the current patch line")
    if capabilities["active_environment_slots"] != 1:
        raise AssertionError("endpoint must expose one active render environment")
    if capabilities["preflight"]["supported_operations"] != [
        "get_playback_state",
        "seek_to_timestamp",
        "set_camera_render_settings",
    ]:
        raise AssertionError("endpoint must expose selected-window replay-control operations")

    lease = client.get("/render-host/leases/preview").json()
    if lease["accepted"] is not True:
        raise AssertionError("compatible lease previews should be accepted")
    if lease["lease_id"] != "lease:job-preview:mock_replay_control":
        raise AssertionError("lease preview should be deterministic for the mock host")
    wrong_environment = client.get(
        "/render-host/leases/preview",
        params={"environment_family": "global_assumption_not_registered"},
    ).json()
    if wrong_environment["accepted"]:
        raise AssertionError("lease endpoint must reject unregistered environment families")

    heartbeat = client.get(
        "/render-host/heartbeat",
        params={"phase": RenderPhase.REPLAY_API_READY.value},
    ).json()
    if heartbeat["phase"] != "replay_api_ready":
        raise AssertionError("heartbeat must emit canonical phase values")
    if heartbeat["worker_id_ref"] != "mock-worker-ref":
        raise AssertionError("heartbeat must use a worker reference, not a secret")

    expiry = client.get("/render-host/leases/expiry-preview").json()
    if expiry["next_status"] != "queued" or expiry["retry_allowed"] is not True:
        raise AssertionError("lease expiry should requeue retryable render jobs")
    if expiry["lease_released"] is not True:
        raise AssertionError("lease expiry must release the worker lease")
    if expiry["billing_decision_allowed"] or expiry["secrets_exposed"]:
        raise AssertionError("lease expiry previews must not decide billing or expose secrets")

    readiness = client.get("/render-host/readiness").json()
    if readiness["schema_version"] != "render_environment_readiness.v1":
        raise AssertionError("readiness endpoint must expose the canonical artifact")
    if readiness["active_environment_family"] != "mock_replay_control":
        raise AssertionError("readiness endpoint must expose the one selected environment family")
    if readiness["active_environment_image"] != ACTIVE_RENDER_ENVIRONMENT_IMAGE:
        raise AssertionError("readiness endpoint must expose the active image")
    if readiness["active_environment_version"] != ACTIVE_RENDER_ENVIRONMENT_VERSION:
        raise AssertionError("readiness endpoint must expose the active image version")
    if readiness["hard_concurrency_cap"] != 1:
        raise AssertionError("readiness endpoint must expose the single-host concurrency cap")
    if readiness["render_profile_id"] != "current_patch_720p30":
        raise AssertionError("readiness endpoint must expose the selected-window render profile")
    if readiness["render_profile_resolution"] != "1280x720":
        raise AssertionError("readiness endpoint must expose the 720p render profile")
    if readiness["render_profile_fps"] != 30:
        raise AssertionError("readiness endpoint must expose the 30fps render profile")
    if readiness["render_profile_codec"] != "webm_vp9":
        raise AssertionError("readiness endpoint must expose the WebM render profile")
    if readiness["render_profile_audio_enabled"]:
        raise AssertionError("readiness endpoint must expose the no-audio render profile")
    if readiness["readiness_gate_passed"] is not True:
        raise AssertionError("mock readiness endpoint should pass narrow P3B0 readiness")
    if readiness["fallback_options"] != [
        "timeline_only_review",
        "manual_video_upload",
        "retry_compatible_environment",
    ]:
        raise AssertionError("readiness endpoint must expose unsupported-patch fallbacks")
    if readiness["full_game_rendering_allowed"] or readiness["old_patch_archive_allowed"]:
        raise AssertionError("readiness endpoint must not promise future render surfaces")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_lease_expiry_decision_retries_or_fails_without_billing__T_L3B_UX_027() -> None:
    retryable = build_lease_expiry_decision(
        job_id="job-preview",
        lease_id="lease:job-preview:mock_replay_control",
        current_status="rendering",
        attempt_count=1,
        max_attempts=3,
    )
    exhausted = build_lease_expiry_decision(
        job_id="job-preview",
        lease_id="lease:job-preview:mock_replay_control",
        current_status="rendering",
        attempt_count=3,
        max_attempts=3,
    )
    deleted = build_lease_expiry_decision(
        job_id="job-preview",
        lease_id="lease:job-preview:mock_replay_control",
        current_status="rendering",
        attempt_count=1,
        max_attempts=3,
        source_deleted=True,
    )

    if retryable.next_status != "queued" or not retryable.retry_allowed:
        raise AssertionError("non-exhausted expired leases should be retryable")
    if not retryable.lease_released:
        raise AssertionError("expired leases must be released before retry")
    if exhausted.next_status != "failed_final" or exhausted.retry_allowed:
        raise AssertionError("exhausted lease attempts should fail finally")
    if exhausted.fallback_options != (FallbackOption.MANUAL_VIDEO_UPLOAD,):
        raise AssertionError("exhausted render jobs should expose manual video fallback")
    if deleted.next_status != "source_deleted" or deleted.retry_allowed:
        raise AssertionError("source-deleted leases must not retry")
    if retryable.billing_decision_allowed or exhausted.billing_decision_allowed:
        raise AssertionError("render workers must never decide billing on lease expiry")
    if retryable.secrets_exposed or exhausted.secrets_exposed or deleted.secrets_exposed:
        raise AssertionError("lease expiry decisions must not expose secrets")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_render_failure_report_emits_required_enum_without_evidence_or_billing() -> None:
    expected_codes = {
        "invalid_replay",
        "replay_hash_mismatch",
        "replay_upload_incomplete",
        "replay_metadata_unreadable",
        "match_link_failed",
        "target_participant_not_found",
        "unsupported_patch",
        "patch_environment_missing",
        "client_install_unavailable",
        "client_launch_failed",
        "client_auth_required",
        "client_terms_or_update_blocked",
        "client_update_in_progress",
        "anti_cheat_or_policy_blocked",
        "replay_api_disabled",
        "replay_api_unavailable",
        "replay_api_schema_changed",
        "replay_load_failed",
        "replay_seek_failed",
        "recording_start_failed",
        "recording_poll_timeout",
        "recording_output_missing",
        "recording_codec_unsupported",
        "render_output_corrupt",
        "render_output_too_large",
        "upload_failed",
        "checksum_mismatch",
        "alignment_low",
        "capacity_unavailable",
        "worker_preempted",
        "worker_unhealthy",
        "budget_exceeded",
        "user_cancelled",
        "source_deleted",
    }

    if {code.value for code in REQUIRED_RENDER_FAILURE_CODES} != expected_codes:
        raise AssertionError("mock render worker must emit the full required L3B failure enum")

    for failure_code in REQUIRED_RENDER_FAILURE_CODES:
        report = build_render_failure_report(failure_code)
        if report.failure_code != failure_code:
            raise AssertionError("failure report must preserve the exact backend failure code")
        if report.review_unit_consumed:
            raise AssertionError("render workers must not consume review units on failure")
        if report.vod_evidence_available or report.evidence_writes_allowed:
            raise AssertionError("failure reports must not fabricate VOD evidence")
        if report.model_context_allowed or report.billing_decision_allowed:
            raise AssertionError("workers must not build model context or decide billing")
        if not report.post_game_only or not report.selected_window_only:
            raise AssertionError("failure reports must stay post-game and selected-window scoped")
        if report.secrets_exposed:
            raise AssertionError("failure reports must not expose secrets")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_render_failure_mapping_endpoint_exposes_user_actions() -> None:
    client = TestClient(app)

    unsupported_patch = client.get(
        "/render-host/failure-mapping",
        params={"failure_code": RenderFailureCode.UNSUPPORTED_PATCH.value},
    ).json()
    capacity = client.get(
        "/render-host/failure-mapping",
        params={"failure_code": RenderFailureCode.CAPACITY_UNAVAILABLE.value},
    ).json()
    alignment = client.get(
        "/render-host/failure-mapping",
        params={"failure_code": RenderFailureCode.ALIGNMENT_LOW.value},
    ).json()

    if unsupported_patch["failure_code"] != "unsupported_patch":
        raise AssertionError("endpoint must preserve unsupported_patch as the backend code")
    if unsupported_patch["render_job_status"] != "needs_supported_environment":
        raise AssertionError("unsupported patch should wait for a supported environment")
    if "manual_video_upload" not in unsupported_patch["fallback_options"]:
        raise AssertionError("unsupported patch may offer optional fallback video")
    if unsupported_patch["review_unit_consumed"]:
        raise AssertionError("unsupported patch must not consume a review unit")

    if capacity["render_job_status"] != "queued":
        raise AssertionError("capacity unavailable should keep the job queued")
    if not capacity["retry_allowed"] or not capacity["wait_for_capacity_allowed"]:
        raise AssertionError("capacity unavailable should allow wait/retry")

    if alignment["render_job_status"] != "completed_partial":
        raise AssertionError("low alignment should report a partial result")
    if alignment["vod_evidence_available"]:
        raise AssertionError("low alignment must not create VOD evidence")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_patch_rollover_canary_blocks_public_promises_until_safe__T_L3B_E2E_004() -> None:
    unproven = evaluate_patch_rollover_canary_gate(
        current_patch_render_passed=True,
        patch_rollover_observed=False,
        old_patch_replay_failure_code=None,
        render_success_rate_gate_passed=True,
        cost_gate_passed=True,
        policy_gate_passed=True,
    )

    if unproven.selected_window_public_beta_allowed:
        raise AssertionError("public selected-window VOD should wait for rollover proof")
    if "patch_rollover_not_observed" not in unproven.blocking_reasons:
        raise AssertionError("rollover proof must be an explicit blocker")
    if "old_patch_replay_not_rejected_safely" not in unproven.blocking_reasons:
        raise AssertionError("old-patch replay safety must be an explicit blocker")
    if unproven.public_vod_cta_scope != "selected_window_visual_confirmation_only":
        raise AssertionError("public VOD CTAs must remain selected-window scoped")
    if unproven.old_patch_archive_allowed or unproven.full_game_rendering_allowed:
        raise AssertionError("L3B canary must not promise old-patch archives or full-game render")
    if unproven.broad_vod_promises_allowed:
        raise AssertionError("broad VOD promises must remain blocked in L3B")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_patch_rollover_canary_allows_scoped_beta_after_safe_old_patch__T_L3B_E2E_004() -> None:
    proven = evaluate_patch_rollover_canary_gate(
        current_patch_render_passed=True,
        patch_rollover_observed=True,
        old_patch_replay_failure_code=RenderFailureCode.UNSUPPORTED_PATCH,
        render_success_rate_gate_passed=True,
        cost_gate_passed=True,
        policy_gate_passed=True,
    )

    if not proven.selected_window_public_beta_allowed:
        raise AssertionError("safe rollover behavior should allow scoped selected-window beta")
    if proven.blocking_reasons:
        raise AssertionError("all canary gates passing should clear blockers")
    if not proven.old_patch_replay_failed_safely:
        raise AssertionError("old-patch replay must fail through unsupported_patch")
    if proven.old_patch_replay_status != "needs_supported_environment":
        raise AssertionError("old-patch replay must pause for supported environment")
    if not proven.old_patch_review_unit_restored:
        raise AssertionError("old-patch replay failure must restore the review unit")
    if proven.old_patch_fallback_options != (
        FallbackOption.TIMELINE_ONLY_REVIEW,
        FallbackOption.MANUAL_VIDEO_UPLOAD,
    ):
        raise AssertionError("old-patch replay must offer timeline/manual-video fallbacks")
    if proven.old_patch_archive_allowed or proven.full_game_rendering_allowed:
        raise AssertionError("patch rollover proof must not unlock old archives or full games")
    if proven.broad_vod_promises_allowed:
        raise AssertionError("scoped selected-window beta must not become broad VOD promise")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_patch_rollover_canary_endpoint_exposes_safe_old_patch_result__T_L3B_E2E_004() -> None:
    client = TestClient(app)
    decision = client.get(
        "/render-host/patch-rollover-gate-preview",
        params={
            "current_patch_render_passed": True,
            "patch_rollover_observed": True,
            "old_patch_replay_failure_code": RenderFailureCode.UNSUPPORTED_PATCH.value,
            "render_success_rate_gate_passed": True,
            "cost_gate_passed": True,
            "policy_gate_passed": True,
        },
    ).json()

    if decision["gate_name"] != "patch_rollover_render_canary":
        raise AssertionError("endpoint must expose the canonical rollover gate name")
    if decision["layer"] != "L3B":
        raise AssertionError("patch rollover gate must be scoped to L3B")
    if decision["selected_window_public_beta_allowed"] is not True:
        raise AssertionError("endpoint should allow scoped beta only when all gates pass")
    if decision["old_patch_replay_failure_code"] != "unsupported_patch":
        raise AssertionError("old replay after rollover must map to unsupported_patch")
    if decision["old_patch_replay_status"] != "needs_supported_environment":
        raise AssertionError("old replay after rollover must pause for a supported environment")
    if decision["old_patch_review_unit_restored"] is not True:
        raise AssertionError("old-patch render failure must restore the review unit")
    if decision["old_patch_fallback_options"] != [
        "timeline_only_review",
        "manual_video_upload",
    ]:
        raise AssertionError("endpoint must expose safe old-patch fallback options")
    if decision["public_vod_cta_scope"] != "selected_window_visual_confirmation_only":
        raise AssertionError("endpoint must keep VOD CTA scope selected-window-only")
    if decision["old_patch_archive_allowed"] or decision["full_game_rendering_allowed"]:
        raise AssertionError("endpoint must not unlock old-patch archive or full-game rendering")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_selected_window_control_plan_launches_rofl_server_side__T_L3B_IT_026() -> None:
    plan = build_selected_window_render_control_plan(
        job_id="job-preview",
        lease_id="lease:job-preview:mock_replay_control",
        replay_input_ref="private-replay-object-ref",
        output_recording_ref="private-selected-window-output-ref",
        target_participant_puuid="subject-puuid",
        selected_window_start_ms=120000,
        selected_window_end_ms=150000,
    )

    if plan.capture_duration_ms != 30000:
        raise AssertionError("selected-window capture duration must be exact")
    if plan.replay_control_operations != (
        "fetch_replay_object",
        "launch_rofl_replay",
        "wait_for_replay_api_ready",
        "seek_selected_window_start",
        "set_target_participant_camera",
        "record_selected_window",
        "stop_recording_at_window_end",
    ):
        raise AssertionError("render worker must expose the selected-window control sequence")
    if plan.phases != (
        RenderPhase.FETCHING_REPLAY,
        RenderPhase.ENVIRONMENT_PREPARING,
        RenderPhase.CLIENT_LAUNCHING,
        RenderPhase.REPLAY_LOADING,
        RenderPhase.REPLAY_API_READY,
        RenderPhase.SEEKING_WINDOW,
        RenderPhase.RECORDING_WINDOW,
    ):
        raise AssertionError("render worker must emit canonical launch/control phases")
    if not plan.server_side_only or not plan.selected_window_only:
        raise AssertionError(".rofl launch must be server-side and selected-window only")
    if plan.full_game_rendering_allowed or plan.live_client_control_allowed:
        raise AssertionError("render worker must not expose full-game or live-client control")
    if plan.native_capture_required or plan.user_local_recording_required:
        raise AssertionError("render worker must not require native capture or user recording")
    if plan.local_path_exposed or plan.secrets_exposed:
        raise AssertionError("render worker control plan must not expose local paths or secrets")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_selected_window_control_endpoint__T_L3B_IT_026() -> None:
    client = TestClient(app)
    plan = client.get("/render-host/selected-window-control-preview").json()

    if plan["capture_duration_ms"] != 30000:
        raise AssertionError("mock endpoint should expose selected-window duration")
    if "launch_rofl_replay" not in plan["replay_control_operations"]:
        raise AssertionError("mock endpoint must include server-side .rofl launch")
    if plan["phases"] != [
        "fetching_replay",
        "environment_preparing",
        "client_launching",
        "replay_loading",
        "replay_api_ready",
        "seeking_window",
        "recording_window",
    ]:
        raise AssertionError("mock endpoint must expose canonical selected-window phases")
    if plan["full_game_rendering_allowed"] or plan["live_client_control_allowed"]:
        raise AssertionError("mock endpoint must not expose full-game or live-client control")
    if plan["native_capture_required"] or plan["user_local_recording_required"]:
        raise AssertionError("mock endpoint must not require native/user recording")
    if plan["local_path_exposed"] or plan["secrets_exposed"]:
        raise AssertionError("mock endpoint must not expose local paths or secrets")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_rendered_output_upload_plan_uses_private_storage__T_L3B_IT_027() -> None:
    plan = build_rendered_output_upload_plan(
        job_id="job-preview",
        lease_id="lease:job-preview:mock_replay_control",
        rendered_output_ref="worker-rendered-output-ref",
        storage_object_ref="private-rendered-output-object-ref",
        content_type="video/webm",
        byte_size=1234567,
        checksum_sha256="a" * 64,
    )

    if plan.storage_bucket != "rendered-assets":
        raise AssertionError("rendered outputs must upload to the private rendered-assets bucket")
    if plan.storage_privacy_class != "private_generated":
        raise AssertionError("rendered outputs must use the private generated storage class")
    if plan.content_type != "video/webm" or plan.container != "webm":
        raise AssertionError("WebM rendered outputs must retain their content type/container")
    if plan.byte_size != 1234567 or plan.checksum_sha256 != "a" * 64:
        raise AssertionError("rendered output upload must carry byte size and checksum")
    if plan.upload_operations != (
        "compute_rendered_output_sha256",
        "upload_rendered_output_to_private_storage",
        "verify_private_storage_checksum",
    ):
        raise AssertionError("render worker must expose the checksum-gated upload sequence")
    if plan.phases != (
        RenderPhase.UPLOADING_RENDERED_ARTIFACT,
        RenderPhase.VERIFYING_RENDERED_ARTIFACT,
    ):
        raise AssertionError("render worker must emit canonical upload/verification phases")
    if not plan.upload_allowed or not plan.private_storage_write_allowed:
        raise AssertionError("ready rendered output should upload to private storage")
    if not plan.private_by_default or not plan.checksum_verification_required:
        raise AssertionError("rendered output upload must be private and checksum verified")
    if plan.public_acl_allowed or plan.share_link_allowed:
        raise AssertionError("render worker must not allow public ACLs or share links")
    if plan.signed_put_url_exposed or plan.local_path_exposed or plan.secrets_exposed:
        raise AssertionError("upload plan must not expose signed URLs, host paths, or secrets")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_rendered_output_upload_endpoint__T_L3B_IT_027() -> None:
    client = TestClient(app)
    plan = client.get("/render-host/rendered-output-upload-preview").json()
    mp4_plan = client.get(
        "/render-host/rendered-output-upload-preview",
        params={"content_type": "video/mp4", "checksum_sha256": "b" * 64},
    ).json()

    if plan["storage_bucket"] != "rendered-assets":
        raise AssertionError("mock endpoint must expose private rendered output storage bucket")
    if plan["storage_privacy_class"] != "private_generated":
        raise AssertionError("mock endpoint must expose private generated storage class")
    if plan["content_type"] != "video/webm" or plan["container"] != "webm":
        raise AssertionError("mock endpoint should default to WebM output")
    if plan["upload_operations"] != [
        "compute_rendered_output_sha256",
        "upload_rendered_output_to_private_storage",
        "verify_private_storage_checksum",
    ]:
        raise AssertionError("mock endpoint must expose checksum-gated upload operations")
    if plan["phases"] != ["uploading_rendered_artifact", "verifying_rendered_artifact"]:
        raise AssertionError("mock endpoint must expose canonical upload phases")
    if plan["public_acl_allowed"] or plan["share_link_allowed"]:
        raise AssertionError("mock endpoint must not expose public sharing controls")
    if plan["signed_put_url_exposed"] or plan["local_path_exposed"] or plan["secrets_exposed"]:
        raise AssertionError("mock endpoint must not expose URLs, local paths, or secrets")
    if mp4_plan["container"] != "mp4":
        raise AssertionError("mock endpoint must allow MP4 compatibility outputs")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_render_diagnostics_redact_secret_material__T_L3A_CC_007_T_L3A_SEC_020() -> None:
    log = build_redacted_diagnostic_log(
        event_name="worker_preflight_checked",
        phase=RenderPhase.WORKER_PREFLIGHT,
        severity="warning",
        message=(
            "checked https://signed.example/replay.rofl?token=abc with riot_api_key=RGAPI-secret"
        ),
        fields={
            "input_signed_get_url_ref": "opaque-secret-ref",
            "raw_private_video_url": "https://signed.example/video.mp4?token=abc",
            "chat_text": "chat_text=private player chat",
        },
    )
    serialized = log.model_dump_json()

    if "https://signed.example" in serialized:
        raise AssertionError("signed URLs must be redacted from render diagnostics")
    if "RGAPI-secret" in serialized:
        raise AssertionError("Riot API keys must be redacted from render diagnostics")
    if "private player chat" in serialized:
        raise AssertionError("chat text must be redacted from render diagnostics")
    if "[redacted]" not in serialized:
        raise AssertionError("diagnostics should retain redaction markers")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_render_success_rate_groups_by_patch_and_environment__T_L0_CC_026_T_L3B_E2E_001() -> None:
    metrics = build_render_success_rate_metrics(
        (
            RenderJobMetricSample(
                job_id="job-1",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="completed",
            ),
            RenderJobMetricSample(
                job_id="job-2",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="failed_final",
            ),
            RenderJobMetricSample(
                job_id="job-3",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="rendering",
            ),
            RenderJobMetricSample(
                job_id="job-4",
                patch_line="next_patch",
                client_version="next_patch",
                environment_family="mock_replay_control",
                status="needs_supported_environment",
            ),
        )
    )

    current_patch = next(metric for metric in metrics if metric.patch_line == "current_patch")
    next_patch = next(metric for metric in metrics if metric.patch_line == "next_patch")

    if current_patch.metric_name != "render_success_rate_by_patch_environment":
        raise AssertionError("metric must be explicitly named for dashboard/CI collection")
    if current_patch.client_version != "current_patch":
        raise AssertionError("success-rate dimensions must include client version")
    if current_patch.environment_family != "mock_replay_control":
        raise AssertionError("success-rate dimensions must include render environment family")
    if current_patch.total_terminal_jobs != 2:
        raise AssertionError("active non-terminal jobs must not skew success-rate metrics")
    if current_patch.successful_jobs != 1 or current_patch.failed_jobs != 1:
        raise AssertionError("success and failure counts must be tracked separately")
    if current_patch.success_rate != 0.5:
        raise AssertionError(
            "success rate should be successful terminal jobs divided by all terminals"
        )
    if next_patch.failed_jobs != 1 or next_patch.success_rate != 0.0:
        raise AssertionError("unsupported patch outcomes must be visible in patch-specific metrics")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_render_success_rate_metric_endpoint__T_L0_CC_026() -> None:
    client = TestClient(app)
    metrics = client.get("/render-host/metrics/render-success-rate").json()

    if metrics[0]["metric_name"] != "render_success_rate_by_patch_environment":
        raise AssertionError("metric endpoint must expose the canonical metric name")
    if metrics[0]["patch_line"] != "current_patch":
        raise AssertionError("metric endpoint must expose patch-line dimension")
    if metrics[0]["client_version"] != "current_patch":
        raise AssertionError("metric endpoint must expose client-version dimension")
    if metrics[0]["environment_family"] != "mock_replay_control":
        raise AssertionError("metric endpoint must expose environment-family dimension")
    if metrics[0]["total_terminal_jobs"] != 2:
        raise AssertionError("endpoint fixture should ignore active non-terminal jobs")
    if metrics[0]["success_rate"] != 0.5:
        raise AssertionError("endpoint fixture should report deterministic success rate")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_render_queue_age_uses_durable_job_timestamps__T_L0_CC_026_T_L3B_PERF_015() -> None:
    observed_at = datetime(2026, 5, 5, 12, 0, tzinfo=UTC)
    metrics = build_render_queue_age_metrics(
        (
            RenderJobMetricSample(
                job_id="job-waiting-30s",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="queued",
                queued_at=observed_at - timedelta(seconds=30),
            ),
            RenderJobMetricSample(
                job_id="job-leased-90s",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="leased",
                queued_at=observed_at - timedelta(seconds=120),
                leased_at=observed_at - timedelta(seconds=30),
            ),
            RenderJobMetricSample(
                job_id="job-other-env",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="backup_replay_control",
                status="queued",
                queued_at=observed_at - timedelta(seconds=300),
            ),
            RenderJobMetricSample(
                job_id="job-without-queued-at",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="created",
            ),
        ),
        observed_at=observed_at,
    )

    primary = next(
        metric for metric in metrics if metric.environment_family == "mock_replay_control"
    )
    backup = next(
        metric for metric in metrics if metric.environment_family == "backup_replay_control"
    )

    if primary.metric_name != "median_render_queue_age_seconds":
        raise AssertionError("metric must be explicitly named for dashboard/CI collection")
    if primary.patch_line != "current_patch" or primary.client_version != "current_patch":
        raise AssertionError("queue age dimensions must include patch and client version")
    if primary.observed_jobs != 2:
        raise AssertionError("queue age must use rows with durable queued timestamps")
    if primary.median_queue_age_seconds != 60.0:
        raise AssertionError("median queue age should be computed from queued/leased timestamps")
    if backup.median_queue_age_seconds != 300.0:
        raise AssertionError("queue age must be grouped by render environment family")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_render_queue_age_metric_endpoint__T_L0_CC_026_T_L3B_PERF_015() -> None:
    client = TestClient(app)
    metrics = client.get("/render-host/metrics/render-queue-age").json()

    if metrics[0]["metric_name"] != "median_render_queue_age_seconds":
        raise AssertionError("metric endpoint must expose the canonical queue-age metric name")
    if metrics[0]["patch_line"] != "current_patch":
        raise AssertionError("metric endpoint must expose patch-line dimension")
    if metrics[0]["client_version"] != "current_patch":
        raise AssertionError("metric endpoint must expose client-version dimension")
    if metrics[0]["environment_family"] != "mock_replay_control":
        raise AssertionError("metric endpoint must expose environment-family dimension")
    if metrics[0]["observed_jobs"] != 2:
        raise AssertionError("endpoint fixture should count durable queued timestamp rows")
    if metrics[0]["median_queue_age_seconds"] != 60.0:
        raise AssertionError("endpoint fixture should report deterministic median queue age")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_alignment_confidence_distribution_counts_low_outputs__T_L0_CC_026_T_L3B_PERF_008() -> None:
    metrics = build_alignment_confidence_metrics(
        (
            RenderJobMetricSample(
                job_id="job-high",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="completed",
                alignment_confidence=0.96,
            ),
            RenderJobMetricSample(
                job_id="job-medium",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="completed",
                alignment_confidence=0.80,
            ),
            RenderJobMetricSample(
                job_id="job-low",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="completed_partial",
                alignment_confidence=0.58,
            ),
            RenderJobMetricSample(
                job_id="job-unaligned",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="completed_partial",
                alignment_confidence=0.24,
            ),
            RenderJobMetricSample(
                job_id="job-other-env",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="backup_replay_control",
                status="completed_partial",
                alignment_confidence=0.49,
            ),
            RenderJobMetricSample(
                job_id="job-without-alignment",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="rendering",
            ),
        )
    )

    primary = next(
        metric for metric in metrics if metric.environment_family == "mock_replay_control"
    )
    backup = next(
        metric for metric in metrics if metric.environment_family == "backup_replay_control"
    )

    if primary.metric_name != "render_alignment_confidence_distribution":
        raise AssertionError("metric must be explicitly named for dashboard/CI collection")
    if primary.patch_line != "current_patch" or primary.client_version != "current_patch":
        raise AssertionError("alignment metric dimensions must include patch/client version")
    if primary.observed_outputs != 4:
        raise AssertionError("alignment metrics should ignore samples without confidence")
    if primary.high_confidence_jobs != 1 or primary.medium_confidence_jobs != 1:
        raise AssertionError("high and medium alignment should be bucketed separately")
    if primary.low_confidence_jobs != 1 or primary.unaligned_jobs != 1:
        raise AssertionError("low-alignment outputs must count in the distribution")
    if primary.vod_confirmed_eligible_jobs != 2:
        raise AssertionError("only high/medium aligned outputs may be vod_confirmed eligible")
    if backup.unaligned_jobs != 1:
        raise AssertionError("alignment metrics must group by render environment family")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_alignment_confidence_metric_endpoint__T_L0_CC_026_T_L3B_PERF_008() -> None:
    client = TestClient(app)
    metrics = client.get("/render-host/metrics/alignment-confidence").json()

    if metrics[0]["metric_name"] != "render_alignment_confidence_distribution":
        raise AssertionError("endpoint must expose the canonical alignment metric name")
    if metrics[0]["patch_line"] != "current_patch":
        raise AssertionError("endpoint must expose patch-line dimension")
    if metrics[0]["client_version"] != "current_patch":
        raise AssertionError("endpoint must expose client-version dimension")
    if metrics[0]["environment_family"] != "mock_replay_control":
        raise AssertionError("endpoint must expose render environment family dimension")
    if metrics[0]["observed_outputs"] != 3:
        raise AssertionError("endpoint fixture should count confidence-bearing outputs")
    if metrics[0]["low_confidence_jobs"] != 1:
        raise AssertionError("endpoint fixture must count low-alignment outputs")
    if metrics[0]["vod_confirmed_eligible_jobs"] != 2:
        raise AssertionError("endpoint fixture must separate vod_confirmed eligibility")
