import unittest

from workers.source_lifecycle import (
    WorkerSourceLifecycleError,
    build_worker_source_retrieval_filters,
    require_worker_source_retrieval_allowed,
)
from workers.tenant_scope import require_worker_tenant_scope


class TestWorkerSourceLifecycle(unittest.TestCase):
    def test_worker_blocks_deleted_source_payload_before_model_context(self) -> None:
        payload = {
            "tenant_id": "tenant-1",
            "user_id": "user-1",
            "source_object_id": "evidence-1",
            "source_lifecycle_status": "retrieval_disabled",
            "retrieval_allowed": False,
            "model_context_allowed": False,
        }
        scope = require_worker_tenant_scope(payload)

        with self.assertRaises(WorkerSourceLifecycleError) as raised:
            require_worker_source_retrieval_allowed(scope, payload)

        violation = raised.exception.violation
        self.assertEqual(violation.error_code, "source_retrieval_disabled")
        self.assertEqual(violation.as_quality_check_row()["check_id"], "T-L0-CC-033")

    def test_worker_allows_published_retrieval_payload_in_scope(self) -> None:
        payload = {
            "tenant_id": "tenant-1",
            "user_id": "user-1",
            "source_object_id": "evidence-1",
            "source_lifecycle_status": "published",
            "retrieval_allowed": True,
            "model_context_allowed": True,
        }
        scope = require_worker_tenant_scope(payload)

        require_worker_source_retrieval_allowed(scope, payload)

    def test_worker_source_filters_include_scope_and_deletion_gates(self) -> None:
        scope = require_worker_tenant_scope({"tenant_id": "tenant-1", "user_id": "user-1"})

        filters = build_worker_source_retrieval_filters(scope, source_object_ids=("evidence-1",))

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
