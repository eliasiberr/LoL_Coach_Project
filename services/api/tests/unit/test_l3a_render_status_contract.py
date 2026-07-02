from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.render_status import (
    MAX_RENDER_LEASE_TTL_SECONDS,
    PRIVATE_BETA_MAX_RENDER_CONCURRENCY,
    PRIVATE_BETA_RENDER_PROFILE_ID,
    RenderFailureCode,
    RenderLeasePhase,
    RenderLeaseState,
    RenderStatusContractError,
    RenderWorkerCapabilities,
    RenderWorkerHealth,
    build_render_heartbeat_receipt,
    build_render_status_snapshot,
    detect_patch_client_compatibility,
    evaluate_patch_rollover_render_gate,
    evaluate_private_beta_render_canary_eligibility,
    evaluate_replay_control_readiness,
    l3b_review_outcome_policy,
    map_render_failure_to_user_message,
    plan_render_worker_pool_environment,
    plan_rendered_replay_output_upload,
    plan_replay_render_job_orchestration,
    plan_selected_window_replay_launch_control,
    preview_render_queue_admission,
    preview_render_worker_lease,
    preview_render_worker_lifecycle,
    private_beta_render_notice,
    private_beta_render_profile,
    register_render_worker_capabilities,
    render_failure_code_values,
)
from app.tenant import require_tenant_scope

pytestmark = pytest.mark.layer_3a


def expect_equal(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"expected {expected!r}, got {actual!r}")


def expect_true(value: object, message: str) -> None:
    if value is not True:
        raise AssertionError(message)


def expect_false(value: object, message: str) -> None:
    if value is not False:
        raise AssertionError(message)


def compatible_capabilities() -> RenderWorkerCapabilities:
    return register_render_worker_capabilities(
        worker_id_ref="mock-worker-ref",
        environment_family="mock_replay_control",
        supported_client_versions=("current_patch",),
        supported_profiles=("current_patch_720p30",),
        max_concurrency=1,
        health=RenderWorkerHealth.READY,
        replay_control_enabled=True,
        replay_api_reachable=True,
        replay_api_schema_compatible=True,
    )


def capabilities_payload() -> dict[str, object]:
    return {
        "worker_id_ref": "mock-worker-ref",
        "environment_family": "mock_replay_control",
        "supported_client_versions": ["current_patch"],
        "supported_profiles": ["current_patch_720p30"],
        "max_concurrency": 1,
        "health": "ready",
        "replay_control_enabled": True,
        "replay_api_reachable": True,
        "replay_api_schema_compatible": True,
    }


def test_render_worker_capabilities_are_host_portable__T_L3A_CT_017() -> None:
    capabilities = compatible_capabilities()
    payload = capabilities.as_dict()

    expect_equal(payload["worker_id_ref"], "mock-worker-ref")
    expect_equal(payload["environment_family"], "mock_replay_control")
    expect_equal(payload["host_binding_kind"], "portable_render_worker")
    expect_false(payload["local_path_required"], "API lease contract must not require host paths")
    expect_false(payload["secrets_exposed"], "capability registration must not expose secrets")
    expect_true(capabilities.preflight_ready, "compatible mock capabilities should pass preflight")
    expect_equal(payload["hard_concurrency_cap"], PRIVATE_BETA_MAX_RENDER_CONCURRENCY)
    expect_true(
        capabilities.can_accept_lease_for(
            required_client_version="current_patch",
            render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        ),
        "matching current-patch render jobs should be leaseable",
    )


@pytest.mark.layer_3b
def test_private_beta_render_profile_is_single_cost_controlled_webm_no_audio() -> None:
    """Covers T-L3B-UX-024, T-L3B-UT-021, T-L3B-PERF-001, T-L3B-PERF-002."""
    profile = private_beta_render_profile()
    payload = profile.as_dict()

    expect_equal(profile.profile_id, PRIVATE_BETA_RENDER_PROFILE_ID)
    expect_equal(profile.width_px, 1280)
    expect_equal(profile.height_px, 720)
    expect_equal(profile.frame_rate_fps, 30)
    expect_equal(profile.primary_container, "webm")
    expect_false(profile.audio_enabled, "replay-rendered output must disable audio by default")
    expect_true(profile.selected_window_only, "private beta renders one selected window")
    expect_false(profile.full_game_rendering_allowed, "full-game rendering must stay unavailable")
    expect_false(profile.multi_window_bundle_allowed, "multi-window bundles must stay unavailable")
    expect_false(profile.old_patch_archive_allowed, "old-patch archives must stay unavailable")
    expect_false(profile.public_sla_promise_allowed, "public SLA promises must stay unavailable")
    expect_equal(profile.mp4_policy, "compatibility_required_only")
    expect_true(profile.replay_api_local_only, "Replay API is a local client API")
    expect_false(profile.rofl_cloud_decoder_available, ".rofl files are not cloud videos")
    expect_equal(payload["profile_id"], "current_patch_720p30")


@pytest.mark.layer_3b
def test_private_beta_render_notice_avoids_instant_or_sla_promises__T_L3B_UT_022_T_L3B_UX_025() -> (
    None
):
    notice = private_beta_render_notice()
    serialized = " ".join(str(value) for value in notice.as_dict().values()).lower()

    if "beta" not in serialized:
        raise AssertionError("private beta copy must label replay rendering as beta")
    if "restore" not in serialized and "restored" not in serialized:
        raise AssertionError("private beta copy must say technical failures restore review units")
    if "optional" not in serialized:
        raise AssertionError("private beta copy must say fallback video is optional")
    expect_false(notice.instant_processing_promised, "copy must not promise instant processing")
    expect_false(notice.public_sla_promise_allowed, "copy must not promise a public SLA")


@pytest.mark.layer_3b
def test_private_beta_render_canary_eligibility_restores_units_and_blocks_unproven_capacity__T_L3B_CT_009_T_L3B_PERF_011_T_L3B_PERF_013() -> (  # noqa: E501
    None
):
    blocked = evaluate_private_beta_render_canary_eligibility(
        capabilities=(compatible_capabilities(),),
        riot_policy_reviewed=False,
        account_session_model_verified=False,
        host_runtime_ready=False,
        replay_api_ready=False,
        codec_storage_ready=False,
        active_render_jobs=PRIVATE_BETA_MAX_RENDER_CONCURRENCY,
    )

    expect_false(blocked.eligible, "unproven policy/runtime/capacity must block canary")
    for reason in (
        "riot_policy_not_reviewed",
        "account_session_model_not_verified",
        "host_runtime_not_ready",
        "replay_api_not_ready",
        "codec_storage_not_ready",
        "capacity_unavailable",
    ):
        if reason not in blocked.blocking_reasons:
            raise AssertionError(f"eligibility artifact must expose {reason}")
    expect_equal(blocked.review_unit_state, "released")
    expect_equal(blocked.review_unit_action, "restore_review_unit")
    expect_false(blocked.credit_consumption_allowed, "blocked canaries must not consume credits")
    expect_true(blocked.fallback_video_allowed, "fallback video remains optional")
    expect_true(blocked.timeline_only_allowed, "timeline-only review remains available")
    expect_false(blocked.ordinary_ci_blocked, "not-ready real canary must not block normal CI")
    expect_false(blocked.full_game_rendering_allowed, "eligibility must stay selected-window")

    eligible = evaluate_private_beta_render_canary_eligibility(
        capabilities=(compatible_capabilities(),),
        riot_policy_reviewed=True,
        account_session_model_verified=True,
        host_runtime_ready=True,
        replay_api_ready=True,
        codec_storage_ready=True,
        active_render_jobs=PRIVATE_BETA_MAX_RENDER_CONCURRENCY - 1,
    )

    expect_true(eligible.eligible, "all private beta gates passing should allow canary")
    expect_equal(eligible.review_unit_state, "not_required_private_beta")
    expect_equal(eligible.review_unit_action, "record_private_beta_usage_without_consumption")
    expect_false(eligible.credit_consumption_allowed, "private beta does not consume paid credit")


