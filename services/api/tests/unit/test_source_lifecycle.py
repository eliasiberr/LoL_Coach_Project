import unittest
from datetime import UTC, datetime

from app.source_lifecycle import (
    DELETION_PROPAGATION_OBJECT_KINDS,
    SourceLifecycleError,
    SourceLifecycleRegistry,
    SourceLifecycleStatus,
    SourceLineageEdge,
    SourceObjectKind,
    SourceObjectRecord,
    build_source_retrieval_filters,
    deletion_propagation_object_kind_values,
)
from app.tenant import require_tenant_scope


class TestSourceLifecycleRegistry(unittest.TestCase):
    def test_descendants_traverse_source_lineage_without_collapsing_objects(self) -> None:
        registry = SourceLifecycleRegistry()
        source = self._record("source", SourceObjectKind.SOURCE_SESSION)
        snapshot = self._record("snapshot", SourceObjectKind.RAW_SNAPSHOT)
        evidence = self._record("evidence", SourceObjectKind.EVIDENCE_ITEM)
        claim = self._record("claim", SourceObjectKind.COACHING_CLAIM)

        for record in (source, snapshot, evidence, claim):
            registry.add_object(record)
        registry.add_edge(SourceLineageEdge("source", "snapshot"))
        registry.add_edge(SourceLineageEdge("snapshot", "evidence"))
        registry.add_edge(SourceLineageEdge("evidence", "claim"))

        descendants = registry.descendants_of("source")

        self.assertEqual(
            [record.source_object_id for record in descendants],
            ["snapshot", "evidence", "claim"],
        )
        self.assertEqual(
            registry.get_object("evidence").object_kind,
            SourceObjectKind.EVIDENCE_ITEM,
        )

    def test_delete_source_synchronously_disables_descendant_retrieval_surfaces(self) -> None:
        registry = SourceLifecycleRegistry()
        disabled_at = datetime(2026, 5, 3, tzinfo=UTC)
        records = [
            self._record("source", SourceObjectKind.SOURCE_SESSION),
            self._record("snapshot", SourceObjectKind.RAW_SNAPSHOT),
            self._record("metric", SourceObjectKind.DERIVED_METRIC),
            self._record("evidence", SourceObjectKind.EVIDENCE_ITEM),
            self._record("claim", SourceObjectKind.COACHING_CLAIM),
            self._record("finding", SourceObjectKind.COACHING_FINDING),
            self._record("report", SourceObjectKind.PLAYER_MATCH_REPORT),
            self._record("chat", SourceObjectKind.CHAT_CHUNK),
            self._record("memory", SourceObjectKind.MEMORY_OCCURRENCE),
            self._record("storage", SourceObjectKind.STORAGE_OBJECT),
        ]
        for record in records:
            registry.add_object(record)
        for parent, child in (
            ("source", "snapshot"),
            ("snapshot", "metric"),
            ("metric", "evidence"),
            ("evidence", "claim"),
            ("claim", "finding"),
            ("finding", "report"),
            ("finding", "chat"),
            ("finding", "memory"),
            ("evidence", "storage"),
        ):
            registry.add_edge(SourceLineageEdge(parent, child))

        disabled = registry.disable_source_for_deletion(
            "source",
            deletion_request_id="delete-1",
            disabled_at=disabled_at,
        )

        self.assertEqual(len(disabled), len(records))
        for record in disabled:
            self.assertEqual(record.lifecycle_status, SourceLifecycleStatus.RETRIEVAL_DISABLED)
            self.assertFalse(record.retrieval_allowed)
            self.assertFalse(record.signed_url_allowed)
            self.assertFalse(record.share_link_allowed)
            self.assertFalse(record.model_context_allowed)
            self.assertFalse(record.memory_allowed)
            self.assertEqual(record.source_deleted_at, disabled_at)
            self.assertEqual(record.retrieval_disabled_at, disabled_at)
            self.assertEqual(record.deletion_request_id, "delete-1")

    def test_deletion_propagation_kinds_cover_private_future_surfaces_without_tables(self) -> None:
        self.assertEqual(
            deletion_propagation_object_kind_values(),
            tuple(kind.value for kind in DELETION_PROPAGATION_OBJECT_KINDS),
        )
        self.assertGreaterEqual(
            set(deletion_propagation_object_kind_values()),
            {
                "player_match_report",
                "vod_asset",
                "clip_asset",
                "local_log",
                "chat_chunk",
                "knowledge_chunk",
                "embedding",
                "share_link",
                "memory_occurrence",
            },
        )

    def test_report_render_blocks_deleted_or_disabled_evidence_before_payload(self) -> None:
        registry = SourceLifecycleRegistry()
        scope = require_tenant_scope("tenant-1", "user-1")
        registry.add_object(self._record("finding", SourceObjectKind.COACHING_FINDING))
        registry.disable_source_for_deletion("finding", deletion_request_id="delete-1")

        with self.assertRaises(SourceLifecycleError) as raised:
            registry.assert_objects_renderable(scope, ["finding"])

        violation = raised.exception.violation
        self.assertEqual(violation.error_code, "source_retrieval_disabled")
        self.assertEqual(violation.as_quality_check_row()["check_id"], "T-L0-CC-033")

    def test_retrieval_filters_require_scope_and_deletion_gates(self) -> None:
        scope = require_tenant_scope("tenant-1", "user-1")

        filters = build_source_retrieval_filters(scope, source_object_ids=["evidence-1"])

        self.assertEqual(
            filters,
            {
                "tenant_id": "tenant-1",
                "user_id": "user-1",
                "retrieval_allowed": True,
                "signed_url_allowed": True,
                "share_link_allowed": True,
                "model_context_allowed": True,
                "source_deleted_at": None,
                "blocked_lifecycle_statuses": (
                    "quarantined",
                    "deletion_pending",
                    "retrieval_disabled",
                    "deleted",
                    "deidentified",
                ),
                "source_object_ids": ("evidence-1",),
            },
        )

    def _record(self, source_object_id: str, kind: SourceObjectKind) -> SourceObjectRecord:
        return SourceObjectRecord(
            source_object_id=source_object_id,
            object_kind=kind,
            tenant_id="tenant-1",
            user_id="user-1",
        )
