from fastapi.testclient import TestClient

from replay_renderer.mock_worker import app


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