@pytest.mark.layer_3b
def test_required_render_failure_enum_maps_every_code__T_L3B_CT_010_to_T_L3B_CT_044() -> None:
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

    expect_equal(set(render_failure_code_values()), expected_codes)
    for failure_code in RenderFailureCode:
        mapping = map_render_failure_to_user_message(failure_code)
        payload = mapping.as_dict()

        expect_equal(mapping.failure_code, failure_code)
        expect_false(mapping.review_unit_consumed, "failed renders must not consume review units")
        expect_false(mapping.vod_evidence_available, "failed renders must not create VOD evidence")
        expect_false(mapping.evidence_writes_allowed, "failure mapping must not write evidence")
        expect_false(mapping.model_context_allowed, "failure mapping must not build model context")
        expect_true(mapping.post_game_only, "failure mapping must remain post-game only")
        expect_true(mapping.selected_window_only, "failure mapping stays selected-window scoped")
        expect_false(mapping.billing_decision_allowed, "workers must not decide billing")
        expect_false(mapping.secrets_exposed, "failure mapping must not expose secrets")
        if not payload["message"] or not payload["next_actions"]:
            raise AssertionError(f"{failure_code.value} must include copy and next actions")


@pytest.mark.layer_3b
def test_render_failure_mapping_exposes_honest_next_actions__T_L3B_PERF_017() -> None:
    unsupported_patch = map_render_failure_to_user_message(RenderFailureCode.UNSUPPORTED_PATCH)
    capacity = map_render_failure_to_user_message(RenderFailureCode.CAPACITY_UNAVAILABLE)
    alignment = map_render_failure_to_user_message(RenderFailureCode.ALIGNMENT_LOW)
    policy_block = map_render_failure_to_user_message(
        RenderFailureCode.ANTI_CHEAT_OR_POLICY_BLOCKED
    )

    expect_equal(unsupported_patch.render_job_status, "needs_supported_environment")
    expect_true(
        unsupported_patch.timeline_only_allowed,
        "unsupported patches must allow timeline-only review",
    )
    expect_true(
        unsupported_patch.fallback_video_allowed,
        "unsupported patches may offer optional fallback video",
    )
    if "patch-bound" not in unsupported_patch.message:
        raise AssertionError("unsupported patch copy must explain patch-bound playback")

    expect_equal(capacity.render_job_status, "queued")
    expect_true(capacity.retry_allowed, "capacity failures should be retryable")
    expect_true(capacity.wait_for_capacity_allowed, "capacity failures should allow waiting")
    expect_true(capacity.review_unit_restored, "capacity failures must restore review units")

    expect_equal(alignment.render_job_status, "completed_partial")
    expect_false(alignment.vod_evidence_available, "low alignment must not create VOD evidence")
    if "vod_confirmed" not in alignment.message:
        raise AssertionError("low alignment copy must block vod_confirmed certainty")

    expect_equal(policy_block.render_job_status, "needs_supported_environment")
    expect_false(policy_block.retry_allowed, "policy/client blocks must pause render expansion")
    expect_true(policy_block.review_unit_restored, "policy/client blocks restore review units")


@pytest.mark.layer_3b
def test_private_beta_concurrency_cap_blocks_over_advertised_workers__T_L3B_PERF_014() -> None:
    with pytest.raises(RenderStatusContractError) as raised:
        register_render_worker_capabilities(
            worker_id_ref="mock-worker-ref",
            environment_family="mock_replay_control",
            supported_client_versions=("current_patch",),
            supported_profiles=(PRIVATE_BETA_RENDER_PROFILE_ID,),
            max_concurrency=PRIVATE_BETA_MAX_RENDER_CONCURRENCY + 1,
            health=RenderWorkerHealth.READY,
            replay_control_enabled=True,
            replay_api_reachable=True,
            replay_api_schema_compatible=True,
        )

    expect_equal(raised.value.error_code, "render_concurrency_cap_exceeded")
    expect_equal(raised.value.blocked_resource, "max_concurrency")


@pytest.mark.layer_3b
def test_render_queue_admission_queues_when_concurrency_is_saturated__T_L3B_PERF_014() -> None:
    capabilities = register_render_worker_capabilities(
        worker_id_ref="mock-worker-ref",
        environment_family="mock_replay_control",
        supported_client_versions=("current_patch",),
        supported_profiles=(PRIVATE_BETA_RENDER_PROFILE_ID,),
        max_concurrency=PRIVATE_BETA_MAX_RENDER_CONCURRENCY,
        health=RenderWorkerHealth.READY,
        replay_control_enabled=True,
        replay_api_reachable=True,
        replay_api_schema_compatible=True,
    )

    immediate = preview_render_queue_admission(
        capabilities=capabilities,
        active_render_jobs=PRIVATE_BETA_MAX_RENDER_CONCURRENCY - 1,
        queued_render_jobs=0,
    )
    queued = preview_render_queue_admission(
        capabilities=capabilities,
        active_render_jobs=PRIVATE_BETA_MAX_RENDER_CONCURRENCY,
        queued_render_jobs=2,
    )

    expect_true(immediate.accepted_for_lease, "capacity below the cap should lease immediately")
    expect_false(immediate.saturated, "capacity below the cap is not saturated")
    expect_false(queued.accepted_for_lease, "saturated capacity must not lease immediately")
    expect_true(queued.queue_required, "saturated capacity must queue the render")
    expect_true(queued.saturated, "saturation metric must be explicit")
    expect_equal(queued.queue_depth_after_admission, 3)
    expect_equal(queued.metric_name, "render_queue_saturation")


@pytest.mark.layer_3b
def test_patch_client_compatibility_accepts_current_patch_ready_worker__T_L3B_UT_027() -> None:
    compatibility = detect_patch_client_compatibility(
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=(compatible_capabilities(),),
        requested_environment_family="mock_replay_control",
    )
    payload = compatibility.as_dict()

    expect_true(compatibility.compatible, "current-patch ready workers should be compatible")
    expect_equal(compatibility.status, "compatible")
    expect_equal(compatibility.blocked_reason, None)
    expect_equal(payload["compatible_worker_refs"], ["mock-worker-ref"])
    expect_equal(payload["fallback_options"], [])
    expect_true(payload["current_patch_only"], "L3B must stay current-patch only")
    expect_false(payload["old_patch_archive_allowed"], "old-patch archives stay unavailable")
    expect_true(payload["selected_window_only"], "compatibility is for selected-window renders")
    expect_false(payload["public_sla_promise_allowed"], "compatibility must not imply an SLA")
    expect_false(payload["secrets_exposed"], "compatibility payload must not expose secrets")


@pytest.mark.layer_3b
def test_patch_client_compatibility_waits_for_unsupported_patch__T_L3B_UT_027() -> None:
    worker = register_render_worker_capabilities(
        worker_id_ref="old-patch-capable-worker",
        environment_family="mock_replay_control",
        supported_client_versions=("previous_patch",),
        supported_profiles=(PRIVATE_BETA_RENDER_PROFILE_ID,),
        max_concurrency=1,
        health=RenderWorkerHealth.READY,
        replay_control_enabled=True,
        replay_api_reachable=True,
        replay_api_schema_compatible=True,
    )

    compatibility = detect_patch_client_compatibility(
        required_client_version="previous_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=(worker,),
    )
    payload = compatibility.as_dict()

    expect_false(compatibility.compatible, "L3B must not serve old patch archives")
    expect_equal(compatibility.status, "waiting_for_supported_environment")
    expect_equal(compatibility.blocked_reason, "unsupported_patch_or_client")
    expect_equal(payload["compatible_worker_refs"], [])
    expect_equal(payload["incompatible_worker_refs"], ["old-patch-capable-worker"])
    expect_equal(
        payload["fallback_options"],
        ["timeline_only_review", "manual_video_upload", "retry_compatible_environment"],
    )
    expect_false(payload["old_patch_archive_allowed"], "old patch support must remain false")


