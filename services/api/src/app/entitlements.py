"""Layer 2.5 entitlement and usage-event contracts."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from types import MappingProxyType
from typing import Any, Literal

PlanKey = Literal["free_coach_memo", "core_habit_coach", "private_beta_review_units"]
ReportDepth = Literal["free_coach_memo", "core_habit_coach", "provisional_review_unit"]
UsageEventType = Literal[
    "free_coach_card_created",
    "core_habit_coach_report_created",
    "provisional_review_unit_reserved",
    "provisional_review_unit_released",
]

PLAN_KEYS: frozenset[str] = frozenset(
    {"free_coach_memo", "core_habit_coach", "private_beta_review_units"}
)
REPORT_DEPTHS: frozenset[str] = frozenset(
    {"free_coach_memo", "core_habit_coach", "provisional_review_unit"}
)
USAGE_EVENT_TYPES: frozenset[str] = frozenset(
    {
        "free_coach_card_created",
        "core_habit_coach_report_created",
        "provisional_review_unit_reserved",
        "provisional_review_unit_released",
    }
)

FUTURE_PAID_USAGE_EVENT_TYPES: frozenset[str] = frozenset(
    {"vod_credit_consumed", "stripe_subscription_started", "paid_followup_chat_used"}
)


@dataclass(frozen=True, slots=True)
class ReportEntitlementSnapshot:
    id: str
    tenant_id: str
    report_id: str
    user_id: str
    plan_key: PlanKey
    report_depth: ReportDepth
    available_sections: tuple[str, ...]
    locked_sections: tuple[str, ...]
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        _require_non_empty("id", self.id)
        _require_non_empty("tenant_id", self.tenant_id)
        _require_non_empty("report_id", self.report_id)
        _require_non_empty("user_id", self.user_id)
        _require_allowed("plan_key", self.plan_key, PLAN_KEYS)
        _require_allowed("report_depth", self.report_depth, REPORT_DEPTHS)

        overlapping_sections = set(self.available_sections) & set(self.locked_sections)
        if overlapping_sections:
            raise ValueError("available and locked report sections must not overlap")

    @property
    def available_sections_json(self) -> tuple[str, ...]:
        return self.available_sections

    @property
    def locked_sections_json(self) -> tuple[str, ...]:
        return self.locked_sections


@dataclass(frozen=True, slots=True)
class UsageEvent:
    id: str
    tenant_id: str
    user_id: str
    event_type: UsageEventType
    quantity: int
    related_report_id: str | None = None
    related_vod_job_id: None = None
    metadata: MappingProxyType[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        _require_non_empty("id", self.id)
        _require_non_empty("tenant_id", self.tenant_id)
        _require_non_empty("user_id", self.user_id)
        _require_allowed("event_type", self.event_type, USAGE_EVENT_TYPES)
        if self.event_type in FUTURE_PAID_USAGE_EVENT_TYPES:
            raise ValueError("paid usage events wait until Layer 5")
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")
        if self.related_vod_job_id is not None:
            raise ValueError("real VOD job usage links wait until Layer 3/L5")
        if self.related_report_id is not None:
            _require_non_empty("related_report_id", self.related_report_id)

    @property
    def metadata_json(self) -> MappingProxyType[str, Any]:
        return self.metadata


def create_report_entitlement_snapshot(
    *,
    id: str,
    tenant_id: str,
    report_id: str,
    user_id: str,
    plan_key: PlanKey,
    report_depth: ReportDepth,
    available_sections: tuple[str, ...],
    locked_sections: tuple[str, ...] = (),
) -> ReportEntitlementSnapshot:
    return ReportEntitlementSnapshot(
        id=id,
        tenant_id=tenant_id,
        report_id=report_id,
        user_id=user_id,
        plan_key=plan_key,
        report_depth=report_depth,
        available_sections=available_sections,
        locked_sections=locked_sections,
    )


def record_usage_event(
    *,
    id: str,
    tenant_id: str,
    user_id: str,
    event_type: UsageEventType,
    quantity: int = 1,
    related_report_id: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> UsageEvent:
    return UsageEvent(
        id=id,
        tenant_id=tenant_id,
        user_id=user_id,
        event_type=event_type,
        quantity=quantity,
        related_report_id=related_report_id,
        metadata=MappingProxyType(dict(metadata or {})),
    )


def _require_non_empty(field_name: str, value: str) -> None:
    if not value.strip():
        raise ValueError(f"{field_name} is required")


def _require_allowed(field_name: str, value: str, allowed: frozenset[str]) -> None:
    if value not in allowed:
        allowed_values = ", ".join(sorted(allowed))
        raise ValueError(f"{field_name} must be one of {allowed_values}")
