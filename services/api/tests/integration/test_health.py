from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_safe_status__T_L0_IT_901() -> None:
    response = TestClient(app).get("/health")

    assert response.status_code == 200  # nosec B101
    payload = response.json()
    assert payload["status"] == "ok"  # nosec B101
    assert payload["service"] == "api"  # nosec B101
    assert payload["layer"] == "L0"  # nosec B101
    if payload["secrets_exposed"] is not False:
        raise AssertionError("health payload must not expose secrets")
    if "RIOT_API_KEY" in response.text:
        raise AssertionError("health payload leaked Riot secret key name")
    if "SUPABASE_SERVICE_ROLE_KEY" in response.text:
        raise AssertionError("health payload leaked Supabase service key name")


def test_privacy_surfaces_return_l0_shells_and_disclaimer__T_L0_SEC_048_T_L0_CC_029() -> None:
    response = TestClient(app).get("/privacy/surfaces")

    assert response.status_code == 200  # nosec B101
    payload = response.json()
    assert payload["layer"] == "L0"  # nosec B101
    assert payload["forbidden_surfaces_enabled"] == []  # nosec B101
    assert "not endorsed by Riot Games" in payload["riot_disclaimer"]  # nosec B101
    assert {control["id"] for control in payload["controls"]} == {  # nosec B101
        "delete_reviewed_sources",
        "request_report_export",
        "privacy_settings",
    }
    if payload["post_game_only"] is not True:
        raise AssertionError("privacy payload must stay post-game only")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("privacy payload must not expose secrets")
    for control in payload["controls"]:
        assert control["retrieval_disablement"] == "synchronous"  # nosec B101
        if control["polished_sharing_export"] is not False:
            raise AssertionError("L0 privacy shell must not expose polished sharing/export")
    if "RIOT_API_KEY" in response.text:
        raise AssertionError("privacy payload leaked Riot secret key name")
    if "SUPABASE_SERVICE_ROLE_KEY" in response.text:
        raise AssertionError("privacy payload leaked Supabase service key name")