@pytest.mark.layer_3b
def test_render_job_orchestration_queues_selected_window_post_game_jobs__T_L3B_IT_023() -> None:
    plan = plan_replay_render_job_orchestration(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="post_game_eligible",
        replay_asset_id="replay-asset-1",
        review_window_id="review-window-1",
        match_id="match-1",
        target_participant_puuid="subject-puuid",
        selected_window_start_ms=120_000,
        selected_window_end_ms=150_000,
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=compatible_capabilities(),
        active_render_jobs=0,
        queued_render_jobs=0,
    )
    payload = plan.as_dict()

    expect_true(plan.render_job_id.startswith("replay-render-job-"), "job id should be opaque")
    expect_equal(plan.status, "queued")
    expect_equal(
        payload["planned_transitions"],
        ["created", "render_planning", "waiting_for_supported_environment", "queued"],
    )
    expect_equal(payload["tenant_filters"], {"tenant_id": "tenant-a", "user_id": "user-a"})
    expect_true(plan.post_game_only, "orchestration must remain post-game only")
    expect_true(plan.selected_window_only, "orchestration must stay selected-window only")
    expect_true(plan.lease_preview_allowed, "compatible unsaturated jobs may advance to lease")
    expect_false(plan.evidence_writes_allowed, "planning must not write VOD evidence")
    expect_false(plan.model_context_allowed, "planning must not assemble model context")
    expect_false(plan.billing_decision_allowed, "planning must not decide billing")
    expect_false(plan.secrets_exposed, "planning payload must not expose secrets")
    if plan.patch_client_compatibility is None:
        raise AssertionError("orchestration must include patch/client compatibility")
    expect_true(
        plan.patch_client_compatibility.compatible,
        "orchestration must use compatible patch/client detection",
    )
    if plan.queue_admission is None:
        raise AssertionError("queued orchestration must include queue admission metrics")
    expect_true(
        plan.queue_admission.accepted_for_lease,
        "unsaturated queue admission should allow lease preview",
    )


@pytest.mark.layer_3b
def test_render_job_orchestration_waits_for_unsupported_patch__T_L3B_UT_027() -> None:
    plan = plan_replay_render_job_orchestration(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="post_game_eligible",
        replay_asset_id="replay-asset-1",
        review_window_id="review-window-1",
        match_id="match-1",
        target_participant_puuid="subject-puuid",
        selected_window_start_ms=120_000,
        selected_window_end_ms=150_000,
        required_client_version="previous_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=compatible_capabilities(),
        active_render_jobs=0,
        queued_render_jobs=0,
    )

    expect_equal(plan.status, "waiting_for_supported_environment")
    expect_false(plan.lease_preview_allowed, "unsupported patches must not advance to lease")
    if plan.patch_client_compatibility is None:
        raise AssertionError("waiting orchestration must expose compatibility details")
    expect_equal(plan.patch_client_compatibility.blocked_reason, "unsupported_patch_or_client")


@pytest.mark.layer_3b
def test_l3b_partial_limited_outcomes_require_acceptance_or_restore__T_L3B_E2E_002() -> None:
    needs_more_context = l3b_review_outcome_policy(outcome="needs_more_context")
    partial_waiting = l3b_review_outcome_policy(outcome="completed_partial")
    partial_accepted = l3b_review_outcome_policy(
        outcome="completed_partial",
        user_accepted=True,
    )
    limited_waiting = l3b_review_outcome_policy(outcome="limited_data")

    expect_true(needs_more_context.needs_more_context, "needs_more_context flag must be explicit")
    expect_false(
        needs_more_context.usable_review_available,
        "needs_more_context cannot consume a review unit",
    )
    expect_true(needs_more_context.review_unit_restored, "unusable outcomes restore units")
    expect_true(needs_more_context.refund_required, "unusable outcomes require refund/release")

    expect_true(partial_waiting.completed_partial, "partial flag must be independent")
    expect_false(partial_waiting.limited_data, "partial alone must not imply limited data")
    expect_true(
        partial_waiting.user_acceptance_required,
        "partial usable reviews require acceptance before unit use",
    )
    expect_false(partial_waiting.review_unit_consumed, "partial waits before acceptance")
    expect_true(partial_waiting.review_unit_restored, "partial restores until accepted")
    expect_equal(
        partial_waiting.next_actions,
        ("accept_partial_review", "retry_missing_window", "release_review_unit"),
    )

    expect_true(partial_accepted.review_unit_consumed, "accepted partial consumes one unit")
    expect_false(partial_accepted.review_unit_restored, "accepted partial no longer restores")
    expect_true(
        partial_accepted.memory_eligible, "accepted strong partial may become memory eligible"
    )
    expect_false(
        partial_accepted.mistake_occurrence_written,
        "L3B must not write mistake occurrences before L4",
    )

    expect_true(limited_waiting.limited_data, "limited_data flag must be explicit")
    expect_true(
        limited_waiting.user_acceptance_required,
        "limited usable reviews require explicit acceptance",
    )
    expect_false(limited_waiting.memory_eligible, "limited data is not memory eligible in L3B")
    expect_false(limited_waiting.review_unit_consumed, "limited waits before acceptance")
    expect_true(limited_waiting.review_unit_restored, "limited restores until accepted")


@pytest.mark.layer_3b
def test_patch_rollover_render_gate_blocks_public_expansion_until_canary__T_L3B_IT_028() -> None:
    passed = evaluate_patch_rollover_render_gate(
        current_patch_successful=True,
        old_replay_status="unsupported_patch",
    )
    blocked = evaluate_patch_rollover_render_gate(
        current_patch_successful=True,
        old_replay_status="completed",
    )

    expect_true(passed.public_expansion_allowed, "successful rollover canary may open expansion")
    expect_equal(passed.failure_code, RenderFailureCode.UNSUPPORTED_PATCH)
    expect_true(passed.review_unit_restored, "old replay unsupported patch restores unit")
    expect_equal(
        passed.as_dict()["fallback_options"],
        ["timeline_only_review", "manual_video_upload", "retry_compatible_environment"],
    )
    expect_true(passed.selected_window_only, "rollover gate remains selected-window scoped")
    expect_false(
        passed.full_game_rendering_allowed, "rollover gate must not enable full-game render"
    )
    expect_false(passed.public_sla_promise_allowed, "rollover gate must not promise public SLA")

    expect_false(blocked.public_expansion_allowed, "unexpected old replay success blocks expansion")
    expect_equal(blocked.reason_code, "patch_rollover_gate_blocks_public_expansion")


