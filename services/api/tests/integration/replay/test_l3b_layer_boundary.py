import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.migrations.upgrade_to_layer import LAYER_ALEMBIC_TARGETS

pytestmark = [pytest.mark.layer_3b, pytest.mark.migration_boundary]


def test_l3b_upgrade_uses_l3a_schema_head__T_L3B_UT_016_T_L3B_CT_008() -> None:
    if LAYER_ALEMBIC_TARGETS["L3B"] != LAYER_ALEMBIC_TARGETS["L3A"]:
        raise AssertionError("L3B render-host canary must not introduce a separate API DB head")
    if LAYER_ALEMBIC_TARGETS["L3B"] != "0006_l3a_replay_contract":
        raise AssertionError("L3B must upgrade to the active L3 replay/VOD schema boundary")


def test_l3b_layer_is_explicitly_addressable__T_L3B_UT_017_T_L3B_UT_020() -> None:
    if "L3B" not in LAYER_ALEMBIC_TARGETS:
        raise AssertionError("bootstrap L3B upgrade command must be accepted")
    if LAYER_ALEMBIC_TARGETS["L4"] == LAYER_ALEMBIC_TARGETS["L3B"]:
        raise AssertionError("L3B must not leap to L4 habit memory tables")


def test_l3b_private_beta_render_policy_api_contract() -> None:
    """Covers T-L3B-UX-024, UT-021, UT-022, IT-020, UX-025, PERF-001, PERF-002."""
    client = TestClient(app)
    response = client.get(
        "/vod-replay/private-beta-render-policy",
        headers={"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"},
    )

    if response.status_code != 200:
        raise AssertionError(f"expected policy response 200, got {response.status_code}")
    payload = response.json()
    profile = payload["render_profile"]
    notice = payload["beta_notice"]

    if payload["tenant_id"] != "tenant-a" or payload["user_id"] != "user-a":
        raise AssertionError("render policy endpoint must remain tenant scoped")
    if profile["width_px"] != 1280 or profile["height_px"] != 720:
        raise AssertionError("private beta render profile must be 720p")
    if profile["frame_rate_fps"] != 30:
        raise AssertionError("private beta render profile must be 30fps")
    if profile["primary_container"] != "webm":
        raise AssertionError("private beta render profile must be WebM first")
    if profile["audio_enabled"]:
        raise AssertionError("replay-rendered output must not enable audio by default")
    if not profile["selected_window_only"]:
        raise AssertionError("L3B private beta must render selected windows only")
    if profile["full_game_rendering_allowed"] or profile["multi_window_bundle_allowed"]:
        raise AssertionError("L3B private beta must not expose full-game or multi-window rendering")
    if profile["old_patch_archive_allowed"] or profile["public_sla_promise_allowed"]:
        raise AssertionError("L3B private beta must not expose old-patch archives or public SLA")
    if profile["rofl_cloud_decoder_available"]:
        raise AssertionError(".rofl files must not be represented as cloud-decodable video")
    if notice["instant_processing_promised"] or notice["public_sla_promise_allowed"]:
        raise AssertionError("private beta copy must avoid instant-processing and SLA promises")
    if "optional" not in notice["fallback_video_copy"].lower():
        raise AssertionError("private beta copy must say fallback video is optional")
    if payload["forbidden_surfaces_enabled"]:
        raise AssertionError("L3B policy must not enable future-layer surfaces")


