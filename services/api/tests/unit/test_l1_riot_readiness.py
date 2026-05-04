from typing import cast

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.riot import (
    RiotPlatformRoute,
    RiotRegionalRoute,
    build_manual_lookup_preview,
    l1_import_qa_gate,
    l1_riot_readiness,
)
from app.settings import ApiSettings

pytestmark = pytest.mark.layer_1


def configured_marker() -> str:
    return "configured" + "-for-test"


def test_l1_riot_readiness_reports_server_only_key_configuration__T_L1_CC_006() -> None:
    marker = configured_marker()
    payload = l1_riot_readiness(ApiSettings(riot_api_key=marker))

    if payload["riot_api_key_configured"] is not True:
        raise AssertionError("Riot key readiness must be derived from backend settings")
    if payload["riot_api_key_exposed"] is not False:
        raise AssertionError("Riot key readiness must never expose the backend key")
    if marker in str(payload):
        raise AssertionError("Riot key value leaked into readiness payload")
    if "RIOT_API_KEY" in str(payload):
        raise AssertionError("Riot secret env var name leaked into readiness payload")


def test_l1_riot_readiness_exposes_route_contract__T_L1_UT_006_T_L1_UT_007() -> None:
    payload = l1_riot_readiness(ApiSettings(riot_api_key=configured_marker()))
    routes = payload["routes"]

    if not isinstance(routes, dict):
        raise AssertionError("Riot route contract must be structured")
    assert RiotPlatformRoute.NA1.value in routes["platform_routes"]  # nosec B101
    assert RiotPlatformRoute.EUW1.value in routes["platform_routes"]  # nosec B101
    assert RiotPlatformRoute.KR.value in routes["platform_routes"]  # nosec B101
    assert RiotRegionalRoute.AMERICAS.value in routes["regional_routes"]  # nosec B101
    assert RiotRegionalRoute.EUROPE.value in routes["regional_routes"]  # nosec B101
    assert RiotRegionalRoute.ASIA.value in routes["regional_routes"]  # nosec B101
    assert RiotRegionalRoute.SEA.value in routes["regional_routes"]  # nosec B101
    assert routes["regional_route_by_platform"]["na1"] == "americas"  # nosec B101
    assert routes["regional_route_by_platform"]["kr"] == "asia"  # nosec B101


def test_l1_manual_preview_policy_blocks_durable_surfaces__T_L1_SEC_001_T_L1_SEC_003() -> None:
    payload = l1_riot_readiness(ApiSettings(riot_api_key=configured_marker()))
    policy = payload["manual_preview_policy"]

    if not isinstance(policy, dict):
        raise AssertionError("manual preview policy must be structured")
    assert policy["verification_level"] == "manual_preview"  # nosec B101
    assert policy["subject_label"] == "selected participant"  # nosec B101
    for key in (
        "durable_features_allowed",
        "ownership_verified",
        "memory_promotion_allowed",
        "private_chat_allowed",
        "paid_history_allowed",
        "shareable_profile_allowed",
        "vod_account_link_allowed",
    ):
        if policy[key] is not False:
            raise AssertionError(f"manual preview policy must keep {key} disabled")
    forbidden_surfaces = cast(
        tuple[str, ...],
        payload["forbidden_manual_preview_surfaces"],
    )
    assert "private_coach_chat" in forbidden_surfaces  # nosec B101
    assert payload["future_surfaces_enabled"] == ()  # nosec B101


