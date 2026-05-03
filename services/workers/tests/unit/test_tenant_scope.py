import unittest

from workers.tenant_scope import (
    WorkerTenantIsolationError,
    assert_worker_payload_in_scope,
    build_worker_retrieval_filters,
    require_worker_tenant_scope,
)


class TestWorkerTenantScope(unittest.TestCase):
    def test_worker_jobs_require_tenant_and_user_before_claim(self) -> None:
        with self.assertRaises(WorkerTenantIsolationError) as exc_info:
            require_worker_tenant_scope({"tenant_id": "tenant-a"})

        violation = exc_info.exception.violation

        self.assertEqual(violation.error_code, "tenant_scope_required")
        self.assertEqual(violation.as_quality_check_row()["status"], "blocked")

    def test_worker_blocks_cross_user_payloads(self) -> None:
        scope = require_worker_tenant_scope({"tenant_id": "tenant-a", "user_id": "user-a"})

        with self.assertRaises(WorkerTenantIsolationError) as exc_info:
            assert_worker_payload_in_scope(
                scope,
                {"tenant_id": "tenant-a", "user_id": "user-b"},
                resource_name="analysis_jobs",
            )

        self.assertEqual(
            exc_info.exception.violation.as_quality_check_row(),
            {
                "check_id": "T-L0-CC-032",
                "status": "blocked",
                "error_code": "cross_tenant_access_blocked",
                "reason": "analysis_jobs is outside the resolved tenant/user scope",
                "blocked_resource": "analysis_jobs",
                "tenant_id": "tenant-a",
                "user_id": "user-a",
            },
        )

    def test_worker_retrieval_filters_include_scope_deletion_and_tier_gates(self) -> None:
        scope = require_worker_tenant_scope({"tenant_id": "tenant-a", "user_id": "user-a"})

        filters = build_worker_retrieval_filters(
            scope,
            match_scope_id="match-1",
            source_scope_id="source-1",
            tier="free",
        )

        self.assertEqual(
            filters,
            {
                "tenant_id": "tenant-a",
                "user_id": "user-a",
                "retrieval_eligible": True,
                "deleted_at": None,
                "match_scope_id": "match-1",
                "source_scope_id": "source-1",
                "tier": "free",
            },
        )
