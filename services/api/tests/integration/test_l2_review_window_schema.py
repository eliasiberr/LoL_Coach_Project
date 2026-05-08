from typing import cast

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.riot import L2_TIMELINE_REVIEW_WINDOW_SCHEMA_VERSION
from tests.integration.test_l2_timeline_candidate_claims import (
    match_detail_payload,
    timeline_payload,
)

pytestmark = pytest.mark.layer_2


def test_timeline_coach_card_endpoint_returns_review_window_schema__T_L2_CT_011() -> None:
    response = TestClient(app).post(
        "/riot/timeline-coach-card-reports",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={
            "match_detail_payload": match_detail_payload(),
            "timeline_payload": timeline_payload(),
            "platform_route": "na1",
            "subject_puuid": "subject-puuid",
            "verification_level": "manual_preview",
            "manual_lookup_session_id": "manual-1",
            "source_session_id": "source-session-1",
            "source_session_state": "post_game_eligible",
            "source_object_id": "timeline-source-1",
        },
    )
    payload = response.json()

    if response.status_code != 202:
        raise AssertionError("timeline Coach Card endpoint must accept scoped requests")
    review_windows = payload["review_windows"]
    if not isinstance(review_windows, list):
        raise AssertionError("response must expose exactly one selected review window")
    review_windows = cast(list[object], review_windows)
    if len(review_windows) != 1:
        raise AssertionError("response must expose exactly one selected review window")
    review_window = review_windows[0]
    if not isinstance(review_window, dict):
        raise AssertionError("review window must be an object")
    review_window = cast(dict[str, object], review_window)
    report = payload["player_match_report"]
    if not isinstance(report, dict):
        raise AssertionError("published Coach Card synthesis must return a report row")
    report = cast(dict[str, object], report)
    report_payload = report["report_payload"]
    if not isinstance(report_payload, dict):
        raise AssertionError("report row must include report JSON")
    report_payload = cast(dict[str, object], report_payload)

    if report["review_window_id"] != review_window["id"]:
        raise AssertionError("report row must reference the selected review window ID")
    if report_payload["review_window_id"] != review_window["id"]:
        raise AssertionError("report JSON must reference the selected review window ID")
    if report_payload["review_window"] != review_window:
        raise AssertionError("report JSON must embed the same review window schema object")
    if review_window["schema_version"] != L2_TIMELINE_REVIEW_WINDOW_SCHEMA_VERSION:
        raise AssertionError("review window must carry the L2 schema version")
    if review_window["tenant_id"] != payload["tenant_id"]:
        raise AssertionError("review window must stay tenant-scoped")
    if review_window["user_id"] != payload["user_id"]:
        raise AssertionError("review window must stay user-scoped")
    if review_window["evidence_scope"] != "riot_timeline":
        raise AssertionError("review window must identify Riot timeline evidence scope")
    if review_window["post_game_only"] is not True:
        raise AssertionError("review window must remain post-game-only")
    if review_window["future_surfaces_enabled"] != []:
        raise AssertionError("review window must not enable future surfaces")