@pytest.mark.layer_3b
def test_render_job_orchestration_blocks_active_cross_tenant_and_full_game__T_L3B_IT_023() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")

    with pytest.raises(RenderStatusContractError) as active:
        plan_replay_render_job_orchestration(
            scope=scope,
            source_tenant_id="tenant-a",
            source_user_id="user-a",
            source_session_id="source-session-1",
            source_session_state="active",
            replay_asset_id="replay-asset-1",
            review_window_id="review-window-1",
            match_id="match-1",
            target_participant_puuid="subject-puuid",
            selected_window_start_ms=120_000,
            selected_window_end_ms=150_000,
            required_client_version="current_patch",
            render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
            capabilities=compatible_capabilities(),
            active_render_jobs=0,
            queued_render_jobs=0,
        )
    expect_equal(active.value.error_code, "not_yet_post_game")
    expect_equal(active.value.blocked_resource, "render_job_orchestration")

    with pytest.raises(RenderStatusContractError) as cross_tenant:
        plan_replay_render_job_orchestration(
            scope=scope,
            source_tenant_id="tenant-b",
            source_user_id="user-a",
            source_session_id="source-session-1",
            source_session_state="processing",
            replay_asset_id="replay-asset-1",
            review_window_id="review-window-1",
            match_id="match-1",
            target_participant_puuid="subject-puuid",
            selected_window_start_ms=120_000,
            selected_window_end_ms=150_000,
            required_client_version="current_patch",
            render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
            capabilities=compatible_capabilities(),
            active_render_jobs=0,
            queued_render_jobs=0,
        )
    expect_equal(cross_tenant.value.error_code, "cross_tenant_access_blocked")
    expect_equal(cross_tenant.value.blocked_resource, "replay_render_jobs.source_session_id")

    with pytest.raises(RenderStatusContractError) as full_game:
        plan_replay_render_job_orchestration(
            scope=scope,
            source_tenant_id="tenant-a",
            source_user_id="user-a",
            source_session_id="source-session-1",
            source_session_state="processing",
            replay_asset_id="replay-asset-1",
            review_window_id="review-window-1",
            match_id="match-1",
            target_participant_puuid="subject-puuid",
            selected_window_start_ms=120_000,
            selected_window_end_ms=150_000,
            required_client_version="current_patch",
            render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
            capabilities=compatible_capabilities(),
            active_render_jobs=0,
            queued_render_jobs=0,
            full_game_rendering_requested=True,
        )
    expect_equal(full_game.value.error_code, "full_game_rendering_blocked")


@pytest.mark.layer_3b
def test_render_job_orchestration_source_deleted_disables_retrieval__T_L3B_IT_023() -> None:
    plan = plan_replay_render_job_orchestration(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="published",
        replay_asset_id="replay-asset-1",
        review_window_id="review-window-1",
        match_id="match-1",
        target_participant_puuid="subject-puuid",
        selected_window_start_ms=120_000,
        selected_window_end_ms=150_000,
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=compatible_capabilities(),
        active_render_jobs=0,
        queued_render_jobs=0,
        source_deleted=True,
    )

    expect_equal(plan.status, "source_deleted")
    expect_equal(plan.planned_transitions, ("created", "source_deleted"))
    expect_false(plan.retrieval_allowed, "deleted source must disable retrieval immediately")
    expect_false(plan.signed_url_allowed, "deleted source must revoke signed URLs immediately")
    expect_false(plan.evidence_writes_allowed, "deleted source must block evidence writes")
    expect_false(plan.model_context_allowed, "deleted source must block model context")
    expect_false(plan.lease_preview_allowed, "deleted source must not advance to lease")


@pytest.mark.layer_3b
def test_render_worker_pool_plan_selects_one_environment_under_private_cap__T_L3B_IT_024() -> None:
    second_worker = register_render_worker_capabilities(
        worker_id_ref="mock-worker-ref-2",
        environment_family="mock_replay_control",
        supported_client_versions=("current_patch",),
        supported_profiles=(PRIVATE_BETA_RENDER_PROFILE_ID,),
        max_concurrency=1,
        health=RenderWorkerHealth.READY,
        replay_control_enabled=True,
        replay_api_reachable=True,
        replay_api_schema_compatible=True,
    )
    plan = plan_render_worker_pool_environment(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="processing",
        active_environment_ref="current-patch-env-1",
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=(compatible_capabilities(), second_worker),
        active_render_jobs=1,
        queued_render_jobs=0,
        requested_environment_family="mock_replay_control",
    )
    payload = plan.as_dict()

    expect_true(plan.pool_id.startswith("render-worker-pool-"), "pool id should be opaque")
    expect_equal(plan.status, "ready")
    expect_equal(plan.environment_family, "mock_replay_control")
    expect_equal(plan.worker_count, 2)
    expect_equal(plan.ready_worker_count, 2)
    expect_equal(plan.max_pool_concurrency, PRIVATE_BETA_MAX_RENDER_CONCURRENCY)
    expect_equal(plan.hard_concurrency_cap, PRIVATE_BETA_MAX_RENDER_CONCURRENCY)
    expect_true(plan.lease_preview_allowed, "pool below hard cap should allow lease preview")
    expect_true(plan.single_environment_active, "L3B must plan one environment family")
    expect_true(plan.selected_window_only, "worker pool plan must stay selected-window only")
    expect_false(plan.local_path_required, "API pool plan must not expose host paths")
    expect_false(plan.billing_decision_allowed, "pool plan must not decide billing")
    expect_false(plan.secrets_exposed, "pool plan must not expose secrets")
    expect_equal(payload["selected_worker_refs"], ["mock-worker-ref", "mock-worker-ref-2"])
    if plan.patch_client_compatibility is None:
        raise AssertionError("worker pool plan must include patch/client compatibility")
    expect_equal(
        plan.patch_client_compatibility.compatible_worker_refs,
        ("mock-worker-ref", "mock-worker-ref-2"),
    )
    if plan.queue_admission is None:
        raise AssertionError("ready pool must include queue admission")
    expect_equal(plan.queue_admission.metric_name, "render_queue_saturation")


@pytest.mark.layer_3b
def test_worker_pool_blocks_multi_env_and_active_sessions__T_L3B_IT_024() -> None:
    alternate_environment = register_render_worker_capabilities(
        worker_id_ref="mock-worker-ref-2",
        environment_family="other_replay_control",
        supported_client_versions=("current_patch",),
        supported_profiles=(PRIVATE_BETA_RENDER_PROFILE_ID,),
        max_concurrency=1,
        health=RenderWorkerHealth.READY,
        replay_control_enabled=True,
        replay_api_reachable=True,
        replay_api_schema_compatible=True,
    )

    with pytest.raises(RenderStatusContractError) as active:
        plan_render_worker_pool_environment(
            scope=require_tenant_scope("tenant-a", "user-a"),
            source_tenant_id="tenant-a",
            source_user_id="user-a",
            source_session_id="source-session-1",
            source_session_state="active",
            active_environment_ref="current-patch-env-1",
            required_client_version="current_patch",
            render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
            capabilities=(compatible_capabilities(),),
            active_render_jobs=0,
            queued_render_jobs=0,
        )
    expect_equal(active.value.error_code, "not_yet_post_game")
    expect_equal(active.value.blocked_resource, "render_worker_pool")

    with pytest.raises(RenderStatusContractError) as multiple_environments:
        plan_render_worker_pool_environment(
            scope=require_tenant_scope("tenant-a", "user-a"),
            source_tenant_id="tenant-a",
            source_user_id="user-a",
            source_session_id="source-session-1",
            source_session_state="processing",
            active_environment_ref="current-patch-env-1",
            required_client_version="current_patch",
            render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
            capabilities=(compatible_capabilities(), alternate_environment),
            active_render_jobs=0,
            queued_render_jobs=0,
        )
    expect_equal(multiple_environments.value.error_code, "multiple_render_environments_blocked")
    expect_equal(multiple_environments.value.blocked_resource, "environment_family")


@pytest.mark.layer_3b
def test_render_worker_pool_plan_waits_without_compatible_ready_worker__T_L3B_IT_024() -> None:
    unavailable_worker = register_render_worker_capabilities(
        worker_id_ref="mock-worker-ref-unavailable",
        environment_family="mock_replay_control",
        supported_client_versions=("current_patch",),
        supported_profiles=(PRIVATE_BETA_RENDER_PROFILE_ID,),
        max_concurrency=1,
        health=RenderWorkerHealth.UNAVAILABLE,
        replay_control_enabled=True,
        replay_api_reachable=True,
        replay_api_schema_compatible=True,
    )
    plan = plan_render_worker_pool_environment(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="published",
        active_environment_ref="current-patch-env-1",
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=(unavailable_worker,),
        active_render_jobs=0,
        queued_render_jobs=0,
    )

    expect_equal(plan.status, "waiting_for_supported_environment")
    expect_equal(plan.ready_worker_count, 0)
    expect_equal(plan.unavailable_worker_count, 1)
    expect_false(plan.lease_preview_allowed, "unavailable pools must not lease")
    expect_equal(
        plan.as_dict()["fallback_options"],
        ["timeline_only_review", "manual_video_upload", "retry_compatible_environment"],
    )


