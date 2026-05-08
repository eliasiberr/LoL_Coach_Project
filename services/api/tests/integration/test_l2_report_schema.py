from hmac import compare_digest
from typing import cast

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.riot import L2_TIMELINE_REPORT_SCHEMA_VERSION
from tests.integration.test_l2_timeline_candidate_claims import (
    match_detail_payload,
    timeline_payload,
)

pytestmark = pytest.mark.layer_2


def test_timeline_coach_card_endpoint_returns_versioned_report_schema__T_L2_CT_009() -> None:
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
    report = payload["player_match_report"]
    if not isinstance(report, dict):
        raise AssertionError("published Coach Card synthesis must return a report row")
    report = cast(dict[str, object], report)
    report_payload = report["report_payload"]
    if not isinstance(report_payload, dict):
        raise AssertionError("report row must include report JSON")
    report_payload = cast(dict[str, object], report_payload)

    if report["report_schema_version"] != L2_TIMELINE_REPORT_SCHEMA_VERSION:
        raise AssertionError("report row must carry the L2 timeline report schema version")
    if report_payload["report_schema_version"] != report["report_schema_version"]:
        raise AssertionError("report JSON schema version must match the row schema version")
    if not isinstance(report_payload["input_digest"], str) or not isinstance(
        report["input_digest"], str
    ):
        raise AssertionError("report input digests must be strings")
    if not compare_digest(report_payload["input_digest"], report["input_digest"]):
        raise AssertionError("report JSON input digest must match the row input digest")
    if report_payload["supersedes_report_id"] is not None:
        raise AssertionError("first L2 timeline report must not mutate or supersede another report")
    if report_payload["publication_status"] != "published":
        raise AssertionError("valid report schema should publish only after quality gates pass")
    if report_payload["future_surfaces_enabled"] != []:
        raise AssertionError("L2 report schema must not enable future surfaces")
