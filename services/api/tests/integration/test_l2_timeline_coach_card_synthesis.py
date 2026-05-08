from typing import cast

import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.integration.test_l2_timeline_candidate_claims import (
    match_detail_payload,
    timeline_payload,
)

pytestmark = pytest.mark.layer_2


def test_timeline_coach_card_endpoint_requires_tenant_scope__T_L2_CC_024() -> None:
    response = TestClient(app).post(
        "/riot/timeline-coach-card-reports",
        json={
            "match_detail_payload": match_detail_payload(),
            "timeline_payload": timeline_payload(),
            "platform_route": "na1",
            "subject_puuid": "subject-puuid",
            "source_session_id": "source-session-1",
            "source_session_state": "post_game_eligible",
            "source_object_id": "timeline-source-1",
        },
    )

    if response.status_code != 403:
        raise AssertionError("timeline Coach Card synthesis must require tenant/user scope")


def test_timeline_coach_card_endpoint_publishes_report_rows__T_L2_E2E_001() -> None:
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
    if payload["layer"] != "L2":
        raise AssertionError("timeline Coach Card endpoint must identify L2")
    if payload["status"] != "coach_card_published":
        raise AssertionError("valid timeline Coach Card synthesis must publish")
    if payload["quality_checks"] != []:
        raise AssertionError("valid timeline Coach Card synthesis must pass quality gates")
    if payload["coach_card_published"] is not True:
        raise AssertionError("P2b synthesis should publish only after gates pass")
    if payload["model_synthesis_started"] is not False:
        raise AssertionError("deterministic P2b tests must not start external model synthesis")
    if payload["memory_written"] is not False or payload["chat_enabled"] is not False:
        raise AssertionError("P2b must not enable memory or chat surfaces")
    if payload["future_surfaces_enabled"] != []:
        raise AssertionError("P2b must not enable future surfaces")
    subject = payload["normalized_rows"]["user_match_subject"]
    if subject["verification_level"] != "manual_preview":
        raise AssertionError("this endpoint fixture must exercise the manual-preview boundary")
    for blocked_flag in (
        "ownership_verified",
        "durable_features_allowed",
        "memory_allowed",
        "private_chat_allowed",
        "paid_history_allowed",
        "share_profile_allowed",
    ):
        if subject[blocked_flag] is not False:
            raise AssertionError(f"manual-preview subject must keep {blocked_flag}=false")

    report = payload["player_match_report"]
    if not isinstance(report, dict):
        raise AssertionError("published Coach Card synthesis must return a report row")
    report = cast(dict[str, object], report)
    report_payload = report["report_payload"]
    if not isinstance(report_payload, dict):
        raise AssertionError("report row must include report JSON")
    report_payload = cast(dict[str, object], report_payload)
    if report["primary_finding_id"] != report_payload["primary_finding_id"]:
        raise AssertionError("report JSON must reference the durable finding ID")
    if report["claim_ids"] != report_payload["claim_ids"]:
        raise AssertionError("report JSON must reference durable claim IDs")
    if len(payload["coaching_findings"]) != 1:
        raise AssertionError("timeline Coach Card must publish one finding")
    if report["memory_written"] is not False or report["chat_enabled"] is not False:
        raise AssertionError("manual-preview report must not create durable memory or private chat")
    if report["future_surfaces_enabled"] != []:
        raise AssertionError("manual-preview report must not enable durable future surfaces")
    habit = report_payload["primary_next_game_habit"]
    if not isinstance(habit, dict):
        raise AssertionError("report habit payload must be an object")
    habit = cast(dict[str, object], habit)
    if habit["memory_written"] is not False:
        raise AssertionError("manual-preview habit handoff must not write durable memory")
    claim_roles = {claim["claim_role"] for claim in payload["coaching_claims"]}
    if claim_roles != {"primary_improvement", "positive_behavior"}:
        raise AssertionError("timeline Coach Card must include improvement and positive claims")
    if payload["claim_evidence_refs"] == []:
        raise AssertionError("timeline Coach Card claims must cite claim_evidence_refs")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("timeline Coach Card endpoint must not enable forbidden surfaces")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("timeline Coach Card endpoint must report no secret exposure")