@pytest.mark.layer_3b
def test_replay_control_readiness_accepts_ready_worker_preflight__T_L3B_IT_025() -> None:
    readiness = evaluate_replay_control_readiness(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="processing",
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=compatible_capabilities(),
        recording_path_ref="worker-scratch-review-folder",
        recording_path_writable=True,
    )
    payload = readiness.as_dict()

    expect_true(readiness.ready, "ready replay control should pass worker preflight")
    expect_equal(readiness.status, "ready")
    expect_equal(readiness.blocked_reason, None)
    expect_equal(readiness.worker_id_ref, "mock-worker-ref")
    expect_equal(payload["tenant_filters"], {"tenant_id": "tenant-a", "user_id": "user-a"})
    expect_true(payload["replay_control_enabled"], "Replay API control must be enabled")
    expect_true(payload["replay_api_reachable"], "Replay API must be reachable")
    expect_true(payload["replay_api_schema_compatible"], "Replay API schema must be compatible")
    expect_true(payload["recording_path_writable"], "worker recording path must be writable")
    expect_true(readiness.lease_preview_allowed, "ready preflight may accept a lease")
    expect_true(readiness.evidence_writes_allowed, "ready worker may write render evidence")
    expect_true(readiness.post_game_only, "readiness stays post-game only")
    expect_true(readiness.selected_window_only, "readiness stays selected-window only")
    expect_false(payload["local_path_exposed"], "readiness must not expose host-local paths")
    expect_false(payload["billing_decision_allowed"], "readiness must not decide billing")
    expect_false(payload["secrets_exposed"], "readiness must not expose secrets")
    if readiness.patch_client_compatibility is None:
        raise AssertionError("readiness must include patch/client compatibility details")
    expect_true(
        readiness.patch_client_compatibility.compatible,
        "readiness must require compatible patch/client support",
    )


@pytest.mark.layer_3b
def test_replay_control_readiness_blocks_missing_replay_api_or_recording_path__T_L3B_IT_025() -> (
    None
):
    unreachable_worker = register_render_worker_capabilities(
        worker_id_ref="mock-worker-ref",
        environment_family="mock_replay_control",
        supported_client_versions=("current_patch",),
        supported_profiles=(PRIVATE_BETA_RENDER_PROFILE_ID,),
        max_concurrency=1,
        health=RenderWorkerHealth.READY,
        replay_control_enabled=True,
        replay_api_reachable=False,
        replay_api_schema_compatible=True,
    )

    unreachable = evaluate_replay_control_readiness(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="processing",
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=unreachable_worker,
        recording_path_ref="worker-scratch-review-folder",
        recording_path_writable=True,
    )
    unwritable = evaluate_replay_control_readiness(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="processing",
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=compatible_capabilities(),
        recording_path_ref="worker-scratch-review-folder",
        recording_path_writable=False,
    )

    expect_false(unreachable.ready, "unreachable Replay API must block readiness")
    expect_equal(unreachable.status, "worker_preflight_blocked")
    expect_equal(unreachable.blocked_reason, "replay_api_unreachable")
    expect_equal(
        unreachable.not_ready_reasons,
        ("replay_api_unreachable",),
    )
    expect_equal(unreachable.failure_code, RenderFailureCode.REPLAY_API_UNAVAILABLE)
    expect_false(unreachable.lease_preview_allowed, "blocked preflight must not lease")
    expect_equal(
        unreachable.as_dict()["fallback_options"],
        ["timeline_only_review", "manual_video_upload", "retry_compatible_environment"],
    )
    expect_false(unwritable.ready, "unwritable local recording area must block readiness")
    expect_equal(unwritable.blocked_reason, "recording_path_not_writable")
    expect_equal(unwritable.failure_code, RenderFailureCode.RECORDING_OUTPUT_MISSING)


@pytest.mark.layer_3b
def test_preflight_failure_metadata_blocks_api_lease_acceptance__T_L3B_IT_025() -> None:
    schema_changed_worker = register_render_worker_capabilities(
        worker_id_ref="mock-worker-ref",
        environment_family="mock_replay_control",
        supported_client_versions=("current_patch",),
        supported_profiles=(PRIVATE_BETA_RENDER_PROFILE_ID,),
        max_concurrency=1,
        health=RenderWorkerHealth.READY,
        replay_control_enabled=True,
        replay_api_reachable=True,
        replay_api_schema_compatible=False,
    )

    expect_equal(
        schema_changed_worker.preflight_not_ready_reasons,
        ("replay_api_schema_changed",),
    )
    expect_equal(
        schema_changed_worker.preflight_failure_code, RenderFailureCode.REPLAY_API_SCHEMA_CHANGED
    )
    compatibility = detect_patch_client_compatibility(
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=(schema_changed_worker,),
    )
    expect_false(compatibility.compatible, "schema-changed workers must not be compatible")
    expect_equal(compatibility.blocked_reason, "replay_api_schema_changed")
    expect_equal(
        compatibility.worker_failure_codes,
        {"mock-worker-ref": "replay_api_schema_changed"},
    )

    lease = preview_render_worker_lease(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_session_id="source-session-1",
        source_session_state="processing",
        render_job_id="render-job-1",
        current_status="queued",
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=schema_changed_worker,
    )

    expect_false(lease.accepted, "failed preflight must block before lease acceptance")
    expect_equal(lease.status, "worker_preflight_blocked")
    expect_equal(lease.blocked_reason, "replay_api_schema_changed")
    expect_equal(lease.failure_code, RenderFailureCode.REPLAY_API_SCHEMA_CHANGED)
    expect_equal(lease.preflight_not_ready_reasons, ("replay_api_schema_changed",))
    expect_true(lease.retry_on_different_worker, "schema failures should retry a compatible worker")


@pytest.mark.layer_3b
def test_replay_control_readiness_blocks_active_cross_tenant_deleted_sources__T_L3B_IT_025() -> (
    None
):
    scope = require_tenant_scope("tenant-a", "user-a")
    with pytest.raises(RenderStatusContractError) as active:
        evaluate_replay_control_readiness(
            scope=scope,
            source_tenant_id="tenant-a",
            source_user_id="user-a",
            source_session_id="source-session-1",
            source_session_state="active",
            required_client_version="current_patch",
            render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
            capabilities=compatible_capabilities(),
            recording_path_ref="worker-scratch-review-folder",
            recording_path_writable=True,
        )
    expect_equal(active.value.error_code, "not_yet_post_game")
    expect_equal(active.value.blocked_resource, "replay_control_readiness")

    with pytest.raises(RenderStatusContractError) as cross_tenant:
        evaluate_replay_control_readiness(
            scope=scope,
            source_tenant_id="tenant-b",
            source_user_id="user-a",
            source_session_id="source-session-1",
            source_session_state="processing",
            required_client_version="current_patch",
            render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
            capabilities=compatible_capabilities(),
            recording_path_ref="worker-scratch-review-folder",
            recording_path_writable=True,
        )
    expect_equal(cross_tenant.value.error_code, "cross_tenant_access_blocked")
    expect_equal(
        cross_tenant.value.blocked_resource,
        "replay_control_readiness.source_session_id",
    )

    deleted = evaluate_replay_control_readiness(
        scope=scope,
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="published",
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=compatible_capabilities(),
        recording_path_ref="worker-scratch-review-folder",
        recording_path_writable=True,
        source_deleted=True,
    )
    expect_false(deleted.ready, "deleted sources must not pass replay-control readiness")
    expect_equal(deleted.status, "source_deleted")
    expect_equal(deleted.blocked_reason, "source_deleted")
    expect_false(deleted.lease_preview_allowed, "deleted sources must not accept leases")
    expect_false(deleted.evidence_writes_allowed, "deleted sources must not write evidence")


