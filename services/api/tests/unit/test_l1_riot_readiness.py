from typing import cast

from fastapi.testclient import TestClient

from app.main import app
from app.riot import RiotPlatformRoute, RiotRegionalRoute, l1_riot_readiness
from app.settings import ApiSettings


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