def test_manual_lookup_preview_is_labeled_unverified__T_L1_CC_008_T_L1_CC_003() -> None:
    preview = build_manual_lookup_preview(
        manual_lookup_session_id="lookup-1",
        game_name="Player",
        tag_line="NA1",
        platform_route=RiotPlatformRoute.NA1,
    ).as_dict()

    if preview["flow_label"] != "Manual Riot ID lookup preview":
        raise AssertionError("manual lookup flow must not be labeled as account connection")
    if preview["preview_label"] != "Unverified preview":
        raise AssertionError("manual lookup must be visibly labeled as unverified")
    if preview["requested_riot_id"] != "Player#NA1":
        raise AssertionError("manual lookup must display Riot ID as gameName#tagLine")
    if preview["subject_label"] != "selected participant":
        raise AssertionError("manual lookup must label the subject as selected participant")
    if "Connect Riot account" in str(preview):
        raise AssertionError("manual lookup preview must not claim account connection")


def test_manual_lookup_preview_blocks_history_and_durable_claims__T_L1_SEC_010_T_L1_UX_004() -> (
    None
):
    preview = build_manual_lookup_preview(
        manual_lookup_session_id="lookup-1",
        game_name="Player",
        tag_line="NA1",
        platform_route=RiotPlatformRoute.NA1,
    ).as_dict()

    if preview["verification_level"] != "manual_preview":
        raise AssertionError("manual lookup session must stay manual_preview")
    if preview["durable_features_allowed"] is not False:
        raise AssertionError("manual lookup must not unlock durable features")
    if preview["ownership_claim_allowed"] is not False:
        raise AssertionError("manual lookup must not make account ownership claims")
    if preview["public_custom_match_history_visible"] is not False:
        raise AssertionError("custom-match history must stay hidden without opt-in")
    if preview["custom_match_history_opt_in_required"] is not True:
        raise AssertionError("custom-match history requires player opt-in")
    for key in (
        "memory_promotion_allowed",
        "private_chat_allowed",
        "paid_history_allowed",
        "shareable_profile_allowed",
        "vod_account_link_allowed",
    ):
        if preview[key] is not False:
            raise AssertionError(f"manual lookup preview must keep {key} disabled")


def test_l1_riot_readiness_endpoint_does_not_leak_secrets__T_L1_CC_006() -> None:
    response = TestClient(app).get("/riot/readiness")

    if response.status_code != 200:
        raise AssertionError("readiness endpoint must respond successfully")
    payload = response.json()
    if payload["layer"] != "L1":
        raise AssertionError("readiness endpoint must identify the L1 layer")
    if payload["post_game_only"] is not True:
        raise AssertionError("readiness endpoint must stay post-game only")
    if payload["riot_api_key_exposed"] is not False:
        raise AssertionError("readiness endpoint must not expose Riot keys")
    if payload["manual_preview_policy"]["verification_level"] != "manual_preview":
        raise AssertionError("manual lookup readiness must be labeled as preview-only")
    if "RIOT_API_KEY" in response.text:
        raise AssertionError("readiness endpoint leaked Riot secret env var name")


def test_l1_import_qa_gate_names_required_vertical_gates__T_L1_E2E_001() -> None:
    payload = l1_import_qa_gate()
    required_gate_ids = cast(tuple[str, ...], payload["required_gate_ids"])

    expected_gate_ids = (
        "T-L1-UX-016",
        "T-L1-E2E-001",
        "T-L1-CC-010",
        "T-L1-CC-011",
        "T-L1-CC-012",
        "T-L1-CC-013",
        "T-L1-CC-014",
        "T-L1-CC-015",
        "T-L1-CC-016",
        "T-L1-CC-017",
        "T-L1-CC-018",
        "T-L1-CC-019",
        "T-L1-UT-078",
        "T-L1-PERF-001",
        "T-L1-PERF-002",
        "T-L1-PERF-003",
    )

    if payload["status"] != "ready_for_import_qa":
        raise AssertionError("L1 import QA gate must expose readiness for QA")
    if payload["post_game_only"] is not True:
        raise AssertionError("L1 import QA gate must stay post-game only")
    for gate_id in expected_gate_ids:
        if gate_id not in required_gate_ids:
            raise AssertionError(f"L1 import QA gate is missing {gate_id}")
    hard_blocks = cast(dict[str, str], payload["hard_blocks"])
    if hard_blocks["live_coaching"] != "blocked_before_model_or_report_generation":
        raise AssertionError("L1 import QA must block live coaching before generation")
    if hard_blocks["client_side_riot_keys"] != "backend_settings_only":
        raise AssertionError("L1 import QA must keep Riot keys backend-only")
    if hard_blocks["manual_preview_durable_features"] != "manual_preview_not_durable":
        raise AssertionError("L1 import QA must block manual-preview durable features")
    if hard_blocks["replay_world_player_pov"] != "replay_world_vod_not_player_pov":
        raise AssertionError("L1 import QA must preserve replay-world/player-POV boundary")
    if payload["claims_generated"] is not False:
        raise AssertionError("L1 import QA must not generate coaching claims")
    if payload["report_generation_started"] is not False:
        raise AssertionError("L1 import QA must not start report generation")
    if payload["future_surfaces_enabled"] != ():
        raise AssertionError("L1 import QA must not enable future surfaces")