def test_l3b_render_failure_mapping_api_exposes_required_enum_and_actions() -> None:
    """Covers T-L3B-CT-010..044 and T-L3B-PERF-017."""
    client = TestClient(app)
    headers = {"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"}

    unsupported_patch = client.post(
        "/vod-replay/render-failures/mapping",
        headers=headers,
        json={"failure_code": "unsupported_patch"},
    )
    capacity = client.post(
        "/vod-replay/render-failures/mapping",
        headers=headers,
        json={"failure_code": "capacity_unavailable"},
    )
    alignment = client.post(
        "/vod-replay/render-failures/mapping",
        headers=headers,
        json={"failure_code": "alignment_low"},
    )

    if unsupported_patch.status_code != 202:
        raise AssertionError(f"expected failure mapping 202, got {unsupported_patch.status_code}")
    payload = unsupported_patch.json()
    required_codes = set(payload["required_failure_codes"])
    if len(required_codes) != 34:
        raise AssertionError("failure mapping endpoint must expose every required L3B enum value")
    for required in {
        "client_auth_required",
        "client_terms_or_update_blocked",
        "anti_cheat_or_policy_blocked",
        "replay_api_unavailable",
        "user_cancelled",
        "source_deleted",
    }:
        if required not in required_codes:
            raise AssertionError(f"missing required render failure code {required}")
    if payload["tenant_id"] != "tenant-a" or payload["user_id"] != "user-a":
        raise AssertionError("failure mapping endpoint must remain tenant scoped")
    if payload["failure_code"] != "unsupported_patch":
        raise AssertionError("failure mapping must preserve the exact backend failure code")
    if payload["render_job_status"] != "needs_supported_environment":
        raise AssertionError("unsupported patches should wait for a supported environment")
    if not payload["timeline_only_allowed"] or not payload["fallback_video_allowed"]:
        raise AssertionError(
            "unsupported patch must allow timeline-only and optional fallback video"
        )
    if payload["review_unit_consumed"] or not payload["review_unit_restored"]:
        raise AssertionError("unsupported patch must not consume the review unit")
    if payload["vod_evidence_available"] or payload["evidence_writes_allowed"]:
        raise AssertionError("failed renders must not fabricate VOD evidence")
    if payload["model_context_allowed"] or payload["billing_decision_allowed"]:
        raise AssertionError("failure mapping must not build model context or decide billing")
    if payload["forbidden_surfaces_enabled"] or payload["secrets_exposed"]:
        raise AssertionError("failure mapping must not expose future surfaces or secrets")

    capacity_payload = capacity.json()
    if capacity_payload["render_job_status"] != "queued":
        raise AssertionError("capacity unavailable should keep the job queued/waiting")
    if not capacity_payload["retry_allowed"] or not capacity_payload["wait_for_capacity_allowed"]:
        raise AssertionError("capacity unavailable must allow wait/retry")
    if "wait_for_capacity" not in capacity_payload["next_actions"]:
        raise AssertionError("capacity unavailable must disclose wait action")

    alignment_payload = alignment.json()
    if alignment_payload["render_job_status"] != "completed_partial":
        raise AssertionError("low alignment should downgrade to partial/limited result")
    if alignment_payload["vod_evidence_available"]:
        raise AssertionError("low alignment must not create vod_confirmed evidence")
    if "vod_confirmed" not in alignment_payload["message"]:
        raise AssertionError("low alignment copy must explicitly block vod_confirmed claims")


def test_l3b_queue_admission_api_enforces_cap_and_saturation_metric__T_L3B_PERF_014() -> None:
    client = TestClient(app)
    headers = {"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"}
    capabilities = {
        "worker_id_ref": "mock-worker-ref",
        "environment_family": "mock_replay_control",
        "supported_client_versions": ["current_patch"],
        "supported_profiles": ["current_patch_720p30"],
        "max_concurrency": 2,
        "health": "ready",
        "replay_control_enabled": True,
        "replay_api_reachable": True,
        "replay_api_schema_compatible": True,
    }

    saturated = client.post(
        "/vod-replay/render-queue/admission-preview",
        headers=headers,
        json={
            "capabilities": capabilities,
            "active_render_jobs": 2,
            "queued_render_jobs": 1,
        },
    )
    over_cap = client.post(
        "/vod-replay/render-queue/admission-preview",
        headers=headers,
        json={
            "capabilities": {**capabilities, "max_concurrency": 3},
            "active_render_jobs": 0,
            "queued_render_jobs": 0,
        },
    )

    if saturated.status_code != 202:
        raise AssertionError(f"expected saturated admission 202, got {saturated.status_code}")
    payload = saturated.json()
    if payload["accepted_for_lease"]:
        raise AssertionError("saturated render capacity must not lease immediately")
    if not payload["queue_required"] or not payload["saturated"]:
        raise AssertionError("saturated render capacity must be represented as queued/saturated")
    if payload["queue_depth_after_admission"] != 2:
        raise AssertionError("queue-depth metric must include the newly queued job")
    if payload["metric_name"] != "render_queue_saturation":
        raise AssertionError("queue saturation metric must be explicit")
    if over_cap.status_code != 409:
        raise AssertionError("worker concurrency above the private beta cap must be rejected")
    if over_cap.json()["detail"]["error_code"] != "render_concurrency_cap_exceeded":
        raise AssertionError("over-cap rejection must expose the canonical error code")


