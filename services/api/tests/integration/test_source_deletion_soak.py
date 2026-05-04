import pytest
from fastapi.testclient import TestClient

from app.main import app

pytestmark = [pytest.mark.cc, pytest.mark.source_deletion]


def test_source_deletion_five_layer_soak_disables_every_descendant__T_CC_SEC_034() -> None:
    response = TestClient(app).post(
        "/privacy/source-deletions",
        headers={"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"},
        json={
            "source_object_id": "source-session-1",
            "deletion_request_id": "delete-1",
            "descendants": [
                {"source_object_id": "snapshot-1", "object_kind": "raw_snapshot"},
                {"source_object_id": "metric-1", "object_kind": "derived_metric"},
                {"source_object_id": "evidence-1", "object_kind": "evidence_item"},
                {"source_object_id": "claim-1", "object_kind": "coaching_claim"},
                {"source_object_id": "finding-1", "object_kind": "coaching_finding"},
                {"source_object_id": "report-1", "object_kind": "player_match_report"},
                {"source_object_id": "chat-chunk-1", "object_kind": "chat_chunk"},
                {"source_object_id": "memory-occurrence-1", "object_kind": "memory_occurrence"},
            ],
        },
    )

    if response.status_code != 202:
        raise AssertionError("source deletion soak must accept a scoped deletion request")
    payload = response.json()
    if payload["retrieval_disablement"] != "synchronous":
        raise AssertionError("retrieval disablement must happen before async cleanup")
    if payload["async_cleanup_pending"] is not True:
        raise AssertionError("hard deletion should remain asynchronous after synchronous disable")
    if payload["hard_delete_completed"] is not False:
        raise AssertionError("the soak must assert state before async hard deletion completes")
    if payload["disabled_count"] != 9:
        raise AssertionError("source plus every descendant must be disabled")

    affected_by_id = {
        affected_object["source_object_id"]: affected_object
        for affected_object in payload["affected_objects"]
    }
    expected_ids = {
        "source-session-1",
        "snapshot-1",
        "metric-1",
        "evidence-1",
        "claim-1",
        "finding-1",
        "report-1",
        "chat-chunk-1",
        "memory-occurrence-1",
    }
    if set(affected_by_id) != expected_ids:
        raise AssertionError(
            "the soak must query every source, evidence, report, chat, and memory level"
        )

    for source_object_id in expected_ids:
        affected_object = affected_by_id[source_object_id]
        if affected_object["retrieval_allowed"] is not False:
            raise AssertionError(f"{source_object_id} must immediately block retrieval")
        if affected_object["signed_url_allowed"] is not False:
            raise AssertionError(f"{source_object_id} must immediately block signed URLs")
        if affected_object["share_link_allowed"] is not False:
            raise AssertionError(f"{source_object_id} must immediately block share links")
        if affected_object["model_context_allowed"] is not False:
            raise AssertionError(f"{source_object_id} must immediately block model context")
        if affected_object["memory_allowed"] is not False:
            raise AssertionError(f"{source_object_id} must immediately block memory")
        if affected_object["lifecycle_status"] != "retrieval_disabled":
            raise AssertionError(f"{source_object_id} must be marked retrieval_disabled")
        if affected_object["source_deleted_at"] is None:
            raise AssertionError(f"{source_object_id} must record source deletion time")
