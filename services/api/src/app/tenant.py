from dataclasses import dataclass
from typing import Annotated, Any

from fastapi import Header, HTTPException, status

TENANT_HEADER = "X-Tenant-Id"
USER_HEADER = "X-User-Id"


@dataclass(frozen=True, slots=True)
class TenantScope:
    tenant_id: str
    user_id: str

    def identity_filters(self) -> dict[str, str]:
        return {"tenant_id": self.tenant_id, "user_id": self.user_id}


@dataclass(frozen=True, slots=True)
class TenantIsolationViolation:
    error_code: str
    reason: str
    blocked_resource: str
    tenant_id: str | None = None
    user_id: str | None = None

    def as_error_detail(self) -> dict[str, str | None]:
        return {
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_resource": self.blocked_resource,
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
        }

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


class TenantIsolationError(ValueError):
    def __init__(self, violation: TenantIsolationViolation) -> None:
        super().__init__(violation.reason)
        self.violation = violation


def _required_identifier(value: str | None, *, field_name: str) -> str:
    if value is None or not value.strip():
        raise TenantIsolationError(
            TenantIsolationViolation(
                error_code="tenant_scope_required",
                reason=f"{field_name} is required for tenant-scoped operations",
                blocked_resource="tenant_scope",
            )
        )
    return value.strip()


def require_tenant_scope(tenant_id: str | None, user_id: str | None) -> TenantScope:
    return TenantScope(
        tenant_id=_required_identifier(tenant_id, field_name="tenant_id"),
        user_id=_required_identifier(user_id, field_name="user_id"),
    )


def assert_tenant_match(
    scope: TenantScope,
    *,
    resource_tenant_id: str | None,
    resource_user_id: str | None,
    resource_name: str,
) -> None:
    if resource_tenant_id != scope.tenant_id or resource_user_id != scope.user_id:
        raise TenantIsolationError(
            TenantIsolationViolation(
                error_code="cross_tenant_access_blocked",
                reason=f"{resource_name} is outside the resolved tenant/user scope",
                blocked_resource=resource_name,
                tenant_id=scope.tenant_id,
                user_id=scope.user_id,
            )
        )


def build_retrieval_filters(
    scope: TenantScope,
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


def build_chat_retrieval_filters(
    scope: TenantScope,
    *,
    match_scope_id: str | None,
    reviewed_moment_id: str | None = None,
) -> dict[str, Any]:
    filters = build_retrieval_filters(
        scope,
        match_scope_id=_required_identifier(match_scope_id, field_name="match_scope_id"),
    )
    filters.update(
        {
            "publication_state": "published",
            "evidence_scope": "reviewed_moment",
            "reviewed_evidence_only": True,
        }
    )
    if reviewed_moment_id is not None:
        filters["reviewed_moment_id"] = _required_identifier(
            reviewed_moment_id,
            field_name="reviewed_moment_id",
        )
    return filters


def tenant_scope_from_headers(
    x_tenant_id: Annotated[str | None, Header(alias=TENANT_HEADER)] = None,
    x_user_id: Annotated[str | None, Header(alias=USER_HEADER)] = None,
) -> TenantScope:
    try:
        return require_tenant_scope(x_tenant_id, x_user_id)
    except TenantIsolationError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=exc.violation.as_error_detail(),
        ) from exc
