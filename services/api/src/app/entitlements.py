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
Layer35SurfaceState = Literal[
    "state_backed_cta",
    "visible_below_complete_card_and_habit",
    "selected_window_visual_confirmation_only",
    "success_failure_fallback_limited_data_explained",
    "not_started",
    "absent",
]
EvidenceGapFindingSupportLabel = Literal["timeline_supported", "stat_inferred", "limited_data"]
Layer35AnalyticsTrigger = Literal[
    "replay_upload_interest",
    "fallback_video_interest",
    "second_review_interest",
    "core_continuity_interest",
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
LAYER_3_5_SURFACE_STATES: frozenset[str] = frozenset(
    {
        "state_backed_cta",
        "visible_below_complete_card_and_habit",
        "selected_window_visual_confirmation_only",
        "success_failure_fallback_limited_data_explained",
        "not_started",
        "absent",
    }
)
LAYER_3_5_SUPPORT_LABELS: frozenset[str] = frozenset(
    {"timeline_supported", "stat_inferred", "limited_data"}
)
LAYER_3_5_ANALYTICS_TRIGGERS: frozenset[str] = frozenset(
    {
        "replay_upload_interest",
        "fallback_video_interest",
        "second_review_interest",
        "core_continuity_interest",
    }
)
PLAYER_POV_ONLY_GAPS: frozenset[str] = frozenset({"camera_awareness", "mechanics", "intent"})
FORBIDDEN_LAYER_3_5_COPY: tuple[str, ...] = (
    "unlock the real review",
    "not a real review",
    "full-game",
    "broad replay-render",
    "stripe",
    "billing",
    "paid credit",
)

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


@dataclass(frozen=True, slots=True)
class Layer35EvidenceGapCTA:
    gap_key: EvidenceGapKey
    finding_support_label: EvidenceGapFindingSupportLabel
    player_copy: str
    required_source: RequiredEvidenceSource
    analytics_trigger: Layer35AnalyticsTrigger
    public_vod_cta_scope: Layer35SurfaceState = "selected_window_visual_confirmation_only"
    visible_to_player: bool = True
    paid_enforcement_active: bool = False
    broad_replay_promise_visible: bool = False

    def __post_init__(self) -> None:
        _require_allowed("gap_key", self.gap_key, EVIDENCE_GAP_KEYS)
        _require_allowed(
            "finding_support_label",
            self.finding_support_label,
            LAYER_3_5_SUPPORT_LABELS,
        )
        _require_non_empty("player_copy", self.player_copy)
        _require_allowed("required_source", self.required_source, REQUIRED_EVIDENCE_SOURCES)
        _require_allowed(
            "analytics_trigger",
            self.analytics_trigger,
            LAYER_3_5_ANALYTICS_TRIGGERS,
        )
        _require_allowed(
            "public_vod_cta_scope",
            self.public_vod_cta_scope,
            LAYER_3_5_SURFACE_STATES,
        )
        if self.public_vod_cta_scope != "selected_window_visual_confirmation_only":
            raise ValueError("Layer 3.5 VOD CTAs must stay scoped to selected-window proof")
        if not self.visible_to_player:
            raise ValueError("Layer 3.5 evidence-gap CTAs are player-visible packaging")
        if self.paid_enforcement_active:
            raise ValueError("paid enforcement waits until Layer 5")
        if self.broad_replay_promise_visible:
            raise ValueError("broad replay-render promises wait for reliability and cost gates")
        if (
            self.gap_key in PLAYER_POV_ONLY_GAPS
            and self.required_source != "uploaded_player_pov_vod"
        ):
            raise ValueError("player-POV-only gaps cannot be satisfied by replay-world VOD")
        _reject_layer_3_5_forbidden_copy(self.player_copy)


@dataclass(frozen=True, slots=True)
class Layer35LockedPreview:
    preview_key: str
    title: str
    player_copy: str
    placement_state: Layer35SurfaceState = "visible_below_complete_card_and_habit"
    paid_enforcement_active: bool = False

    def __post_init__(self) -> None:
        _require_non_empty("preview_key", self.preview_key)
        _require_non_empty("title", self.title)
        _require_non_empty("player_copy", self.player_copy)
        _require_allowed("placement_state", self.placement_state, LAYER_3_5_SURFACE_STATES)
        if self.placement_state != "visible_below_complete_card_and_habit":
            raise ValueError("locked previews must sit below the complete Coach Card and habit")
        if self.paid_enforcement_active:
            raise ValueError("paid enforcement waits until Layer 5")
        _reject_layer_3_5_forbidden_copy(self.title)
        _reject_layer_3_5_forbidden_copy(self.player_copy)


@dataclass(frozen=True, slots=True)
class Layer35PublicPackagingGate:
    missing_evidence_cta_state: Layer35SurfaceState = "state_backed_cta"
    locked_section_preview_state: Layer35SurfaceState = "visible_below_complete_card_and_habit"
    replay_render_state_proof: Layer35SurfaceState = (
        "success_failure_fallback_limited_data_explained"
    )
    public_vod_cta_scope: Layer35SurfaceState = "selected_window_visual_confirmation_only"
    billing_enforcement_state: Layer35SurfaceState = "not_started"
    stripe_checkout_state: Layer35SurfaceState = "absent"
    paid_credit_consumption_state: Layer35SurfaceState = "absent"

    def __post_init__(self) -> None:
        for field_name, value in (
            ("missing_evidence_cta_state", self.missing_evidence_cta_state),
            ("locked_section_preview_state", self.locked_section_preview_state),
            ("replay_render_state_proof", self.replay_render_state_proof),
            ("public_vod_cta_scope", self.public_vod_cta_scope),
            ("billing_enforcement_state", self.billing_enforcement_state),
            ("stripe_checkout_state", self.stripe_checkout_state),
            ("paid_credit_consumption_state", self.paid_credit_consumption_state),
        ):
            _require_allowed(field_name, value, LAYER_3_5_SURFACE_STATES)
        if self.missing_evidence_cta_state != "state_backed_cta":
            raise ValueError("Layer 3.5 evidence-gap CTAs must be backed by real states")
        if self.locked_section_preview_state != "visible_below_complete_card_and_habit":
            raise ValueError("locked previews must follow the complete Coach Card and habit")
        if self.replay_render_state_proof != "success_failure_fallback_limited_data_explained":
            raise ValueError("Layer 3.5 waits for render success/failure/fallback proof")
        if self.public_vod_cta_scope != "selected_window_visual_confirmation_only":
            raise ValueError("public VOD CTAs must stay selected-window scoped")
        if (
            self.billing_enforcement_state != "not_started"
            or self.stripe_checkout_state != "absent"
            or self.paid_credit_consumption_state != "absent"
        ):
            raise ValueError("Stripe, billing enforcement, and paid credits wait until Layer 5")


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


def layer_3_5_review_unit_message(required_units: int = 1) -> ProvisionalReviewUnitMessage:
    return ProvisionalReviewUnitMessage(
        required_units=required_units,
        state="private_beta_selected_window_hold",
        user_message=(
            "A private beta review unit can hold a selected-window VOD review. "
            "Technical, policy, unsupported-patch, low-alignment, or no-usable-review "
            "outcomes release it; usable partial reviews ask before the unit is used."
        ),
        future_credit_mapping="one_review_unit_can_map_to_one_future_selected_window_vod_credit",
    )


def layer_3_5_evidence_gap_ctas() -> tuple[Layer35EvidenceGapCTA, ...]:
    return (
        Layer35EvidenceGapCTA(
            gap_key="wave_state",
            finding_support_label="timeline_supported",
            player_copy=("Add selected-window visual confirmation for this wave-state gap."),
            required_source="replay_or_uploaded_vod",
            analytics_trigger="replay_upload_interest",
        ),
        Layer35EvidenceGapCTA(
            gap_key="target_selection",
            finding_support_label="stat_inferred",
            player_copy=(
                "Add selected-window VOD before treating this target-selection read as decisive."
            ),
            required_source="replay_or_uploaded_vod",
            analytics_trigger="fallback_video_interest",
        ),
        Layer35EvidenceGapCTA(
            gap_key="spacing",
            finding_support_label="timeline_supported",
            player_copy=(
                "Track second selected-window review interest when spacing remains the "
                "unanswered evidence gap."
            ),
            required_source="replay_or_uploaded_vod",
            analytics_trigger="second_review_interest",
        ),
        Layer35EvidenceGapCTA(
            gap_key="camera_awareness",
            finding_support_label="limited_data",
            player_copy=(
                "Camera, screen, cursor, comms, and intent questions need uploaded "
                "player-POV evidence."
            ),
            required_source="uploaded_player_pov_vod",
            analytics_trigger="core_continuity_interest",
        ),
    )


def layer_3_5_locked_previews() -> tuple[Layer35LockedPreview, ...]:
    return (
        Layer35LockedPreview(
            preview_key="vod_confirmation",
            title="VOD confirmation preview",
            player_copy=(
                "Selected-window video can add proof for visible wave, spacing, and "
                "target-selection questions."
            ),
        ),
        Layer35LockedPreview(
            preview_key="mistake_continuity",
            title="Mistake continuity preview",
            player_copy=(
                "Future habit memory will compare this mistake against later games "
                "after the beta memory layer opens."
            ),
        ),
        Layer35LockedPreview(
            preview_key="controlled_followup",
            title="Controlled follow-up preview",
            player_copy=(
                "Later follow-up answers will stay scoped to reviewed evidence for this moment."
            ),
        ),
    )


def layer_3_5_public_packaging_gate() -> Layer35PublicPackagingGate:
    return Layer35PublicPackagingGate()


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


def _reject_layer_3_5_forbidden_copy(copy: str) -> None:
    normalized_copy = copy.casefold()
    for forbidden_phrase in FORBIDDEN_LAYER_3_5_COPY:
        if forbidden_phrase in normalized_copy:
            raise ValueError(f"Layer 3.5 copy cannot include {forbidden_phrase!r}")
