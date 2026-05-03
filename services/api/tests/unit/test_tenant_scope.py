import unittest
from typing import Any, cast

from fastapi import HTTPException

from app.tenant import (
    TenantIsolationError,
    assert_tenant_match,
    build_chat_retrieval_filters,
    build_retrieval_filters,
    require_tenant_scope,
    tenant_scope_from_headers,
)


class TestTenantScope(unittest.TestCase):
    def test_tenant_scope_requires_tenant_and_user(self) -> None:
        with self.assertRaises(TenantIsolationError) as exc_info:
            require_tenant_scope("tenant-a", " ")

        violation = exc_info.exception.violation

        self.assertEqual(violation.error_code, "tenant_scope_required")
        self.assertEqual(violation.as_quality_check_row()["status"], "blocked")

    def test_tenant_match_blocks_cross_user_fixture_with_quality_check_row(self) -> None:
        scope = require_tenant_scope("tenant-a", "user-a")

        with self.assertRaises(TenantIsolationError) as exc_info:
            assert_tenant_match(
                scope,
                resource_tenant_id="tenant-a",
                resource_user_id="user-b",
                resource_name="evidence_items",
            )

        violation = exc_info.exception.violation

        self.assertEqual(violation.error_code, "cross_tenant_access_blocked")
        self.assertEqual(
            violation.as_quality_check_row(),
            {
                "check_id": "T-L0-CC-032",
                "status": "blocked",
                "error_code": "cross_tenant_access_blocked",
                "reason": "evidence_items is outside the resolved tenant/user scope",
                "blocked_resource": "evidence_items",
                "tenant_id": "tenant-a",
                "user_id": "user-a",
            },
        )

    def test_retrieval_filters_include_required_scope_and_deletion_gates(self) -> None:
        scope = require_tenant_scope("tenant-a", "user-a")

        filters = build_retrieval_filters(
            scope,
            match_scope_id="match-1",
            source_scope_id="source-1",
            tier="core",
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
                "tier": "core",
            },
        )

    def test_chat_retrieval_filters_only_published_reviewed_evidence_for_match(
        self,
    ) -> None:
        scope = require_tenant_scope("tenant-a", "user-a")

        filters = build_chat_retrieval_filters(
            scope,
            match_scope_id="match-1",
            reviewed_moment_id="moment-1",
        )

        self.assertEqual(
            filters,
            {
                "tenant_id": "tenant-a",
                "user_id": "user-a",
                "retrieval_eligible": True,
                "deleted_at": None,
                "match_scope_id": "match-1",
                "publication_state": "published",
                "evidence_scope": "reviewed_moment",
                "reviewed_evidence_only": True,
                "reviewed_moment_id": "moment-1",
            },
        )

    def test_chat_retrieval_filters_require_explicit_match_scope(self) -> None:
        scope = require_tenant_scope("tenant-a", "user-a")

        with self.assertRaises(TenantIsolationError) as exc_info:
            build_chat_retrieval_filters(scope, match_scope_id=" ")

        violation = exc_info.exception.violation

        self.assertEqual(violation.error_code, "tenant_scope_required")
        self.assertEqual(
            violation.reason,
            "match_scope_id is required for tenant-scoped operations",
        )

    def test_header_dependency_fails_closed_without_scope(self) -> None:
        with self.assertRaises(HTTPException) as exc_info:
            tenant_scope_from_headers(None, "user-a")

        detail = cast(dict[str, Any], exc_info.exception.detail)

        self.assertEqual(exc_info.exception.status_code, 403)
        self.assertEqual(detail["error_code"], "tenant_scope_required")