@pytest.mark.layer_3b
def test_selected_window_replay_control_plans_server_side_rofl_launch__T_L3B_IT_026() -> None:
    plan = plan_selected_window_replay_launch_control(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="processing",
        render_job_id="render-job-1",
        lease_id="render-lease-1",
        replay_asset_id="replay-asset-1",
        review_window_id="review-window-1",
        target_participant_puuid="subject-puuid",
        input_replay_object_ref="private-replay-object-ref",
        output_recording_ref="private-selected-window-output-ref",
        selected_window_start_ms=120_000,
        selected_window_end_ms=150_000,
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=compatible_capabilities(),
        recording_path_ref="worker-scratch-review-folder",
        recording_path_writable=True,
    )
    payload = plan.as_dict()

    expect_equal(plan.status, "selected_window_control_planned")
    expect_equal(plan.capture_duration_ms, 30_000)
    expect_equal(
        payload["replay_control_operations"],
        [
            "fetch_replay_object",
            "launch_rofl_replay",
            "wait_for_replay_api_ready",
            "seek_selected_window_start",
            "set_target_participant_camera",
            "record_selected_window",
            "stop_recording_at_window_end",
        ],
    )
    expect_equal(
        payload["planned_phases"],
        [
            "fetching_replay",
            "environment_preparing",
            "client_launching",
            "replay_loading",
            "replay_api_ready",
            "seeking_window",
            "recording_window",
        ],
    )
    expect_true(plan.readiness.ready, "selected-window control requires ready Replay API")
    expect_true(plan.recording_allowed, "ready selected-window control should allow recording")
    expect_true(plan.retrieval_allowed, "server-side worker may fetch the private replay object")
    expect_true(plan.signed_url_allowed, "worker may receive a private signed URL server-side")
    expect_true(plan.server_side_only, ".rofl launch must stay server-side")
    expect_true(plan.selected_window_only, "control must stay selected-window only")
    expect_false(plan.full_game_rendering_allowed, "full-game control must remain unavailable")
    expect_false(plan.live_client_control_allowed, "control must never target live clients")
    expect_false(
        plan.native_capture_required,
        "web replay rendering must not require native capture",
    )
    expect_false(
        plan.user_local_recording_required,
        "users must not be asked to record the replay manually",
    )
    expect_false(plan.local_path_exposed, "selected-window control must not expose host paths")
    expect_false(plan.evidence_writes_allowed, "control planning must not publish VOD evidence")
    expect_false(plan.model_context_allowed, "control planning must not assemble model context")
    expect_false(plan.billing_decision_allowed, "workers must not decide billing")
    expect_false(plan.secrets_exposed, "control plan must not expose secrets")


@pytest.mark.layer_3b
def test_selected_window_replay_control_blocks_unready_full_game_deleted_inputs__T_L3B_IT_026() -> (
    None
):
    scope = require_tenant_scope("tenant-a", "user-a")
    unready = plan_selected_window_replay_launch_control(
        scope=scope,
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="processing",
        render_job_id="render-job-1",
        lease_id="render-lease-1",
        replay_asset_id="replay-asset-1",
        review_window_id="review-window-1",
        target_participant_puuid="subject-puuid",
        input_replay_object_ref="private-replay-object-ref",
        output_recording_ref="private-selected-window-output-ref",
        selected_window_start_ms=120_000,
        selected_window_end_ms=150_000,
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=compatible_capabilities(),
        recording_path_ref="worker-scratch-review-folder",
        recording_path_writable=False,
    )
    deleted = plan_selected_window_replay_launch_control(
        scope=scope,
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="published",
        render_job_id="render-job-1",
        lease_id="render-lease-1",
        replay_asset_id="replay-asset-1",
        review_window_id="review-window-1",
        target_participant_puuid="subject-puuid",
        input_replay_object_ref="private-replay-object-ref",
        output_recording_ref="private-selected-window-output-ref",
        selected_window_start_ms=120_000,
        selected_window_end_ms=150_000,
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=compatible_capabilities(),
        recording_path_ref="worker-scratch-review-folder",
        recording_path_writable=True,
        source_deleted=True,
    )

    expect_equal(unready.status, "worker_preflight_blocked")
    expect_equal(unready.blocked_reason, "recording_path_not_writable")
    expect_false(unready.recording_allowed, "unready workers must not record")
    expect_equal(unready.replay_control_operations, ())
    expect_equal(deleted.status, "source_deleted")
    expect_false(deleted.retrieval_allowed, "deleted sources must disable replay retrieval")
    expect_false(deleted.signed_url_allowed, "deleted sources must disable signed URLs")
    expect_false(deleted.recording_allowed, "deleted sources must not record")

    with pytest.raises(RenderStatusContractError) as full_game:
        plan_selected_window_replay_launch_control(
            scope=scope,
            source_tenant_id="tenant-a",
            source_user_id="user-a",
            source_session_id="source-session-1",
            source_session_state="processing",
            render_job_id="render-job-1",
            lease_id="render-lease-1",
            replay_asset_id="replay-asset-1",
            review_window_id="review-window-1",
            target_participant_puuid="subject-puuid",
            input_replay_object_ref="private-replay-object-ref",
            output_recording_ref="private-selected-window-output-ref",
            selected_window_start_ms=120_000,
            selected_window_end_ms=150_000,
            required_client_version="current_patch",
            render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
            capabilities=compatible_capabilities(),
            recording_path_ref="worker-scratch-review-folder",
            recording_path_writable=True,
            full_game_rendering_requested=True,
        )
    expect_equal(full_game.value.error_code, "full_game_rendering_blocked")


@pytest.mark.layer_3b
def test_rendered_replay_output_upload_uses_private_storage_and_checksums__T_L3B_IT_027() -> None:
    plan = plan_rendered_replay_output_upload(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="processing",
        render_job_id="render-job-1",
        lease_id="render-lease-1",
        replay_asset_id="replay-asset-1",
        review_window_id="review-window-1",
        target_participant_puuid="subject-puuid",
        rendered_output_object_ref="private-rendered-output-ref",
        selected_window_start_ms=120_000,
        selected_window_end_ms=150_000,
        required_client_version="current_patch",
        render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        capabilities=compatible_capabilities(),
        recording_path_ref="worker-scratch-review-folder",
        recording_path_writable=True,
        content_type="video/webm",
        byte_size=1_234_567,
        checksum_sha256="a" * 64,
    )
    payload = plan.as_dict()

    expect_equal(plan.status, "rendered_output_upload_ready")
    expect_true(plan.vod_asset_id.startswith("rendered-vod-asset-"), "VOD asset id is opaque")
    expect_equal(plan.storage_bucket, "rendered-assets")
    expect_equal(plan.storage_privacy_class, "private_generated")
    expect_equal(plan.content_type, "video/webm")
    expect_equal(plan.container, "webm")
    expect_equal(plan.byte_size, 1_234_567)
    expect_equal(plan.checksum_sha256, "a" * 64)
    expect_equal(
        payload["upload_operations"],
        [
            "compute_rendered_output_sha256",
            "upload_rendered_output_to_private_storage",
            "verify_private_storage_checksum",
        ],
    )
    expect_equal(
        payload["planned_phases"], ["uploading_rendered_artifact", "verifying_rendered_artifact"]
    )
    expect_true(plan.upload_allowed, "ready rendered outputs may upload to private storage")
    expect_true(plan.private_storage_write_allowed, "upload writes to private object storage")
    expect_true(plan.checksum_verification_required, "rendered output upload must verify checksums")
    expect_true(plan.private_by_default, "rendered VOD output must stay private by default")
    expect_false(plan.public_acl_allowed, "rendered VOD output must never allow public ACLs")
    expect_false(plan.share_link_allowed, "share links wait for later explicit review surfaces")
    expect_false(plan.signed_put_url_exposed, "contract must not expose signed PUT URLs")
    expect_false(plan.local_path_exposed, "contract must not expose worker host paths")
    expect_false(plan.evidence_writes_allowed, "upload must not publish VOD evidence")
    expect_false(plan.model_context_allowed, "upload must not assemble model context")
    expect_false(plan.billing_decision_allowed, "workers must not decide billing")
    expect_false(plan.secrets_exposed, "upload plan must not expose secrets")


