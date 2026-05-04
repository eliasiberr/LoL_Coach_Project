from fastapi.testclient import TestClient
from pytest import MonkeyPatch

from app.main import app
from app.riot import PuuidResolution, RiotApiError, RiotPlatformRoute


def test_puuid_resolution_endpoint_requires_tenant_scope__T_L1_IT_006() -> None:
    response = TestClient(app).post(
        "/riot/puuid-resolutions",
        json={
            "game_name": "Lane Test",
            "tag_line": "NA1",
            "platform_route": "na1",
        },
    )

    if response.status_code != 403:
        raise AssertionError("PUUID resolution must require tenant and user scope")


def test_puuid_resolution_endpoint_returns_manual_preview_payload__T_L1_UX_017(
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_resolver(
        *,
        game_name: str,
        tag_line: str,
        platform_route: RiotPlatformRoute,
    ) -> PuuidResolution:
        return PuuidResolution(
            requested_riot_id=f"{game_name}#{tag_line}",
            puuid="puuid-test-123",
            game_name=game_name,
            tag_line=tag_line,
            platform_route=platform_route.value,
            regional_route="americas",
            account_v1_url=(
                "https://americas.api.riotgames.com"
                "/riot/account/v1/accounts/by-riot-id/Lane%20Test/NA1"
            ),
            verification_level="manual_preview",
            subject_label="selected participant",
            profile_table="riot_account_profiles",
            account_link_table="user_riot_account_links",
            ownership_claim_allowed=False,
            durable_features_allowed=False,
            memory_promotion_allowed=False,
            private_chat_allowed=False,
            paid_history_allowed=False,
            shareable_profile_allowed=False,
            vod_account_link_allowed=False,
        )

    monkeypatch.setattr(
        "app.main.resolve_riot_id_to_puuid",
        fake_resolver,
    )
    response = TestClient(app).post(
        "/riot/puuid-resolutions",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={
            "game_name": "Lane Test",
            "tag_line": "NA1",
            "platform_route": "na1",
        },
    )
    payload = response.json()

    if response.status_code != 202:
        raise AssertionError("PUUID resolution endpoint must accept scoped preview requests")
    if payload["status"] != "resolved_preview":
        raise AssertionError("PUUID resolution endpoint must return a preview result")
    if payload["tenant_id"] != "tenant-1" or payload["user_id"] != "user-1":
        raise AssertionError("PUUID resolution endpoint must echo tenant/user scope")
    if payload["puuid"] != "puuid-test-123":
        raise AssertionError("PUUID resolution endpoint must return the resolved PUUID")
    if payload["verification_level"] != "manual_preview":
        raise AssertionError("PUUID resolution endpoint must not verify ownership")
    if payload["ownership_claim_allowed"] is not False:
        raise AssertionError("PUUID resolution endpoint must not allow ownership claims")
    if payload["memory_promotion_allowed"] is not False:
        raise AssertionError("PUUID resolution endpoint must not allow durable memory")
    if payload["private_chat_allowed"] is not False:
        raise AssertionError("PUUID resolution endpoint must not allow private chat")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("PUUID resolution endpoint must not enable future surfaces")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("PUUID resolution endpoint must report no secret exposure")
    if "RIOT_API_KEY" in response.text:
        raise AssertionError("PUUID resolution endpoint leaked Riot secret env var name")


def test_puuid_resolution_endpoint_maps_client_error_without_secret_leak(
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_resolver(
        *,
        game_name: str,
        tag_line: str,
        platform_route: RiotPlatformRoute,
    ) -> PuuidResolution:
        raise RiotApiError("Riot API key is not configured", status_code=503)

    monkeypatch.setattr("app.main.resolve_riot_id_to_puuid", fake_resolver)
    response = TestClient(app).post(
        "/riot/puuid-resolutions",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={
            "game_name": "Lane Test",
            "tag_line": "NA1",
            "platform_route": "na1",
        },
    )

    if response.status_code != 503:
        raise AssertionError("Riot client errors should map to API errors without model calls")
    if response.json()["detail"]["error_code"] != "riot_puuid_resolution_failed":
        raise AssertionError("PUUID resolution failures must have a stable error code")
    if "RIOT_API_KEY" in response.text:
        raise AssertionError("PUUID error path leaked Riot secret env var name")
