from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from workers.tenant_scope import WorkerTenantScope, assert_worker_payload_in_scope


class WorkerSourceLifecycleStatus(StrEnum):
    ACTIVE = "active"
    QUARANTINED = "quarantined"
    PROCESSING = "processing"
    PUBLISHED = "published"
    DELETION_PENDING = "deletion_pending"
    RETRIEVAL_DISABLED = "retrieval_disabled"
    DELETED = "deleted"
    DEIDENTIFIED = "deidentified"


BLOCKED_WORKER_SOURCE_STATUSES = (
    WorkerSourceLifecycleStatus.QUARANTINED,
    WorkerSourceLifecycleStatus.DELETION_PENDING,
    WorkerSourceLifecycleStatus.RETRIEVAL_DISABLED,
    WorkerSourceLifecycleStatus.DELETED,
    WorkerSourceLifecycleStatus.DEIDENTIFIED,
)


@dataclass(frozen=True, slots=True)
class WorkerSourceLifecycleViolation:
    error_code: str
    reason: str
    blocked_resource: str
    source_object_id: str | None = None
    tenant_id: str | None = None
    user_id: str | None = None

    def as_quality_check_row(self, check_id: str = "T-L0-CC-033") -> dict[str, str | None]:
        return {
            "check_id": check_id,
            "status": "blocked",
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_resource": self.blocked_resource,
            "source_object_id": self.source_object_id,
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
        }


class WorkerSourceLifecycleError(ValueError):
    def __init__(self, violation: WorkerSourceLifecycleViolation) -> None:
        super().__init__(violation.reason)
        self.violation = violation


def require_worker_source_retrieval_allowed(
    scope: WorkerTenantScope,
    payload: Mapping[str, Any],
    *,
    resource_name: str = "worker_source_job",
) -> None:
    assert_worker_payload_in_scope(scope, payload, resource_name=resource_name)
    status_value = payload.get("source_lifecycle_status")
    retrieval_allowed = payload.get("retrieval_allowed")
    model_context_allowed = payload.get("model_context_allowed", True)

    if status_value in {status.value for status in BLOCKED_WORKER_SOURCE_STATUSES}:
        raise _blocked_source_error(scope, payload, resource_name)
    if retrieval_allowed is not True or model_context_allowed is not True:
        raise _blocked_source_error(scope, payload, resource_name)


def build_worker_source_retrieval_filters(
    scope: WorkerTenantScope,
    *,
    source_object_ids: tuple[str, ...] = (),
) -> dict[str, Any]:
    filters: dict[str, Any] = {
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "retrieval_allowed": True,
        "signed_url_allowed": True,
        "share_link_allowed": True,
        "model_context_allowed": True,
        "source_deleted_at": None,
        "blocked_lifecycle_statuses": tuple(
            status.value for status in BLOCKED_WORKER_SOURCE_STATUSES
        ),
    }
    if source_object_ids:
        filters["source_object_ids"] = source_object_ids
    return filters


def _blocked_source_error(
    scope: WorkerTenantScope,
    payload: Mapping[str, Any],
    resource_name: str,
) -> WorkerSourceLifecycleError:
    source_object_id = payload.get("source_object_id")
    return WorkerSourceLifecycleError(
        WorkerSourceLifecycleViolation(
            error_code="source_retrieval_disabled",
            reason="deleted or disabled source data cannot enter worker retrieval or model context",
            blocked_resource=resource_name,
            source_object_id=source_object_id if isinstance(source_object_id, str) else None,
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
        )
    )