def test_l3b_patch_client_compatibility_api_is_current_patch_only__T_L3B_UT_027() -> None:
    client = TestClient(app)
    headers = {"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"}
    capabilities = {
        "worker_id_ref": "mock-worker-ref",
        "environment_family": "mock_replay_control",
        "supported_client_versions": ["current_patch", "previous_patch"],
        "supported_profiles": ["current_patch_720p30"],
        "max_concurrency": 2,
        "health": "ready",
        "replay_control_enabled": True,
        "replay_api_reachable": True,
        "replay_api_schema_compatible": True,
    }

    current_patch = client.post(
        "/vod-replay/render-patch-client-compatibility",
        headers=headers,
        json={
            "required_client_version": "current_patch",
            "render_profile_id": "current_patch_720p30",
            "capabilities": [capabilities],
            "requested_environment_family": "mock_replay_control",
        },
    )
    previous_patch = client.post(
        "/vod-replay/render-patch-client-compatibility",
        headers=headers,
        json={
            "required_client_version": "previous_patch",
            "render_profile_id": "current_patch_720p30",
            "capabilities": [capabilities],
        },
    )

    if current_patch.status_code != 202:
        raise AssertionError(f"expected compatibility 202, got {current_patch.status_code}")
    current_payload = current_patch.json()
    if current_payload["tenant_id"] != "tenant-a" or current_payload["user_id"] != "user-a":
        raise AssertionError("compatibility endpoint must remain tenant scoped")
    if not current_payload["compatible"] or current_payload["status"] != "compatible":
        raise AssertionError("current-patch compatible worker should pass compatibility detection")
    if current_payload["compatible_worker_refs"] != ["mock-worker-ref"]:
        raise AssertionError("compatibility endpoint must expose compatible worker refs")
    if not current_payload["current_patch_only"] or current_payload["old_patch_archive_allowed"]:
        raise AssertionError("L3B compatibility must stay current-patch only")
    if current_payload["public_sla_promise_allowed"] or current_payload["secrets_exposed"]:
        raise AssertionError("compatibility endpoint must not promise SLA or expose secrets")
    if current_payload["forbidden_surfaces_enabled"]:
        raise AssertionError("compatibility endpoint must not enable future-layer surfaces")

    if previous_patch.status_code != 202:
        raise AssertionError("unsupported patch detection should return a preview, not hard fail")
    previous_payload = previous_patch.json()
    if previous_payload["compatible"]:
        raise AssertionError("old-patch compatibility must not be accepted in L3B")
    if previous_payload["blocked_reason"] != "unsupported_patch_or_client":
        raise AssertionError("old-patch rejection must expose the canonical blocked reason")
    if previous_payload["status"] != "waiting_for_supported_environment":
        raise AssertionError("old-patch requests must wait for supported environment/fallback")
    if previous_payload["fallback_options"] != [
        "timeline_only_review",
        "manual_video_upload",
        "retry_compatible_environment",
    ]:
        raise AssertionError("unsupported patch must expose honest fallback options")


def test_l3b_render_job_orchestration_api_is_post_game_selected_window_only__T_L3B_IT_023() -> None:
    client = TestClient(app)
    headers = {"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"}
    capabilities = {
        "worker_id_ref": "mock-worker-ref",
        "environment_family": "mock_replay_control",
        "supported_client_versions": ["current_patch"],
        "supported_profiles": ["current_patch_720p30"],
        "max_concurrency": 2,
        "health": "ready",
        "replay_control_enabled": True,
        "replay_api_reachable": True,
        "replay_api_schema_compatible": True,
    }
    request = {
        "source_tenant_id": "tenant-a",
        "source_user_id": "user-a",
        "source_session_id": "source-session-1",
        "source_session_state": "post_game_eligible",
        "replay_asset_id": "replay-asset-1",
        "review_window_id": "review-window-1",
        "match_id": "match-1",
        "target_participant_puuid": "subject-puuid",
        "selected_window_start_ms": 120000,
        "selected_window_end_ms": 150000,
        "required_client_version": "current_patch",
        "render_profile_id": "current_patch_720p30",
        "capabilities": capabilities,
        "active_render_jobs": 0,
        "queued_render_jobs": 0,
    }

    response = client.post(
        "/vod-replay/render-jobs/orchestration-preview",
        headers=headers,
        json=request,
    )
    active_response = client.post(
        "/vod-replay/render-jobs/orchestration-preview",
        headers=headers,
        json={**request, "source_session_state": "active"},
    )
    full_game_response = client.post(
        "/vod-replay/render-jobs/orchestration-preview",
        headers=headers,
        json={**request, "full_game_rendering_requested": True},
    )

    if response.status_code != 202:
        raise AssertionError(f"expected orchestration 202, got {response.status_code}")
    payload = response.json()
    if payload["tenant_id"] != "tenant-a" or payload["user_id"] != "user-a":
        raise AssertionError("orchestration API must remain tenant scoped")
    if payload["status"] != "queued":
        raise AssertionError("compatible post-game selected-window orchestration should queue")
    if payload["planned_transitions"] != [
        "created",
        "render_planning",
        "waiting_for_supported_environment",
        "queued",
    ]:
        raise AssertionError("orchestration must expose canonical render-job transitions")
    if not payload["post_game_only"] or not payload["selected_window_only"]:
        raise AssertionError("orchestration must stay post-game and selected-window only")
    if payload["evidence_writes_allowed"] or payload["model_context_allowed"]:
        raise AssertionError("orchestration must not write VOD evidence or model context")
    if payload["billing_decision_allowed"] or payload["secrets_exposed"]:
        raise AssertionError("orchestration must not decide billing or expose secrets")
    if not payload["lease_preview_allowed"]:
        raise AssertionError("compatible unsaturated orchestration should allow lease preview")
    if payload["queue_admission"]["metric_name"] != "render_queue_saturation":
        raise AssertionError("orchestration must include queue admission metrics")
    if active_response.status_code != 409:
        raise AssertionError("active source sessions must be rejected before orchestration")
    if active_response.json()["detail"]["error_code"] != "not_yet_post_game":
        raise AssertionError("active-session rejection must use the post-game lockout code")
    if full_game_response.status_code != 409:
        raise AssertionError("full-game render requests must be blocked in L3B")
    if full_game_response.json()["detail"]["error_code"] != "full_game_rendering_blocked":
        raise AssertionError("full-game rejection must expose a canonical block code")


