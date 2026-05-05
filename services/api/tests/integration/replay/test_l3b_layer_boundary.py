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
