"""Layer 2.5 entitlement and usage-event contracts."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from types import MappingProxyType
from typing import Any, Literal

PlanKey = Literal["free_coach_memo", "core_habit_coach", "private_beta_review_units"]
ReportDepth = Literal["free_coach_memo", "core_habit_coach", "provisional_review_unit"]
FeatureFlagKey = Literal["free_depth", "core_depth", "vod_depth"]
FeatureFlagState = Literal[
    "available",
    "internal_only",
    "disabled_until_real_render_states",
]
EvidenceGapKey = Literal[
    "wave_state",
    "spacing",
    "target_selection",
    "camera_awareness",
    "mechanics",
    "intent",
]
RequiredEvidenceSource = Literal["replay_or_uploaded_vod", "uploaded_player_pov_vod"]
Layer25SurfaceState = Literal[
    "copy_only",
    "absent_until_layer_3_5",
    "deferred_until_real_states",
    "not_started",
]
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

FEATURE_FLAG_KEYS: frozenset[str] = frozenset({"free_depth", "core_depth", "vod_depth"})
FEATURE_FLAG_STATES: frozenset[str] = frozenset(
    {"available", "internal_only", "disabled_until_real_render_states"}
)
EVIDENCE_GAP_KEYS: frozenset[str] = frozenset(
    {
        "wave_state",
        "spacing",
        "target_selection",
        "camera_awareness",
        "mechanics",
        "intent",
    }
)
REQUIRED_EVIDENCE_SOURCES: frozenset[str] = frozenset(
    {"replay_or_uploaded_vod", "uploaded_player_pov_vod"}
)
LAYER_2_5_SURFACE_STATES: frozenset[str] = frozenset(
    {
        "copy_only",
        "absent_until_layer_3_5",
        "deferred_until_real_states",
        "not_started",
    }
)
PLAYER_POV_ONLY_GAPS: frozenset[str] = frozenset({"camera_awareness", "mechanics", "intent"})

LAYER_2_5_FEATURE_FLAGS: MappingProxyType[str, str] = MappingProxyType(
    {
        "free_depth": "available",
        "core_depth": "internal_only",
        "vod_depth": "disabled_until_real_render_states",
    }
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


@dataclass(frozen=True, slots=True)
class InternalFeatureFlag:
    key: FeatureFlagKey
    state: FeatureFlagState
    visible_to_player: bool
    rationale: str

    def __post_init__(self) -> None:
        _require_allowed("key", self.key, FEATURE_FLAG_KEYS)
        _require_allowed("state", self.state, FEATURE_FLAG_STATES)
        _require_non_empty("rationale", self.rationale)
        if self.key in {"core_depth", "vod_depth"} and self.visible_to_player:
            raise ValueError("Core and VOD depth flags stay internal in Layer 2.5a")
        if self.key == "vod_depth" and self.state != "disabled_until_real_render_states":
            raise ValueError("VOD depth waits for real render success/failure states")


@dataclass(frozen=True, slots=True)
class ProvisionalReviewUnitMessage:
    required_units: int
    state: str
    user_message: str
    future_credit_mapping: str
    consumes_real_credit: bool = False
    paid_enforcement_active: bool = False

    def __post_init__(self) -> None:
        if self.required_units < 0:
            raise ValueError("required_units cannot be negative")
        _require_non_empty("state", self.state)
        _require_non_empty("user_message", self.user_message)
        _require_non_empty("future_credit_mapping", self.future_credit_mapping)
        if self.consumes_real_credit or self.paid_enforcement_active:
            raise ValueError("real credits and paid enforcement wait until Layer 5")


@dataclass(frozen=True, slots=True)
class MissingEvidenceCopyPrimitive:
    gap_key: EvidenceGapKey
    player_copy: str
    required_source: RequiredEvidenceSource
    support_label: str = "limited_data"
    visible_to_player: bool = True
    locked_preview_visible: bool = False
    public_upgrade_prompt_visible: bool = False
    billing_placeholder_visible: bool = False

    def __post_init__(self) -> None:
        _require_allowed("gap_key", self.gap_key, EVIDENCE_GAP_KEYS)
        _require_non_empty("player_copy", self.player_copy)
        _require_allowed("required_source", self.required_source, REQUIRED_EVIDENCE_SOURCES)
        if self.support_label != "limited_data":
            raise ValueError("missing-evidence copy must use limited_data support")
        if not self.visible_to_player:
            raise ValueError("missing-evidence copy must be visible in Layer 2.5")
        if (
            self.locked_preview_visible
            or self.public_upgrade_prompt_visible
            or self.billing_placeholder_visible
        ):
            raise ValueError("future packaging surfaces wait until later layer proof")
        if (
            self.gap_key in PLAYER_POV_ONLY_GAPS
            and self.required_source != "uploaded_player_pov_vod"
        ):
            raise ValueError("player-POV-only gaps cannot be satisfied by replay-world VOD")


@dataclass(frozen=True, slots=True)
class Layer25PublicPackagingGate:
    missing_evidence_copy_state: Layer25SurfaceState = "copy_only"
    locked_section_preview_state: Layer25SurfaceState = "absent_until_layer_3_5"
    public_upgrade_prompt_state: Layer25SurfaceState = "deferred_until_real_states"
    billing_placeholder_state: Layer25SurfaceState = "not_started"
    layer35_packaging_visible: bool = False

    def __post_init__(self) -> None:
        _require_allowed(
            "missing_evidence_copy_state",
            self.missing_evidence_copy_state,
            LAYER_2_5_SURFACE_STATES,
        )
        _require_allowed(
            "locked_section_preview_state",
            self.locked_section_preview_state,
            LAYER_2_5_SURFACE_STATES,
        )
        _require_allowed(
            "public_upgrade_prompt_state",
            self.public_upgrade_prompt_state,
            LAYER_2_5_SURFACE_STATES,
        )
        _require_allowed(
            "billing_placeholder_state",
            self.billing_placeholder_state,
            LAYER_2_5_SURFACE_STATES,
        )
        if self.missing_evidence_copy_state != "copy_only":
            raise ValueError("Layer 2.5 may expose only missing-evidence copy")
        if self.locked_section_preview_state != "absent_until_layer_3_5":
            raise ValueError("locked previews wait until Layer 3.5 packaging proof")
        if self.public_upgrade_prompt_state != "deferred_until_real_states":
            raise ValueError("public upgrade prompts wait for real missing-evidence states")
        if self.billing_placeholder_state != "not_started" or self.layer35_packaging_visible:
            raise ValueError("billing and Layer 3.5 packaging are not visible in Layer 2.5")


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


def layer_2_5_feature_flags() -> tuple[InternalFeatureFlag, ...]:
    return (
        InternalFeatureFlag(
            key="free_depth",
            state="available",
            visible_to_player=True,
            rationale="Free Coach Cards are the first useful reviewed-moment loop.",
        ),
        InternalFeatureFlag(
            key="core_depth",
            state="internal_only",
            visible_to_player=False,
            rationale="Core Habit Coach continuity is scoped internally before packaging.",
        ),
        InternalFeatureFlag(
            key="vod_depth",
            state="disabled_until_real_render_states",
            visible_to_player=False,
            rationale="VOD depth waits for trustworthy replay render states.",
        ),
    )


def provisional_review_unit_message(required_units: int = 1) -> ProvisionalReviewUnitMessage:
    return ProvisionalReviewUnitMessage(
        required_units=required_units,
        state="private_beta_placeholder",
        user_message=(
            "Private beta review units are placeholders for selected-window VOD reviews; "
            "they are not charged or consumed by this timeline Coach Card."
        ),
        future_credit_mapping="one_review_unit_can_map_to_one_future_selected_window_vod_credit",
    )


def layer_2_5_missing_evidence_copy() -> tuple[MissingEvidenceCopyPrimitive, ...]:
    return (
        MissingEvidenceCopyPrimitive(
            gap_key="wave_state",
            player_copy=(
                "Timeline data alone cannot judge wave state. Treat it as an "
                "evidence gap until replay or uploaded VOD can show the wave."
            ),
            required_source="replay_or_uploaded_vod",
        ),
        MissingEvidenceCopyPrimitive(
            gap_key="spacing",
            player_copy=(
                "Timeline data alone cannot confirm spacing or target selection. "
                "Keep those claims limited until visual evidence exists."
            ),
            required_source="replay_or_uploaded_vod",
        ),
        MissingEvidenceCopyPrimitive(
            gap_key="camera_awareness",
            player_copy=(
                "Camera awareness, screen attention, cursor-visible mechanics, "
                "original player POV UI, comms, and intent require uploaded "
                "player-POV evidence."
            ),
            required_source="uploaded_player_pov_vod",
        ),
    )


def layer_2_5_public_packaging_gate() -> Layer25PublicPackagingGate:
    return Layer25PublicPackagingGate()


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