@pytest.mark.layer_3b
def test_rendered_replay_output_upload_blocks_invalid_inputs__T_L3B_IT_027() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")

    def make_plan(
        *,
        recording_path_writable: bool = True,
        content_type: str = "video/mp4",
        checksum_sha256: str = "b" * 64,
        current_status: str = "rendering",
        source_deleted: bool = False,
    ):
        return plan_rendered_replay_output_upload(
            scope=scope,
            source_tenant_id="tenant-a",
            source_user_id="user-a",
            source_session_id="source-session-1",
            source_session_state="processing",
            render_job_id="render-job-1",
            lease_id="render-lease-1",
            replay_asset_id="replay-asset-1",
            review_window_id="review-window-1",
            target_participant_puuid="subject-puuid",
            rendered_output_object_ref="private-rendered-output-ref",
            selected_window_start_ms=120_000,
            selected_window_end_ms=150_000,
            required_client_version="current_patch",
            render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
            capabilities=compatible_capabilities(),
            recording_path_ref="worker-scratch-review-folder",
            recording_path_writable=recording_path_writable,
            content_type=content_type,
            byte_size=1_234_567,
            checksum_sha256=checksum_sha256,
            current_status=current_status,
            source_deleted=source_deleted,
        )

    deleted = make_plan(source_deleted=True)
    unready = make_plan(recording_path_writable=False)

    expect_equal(deleted.status, "source_deleted")
    expect_false(deleted.retrieval_allowed, "deleted sources must disable retrieval")
    expect_false(deleted.signed_url_allowed, "deleted sources must disable signed URLs")
    expect_false(deleted.upload_allowed, "deleted sources must not upload rendered outputs")
    expect_false(
        deleted.private_storage_write_allowed,
        "deleted sources must block private object writes",
    )
    expect_equal(unready.status, "worker_preflight_blocked")
    expect_false(unready.upload_allowed, "unready workers must not upload rendered outputs")

    with pytest.raises(RenderStatusContractError) as unsupported_type:
        make_plan(content_type="video/quicktime")
    expect_equal(unsupported_type.value.error_code, "unsupported_render_output_content_type")

    with pytest.raises(RenderStatusContractError) as bad_checksum:
        make_plan(checksum_sha256="z" * 64)
    expect_equal(bad_checksum.value.error_code, "invalid_rendered_output_checksum")

    with pytest.raises(RenderStatusContractError) as not_ready:
        make_plan(current_status="queued")
    expect_equal(not_ready.value.error_code, "render_output_not_ready")


def test_non_portable_worker_bindings_are_rejected__T_L3A_CT_017() -> None:
    with pytest.raises(RenderStatusContractError) as raised:
        register_render_worker_capabilities(
            worker_id_ref="worker\\local-binding",
            environment_family="mock_replay_control",
            supported_client_versions=("current_patch",),
            supported_profiles=("current_patch_720p30",),
            max_concurrency=1,
            health=RenderWorkerHealth.READY,
            replay_control_enabled=True,
            replay_api_reachable=True,
            replay_api_schema_compatible=True,
        )

    expect_equal(raised.value.error_code, "non_portable_worker_binding")
    expect_equal(raised.value.blocked_resource, "worker_id_ref")


def test_render_lease_preview_accepts_queued_post_game_jobs__T_L3A_CT_017() -> None:
    now = datetime(2026, 5, 5, tzinfo=UTC)
    lease = preview_render_worker_lease(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_session_id="source-session-1",
        source_session_state="post_game_eligible",
        render_job_id="render-job-1",
        current_status="queued",
        required_client_version="current_patch",
        render_profile_id="current_patch_720p30",
        capabilities=compatible_capabilities(),
        now=now,
        ttl_seconds=3600,
    )

    expect_true(lease.accepted, "compatible queued render jobs should receive a lease")
    if lease.lease_id is None:
        raise AssertionError("accepted leases must include an opaque lease id")
    expect_true(lease.lease_id.startswith("render-lease-"), "lease ids should be opaque")
    expect_equal(lease.status, "leased")
    expect_equal(lease.worker_lease_state, RenderLeaseState.LEASED)
    expect_equal(lease.expires_at, now + timedelta(seconds=MAX_RENDER_LEASE_TTL_SECONDS))
    expect_equal(lease.lease_ttl_seconds, MAX_RENDER_LEASE_TTL_SECONDS)
    expect_false(lease.billing_decision_allowed, "render workers must never decide billing")
    expect_false(lease.secrets_exposed, "lease payloads must not expose secrets")


def test_render_lease_preview_blocks_active_or_unfinalized_sessions__T_L3A_CT_017() -> None:
    with pytest.raises(RenderStatusContractError) as raised:
        preview_render_worker_lease(
            scope=require_tenant_scope("tenant-a", "user-a"),
            source_session_id="source-session-1",
            source_session_state="active",
            render_job_id="render-job-1",
            current_status="queued",
            required_client_version="current_patch",
            render_profile_id="current_patch_720p30",
            capabilities=compatible_capabilities(),
        )

    expect_equal(raised.value.error_code, "not_yet_post_game")
    expect_equal(raised.value.blocked_resource, "render_worker_lease")


def test_render_lease_preview_falls_back_for_incompatible_worker__T_L3A_CT_017() -> None:
    lease = preview_render_worker_lease(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_session_id="source-session-1",
        source_session_state="processing",
        render_job_id="render-job-1",
        current_status="queued",
        required_client_version="unsupported_patch",
        render_profile_id="current_patch_720p30",
        capabilities=compatible_capabilities(),
    )

    expect_false(lease.accepted, "incompatible workers should not receive leases")
    expect_equal(lease.status, "waiting_for_supported_environment")
    expect_equal(lease.blocked_reason, "unsupported_patch_or_client")
    expect_equal(lease.failure_code, RenderFailureCode.UNSUPPORTED_PATCH)
    expect_equal(
        lease.as_dict()["fallback_options"],
        ["timeline_only_review", "manual_video_upload", "retry_compatible_environment"],
    )


def test_source_deletion_cancels_worker_leases_and_writes__T_L3A_CT_017() -> None:
    lease = preview_render_worker_lease(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_session_id="source-session-1",
        source_session_state="published",
        render_job_id="render-job-1",
        current_status="queued",
        required_client_version="current_patch",
        render_profile_id="current_patch_720p30",
        capabilities=compatible_capabilities(),
        source_deleted=True,
    )

    expect_false(lease.accepted, "deleted sources must not receive worker leases")
    expect_equal(lease.status, "source_deleted")
    expect_equal(lease.worker_lease_state, RenderLeaseState.CANCELLED)

    deleted_at = datetime(2026, 5, 5, tzinfo=UTC)
    snapshot = build_render_status_snapshot(
        render_job_id="render-job-1",
        status="leased",
        source_deleted_at=deleted_at,
    )

    expect_equal(snapshot.status, "source_deleted")
    expect_equal(snapshot.worker_lease_state, RenderLeaseState.CANCELLED)
    expect_false(snapshot.retrieval_allowed, "deleted sources must disable retrieval")
    expect_false(snapshot.signed_url_allowed, "deleted sources must revoke signed URLs")
    expect_false(snapshot.evidence_writes_allowed, "deleted sources must block evidence writes")
    expect_false(snapshot.model_context_allowed, "deleted sources must block model context")