def test_l3b_render_worker_pool_plan_api_uses_one_environment_and_private_cap__T_L3B_IT_024() -> (
    None
):
    client = TestClient(app)
    headers = {"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"}
    worker = {
        "worker_id_ref": "mock-worker-ref",
        "environment_family": "mock_replay_control",
        "supported_client_versions": ["current_patch"],
        "supported_profiles": ["current_patch_720p30"],
        "max_concurrency": 2,
        "health": "ready",
        "replay_control_enabled": True,
        "replay_api_reachable": True,
        "replay_api_schema_compatible": True,
    }
    request = {
        "source_tenant_id": "tenant-a",
        "source_user_id": "user-a",
        "source_session_id": "source-session-1",
        "source_session_state": "processing",
        "active_environment_ref": "current-patch-env-1",
        "required_client_version": "current_patch",
        "render_profile_id": "current_patch_720p30",
        "capabilities": [worker],
        "active_render_jobs": 1,
        "queued_render_jobs": 0,
        "requested_environment_family": "mock_replay_control",
    }

    response = client.post(
        "/vod-replay/render-worker-pool/plan-preview",
        headers=headers,
        json=request,
    )
    active_response = client.post(
        "/vod-replay/render-worker-pool/plan-preview",
        headers=headers,
        json={**request, "source_session_state": "active"},
    )
    multi_environment_response = client.post(
        "/vod-replay/render-worker-pool/plan-preview",
        headers=headers,
        json={
            **request,
            "capabilities": [
                worker,
                {**worker, "worker_id_ref": "mock-worker-ref-2", "environment_family": "other"},
            ],
        },
    )

    if response.status_code != 202:
        raise AssertionError(f"expected worker pool plan 202, got {response.status_code}")
    payload = response.json()
    if payload["tenant_id"] != "tenant-a" or payload["user_id"] != "user-a":
        raise AssertionError("worker pool endpoint must remain tenant scoped")
    if payload["status"] != "ready":
        raise AssertionError("compatible worker pool should be ready")
    if not payload["post_game_only"] or not payload["selected_window_only"]:
        raise AssertionError("worker pool plan must stay post-game and selected-window only")
    if not payload["single_environment_active"]:
        raise AssertionError("L3B must expose exactly one active render environment")
    if payload["max_pool_concurrency"] != 2 or payload["hard_concurrency_cap"] != 2:
        raise AssertionError("worker pool plan must honor the private beta hard cap")
    if payload["local_path_required"]:
        raise AssertionError("worker pool plan must not require host-local paths from API clients")
    if payload["billing_decision_allowed"] or payload["secrets_exposed"]:
        raise AssertionError("worker pool plan must not decide billing or expose secrets")
    if payload["queue_admission"]["metric_name"] != "render_queue_saturation":
        raise AssertionError("worker pool plan must include queue saturation metrics")
    if active_response.status_code != 409:
        raise AssertionError("active source sessions must be rejected before pool planning")
    if active_response.json()["detail"]["error_code"] != "not_yet_post_game":
        raise AssertionError("active-session rejection must use the post-game lockout code")
    if multi_environment_response.status_code != 409:
        raise AssertionError("multi-environment pools must be rejected in L3B")
    if (
        multi_environment_response.json()["detail"]["error_code"]
        != "multiple_render_environments_blocked"
    ):
        raise AssertionError("multi-environment rejection must expose a canonical block code")


