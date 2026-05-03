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
