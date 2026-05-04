from fastapi.testclient import TestClient
from pytest import MonkeyPatch

from app.main import app
from app.riot import (
    MatchDetailTimelineImportResult,
    RiotApiError,
    RiotPlatformRoute,
    RiotRawSnapshot,
)


def test_match_detail_timeline_endpoint_requires_tenant_scope__T_L1_IT_007() -> None:
    response = TestClient(app).post(
        "/riot/match-detail-timeline-imports",
        json={
            "riot_match_id": "NA1_1",
            "platform_route": "na1",
            "source_session_id": "source-session-1",
        },
    )

    if response.status_code != 403:
        raise AssertionError("match detail/timeline import must require tenant and user scope")


def test_match_detail_timeline_endpoint_returns_snapshot_shell__T_L1_IT_007(
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_importer(
        *,
        tenant_id: str,
        user_id: str,
        source_session_id: str,
        riot_match_id: str,
        platform_route: RiotPlatformRoute,
    ) -> MatchDetailTimelineImportResult:
        detail_snapshot = RiotRawSnapshot(
            id="detail-snapshot",
            tenant_id=tenant_id,
            user_id=user_id,
            source_session_id=source_session_id,
            riot_match_id=riot_match_id,
            platform_route=platform_route.value,
            regional_route="americas",
            snapshot_type="match_detail",
            payload={"metadata": {"matchId": riot_match_id}},
            payload_sha256="a" * 64,
            idempotency_key="b" * 64,
            fetched_at="2026-05-04T12:00:00+00:00",
        )
        timeline_snapshot = RiotRawSnapshot(
            id="timeline-snapshot",
            tenant_id=tenant_id,
            user_id=user_id,
            source_session_id=source_session_id,
            riot_match_id=riot_match_id,
            platform_route=platform_route.value,
            regional_route="americas",
            snapshot_type="match_timeline",
            payload={"metadata": {"matchId": riot_match_id}, "info": {"frames": []}},
            payload_sha256="c" * 64,
            idempotency_key="d" * 64,
            fetched_at="2026-05-04T12:00:00+00:00",
        )
        return MatchDetailTimelineImportResult(
            status="snapshots_stored",
            riot_match_id=riot_match_id,
            platform_route=platform_route.value,
            regional_route="americas",
            source_session_id=source_session_id,
            match_detail_url="https://americas.api.riotgames.com/lol/match/v5/matches/NA1_1",
            match_timeline_url=(
                "https://americas.api.riotgames.com/lol/match/v5/matches/NA1_1/timeline"
            ),
            match_detail_snapshot=detail_snapshot,
            match_timeline_snapshot=timeline_snapshot,
        )

    monkeypatch.setattr("app.main.import_match_detail_and_timeline", fake_importer)
    response = TestClient(app).post(
        "/riot/match-detail-timeline-imports",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={
            "riot_match_id": "NA1_1",
            "platform_route": "na1",
            "source_session_id": "source-session-1",
        },
    )
    payload = response.json()

    if response.status_code != 202:
        raise AssertionError("match detail/timeline endpoint must accept scoped import requests")
    if payload["tenant_id"] != "tenant-1" or payload["user_id"] != "user-1":
        raise AssertionError("match detail/timeline endpoint must echo tenant/user scope")
    if payload["status"] != "snapshots_stored":
        raise AssertionError("match detail/timeline endpoint must expose snapshot status")
    if payload["durable_snapshots_written"] is not True:
        raise AssertionError("match detail/timeline import must write durable raw snapshots")
    if payload["match_detail_snapshot"]["snapshot_type"] != "match_detail":
        raise AssertionError("match detail snapshot must use the canonical snapshot type")
    if payload["match_timeline_snapshot"]["snapshot_type"] != "match_timeline":
        raise AssertionError("match timeline snapshot must use the canonical snapshot type")
    if payload["report_generation_started"] is not False:
        raise AssertionError("match detail/timeline import must not start report generation")
    if payload["future_surfaces_enabled"] != []:
        raise AssertionError("match detail/timeline import must not enable future surfaces")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("match detail/timeline import must not enable forbidden surfaces")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("match detail/timeline import must report no secret exposure")


def test_match_detail_timeline_endpoint_maps_riot_error_without_secret_leak(
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_importer(
        *,
        tenant_id: str,
        user_id: str,
        source_session_id: str,
        riot_match_id: str,
        platform_route: RiotPlatformRoute,
    ) -> MatchDetailTimelineImportResult:
        raise RiotApiError("Riot API key is not configured", status_code=503)

    monkeypatch.setattr("app.main.import_match_detail_and_timeline", fake_importer)
    response = TestClient(app).post(
        "/riot/match-detail-timeline-imports",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={
            "riot_match_id": "NA1_1",
            "platform_route": "na1",
            "source_session_id": "source-session-1",
        },
    )

    if response.status_code != 503:
        raise AssertionError("Riot match detail/timeline errors should map to API errors")
    if response.json()["detail"]["error_code"] != "riot_match_detail_timeline_import_failed":
        raise AssertionError("match detail/timeline errors must have a stable error code")
    if "RIOT_API_KEY" in response.text:
        raise AssertionError("match detail/timeline error path leaked Riot secret env var name")