def test_l3b_replay_control_readiness_api_blocks_unready_worker_preflight__T_L3B_IT_025() -> None:
    client = TestClient(app)
    headers = {"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"}
    worker = {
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
    request = {
        "source_tenant_id": "tenant-a",
        "source_user_id": "user-a",
        "source_session_id": "source-session-1",
        "source_session_state": "processing",
        "required_client_version": "current_patch",
        "render_profile_id": "current_patch_720p30",
        "capabilities": worker,
        "recording_path_ref": "worker-scratch-review-folder",
        "recording_path_writable": True,
    }

    ready_response = client.post(
        "/vod-replay/replay-control/readiness-preview",
        headers=headers,
        json=request,
    )
    unreachable_response = client.post(
        "/vod-replay/replay-control/readiness-preview",
        headers=headers,
        json={
            **request,
            "capabilities": {**worker, "replay_api_reachable": False},
        },
    )
    unwritable_response = client.post(
        "/vod-replay/replay-control/readiness-preview",
        headers=headers,
        json={**request, "recording_path_writable": False},
    )
    active_response = client.post(
        "/vod-replay/replay-control/readiness-preview",
        headers=headers,
        json={**request, "source_session_state": "active"},
    )
    cross_tenant_response = client.post(
        "/vod-replay/replay-control/readiness-preview",
        headers=headers,
        json={**request, "source_tenant_id": "tenant-b"},
    )

    if ready_response.status_code != 202:
        raise AssertionError(f"expected readiness 202, got {ready_response.status_code}")
    payload = ready_response.json()
    if payload["tenant_id"] != "tenant-a" or payload["user_id"] != "user-a":
        raise AssertionError("replay-control readiness endpoint must remain tenant scoped")
    if not payload["ready"] or payload["status"] != "ready":
        raise AssertionError("ready replay-control worker should pass readiness preflight")
    if not payload["lease_preview_allowed"] or not payload["evidence_writes_allowed"]:
        raise AssertionError(
            "ready replay-control worker may accept lease and write render evidence"
        )
    if not payload["post_game_only"] or not payload["selected_window_only"]:
        raise AssertionError(
            "replay-control readiness must stay post-game and selected-window only"
        )
    if payload["local_path_exposed"]:
        raise AssertionError("readiness endpoint must not expose host-local recording paths")
    if payload["billing_decision_allowed"] or payload["secrets_exposed"]:
        raise AssertionError("readiness endpoint must not decide billing or expose secrets")
    if payload["forbidden_surfaces_enabled"]:
        raise AssertionError("readiness endpoint must not enable future-layer surfaces")

    if unreachable_response.status_code != 202:
        raise AssertionError("unreachable Replay API should return a blocked readiness preview")
    if unreachable_response.json()["blocked_reason"] != "replay_api_unreachable":
        raise AssertionError("unreachable Replay API must expose a specific blocked reason")
    if unreachable_response.json()["lease_preview_allowed"]:
        raise AssertionError("unreachable Replay API must not allow lease preview")
    if unwritable_response.json()["blocked_reason"] != "recording_path_not_writable":
        raise AssertionError("unwritable recording path must block readiness")
    if active_response.status_code != 409:
        raise AssertionError("active source sessions must be rejected before readiness checks")
    if active_response.json()["detail"]["error_code"] != "not_yet_post_game":
        raise AssertionError("active-session readiness rejection must use post-game lockout")
    if cross_tenant_response.status_code != 409:
        raise AssertionError("cross-tenant readiness requests must be rejected")
    if cross_tenant_response.json()["detail"]["error_code"] != "cross_tenant_access_blocked":
        raise AssertionError("cross-tenant readiness rejection must use tenant isolation")


def test_l3b_worker_lifecycle_api_emits_capability_lease_heartbeat_and_expiry__T_L3B_UX_027() -> (
    None
):
    client = TestClient(app)
    headers = {"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"}
    worker = {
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
    request = {
        "source_tenant_id": "tenant-a",
        "source_user_id": "user-a",
        "source_session_id": "source-session-1",
        "source_session_state": "processing",
        "render_job_id": "render-job-1",
        "current_status": "queued",
        "required_client_version": "current_patch",
        "render_profile_id": "current_patch_720p30",
        "capabilities": worker,
        "phase": "worker_preflight",
    }

    response = client.post(
        "/vod-replay/render-worker-lifecycle/preview",
        headers=headers,
        json=request,
    )
    deleted_response = client.post(
        "/vod-replay/render-worker-lifecycle/preview",
        headers=headers,
        json={**request, "source_deleted": True},
    )
    active_response = client.post(
        "/vod-replay/render-worker-lifecycle/preview",
        headers=headers,
        json={**request, "source_session_state": "active"},
    )
    cross_tenant_response = client.post(
        "/vod-replay/render-worker-lifecycle/preview",
        headers=headers,
        json={**request, "source_tenant_id": "tenant-b"},
    )

    if response.status_code != 202:
        raise AssertionError(f"expected worker lifecycle 202, got {response.status_code}")
    payload = response.json()
    if payload["tenant_id"] != "tenant-a" or payload["user_id"] != "user-a":
        raise AssertionError("worker lifecycle endpoint must remain tenant scoped")
    if payload["layer"] != "L3B" or payload["status"] != "worker_preflight":
        raise AssertionError("worker lifecycle endpoint must expose the L3B phase status")
    if not payload["lease"]["accepted"] or payload["lease"]["worker_lease_state"] != "leased":
        raise AssertionError("worker lifecycle must include lease acquisition")
    if payload["heartbeat"]["worker_lease_state"] != "heartbeat_received":
        raise AssertionError("worker lifecycle must include phase heartbeat receipt")
    if payload["lease_expiry_snapshot"]["worker_lease_state"] != "expired":
        raise AssertionError("worker lifecycle must include lease expiry status")
    if payload["lease_expiry_snapshot"]["evidence_writes_allowed"]:
        raise AssertionError("expired lease snapshots must stop worker evidence writes")
    if payload["lease_expiry_snapshot"]["model_context_allowed"]:
        raise AssertionError("worker lifecycle snapshots must not build model context")
    if [event["event_type"] for event in payload["events"]] != [
        "capabilities_registered",
        "lease_acquired",
        "phase_heartbeat_recorded",
        "lease_expired",
    ]:
        raise AssertionError("worker lifecycle must emit canonical phase-level events")
    if payload["events"][0]["tenant_filters"] != {"tenant_id": "tenant-a", "user_id": "user-a"}:
        raise AssertionError("worker lifecycle events must carry tenant filters")
    if not payload["post_game_only"] or not payload["selected_window_only"]:
        raise AssertionError("worker lifecycle must stay post-game and selected-window only")
    if payload["live_surface_enabled"] or payload["billing_decision_allowed"]:
        raise AssertionError("worker lifecycle must not enable live coaching or billing decisions")
    if payload["model_context_allowed"] or payload["secrets_exposed"]:
        raise AssertionError("worker lifecycle must not expose model context or secrets")
    if payload["forbidden_surfaces_enabled"]:
        raise AssertionError("worker lifecycle endpoint must not enable future-layer surfaces")
    if payload["events"][-1]["evidence_writes_allowed"]:
        raise AssertionError("expired leases must block further worker evidence writes")

    if deleted_response.status_code != 202:
        raise AssertionError("deleted source should return a cancelled lifecycle preview")
    deleted_payload = deleted_response.json()
    if deleted_payload["status"] != "source_deleted" or deleted_payload["lease"]["accepted"]:
        raise AssertionError("deleted source must cancel the lifecycle before leasing")
    if deleted_payload["retrieval_allowed"] or deleted_payload["signed_url_allowed"]:
        raise AssertionError("deleted source must disable retrieval and signed URLs synchronously")
    if active_response.status_code != 409:
        raise AssertionError("active sessions must be rejected before worker lifecycle preview")
    if active_response.json()["detail"]["error_code"] != "not_yet_post_game":
        raise AssertionError("active lifecycle rejection must use post-game lockout")
    if cross_tenant_response.status_code != 409:
        raise AssertionError("cross-tenant lifecycle requests must be rejected")
    if cross_tenant_response.json()["detail"]["error_code"] != "cross_tenant_access_blocked":
        raise AssertionError("cross-tenant lifecycle rejection must use tenant isolation")


def test_l3b_selected_window_replay_control_api_is_server_side_only__T_L3B_IT_026() -> None:
    client = TestClient(app)
    headers = {"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"}
    worker = {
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
    request = {
        "source_tenant_id": "tenant-a",
        "source_user_id": "user-a",
        "source_session_id": "source-session-1",
        "source_session_state": "processing",
        "render_job_id": "render-job-1",
        "lease_id": "render-lease-1",
        "replay_asset_id": "replay-asset-1",
        "review_window_id": "review-window-1",
        "target_participant_puuid": "subject-puuid",
        "input_replay_object_ref": "private-replay-object-ref",
        "output_recording_ref": "private-selected-window-output-ref",
        "selected_window_start_ms": 120000,
        "selected_window_end_ms": 150000,
        "required_client_version": "current_patch",
        "render_profile_id": "current_patch_720p30",
        "capabilities": worker,
        "recording_path_ref": "worker-scratch-review-folder",
        "recording_path_writable": True,
        "current_status": "leased",
    }

    response = client.post(
        "/vod-replay/render-control/selected-window-preview",
        headers=headers,
        json=request,
    )
    full_game_response = client.post(
        "/vod-replay/render-control/selected-window-preview",
        headers=headers,
        json={**request, "full_game_rendering_requested": True},
    )
    unleased_response = client.post(
        "/vod-replay/render-control/selected-window-preview",
        headers=headers,
        json={**request, "current_status": "queued"},
    )
    deleted_response = client.post(
        "/vod-replay/render-control/selected-window-preview",
        headers=headers,
        json={**request, "source_deleted": True},
    )

    if response.status_code != 202:
        raise AssertionError(f"expected selected-window control 202, got {response.status_code}")
    payload = response.json()
    if payload["tenant_id"] != "tenant-a" or payload["user_id"] != "user-a":
        raise AssertionError("selected-window control endpoint must remain tenant scoped")
    if payload["status"] != "selected_window_control_planned":
        raise AssertionError("ready leased render job should plan selected-window control")
    if payload["capture_duration_ms"] != 30000:
        raise AssertionError("capture duration must match the selected review window")
    if payload["replay_control_operations"] != [
        "fetch_replay_object",
        "launch_rofl_replay",
        "wait_for_replay_api_ready",
        "seek_selected_window_start",
        "set_target_participant_camera",
        "record_selected_window",
        "stop_recording_at_window_end",
    ]:
        raise AssertionError("control endpoint must expose selected-window render operations")
    if payload["planned_phases"] != [
        "fetching_replay",
        "environment_preparing",
        "client_launching",
        "replay_loading",
        "replay_api_ready",
        "seeking_window",
        "recording_window",
    ]:
        raise AssertionError("control endpoint must expose canonical render phases")
    if not payload["server_side_only"] or not payload["selected_window_only"]:
        raise AssertionError("render control must stay server-side and selected-window only")
    if payload["full_game_rendering_allowed"] or payload["live_client_control_allowed"]:
        raise AssertionError("render control must not expose full-game or live-client control")
    if payload["native_capture_required"] or payload["user_local_recording_required"]:
        raise AssertionError("render control must not require native capture or user recording")
    if payload["local_path_exposed"] or payload["secrets_exposed"]:
        raise AssertionError("render control must not expose local paths or secrets")
    if payload["evidence_writes_allowed"] or payload["model_context_allowed"]:
        raise AssertionError("control planning must not publish evidence or model context")
    if payload["forbidden_surfaces_enabled"]:
        raise AssertionError("control endpoint must not enable future-layer surfaces")

    if full_game_response.status_code != 409:
        raise AssertionError("full-game control requests must be rejected")
    if full_game_response.json()["detail"]["error_code"] != "full_game_rendering_blocked":
        raise AssertionError("full-game rejection must expose the canonical error code")
    if unleased_response.status_code != 409:
        raise AssertionError("selected-window control requires a leased render job")
    if unleased_response.json()["detail"]["error_code"] != "render_job_not_leased":
        raise AssertionError("unleased rejection must expose the canonical error code")
    if deleted_response.status_code != 202:
        raise AssertionError("deleted source should return a blocked control preview")
    deleted_payload = deleted_response.json()
    if deleted_payload["status"] != "source_deleted" or deleted_payload["recording_allowed"]:
        raise AssertionError("deleted source must block selected-window recording")
    if deleted_payload["retrieval_allowed"] or deleted_payload["signed_url_allowed"]:
        raise AssertionError("deleted source must disable replay retrieval and signed URLs")


def test_l3b_rendered_output_upload_api_uses_private_object_storage__T_L3B_IT_027() -> None:
    client = TestClient(app)
    headers = {"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"}
    worker = {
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
    request = {
        "source_tenant_id": "tenant-a",
        "source_user_id": "user-a",
        "source_session_id": "source-session-1",
        "source_session_state": "processing",
        "render_job_id": "render-job-1",
        "lease_id": "render-lease-1",
        "replay_asset_id": "replay-asset-1",
        "review_window_id": "review-window-1",
        "target_participant_puuid": "subject-puuid",
        "rendered_output_object_ref": "private-rendered-output-ref",
        "selected_window_start_ms": 120000,
        "selected_window_end_ms": 150000,
        "required_client_version": "current_patch",
        "render_profile_id": "current_patch_720p30",
        "capabilities": worker,
        "recording_path_ref": "worker-scratch-review-folder",
        "recording_path_writable": True,
        "content_type": "video/webm",
        "byte_size": 1234567,
        "checksum_sha256": "a" * 64,
    }

    response = client.post(
        "/vod-replay/render-outputs/upload-preview",
        headers=headers,
        json=request,
    )
    mp4_response = client.post(
        "/vod-replay/render-outputs/upload-preview",
        headers=headers,
        json={**request, "content_type": "video/mp4", "checksum_sha256": "b" * 64},
    )
    unsupported_response = client.post(
        "/vod-replay/render-outputs/upload-preview",
        headers=headers,
        json={**request, "content_type": "video/quicktime"},
    )
    deleted_response = client.post(
        "/vod-replay/render-outputs/upload-preview",
        headers=headers,
        json={**request, "source_deleted": True},
    )
    active_response = client.post(
        "/vod-replay/render-outputs/upload-preview",
        headers=headers,
        json={**request, "source_session_state": "active"},
    )

    if response.status_code != 202:
        raise AssertionError(f"expected rendered output upload 202, got {response.status_code}")
    payload = response.json()
    if payload["tenant_id"] != "tenant-a" or payload["user_id"] != "user-a":
        raise AssertionError("rendered output upload endpoint must remain tenant scoped")
    if payload["status"] != "rendered_output_upload_ready":
        raise AssertionError("ready rendered output should be uploadable")
    if payload["storage_bucket"] != "rendered-assets":
        raise AssertionError("rendered output must upload into the private rendered-assets bucket")
    if payload["storage_privacy_class"] != "private_generated":
        raise AssertionError("rendered output storage privacy class must be private generated")
    if payload["content_type"] != "video/webm" or payload["container"] != "webm":
        raise AssertionError("WebM outputs must be preserved as WebM container uploads")
    if payload["byte_size"] != 1234567 or payload["checksum_sha256"] != "a" * 64:
        raise AssertionError("upload endpoint must preserve byte size and checksum evidence")
    if not payload["upload_allowed"] or not payload["private_storage_write_allowed"]:
        raise AssertionError("ready rendered output must allow private storage writes")
    if not payload["checksum_verification_required"]:
        raise AssertionError("rendered output upload must require checksum verification")
    if not payload["private_by_default"]:
        raise AssertionError("rendered outputs must be private by default")
    if payload["public_acl_allowed"] or payload["share_link_allowed"]:
        raise AssertionError("rendered output upload must not enable public ACLs or share links")
    if payload["signed_put_url_exposed"] or payload["local_path_exposed"]:
        raise AssertionError("upload contract must not expose signed URLs or host paths")
    if payload["evidence_writes_allowed"] or payload["model_context_allowed"]:
        raise AssertionError("upload contract must not publish evidence or model context")
    if payload["billing_decision_allowed"] or payload["secrets_exposed"]:
        raise AssertionError("upload contract must not decide billing or expose secrets")
    if payload["forbidden_surfaces_enabled"]:
        raise AssertionError("upload endpoint must not enable future-layer surfaces")

    if mp4_response.status_code != 202:
        raise AssertionError("MP4 compatibility output should be accepted")
    if mp4_response.json()["container"] != "mp4":
        raise AssertionError("MP4 output uploads must expose the mp4 container")
    if unsupported_response.status_code != 409:
        raise AssertionError("unsupported rendered output content types must be rejected")
    if (
        unsupported_response.json()["detail"]["error_code"]
        != "unsupported_render_output_content_type"
    ):
        raise AssertionError("unsupported content type rejection must expose canonical code")
    if deleted_response.status_code != 202:
        raise AssertionError("deleted source should return a blocked upload preview")
    deleted_payload = deleted_response.json()
    if deleted_payload["status"] != "source_deleted" or deleted_payload["upload_allowed"]:
        raise AssertionError("deleted source must block rendered output upload")
    if deleted_payload["retrieval_allowed"] or deleted_payload["signed_url_allowed"]:
        raise AssertionError("deleted source must synchronously disable retrieval and signed URLs")
    if active_response.status_code != 409:
        raise AssertionError("active source sessions must be rejected before rendered upload")
    if active_response.json()["detail"]["error_code"] != "not_yet_post_game":
        raise AssertionError("active rendered-upload rejection must use post-game lockout")
