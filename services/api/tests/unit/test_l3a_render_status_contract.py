from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.render_status import (
    MAX_RENDER_LEASE_TTL_SECONDS,
    RenderLeasePhase,
    RenderLeaseState,
    RenderStatusContractError,
    RenderWorkerCapabilities,
    RenderWorkerHealth,
    build_render_heartbeat_receipt,
    build_render_status_snapshot,
    preview_render_worker_lease,
    register_render_worker_capabilities,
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
    expect_true(
        capabilities.can_accept_lease_for(
            required_client_version="current_patch",
            render_profile_id="current_patch_720p30",
        ),
        "matching current-patch render jobs should be leaseable",
    )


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
    expect_equal(lease.blocked_reason, "render_environment_not_compatible_or_ready")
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
