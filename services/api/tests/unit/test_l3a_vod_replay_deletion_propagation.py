from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.source_lifecycle import (
    SourceLifecycleRegistry,
    SourceLifecycleStatus,
    SourceLineageEdge,
    SourceObjectKind,
    SourceObjectRecord,
    build_vod_replay_deletion_summary,
    vod_replay_deletion_object_kind_values,
)

pytestmark = pytest.mark.layer_3a


def expect_equal(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"expected {expected!r}, got {actual!r}")


def expect_false(value: object, message: str) -> None:
    if value is not False:
        raise AssertionError(message)


def expect_true(value: object, message: str) -> None:
    if value is not True:
        raise AssertionError(message)


def test_vod_replay_deletion_summary_revokes_all_required_surfaces__T_L3A_SEC_029() -> None:
    registry = SourceLifecycleRegistry()
    disabled_at = datetime(2026, 5, 5, tzinfo=UTC)
    records = [
        _record("replay", SourceObjectKind.REPLAY_ASSET),
        _record("render-job", SourceObjectKind.REPLAY_RENDER_JOB),
        _record("storage-replay", SourceObjectKind.STORAGE_OBJECT),
        _record("vod", SourceObjectKind.VOD_ASSET),
        _record("analysis-job", SourceObjectKind.VOD_ANALYSIS_JOB),
        _record("segment", SourceObjectKind.VOD_SEGMENT),
        _record("clip", SourceObjectKind.CLIP_ASSET),
        _record("evidence", SourceObjectKind.EVIDENCE_ITEM),
        _record("claim", SourceObjectKind.COACHING_CLAIM),
        _record("finding", SourceObjectKind.COACHING_FINDING),
        _record("chunk", SourceObjectKind.KNOWLEDGE_CHUNK),
        _record("embedding", SourceObjectKind.EMBEDDING),
        _record("share", SourceObjectKind.SHARE_LINK),
        _record("memory", SourceObjectKind.MEMORY_OCCURRENCE),
        _record("artifact", SourceObjectKind.MODEL_ATTEMPT_ARTIFACT),
    ]
    for record in records:
        registry.add_object(record)
    for parent, child in (
        ("replay", "render-job"),
        ("replay", "storage-replay"),
        ("render-job", "vod"),
        ("vod", "analysis-job"),
        ("analysis-job", "segment"),
        ("segment", "clip"),
        ("segment", "evidence"),
        ("evidence", "claim"),
        ("claim", "finding"),
        ("evidence", "chunk"),
        ("chunk", "embedding"),
        ("clip", "share"),
        ("finding", "memory"),
        ("analysis-job", "artifact"),
    ):
        registry.add_edge(SourceLineageEdge(parent, child))

    disabled = registry.disable_source_for_deletion(
        "replay",
        deletion_request_id="delete-vod-1",
        disabled_at=disabled_at,
    )
    summary = build_vod_replay_deletion_summary(disabled)

    expect_true(
        summary["synchronous_revoke_completed"],
        "VOD/replay deletion must complete synchronous revocation first",
    )
    expect_true(summary["signed_urls_revoked"], "signed URLs must be revoked")
    expect_true(summary["share_links_revoked"], "share links must be revoked")
    expect_true(
        summary["vod_derived_evidence_disabled"],
        "VOD-derived evidence and claim support must be disabled",
    )
    expect_true(
        summary["vod_derived_chunks_disabled"],
        "VOD-derived chunks and embeddings must be disabled",
    )
    expect_true(
        summary["vod_derived_memory_eligibility_disabled"],
        "VOD-derived memory eligibility must be disabled",
    )
    expect_true(summary["model_context_disabled"], "model context must be disabled")
    expect_equal(summary["missing_object_kinds"], ())
    expect_false(
        summary["hard_delete_completed"],
        "hard deletion must remain asynchronous after synchronous revocation",
    )
    expect_equal(summary["required_object_kinds"], vod_replay_deletion_object_kind_values())

    for record in disabled:
        expect_equal(record.lifecycle_status, SourceLifecycleStatus.RETRIEVAL_DISABLED)
        expect_false(record.retrieval_allowed, f"{record.source_object_id} retrieval")
        expect_false(record.signed_url_allowed, f"{record.source_object_id} signed URL")
        expect_false(record.share_link_allowed, f"{record.source_object_id} share link")
        expect_false(record.model_context_allowed, f"{record.source_object_id} model context")
        expect_false(record.memory_allowed, f"{record.source_object_id} memory")


def test_vod_replay_source_deletion_api_returns_l3a_propagation_contract__T_L3A_SEC_029() -> None:
    response = TestClient(app).post(
        "/privacy/source-deletions",
        headers={"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"},
        json={
            "source_object_id": "replay-1",
            "source_object_kind": "replay_asset",
            "deletion_request_id": "delete-vod-1",
            "descendants": [
                {"source_object_id": "storage-1", "object_kind": "storage_object"},
                {"source_object_id": "vod-1", "object_kind": "vod_asset"},
                {"source_object_id": "segment-1", "object_kind": "vod_segment"},
                {"source_object_id": "clip-1", "object_kind": "clip_asset"},
                {"source_object_id": "evidence-1", "object_kind": "evidence_item"},
                {"source_object_id": "chunk-1", "object_kind": "knowledge_chunk"},
                {"source_object_id": "embedding-1", "object_kind": "embedding"},
                {"source_object_id": "share-1", "object_kind": "share_link"},
                {"source_object_id": "memory-1", "object_kind": "memory_occurrence"},
            ],
        },
    )

    expect_equal(response.status_code, 202)
    payload = response.json()
    expect_equal(payload["layer"], "L3A")
    expect_equal(payload["retrieval_disablement"], "synchronous")
    expect_true(payload["async_cleanup_pending"], "async cleanup should be queued after revoke")
    expect_false(payload["hard_delete_completed"], "hard deletion should not be synchronous")
    summary = payload["vod_replay_deletion"]
    expect_equal(summary["scope"], "vod_replay")
    expect_true(summary["synchronous_revoke_completed"], "VOD/replay revoke must complete first")
    expect_true(summary["signed_urls_revoked"], "API must report signed URL revocation")
    expect_true(summary["share_links_revoked"], "API must report share-link revocation")
    expect_true(summary["vod_derived_evidence_disabled"], "API must report evidence disablement")
    expect_true(summary["vod_derived_chunks_disabled"], "API must report chunk disablement")
    expect_true(
        summary["vod_derived_memory_eligibility_disabled"],
        "API must report memory eligibility disablement",
    )
    expect_equal(payload["forbidden_surfaces_enabled"], [])

    for affected_object in payload["affected_objects"]:
        expect_false(affected_object["retrieval_allowed"], "retrieval must be disabled")
        expect_false(affected_object["signed_url_allowed"], "signed URLs must be disabled")
        expect_false(affected_object["share_link_allowed"], "share links must be disabled")
        expect_false(affected_object["model_context_allowed"], "model context must be disabled")
        expect_false(affected_object["memory_allowed"], "memory must be disabled")


def _record(source_object_id: str, kind: SourceObjectKind) -> SourceObjectRecord:
    return SourceObjectRecord(
        source_object_id=source_object_id,
        object_kind=kind,
        tenant_id="tenant-a",
        user_id="user-a",
    )
