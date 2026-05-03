from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class WorkerTenantScope:
    tenant_id: str
    user_id: str

    def identity_filters(self) -> dict[str, str]:
        return {"tenant_id": self.tenant_id, "user_id": self.user_id}


@dataclass(frozen=True, slots=True)
class WorkerTenantViolation:
    error_code: str
    reason: str
    blocked_resource: str
    tenant_id: str | None = None
    user_id: str | None = None

    def as_quality_check_row(self, check_id: str = "T-L0-CC-032") -> dict[str, str | None]:
        return {
            "check_id": check_id,
            "status": "blocked",
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_resource": self.blocked_resource,
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
        }


class WorkerTenantIsolationError(ValueError):
    def __init__(self, violation: WorkerTenantViolation) -> None:
        super().__init__(violation.reason)
        self.violation = violation


def _required_payload_identifier(payload: Mapping[str, Any], field_name: str) -> str:
    value = payload.get(field_name)
    if not isinstance(value, str) or not value.strip():
        raise WorkerTenantIsolationError(
            WorkerTenantViolation(
                error_code="tenant_scope_required",
                reason=f"{field_name} is required before a worker can claim tenant-scoped jobs",
                blocked_resource="worker_job",
            )
        )
    return value.strip()


def require_worker_tenant_scope(payload: Mapping[str, Any]) -> WorkerTenantScope:
    return WorkerTenantScope(
        tenant_id=_required_payload_identifier(payload, "tenant_id"),
        user_id=_required_payload_identifier(payload, "user_id"),
    )


def assert_worker_payload_in_scope(
    scope: WorkerTenantScope,
    payload: Mapping[str, Any],
    *,
    resource_name: str = "worker_job",
) -> None:
    if payload.get("tenant_id") != scope.tenant_id or payload.get("user_id") != scope.user_id:
        raise WorkerTenantIsolationError(
            WorkerTenantViolation(
                error_code="cross_tenant_access_blocked",
                reason=f"{resource_name} is outside the resolved tenant/user scope",
                blocked_resource=resource_name,
                tenant_id=scope.tenant_id,
                user_id=scope.user_id,
            )
        )


def build_worker_retrieval_filters(
    scope: WorkerTenantScope,
    *,
    match_scope_id: str | None = None,
    source_scope_id: str | None = None,
    tier: str | None = None,
) -> dict[str, Any]:
    filters: dict[str, Any] = {
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "retrieval_eligible": True,
        "deleted_at": None,
    }
    if match_scope_id is not None:
        filters["match_scope_id"] = match_scope_id
    if source_scope_id is not None:
        filters["source_scope_id"] = source_scope_id
    if tier is not None:
        filters["tier"] = tier
    return filters