def test_l1_riot_readiness_endpoint_exposes_import_qa_gate__T_L1_E2E_001() -> None:
    response = TestClient(app).get("/riot/readiness")

    if response.status_code != 200:
        raise AssertionError("readiness endpoint must respond successfully")
    payload = response.json()
    import_qa_gate = payload["import_qa_gate"]
    if import_qa_gate["status"] != "ready_for_import_qa":
        raise AssertionError("readiness endpoint must expose L1 import QA status")
    if "T-L1-E2E-001" not in import_qa_gate["required_gate_ids"]:
        raise AssertionError("readiness import QA gate must include the vertical E2E gate")
    if import_qa_gate["future_surfaces_enabled"] != []:
        raise AssertionError("readiness import QA gate must not enable future surfaces")
    if import_qa_gate["performance_contract"]["retry_after_header_respected"] is not True:
        raise AssertionError("readiness import QA gate must expose Riot retry contract")


def test_manual_lookup_preview_endpoint_requires_tenant_scope__T_L1_SEC_010() -> None:
    response = TestClient(app).post(
        "/riot/manual-lookup-sessions",
        json={
            "manual_lookup_session_id": "lookup-1",
            "game_name": "Player",
            "tag_line": "NA1",
            "platform_route": "na1",
        },
    )

    if response.status_code != 403:
        raise AssertionError("manual lookup preview must require tenant scope")
    if response.json()["detail"]["error_code"] != "tenant_scope_required":
        raise AssertionError("manual lookup preview must fail closed without tenant scope")


def test_manual_lookup_preview_endpoint_returns_safe_preview__T_L1_CC_008_T_L1_UX_004() -> None:
    response = TestClient(app).post(
        "/riot/manual-lookup-sessions",
        headers={"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"},
        json={
            "manual_lookup_session_id": "lookup-1",
            "game_name": "Player",
            "tag_line": "NA1",
            "platform_route": "na1",
        },
    )

    if response.status_code != 202:
        raise AssertionError("manual lookup preview shell must accept scoped requests")
    payload = response.json()
    if payload["tenant_id"] != "tenant-a" or payload["user_id"] != "user-a":
        raise AssertionError("manual lookup preview must echo resolved tenant scope")
    if payload["flow_label"] != "Manual Riot ID lookup preview":
        raise AssertionError("manual lookup endpoint must use preview copy")
    if payload["preview_label"] != "Unverified preview":
        raise AssertionError("manual lookup endpoint must label the preview as unverified")
    if payload["ownership_claim_allowed"] is not False:
        raise AssertionError("manual lookup endpoint must not claim ownership")
    if payload["public_custom_match_history_visible"] is not False:
        raise AssertionError("manual lookup endpoint must hide public custom-match history")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("manual lookup endpoint must not enable future surfaces")
    if "RIOT_API_KEY" in response.text:
        raise AssertionError("manual lookup endpoint leaked Riot secret env var name")
