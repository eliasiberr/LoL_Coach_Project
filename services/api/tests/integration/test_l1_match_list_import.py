from fastapi.testclient import TestClient
from pytest import MonkeyPatch

from app.main import app
from app.riot import MatchListImportResult, RiotApiError, RiotPlatformRoute


def test_match_list_import_endpoint_requires_tenant_scope__T_L1_IT_006() -> None:
    response = TestClient(app).post(
        "/riot/match-list-imports",
        json={
            "puuid": "puuid-1",
            "platform_route": "na1",
            "start": 0,
            "count": 20,
            "queue": 420,
        },
    )

    if response.status_code != 403:
        raise AssertionError("match list import must require tenant and user scope")


def test_match_list_import_endpoint_returns_import_shell__T_L1_IT_006(
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_importer(
        *,
        tenant_id: str,
        user_id: str,
        puuid: str,
        platform_route: RiotPlatformRoute,
        start: int,
        count: int,
        queue: int | None,
        queue_type: str | None = None,
    ) -> MatchListImportResult:
        return MatchListImportResult(
            status="imported",
            puuid=puuid,
            platform_route=platform_route.value,
            regional_route="americas",
            match_v5_url=(
                "https://americas.api.riotgames.com"
                "/lol/match/v5/matches/by-puuid/puuid-1/ids?start=0&count=20&queue=420"
            ),
            idempotency_key=f"{tenant_id}-{user_id}-stable-key",
            imported_match_ids=("NA1_1", "NA1_2"),
            duplicate_match_ids_suppressed=(),
            requested_count=count,
            start=start,
            retry_after_seconds=None,
            rate_limit_type=None,
        )

    monkeypatch.setattr("app.main.import_match_list", fake_importer)
    response = TestClient(app).post(
        "/riot/match-list-imports",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={
            "puuid": "puuid-1",
            "platform_route": "na1",
            "start": 0,
            "count": 20,
            "queue": 420,
        },
    )
    payload = response.json()

    if response.status_code != 202:
        raise AssertionError("match list import endpoint must accept scoped import requests")
    if payload["status"] != "imported":
        raise AssertionError("match list import endpoint must expose imported status")
    if payload["tenant_id"] != "tenant-1" or payload["user_id"] != "user-1":
        raise AssertionError("match list import endpoint must echo tenant/user scope")
    if payload["imported_match_ids"] != ["NA1_1", "NA1_2"]:
        raise AssertionError("match list import endpoint must return imported match ids")
    if payload["durable_snapshots_written"] is not False:
        raise AssertionError("match list import must not write raw snapshots before L1-005")
    if payload["report_generation_started"] is not False:
        raise AssertionError("match list import must not start report generation")
    if payload["future_surfaces_enabled"] != []:
        raise AssertionError("match list import must not enable future surfaces")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("match list import must not enable forbidden surfaces")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("match list import must report no secret exposure")


def test_match_list_import_endpoint_returns_riot_retry_plan__T_L1_IT_900(
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_importer(
        *,
        tenant_id: str,
        user_id: str,
        puuid: str,
        platform_route: RiotPlatformRoute,
        start: int,
        count: int,
        queue: int | None,
        queue_type: str | None = None,
    ) -> MatchListImportResult:
        return MatchListImportResult(
            status="rate_limited",
            puuid=puuid,
            platform_route=platform_route.value,
            regional_route="americas",
            match_v5_url="https://americas.api.riotgames.com/lol/match/v5/...",
            idempotency_key="stable-rate-limit-key",
            imported_match_ids=(),
            duplicate_match_ids_suppressed=(),
            requested_count=count,
            start=start,
            retry_after_seconds=9,
            rate_limit_type="method",
        )

    monkeypatch.setattr("app.main.import_match_list", fake_importer)
    response = TestClient(app).post(
        "/riot/match-list-imports",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={"puuid": "puuid-1", "platform_route": "na1"},
    )
    payload = response.json()

    if response.status_code != 202:
        raise AssertionError("rate-limited imports should return a retry plan")
    if payload["status"] != "rate_limited":
        raise AssertionError("rate-limited imports must not masquerade as imported")
    if payload["retry_after_seconds"] != 9:
        raise AssertionError("rate-limited imports must preserve Retry-After")
    if payload["imported_match_ids"] != []:
        raise AssertionError("rate-limited imports must not create imported matches")


def test_match_list_import_endpoint_maps_riot_error_without_secret_leak(
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_importer(
        *,
        tenant_id: str,
        user_id: str,
        puuid: str,
        platform_route: RiotPlatformRoute,
        start: int,
        count: int,
        queue: int | None,
        queue_type: str | None = None,
    ) -> MatchListImportResult:
        raise RiotApiError("Riot API key is not configured", status_code=503)

    monkeypatch.setattr("app.main.import_match_list", fake_importer)
    response = TestClient(app).post(
        "/riot/match-list-imports",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={"puuid": "puuid-1", "platform_route": "na1"},
    )

    if response.status_code != 503:
        raise AssertionError("Riot match list errors should map to API errors")
    if response.json()["detail"]["error_code"] != "riot_match_list_import_failed":
        raise AssertionError("match list errors must have a stable error code")
    if "RIOT_API_KEY" in response.text:
        raise AssertionError("match list error path leaked Riot secret env var name")