def test_phase_heartbeats_emit_canonical_render_status__T_L3A_CT_017() -> None:
    now = datetime(2026, 5, 5, tzinfo=UTC)
    heartbeat = build_render_heartbeat_receipt(
        source_session_state="processing",
        render_job_id="render-job-1",
        lease_id="lease-1",
        current_status="worker_preflight",
        phase=RenderLeasePhase.SEEKING_WINDOW,
        now=now,
    )

    expect_equal(heartbeat.status, "rendering")
    expect_equal(heartbeat.worker_lease_state, RenderLeaseState.HEARTBEAT_RECEIVED)
    expect_equal(heartbeat.phase, RenderLeasePhase.SEEKING_WINDOW)
    expect_equal(heartbeat.lease_expires_at, now + timedelta(seconds=MAX_RENDER_LEASE_TTL_SECONDS))
    expect_true(heartbeat.evidence_writes_allowed, "active heartbeats may write render evidence")
    expect_false(heartbeat.billing_decision_allowed, "workers must not decide billing")


@pytest.mark.layer_3b
def test_worker_lifecycle_preview_links_capability_lease_heartbeat_and_expiry__T_L3B_UX_027() -> (
    None
):
    now = datetime(2026, 5, 5, tzinfo=UTC)
    lifecycle = preview_render_worker_lifecycle(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="processing",
        render_job_id="render-job-1",
        current_status="queued",
        required_client_version="current_patch",
        render_profile_id="current_patch_720p30",
        capabilities=compatible_capabilities(),
        phase=RenderLeasePhase.WORKER_PREFLIGHT,
        now=now,
    )

    expect_equal(lifecycle.status, "worker_preflight")
    expect_true(lifecycle.lease.accepted, "queued compatible workers should acquire a lease")
    expect_equal(lifecycle.heartbeat.status if lifecycle.heartbeat else None, "worker_preflight")
    expect_equal(lifecycle.lease_expiry_snapshot.worker_lease_state, RenderLeaseState.EXPIRED)
    expect_false(
        lifecycle.lease_expiry_snapshot.evidence_writes_allowed,
        "expired lease snapshots must stop worker evidence writes",
    )
    expect_false(
        lifecycle.lease_expiry_snapshot.model_context_allowed,
        "render lifecycle snapshots must not build model context",
    )
    expect_equal(
        [event.event_type for event in lifecycle.events],
        [
            "capabilities_registered",
            "lease_acquired",
            "phase_heartbeat_recorded",
            "lease_expired",
        ],
    )
    expect_equal(
        lifecycle.events[0].tenant_filters,
        {"tenant_id": "tenant-a", "user_id": "user-a"},
    )
    expect_true(lifecycle.post_game_only, "worker lifecycle must remain post-game only")
    expect_true(
        lifecycle.selected_window_only,
        "worker lifecycle must remain selected-window only",
    )
    expect_false(lifecycle.live_surface_enabled, "worker lifecycle must not enable live surfaces")
    expect_false(
        lifecycle.model_context_allowed,
        "render worker lifecycle must not build model context",
    )
    expect_false(lifecycle.billing_decision_allowed, "render workers must not decide billing")
    expect_false(lifecycle.secrets_exposed, "worker lifecycle must not expose secrets")
    expect_false(
        lifecycle.events[-1].evidence_writes_allowed,
        "expired leases must stop worker evidence writes",
    )


@pytest.mark.layer_3b
def test_worker_lifecycle_source_deletion_cancels_lease_and_writes__T_L3B_UX_027() -> None:
    now = datetime(2026, 5, 5, tzinfo=UTC)
    lifecycle = preview_render_worker_lifecycle(
        scope=require_tenant_scope("tenant-a", "user-a"),
        source_tenant_id="tenant-a",
        source_user_id="user-a",
        source_session_id="source-session-1",
        source_session_state="processing",
        render_job_id="render-job-1",
        current_status="queued",
        required_client_version="current_patch",
        render_profile_id="current_patch_720p30",
        capabilities=compatible_capabilities(),
        source_deleted=True,
        now=now,
    )

    expect_false(lifecycle.lease.accepted, "deleted sources must not acquire leases")
    expect_equal(lifecycle.status, "source_deleted")
    expect_equal(lifecycle.lease.worker_lease_state, RenderLeaseState.CANCELLED)
    expect_equal(lifecycle.lease_expiry_snapshot.status, "source_deleted")
    expect_equal(lifecycle.events[1].event_type, "lease_cancelled")
    expect_false(lifecycle.retrieval_allowed, "deleted sources must disable retrieval")
    expect_false(lifecycle.signed_url_allowed, "deleted sources must revoke signed URLs")
    expect_false(lifecycle.evidence_writes_allowed, "deleted sources must block evidence writes")
    expect_false(lifecycle.model_context_allowed, "deleted sources must block model context")


def test_render_status_api_surface_is_tenant_scoped_and_secret_free__T_L3A_CT_017() -> None:
    client = TestClient(app)
    headers = {"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"}

    capabilities_response = client.post(
        "/vod-replay/render-worker-capabilities",
        headers=headers,
        json=capabilities_payload(),
    )
    expect_equal(capabilities_response.status_code, 202)
    capabilities = capabilities_response.json()
    expect_equal(capabilities["layer"], "L3A")
    expect_equal(capabilities["tenant_id"], "tenant-a")
    expect_equal(capabilities["user_id"], "user-a")
    expect_equal(capabilities["host_binding_kind"], "portable_render_worker")
    expect_false(capabilities["secrets_exposed"], "capability API must not expose secrets")

    lease_response = client.post(
        "/vod-replay/render-leases/preview",
        headers=headers,
        json={
            "source_session_id": "source-session-1",
            "source_session_state": "post_game_eligible",
            "render_job_id": "render-job-1",
            "current_status": "queued",
            "required_client_version": "current_patch",
            "render_profile_id": "current_patch_720p30",
            "capabilities": capabilities_payload(),
        },
    )
    expect_equal(lease_response.status_code, 202)
    lease = lease_response.json()
    expect_true(lease["accepted"], "compatible lease preview should be accepted")
    expect_equal(lease["status"], "leased")
    expect_equal(lease["worker_lease_state"], "leased")
    expect_true(lease["post_game_only"], "lease APIs must stay post-game only")
    expect_false(lease["billing_decision_allowed"], "lease API must not decide billing")

    heartbeat_response = client.post(
        "/vod-replay/render-heartbeats",
        headers=headers,
        json={
            "source_session_state": "processing",
            "render_job_id": "render-job-1",
            "lease_id": lease["lease_id"],
            "current_status": "leased",
            "phase": "worker_preflight",
        },
    )
    expect_equal(heartbeat_response.status_code, 202)
    heartbeat = heartbeat_response.json()
    expect_equal(heartbeat["status"], "worker_preflight")
    expect_equal(heartbeat["worker_lease_state"], "heartbeat_received")
    expect_false(heartbeat["billing_decision_allowed"], "heartbeat API must not decide billing")

    status_response = client.post(
        "/vod-replay/render-statuses",
        headers=headers,
        json={
            "render_job_id": "render-job-1",
            "status": "leased",
            "lease_expires_at": lease["expires_at"],
        },
    )
    expect_equal(status_response.status_code, 202)
    snapshot = status_response.json()
    expect_equal(snapshot["status"], "leased")
    expect_equal(snapshot["worker_lease_state"], "leased")
    expect_true(snapshot["retrieval_allowed"], "active render status should allow retrieval")
    expect_false(snapshot["secrets_exposed"], "status API must not expose secrets")

    if "RIOT_API_KEY" in lease_response.text:
        raise AssertionError("render lease API leaked Riot secret key name")
    if "SUPABASE_SERVICE_ROLE_KEY" in lease_response.text:
        raise AssertionError("render lease API leaked Supabase service key name")
