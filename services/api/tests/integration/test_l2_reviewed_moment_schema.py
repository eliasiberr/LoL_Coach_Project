from typing import cast

import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.integration.test_l2_timeline_candidate_claims import (
    match_detail_payload,
    timeline_payload,
)

pytestmark = pytest.mark.layer_2


def test_timeline_coach_card_endpoint_returns_reviewed_moment_schema__T_L2_CT_010() -> None:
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
    reviewed_moments = payload["reviewed_moments"]
    if not isinstance(reviewed_moments, list):
        raise AssertionError("response must expose exactly one reviewed moment")
    reviewed_moments = cast(list[object], reviewed_moments)
    if len(reviewed_moments) != 1:
        raise AssertionError("response must expose exactly one reviewed moment")
    reviewed_moment = reviewed_moments[0]
    if not isinstance(reviewed_moment, dict):
        raise AssertionError("reviewed moment must be an object")
    reviewed_moment = cast(dict[str, object], reviewed_moment)
    report = payload["player_match_report"]
    if not isinstance(report, dict):
        raise AssertionError("published Coach Card synthesis must return a report row")
    report = cast(dict[str, object], report)
    report_payload = report["report_payload"]
    if not isinstance(report_payload, dict):
        raise AssertionError("report row must include report JSON")
    report_payload = cast(dict[str, object], report_payload)

    if report["reviewed_moment_id"] != reviewed_moment["id"]:
        raise AssertionError("report row must reference the durable reviewed moment ID")
    if report_payload["reviewed_moment_id"] != reviewed_moment["id"]:
        raise AssertionError("report JSON must reference the durable reviewed moment ID")
    if report_payload["reviewed_moment"] != reviewed_moment:
        raise AssertionError("report JSON must embed the same reviewed moment schema object")
    if reviewed_moment["tenant_id"] != payload["tenant_id"]:
        raise AssertionError("reviewed moment must stay tenant-scoped")
    if reviewed_moment["user_id"] != payload["user_id"]:
        raise AssertionError("reviewed moment must stay user-scoped")
    if reviewed_moment["source_mode"] != "timeline_supported_coach_card":
        raise AssertionError("reviewed moment must name the L2 source mode")
    if (
        not isinstance(reviewed_moment["coach_verdict"], str)
        or not reviewed_moment["coach_verdict"].strip()
    ):
        raise AssertionError("reviewed moment must include a coach verdict")
    if reviewed_moment["future_surfaces_enabled"] != []:
        raise AssertionError("reviewed moment must not enable future surfaces")
