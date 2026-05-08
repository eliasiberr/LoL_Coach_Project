"""Entitlement, evidence-gap packaging, and billing/credit contracts."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from types import MappingProxyType
from typing import Any, Literal, cast

from app.active_match_lockout import assert_post_game_source_session

PlanKey = Literal[
    "free_coach_memo",
    "core_habit_coach",
    "private_beta_review_units",
]
Layer5PlanKey = Literal[
    "free_coach_memo",
    "core_habit_coach",
    "vod_review_pass",
    "pro_review_credits",
]
ReportDepth = Literal["free_coach_memo", "core_habit_coach", "provisional_review_unit"]
Layer5ReportDepth = Literal[
    "free_coach_memo",
    "core_habit_coach",
    "selected_moment_vod_review",
]
Layer5ReportCapKey = Literal[
    "free_coach_memo",
    "core_habit_coach",
    "selected_moment_vod_review",
]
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
BetaSuccessCriterionKey = Literal[
    "coach_card_completion",
    "habit_activation",
    "rofl_render_proof",
    "evidence_trust_feedback",
    "second_session_behavior",
    "habit_attempt_classification",
    "second_review_demand",
    "quality_feedback",
]
BetaReadinessMetricKey = Literal[
    "coach_card_completion",
    "habit_activation",
    "selected_window_rofl_render_proof",
    "evidence_trust_useful",
    "evidence_trust_wrong",
    "second_session_import",
    "habit_attempt_succeeded",
    "habit_attempt_repeated",
    "habit_attempt_not_observed",
    "habit_attempt_unclear",
    "habit_attempt_needs_vod",
    "second_review_demand",
    "quality_feedback_useful",
    "quality_feedback_wrong",
    "quality_feedback_too_generic",
    "quality_feedback_needs_video",
    "quality_feedback_not_actionable",
]
BetaReadinessEventSource = Literal[
    "usage_events",
    "practice_habits",
    "replay_render_jobs",
    "riot_import_jobs",
    "habit_attempts",
    "user_feedback_on_findings",
    "layer_3_5_analytics_events",
]
UsageEventType = Literal[
    "free_coach_card_created",
    "core_habit_coach_report_created",
    "provisional_review_unit_reserved",
    "provisional_review_unit_released",
]
ReviewScope = Literal["timeline_coach_card", "current_habit", "selected_moment_vod"]
Layer5UsageMeterEventType = Literal[
    "timeline_report_metered",
    "current_habit_metered",
    "selected_moment_vod_metered",
    "stripe_subscription_metered",
]
ReviewCreditEventType = Literal[
    "credit_granted",
    "credit_held",
    "credit_released",
    "credit_consumed",
    "credit_refunded",
    "credit_restored",
]
ReviewCreditReasonCode = Literal[
    "monthly_pro_grant",
    "one_off_vod_review_pass",
    "selected_moment_review_started",
    "usable_review_published",
    "technical_failure",
    "quality_gate_failed",
    "no_usable_review",
    "partial_result_declined",
]
ReviewCreditEvidenceSource = Literal[
    "not_applicable",
    "replay_world_vod",
    "uploaded_player_pov_vod",
]
StripeBillingEventType = Literal[
    "checkout_session_created",
    "subscription_started",
    "subscription_renewed",
    "subscription_cancel_requested",
    "subscription_cancelled",
    "payment_failed",
]
Layer5UpgradePromptTrigger = Literal[
    "missing_evidence",
    "habit_continuity",
    "controlled_followup",
]
Layer5CreditRestorationOutcome = Literal[
    "technical_failure",
    "quality_gate_failed",
    "no_usable_review",
    "partial_result_declined",
]
Layer5RiotDisclaimerSurfaceKey = Literal[
    "billing_checkout",
    "vod_consent",
    "report_footer",
]
Layer5ConsentSurfaceKey = Literal[
    "selected_moment_vod_processing",
    "reviewed_evidence_chat",
]

PLAN_KEYS: frozenset[str] = frozenset(
    {"free_coach_memo", "core_habit_coach", "private_beta_review_units"}
)
LAYER_5_PLAN_KEYS: frozenset[str] = frozenset(
    {"free_coach_memo", "core_habit_coach", "vod_review_pass", "pro_review_credits"}
)
REPORT_DEPTHS: frozenset[str] = frozenset(
    {"free_coach_memo", "core_habit_coach", "provisional_review_unit"}
)
LAYER_5_REPORT_DEPTHS: frozenset[str] = frozenset(
    {"free_coach_memo", "core_habit_coach", "selected_moment_vod_review"}
)
LAYER_5_REPORT_CAP_KEYS: frozenset[str] = frozenset(
    {"free_coach_memo", "core_habit_coach", "selected_moment_vod_review"}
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
REVIEW_SCOPES: frozenset[str] = frozenset(
    {"timeline_coach_card", "current_habit", "selected_moment_vod"}
)
LAYER_5_USAGE_METER_EVENT_TYPES: frozenset[str] = frozenset(
    {
        "timeline_report_metered",
        "current_habit_metered",
        "selected_moment_vod_metered",
        "stripe_subscription_metered",
    }
)
VOD_CREDIT_SCOPES: frozenset[str] = frozenset({"selected_moment_vod"})
FUTURE_REVIEW_SCOPES: frozenset[str] = frozenset(
    {"lane_phase_vod", "full_game_vod", "full_history_chat", "native_capture"}
)
REVIEW_CREDIT_EVENT_TYPES: frozenset[str] = frozenset(
    {
        "credit_granted",
        "credit_held",
        "credit_released",
        "credit_consumed",
        "credit_refunded",
        "credit_restored",
    }
)
REVIEW_CREDIT_REASON_CODES: frozenset[str] = frozenset(
    {
        "monthly_pro_grant",
        "one_off_vod_review_pass",
        "selected_moment_review_started",
        "usable_review_published",
        "technical_failure",
        "quality_gate_failed",
        "no_usable_review",
        "partial_result_declined",
    }
)
REVIEW_CREDIT_EVIDENCE_SOURCES: frozenset[str] = frozenset(
    {"not_applicable", "replay_world_vod", "uploaded_player_pov_vod"}
)
STRIPE_BILLING_EVENT_TYPES: frozenset[str] = frozenset(
    {
        "checkout_session_created",
        "subscription_started",
        "subscription_renewed",
        "subscription_cancel_requested",
        "subscription_cancelled",
        "payment_failed",
    }
)
LAYER_5_UPGRADE_PROMPT_TRIGGERS: frozenset[str] = frozenset(
    {"missing_evidence", "habit_continuity", "controlled_followup"}
)
LAYER_5_CREDIT_RESTORATION_OUTCOMES: frozenset[str] = frozenset(
    {"technical_failure", "quality_gate_failed", "no_usable_review", "partial_result_declined"}
)
LAYER_5_RIOT_DISCLAIMER_SURFACE_KEYS: frozenset[str] = frozenset(
    {"billing_checkout", "vod_consent", "report_footer"}
)
LAYER_5_CONSENT_SURFACE_KEYS: frozenset[str] = frozenset(
    {"selected_moment_vod_processing", "reviewed_evidence_chat"}
)
LAYER_5_CREDIT_POST_GAME_OPERATION = "selected_moment_vod_credit_ledger"
LAYER_5_USAGE_POST_GAME_OPERATION = "layer_5_usage_metering"
NON_PAYWALLED_PRIVACY_RIGHTS: frozenset[str] = frozenset(
    {
        "privacy_controls",
        "account_unlinking",
        "report_deletion",
        "vod_deletion",
        "chat_deletion",
        "export",
        "share_link_revocation",
        "billing_cancellation",
    }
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
BETA_SUCCESS_CRITERIA: frozenset[str] = frozenset(
    {
        "coach_card_completion",
        "habit_activation",
        "rofl_render_proof",
        "evidence_trust_feedback",
        "second_session_behavior",
        "habit_attempt_classification",
        "second_review_demand",
        "quality_feedback",
    }
)
BETA_READINESS_METRICS: frozenset[str] = frozenset(
    {
        "coach_card_completion",
        "habit_activation",
        "selected_window_rofl_render_proof",
        "evidence_trust_useful",
        "evidence_trust_wrong",
        "second_session_import",
        "habit_attempt_succeeded",
        "habit_attempt_repeated",
        "habit_attempt_not_observed",
        "habit_attempt_unclear",
        "habit_attempt_needs_vod",
        "second_review_demand",
        "quality_feedback_useful",
        "quality_feedback_wrong",
        "quality_feedback_too_generic",
        "quality_feedback_needs_video",
        "quality_feedback_not_actionable",
    }
)
BETA_READINESS_EVENT_SOURCES: frozenset[str] = frozenset(
    {
        "usage_events",
        "practice_habits",
        "replay_render_jobs",
        "riot_import_jobs",
        "habit_attempts",
        "user_feedback_on_findings",
        "layer_3_5_analytics_events",
    }
)
BETA_READINESS_METRIC_SOURCES: MappingProxyType[str, str] = MappingProxyType(
    {
        "coach_card_completion": "usage_events",
        "habit_activation": "practice_habits",
        "selected_window_rofl_render_proof": "replay_render_jobs",
        "evidence_trust_useful": "user_feedback_on_findings",
        "evidence_trust_wrong": "user_feedback_on_findings",
        "second_session_import": "riot_import_jobs",
        "habit_attempt_succeeded": "habit_attempts",
        "habit_attempt_repeated": "habit_attempts",
        "habit_attempt_not_observed": "habit_attempts",
        "habit_attempt_unclear": "habit_attempts",
        "habit_attempt_needs_vod": "habit_attempts",
        "second_review_demand": "layer_3_5_analytics_events",
        "quality_feedback_useful": "user_feedback_on_findings",
        "quality_feedback_wrong": "user_feedback_on_findings",
        "quality_feedback_too_generic": "user_feedback_on_findings",
        "quality_feedback_needs_video": "user_feedback_on_findings",
        "quality_feedback_not_actionable": "user_feedback_on_findings",
    }
)
BETA_SUCCESS_CRITERION_METRICS: MappingProxyType[str, tuple[str, ...]] = MappingProxyType(
    {
        "coach_card_completion": ("coach_card_completion",),
        "habit_activation": ("habit_activation",),
        "rofl_render_proof": ("selected_window_rofl_render_proof",),
        "evidence_trust_feedback": ("evidence_trust_useful", "evidence_trust_wrong"),
        "second_session_behavior": ("second_session_import",),
        "habit_attempt_classification": (
            "habit_attempt_succeeded",
            "habit_attempt_repeated",
            "habit_attempt_not_observed",
            "habit_attempt_unclear",
            "habit_attempt_needs_vod",
        ),
        "second_review_demand": ("second_review_demand",),
        "quality_feedback": (
            "quality_feedback_useful",
            "quality_feedback_wrong",
            "quality_feedback_too_generic",
            "quality_feedback_needs_video",
            "quality_feedback_not_actionable",
        ),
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


@dataclass(frozen=True, slots=True)
class BetaReadinessMeasurementEvent:
    id: str
    tenant_id: str
    user_id: str
    metric_key: BetaReadinessMetricKey
    source_table: BetaReadinessEventSource
    source_record_id: str
    numerator: int
    denominator: int
    related_report_id: str | None = None
    related_source_session_id: str | None = None
    related_replay_render_job_id: str | None = None
    post_game_only: bool = True
    active_match_session: bool = False
    metadata: MappingProxyType[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        _require_non_empty("id", self.id)
        _require_non_empty("tenant_id", self.tenant_id)
        _require_non_empty("user_id", self.user_id)
        _require_allowed("metric_key", self.metric_key, BETA_READINESS_METRICS)
        _require_allowed("source_table", self.source_table, BETA_READINESS_EVENT_SOURCES)
        _require_non_empty("source_record_id", self.source_record_id)
        expected_source = BETA_READINESS_METRIC_SOURCES[self.metric_key]
        if self.source_table != expected_source:
            raise ValueError(f"{self.metric_key} must be measured from {expected_source}")
        if self.denominator <= 0:
            raise ValueError("denominator must be positive")
        if self.numerator < 0 or self.numerator > self.denominator:
            raise ValueError("numerator must be between zero and denominator")
        if not self.post_game_only or self.active_match_session:
            raise ValueError("beta readiness measurements are post-game only")
        if self.related_report_id is not None:
            _require_non_empty("related_report_id", self.related_report_id)
        if self.related_source_session_id is not None:
            _require_non_empty("related_source_session_id", self.related_source_session_id)
        if self.related_replay_render_job_id is not None:
            _require_non_empty(
                "related_replay_render_job_id",
                self.related_replay_render_job_id,
            )

        if (
            self.metric_key == "selected_window_rofl_render_proof"
            and self.related_replay_render_job_id is None
        ):
            raise ValueError("selected-window .rofl render proof needs a replay render job")
        if self.metric_key == "coach_card_completion" and self.related_report_id is None:
            raise ValueError("Coach Card completion needs a report link")
        if self.metric_key.startswith("habit_attempt_") and self.related_report_id is None:
            raise ValueError("habit attempt measurements need a report link")

    @property
    def metadata_json(self) -> MappingProxyType[str, Any]:
        return self.metadata


@dataclass(frozen=True, slots=True)
class BetaReadinessMetricRow:
    metric_key: str
    source_table: str
    numerator: int
    denominator: int
    observed_event_count: int
    source_record_ids: tuple[str, ...]

    @property
    def measurable(self) -> bool:
        return self.denominator > 0 and self.observed_event_count > 0


@dataclass(frozen=True, slots=True)
class BetaReadinessReport:
    tenant_id: str
    user_id: str
    rows: tuple[BetaReadinessMetricRow, ...]

    def __post_init__(self) -> None:
        _require_non_empty("tenant_id", self.tenant_id)
        _require_non_empty("user_id", self.user_id)
        row_keys = {row.metric_key for row in self.rows}
        if not row_keys.issubset(BETA_READINESS_METRICS):
            raise ValueError("beta readiness report contains unknown metric keys")

    @property
    def rows_by_metric(self) -> MappingProxyType[str, BetaReadinessMetricRow]:
        return MappingProxyType({row.metric_key: row for row in self.rows})

    @property
    def missing_metric_keys(self) -> tuple[str, ...]:
        observed = {row.metric_key for row in self.rows if row.measurable}
        return tuple(sorted(BETA_READINESS_METRICS - observed))

    @property
    def complete(self) -> bool:
        return not self.missing_metric_keys


@dataclass(frozen=True, slots=True)
class Layer5PlanLimit:
    plan_key: Layer5PlanKey
    report_depth: Layer5ReportDepth
    monthly_timeline_report_limit: int | None
    free_coach_card_limit_weekly: int
    current_habit_enabled: bool
    mistake_memory_enabled: bool
    selected_moment_vod_credits_monthly: int
    selected_moment_vod_addon_allowed: bool
    open_coach_chat_enabled: bool = False
    native_capture_enabled: bool = False
    full_game_vod_enabled: bool = False
    role_expansion_enabled: bool = False

    def __post_init__(self) -> None:
        _require_allowed("plan_key", self.plan_key, LAYER_5_PLAN_KEYS)
        _require_allowed("report_depth", self.report_depth, LAYER_5_REPORT_DEPTHS)
        if (
            self.monthly_timeline_report_limit is not None
            and self.monthly_timeline_report_limit < 0
        ):
            raise ValueError("monthly timeline report limit cannot be negative")
        if self.free_coach_card_limit_weekly < 0:
            raise ValueError("free coach card weekly limit cannot be negative")
        if self.selected_moment_vod_credits_monthly < 0:
            raise ValueError("selected-moment VOD credits cannot be negative")
        if self.open_coach_chat_enabled:
            raise ValueError("open coach chat waits for later reviewed-evidence chat layers")
        if self.native_capture_enabled:
            raise ValueError("native capture waits for Layer 8 entry criteria")
        if self.full_game_vod_enabled:
            raise ValueError("full-game VOD waits for later full-VOD layers")
        if self.role_expansion_enabled:
            raise ValueError("role expansion waits for Layer 7")
        if self.plan_key == "free_coach_memo" and (
            self.monthly_timeline_report_limit != 1
            or self.free_coach_card_limit_weekly != 1
            or self.mistake_memory_enabled
            or self.selected_moment_vod_credits_monthly != 0
        ):
            raise ValueError("Free Coach Memo must stay a real one-card, one-habit memo")
        if self.plan_key == "core_habit_coach":
            if not self.current_habit_enabled or not self.mistake_memory_enabled:
                raise ValueError("Core Habit Coach must center habit continuity")
            if self.selected_moment_vod_credits_monthly != 0:
                raise ValueError("Core includes no default VOD credits")
            if not self.selected_moment_vod_addon_allowed:
                raise ValueError("Core users may buy selected-moment VOD credits as add-ons")
        if self.plan_key == "vod_review_pass":
            if self.selected_moment_vod_credits_monthly != 1:
                raise ValueError("VOD Review Pass covers one selected-moment review")
            if self.report_depth != "selected_moment_vod_review":
                raise ValueError("VOD Review Pass must use selected-moment review depth")
        if self.plan_key == "pro_review_credits":
            if self.selected_moment_vod_credits_monthly < 1:
                raise ValueError(
                    "Pro Review Credits must include recurring selected-moment credits"
                )
            if self.report_depth != "selected_moment_vod_review":
                raise ValueError("Pro Review Credits expose only existing selected-moment scope")


@dataclass(frozen=True, slots=True)
class Layer5ReportCap:
    cap_key: Layer5ReportCapKey
    report_depth: Layer5ReportDepth
    min_major_findings: int
    max_major_findings: int
    primary_finding_count: int
    positive_behavior_count: int
    habit_count: int
    secondary_material_competes_with_primary_habit: bool = False
    low_impact_extras_moved_to_notes: bool = True
    primary_habit_dominant: bool = True
    primary_clip_link_required: bool = False
    supporting_notes_tied_to_same_habit: bool = True
    full_game_expansion_allowed: bool = False
    role_phase_expansion_allowed: bool = False

    def __post_init__(self) -> None:
        _require_allowed("cap_key", self.cap_key, LAYER_5_REPORT_CAP_KEYS)
        _require_allowed("report_depth", self.report_depth, LAYER_5_REPORT_DEPTHS)
        if self.min_major_findings < 0:
            raise ValueError("minimum major findings cannot be negative")
        if self.max_major_findings < self.min_major_findings:
            raise ValueError("maximum major findings cannot be below the minimum")
        if self.primary_finding_count != 1:
            raise ValueError("L5 reports must name exactly one primary finding")
        if self.positive_behavior_count != 1:
            raise ValueError("L5 reports must preserve exactly one positive behavior")
        if self.habit_count != 1:
            raise ValueError("L5 reports must preserve exactly one next-game habit")
        if self.secondary_material_competes_with_primary_habit:
            raise ValueError("secondary material cannot compete with the primary habit")
        if not self.primary_habit_dominant:
            raise ValueError("one primary habit must remain dominant")
        if self.full_game_expansion_allowed:
            raise ValueError("full-game expansion waits for later VOD layers")
        if self.role_phase_expansion_allowed:
            raise ValueError("role-phase expansion waits for role expansion layers")

        if self.cap_key == "free_coach_memo":
            if self.report_depth != "free_coach_memo":
                raise ValueError("Free cap must use Free Coach Memo depth")
            if self.min_major_findings != 1 or self.max_major_findings != 1:
                raise ValueError("Free Coach Memo publishes exactly one major finding")
            if not self.low_impact_extras_moved_to_notes:
                raise ValueError("Free low-impact extras must be suppressed or moved out of focus")
            if self.primary_clip_link_required:
                raise ValueError("Free timeline memo cannot require a VOD clip link")

        if self.cap_key == "core_habit_coach":
            if self.report_depth != "core_habit_coach":
                raise ValueError("Core cap must use Core Habit Coach depth")
            if self.min_major_findings != 3 or self.max_major_findings != 6:
                raise ValueError("Core reports publish 3 to 6 major findings at most")
            if not self.low_impact_extras_moved_to_notes:
                raise ValueError("Core low-impact extras must move to notes or be suppressed")
            if self.primary_clip_link_required:
                raise ValueError("Core timeline report cannot require a VOD clip link")

        if self.cap_key == "selected_moment_vod_review":
            if self.report_depth != "selected_moment_vod_review":
                raise ValueError("selected-moment VOD cap must use selected-moment depth")
            if self.min_major_findings != 1 or self.max_major_findings != 1:
                raise ValueError("selected-moment VOD review has one primary Coach Card")
            if not self.primary_clip_link_required:
                raise ValueError("selected-moment VOD review requires a primary clip link")
            if not self.supporting_notes_tied_to_same_habit:
                raise ValueError("selected-moment supporting notes must share the same habit")


@dataclass(frozen=True, slots=True)
class Layer5ReviewCreditLedgerEntry:
    id: str
    tenant_id: str
    user_id: str
    event_type: ReviewCreditEventType
    reason_code: ReviewCreditReasonCode
    review_scope: ReviewScope
    quantity_delta: int
    related_report_id: str | None = None
    related_vod_analysis_job_id: str | None = None
    related_replay_render_job_id: str | None = None
    partial_result_accepted: bool | None = None
    idempotency_key: str | None = None
    source_session_state: str = "post_game_eligible"
    source_deleted: bool = False
    evidence_source: ReviewCreditEvidenceSource = "not_applicable"
    player_pov_claimed_from_replay: bool = False
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        _require_non_empty("id", self.id)
        _require_non_empty("tenant_id", self.tenant_id)
        _require_non_empty("user_id", self.user_id)
        _require_allowed("event_type", self.event_type, REVIEW_CREDIT_EVENT_TYPES)
        _require_allowed("reason_code", self.reason_code, REVIEW_CREDIT_REASON_CODES)
        _require_allowed("review_scope", self.review_scope, REVIEW_SCOPES)
        _require_allowed("evidence_source", self.evidence_source, REVIEW_CREDIT_EVIDENCE_SOURCES)
        assert_post_game_source_session(
            self.source_session_state,
            operation=LAYER_5_CREDIT_POST_GAME_OPERATION,
        )
        if self.idempotency_key is not None:
            _require_non_empty("idempotency_key", self.idempotency_key)
        if self.review_scope not in VOD_CREDIT_SCOPES:
            raise ValueError("paid credits apply only to selected-moment VOD review scope")
        if self.related_report_id is not None:
            _require_non_empty("related_report_id", self.related_report_id)
        if self.related_vod_analysis_job_id is not None:
            _require_non_empty("related_vod_analysis_job_id", self.related_vod_analysis_job_id)
        if self.related_replay_render_job_id is not None:
            _require_non_empty("related_replay_render_job_id", self.related_replay_render_job_id)
        if self.quantity_delta == 0:
            raise ValueError("credit ledger quantity delta cannot be zero")
        if (
            self.reason_code in {"monthly_pro_grant", "one_off_vod_review_pass"}
            and self.event_type != "credit_granted"
        ):
            raise ValueError("credit grants must use credit_granted ledger entries")
        if (
            self.reason_code == "selected_moment_review_started"
            and self.event_type != "credit_held"
        ):
            raise ValueError("selected-moment review starts must hold credit")
        if (
            self.event_type
            in {"credit_granted", "credit_released", "credit_refunded", "credit_restored"}
            and self.quantity_delta <= 0
        ):
            raise ValueError("grant, release, refund, and restore entries add credits")
        if self.event_type in {"credit_held", "credit_consumed"} and self.quantity_delta >= 0:
            raise ValueError("hold and consume entries subtract credits")
        if self.event_type == "credit_consumed" and self.reason_code != "usable_review_published":
            raise ValueError("credits are consumed only after a usable review is published")
        if self.event_type == "credit_consumed":
            if self.related_report_id is None or (
                self.related_vod_analysis_job_id is None
                and self.related_replay_render_job_id is None
            ):
                raise ValueError("credit consumption needs report and render/analysis links")
            if self.evidence_source == "not_applicable":
                raise ValueError("credit consumption must name the selected-moment evidence source")
        if self.reason_code in {
            "technical_failure",
            "quality_gate_failed",
            "no_usable_review",
            "partial_result_declined",
        } and self.event_type not in {"credit_released", "credit_refunded", "credit_restored"}:
            raise ValueError("failure and declined partial outcomes must restore or release credit")
        if (
            self.partial_result_accepted is not None
            and not self.partial_result_accepted
            and self.event_type == "credit_consumed"
        ):
            raise ValueError("declined partial results cannot consume credit")
        if (
            self.reason_code == "partial_result_declined"
            and self.partial_result_accepted is not False
        ):
            raise ValueError("declined partial results must record partial_result_accepted=False")
        if self.source_deleted and self.event_type not in {
            "credit_released",
            "credit_refunded",
            "credit_restored",
        }:
            raise ValueError("deleted sources can only release, refund, or restore credits")
        if self.evidence_source == "replay_world_vod" and self.player_pov_claimed_from_replay:
            raise ValueError("replay-world VOD cannot support player-POV credit claims")

    @property
    def tenant_scoped_idempotency_key(self) -> str | None:
        if self.idempotency_key is None:
            return None
        return f"{self.tenant_id}:{self.user_id}:{self.idempotency_key}"


@dataclass(frozen=True, slots=True)
class Layer5UsageMeterEvent:
    id: str
    tenant_id: str
    user_id: str
    plan_key: Layer5PlanKey
    event_type: Layer5UsageMeterEventType
    review_scope: ReviewScope
    quantity: int
    idempotency_key: str
    related_report_id: str | None = None
    related_vod_analysis_job_id: str | None = None
    related_replay_render_job_id: str | None = None
    stripe_customer_reference: str | None = None
    post_game_only: bool = True
    active_match_session: bool = False
    server_side_only: bool = True
    raw_provider_payload_redacted: bool = True
    service_role_key_exposed: bool = False
    source_session_state: str = "post_game_eligible"
    source_deleted: bool = False
    evidence_source: ReviewCreditEvidenceSource = "not_applicable"
    player_pov_claimed_from_replay: bool = False
    metadata: MappingProxyType[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        _require_non_empty("id", self.id)
        _require_non_empty("tenant_id", self.tenant_id)
        _require_non_empty("user_id", self.user_id)
        _require_allowed("plan_key", self.plan_key, LAYER_5_PLAN_KEYS)
        _require_allowed("event_type", self.event_type, LAYER_5_USAGE_METER_EVENT_TYPES)
        _require_allowed("review_scope", self.review_scope, REVIEW_SCOPES)
        _require_allowed("evidence_source", self.evidence_source, REVIEW_CREDIT_EVIDENCE_SOURCES)
        _require_non_empty("idempotency_key", self.idempotency_key)
        assert_post_game_source_session(
            self.source_session_state,
            operation=LAYER_5_USAGE_POST_GAME_OPERATION,
        )
        if self.quantity <= 0:
            raise ValueError("metered usage quantity must be positive")
        if not self.post_game_only or self.active_match_session:
            raise ValueError("L5 usage metering is post-game only")
        if self.source_deleted:
            raise ValueError("deleted sources cannot be metered for paid usage")
        if self.evidence_source == "replay_world_vod" and self.player_pov_claimed_from_replay:
            raise ValueError("replay-world VOD cannot be metered as player POV evidence")
        if (
            not self.server_side_only
            or not self.raw_provider_payload_redacted
            or self.service_role_key_exposed
        ):
            raise ValueError("usage metering secrets and raw provider payloads stay server-side")
        if self.related_report_id is not None:
            _require_non_empty("related_report_id", self.related_report_id)
        if self.related_vod_analysis_job_id is not None:
            _require_non_empty("related_vod_analysis_job_id", self.related_vod_analysis_job_id)
        if self.related_replay_render_job_id is not None:
            _require_non_empty("related_replay_render_job_id", self.related_replay_render_job_id)
        _reject_future_review_scope_metadata(self.metadata)

        if self.event_type == "timeline_report_metered":
            if self.review_scope != "timeline_coach_card":
                raise ValueError("timeline report usage must meter timeline Coach Card scope")
            if self.related_vod_analysis_job_id or self.related_replay_render_job_id:
                raise ValueError("timeline report usage cannot attach VOD or replay jobs")
        if self.event_type == "current_habit_metered" and self.review_scope != "current_habit":
            raise ValueError("Current Habit usage must meter current_habit scope")
        if self.event_type == "selected_moment_vod_metered":
            if self.plan_key not in {"vod_review_pass", "pro_review_credits"}:
                raise ValueError("selected-moment VOD usage requires a VOD or Pro plan")
            if self.review_scope != "selected_moment_vod":
                raise ValueError("selected-moment VOD usage cannot meter future scopes")
            if self.related_report_id is None or (
                self.related_vod_analysis_job_id is None
                and self.related_replay_render_job_id is None
            ):
                raise ValueError("selected-moment VOD usage needs report and render/analysis links")
            if self.evidence_source == "not_applicable":
                raise ValueError("selected-moment VOD usage must name its evidence source")
        if self.event_type == "stripe_subscription_metered":
            if self.plan_key == "free_coach_memo":
                raise ValueError("Free Coach Memo has no Stripe subscription metering")
            if self.stripe_customer_reference is None:
                raise ValueError("Stripe subscription metering requires a customer reference")
            _require_non_empty("stripe_customer_reference", self.stripe_customer_reference)

    @property
    def metadata_json(self) -> MappingProxyType[str, Any]:
        return self.metadata


@dataclass(frozen=True, slots=True)
class Layer5StripeBillingContract:
    plan_key: Layer5PlanKey
    stripe_customer_reference: str
    stripe_subscription_reference: str | None
    idempotency_key: str
    price_lookup_key: str
    event_type: StripeBillingEventType
    webhook_payload_redacted: bool = True
    webhook_signature_verified: bool = True
    server_side_only: bool = True
    service_role_key_exposed: bool = False
    client_secret_exposed: bool = False
    raw_provider_payload_persisted: bool = False
    usage_metering_enabled: bool = True
    publishes_future_surfaces: bool = False

    def __post_init__(self) -> None:
        _require_allowed("plan_key", self.plan_key, LAYER_5_PLAN_KEYS)
        _require_non_empty("stripe_customer_reference", self.stripe_customer_reference)
        _require_non_empty("idempotency_key", self.idempotency_key)
        _require_non_empty("price_lookup_key", self.price_lookup_key)
        _require_allowed("event_type", self.event_type, STRIPE_BILLING_EVENT_TYPES)
        if self.plan_key == "free_coach_memo":
            raise ValueError("Free Coach Memo has no Stripe subscription contract")
        if (
            self.event_type.startswith("subscription_")
            and self.stripe_subscription_reference is None
        ):
            raise ValueError("subscription events require a Stripe subscription reference")
        if not self.webhook_payload_redacted:
            raise ValueError("Stripe webhook payloads must be redacted before durable storage")
        if not self.webhook_signature_verified:
            raise ValueError("Stripe webhook events require signature verification")
        if self.raw_provider_payload_persisted:
            raise ValueError("raw Stripe payloads cannot be persisted")
        if not self.server_side_only or self.service_role_key_exposed or self.client_secret_exposed:
            raise ValueError("billing secrets and service keys stay server-side only")
        if not self.usage_metering_enabled:
            raise ValueError("monetized beta Stripe integration must feed usage metering")
        if self.publishes_future_surfaces:
            raise ValueError("Stripe integration cannot publish future-layer surfaces")


def create_layer_5_usage_meter_event(
    *,
    id: str,
    tenant_id: str,
    user_id: str,
    plan_key: Layer5PlanKey,
    event_type: Layer5UsageMeterEventType,
    review_scope: ReviewScope,
    quantity: int,
    idempotency_key: str,
    related_report_id: str | None = None,
    related_vod_analysis_job_id: str | None = None,
    related_replay_render_job_id: str | None = None,
    stripe_customer_reference: str | None = None,
    source_session_state: str = "post_game_eligible",
    source_deleted: bool = False,
    evidence_source: ReviewCreditEvidenceSource = "not_applicable",
    player_pov_claimed_from_replay: bool = False,
    metadata: dict[str, Any] | None = None,
) -> Layer5UsageMeterEvent:
    return Layer5UsageMeterEvent(
        id=id,
        tenant_id=tenant_id,
        user_id=user_id,
        plan_key=plan_key,
        event_type=event_type,
        review_scope=review_scope,
        quantity=quantity,
        idempotency_key=idempotency_key,
        related_report_id=related_report_id,
        related_vod_analysis_job_id=related_vod_analysis_job_id,
        related_replay_render_job_id=related_replay_render_job_id,
        stripe_customer_reference=stripe_customer_reference,
        source_session_state=source_session_state,
        source_deleted=source_deleted,
        evidence_source=evidence_source,
        player_pov_claimed_from_replay=player_pov_claimed_from_replay,
        metadata=MappingProxyType(dict(metadata or {})),
    )


@dataclass(frozen=True, slots=True)
class Layer5BillingDisclosure:
    plan_key: Layer5PlanKey
    visible_after_useful_habit: bool
    price_disclosed: bool
    renewal_disclosed: bool
    tier_limits_disclosed: bool
    vod_credit_policy_disclosed: bool
    cancellation_disclosed: bool
    refund_policy_disclosed: bool
    free_tier_available: bool
    privacy_rights_available_to_all_tiers: frozenset[str]
    riot_disclaimer_visible: bool
    vod_consent_required: bool
    chat_consent_required: bool
    copy_text: str

    def __post_init__(self) -> None:
        _require_allowed("plan_key", self.plan_key, LAYER_5_PLAN_KEYS)
        _require_non_empty("copy_text", self.copy_text)
        if not self.visible_after_useful_habit:
            raise ValueError("upgrade prompts must appear after a useful Coach Card and habit")
        required_flags = (
            self.price_disclosed,
            self.renewal_disclosed,
            self.tier_limits_disclosed,
            self.vod_credit_policy_disclosed,
            self.cancellation_disclosed,
            self.refund_policy_disclosed,
            self.free_tier_available,
            self.riot_disclaimer_visible,
            self.vod_consent_required,
            self.chat_consent_required,
        )
        if not all(required_flags):
            raise ValueError("billing disclosure is missing a required L5 user-facing term")
        if not NON_PAYWALLED_PRIVACY_RIGHTS.issubset(self.privacy_rights_available_to_all_tiers):
            raise ValueError(
                "privacy, deletion, export, cancellation, and revocation are never paid"
            )
        _reject_layer_5_forbidden_copy(self.copy_text)


@dataclass(frozen=True, slots=True)
class Layer5UpgradePrompt:
    prompt_key: str
    trigger: Layer5UpgradePromptTrigger
    target_plan: Layer5PlanKey
    copy_text: str
    placement_state: str = "after_useful_coach_card_and_habit"
    requires_completed_coach_card: bool = True
    requires_primary_habit: bool = True
    requires_positive_behavior: bool = True
    reviewed_moment_scope_only: bool = True
    privacy_rights_paywalled: bool = False
    full_game_vod_promised: bool = False
    native_capture_promised: bool = False
    broad_dashboard_promised: bool = False
    open_coach_chat_promised: bool = False
    live_coaching_promised: bool = False

    def __post_init__(self) -> None:
        _require_non_empty("prompt_key", self.prompt_key)
        _require_non_empty("copy_text", self.copy_text)
        _require_allowed("trigger", self.trigger, LAYER_5_UPGRADE_PROMPT_TRIGGERS)
        _require_allowed("target_plan", self.target_plan, LAYER_5_PLAN_KEYS)
        if self.target_plan == "free_coach_memo":
            raise ValueError("upgrade prompts cannot target the already-available free tier")
        if self.placement_state != "after_useful_coach_card_and_habit":
            raise ValueError("L5 prompts must appear after the Coach Card and habit are useful")
        if (
            not self.requires_completed_coach_card
            or not self.requires_primary_habit
            or not self.requires_positive_behavior
        ):
            raise ValueError("upgrade prompts require a completed card, habit, and positive")
        if not self.reviewed_moment_scope_only:
            raise ValueError("upgrade prompts must stay scoped to the reviewed moment loop")
        if self.privacy_rights_paywalled:
            raise ValueError("privacy rights cannot be paywalled")
        if (
            self.full_game_vod_promised
            or self.native_capture_promised
            or self.broad_dashboard_promised
            or self.open_coach_chat_promised
            or self.live_coaching_promised
        ):
            raise ValueError("L5 prompts cannot promise future-layer or live-coaching surfaces")
        if self.trigger == "missing_evidence" and self.target_plan not in {
            "vod_review_pass",
            "pro_review_credits",
        }:
            raise ValueError("missing-evidence prompts target selected-moment VOD credits")
        if self.trigger == "habit_continuity" and self.target_plan not in {
            "core_habit_coach",
            "pro_review_credits",
        }:
            raise ValueError("habit-continuity prompts target habit-memory plans")
        if self.trigger == "controlled_followup" and self.target_plan not in {
            "core_habit_coach",
            "pro_review_credits",
        }:
            raise ValueError("controlled-followup prompts target reviewed-evidence plans")
        _reject_layer_5_forbidden_copy(self.copy_text)


@dataclass(frozen=True, slots=True)
class Layer5CreditRestorationRule:
    outcome: Layer5CreditRestorationOutcome
    event_type: ReviewCreditEventType
    player_copy: str
    review_scope: ReviewScope = "selected_moment_vod"
    quantity_delta: int = 1
    consumes_credit: bool = False
    publishes_usable_review: bool = False

    def __post_init__(self) -> None:
        _require_allowed("outcome", self.outcome, LAYER_5_CREDIT_RESTORATION_OUTCOMES)
        _require_allowed("event_type", self.event_type, REVIEW_CREDIT_EVENT_TYPES)
        _require_allowed("review_scope", self.review_scope, REVIEW_SCOPES)
        _require_non_empty("player_copy", self.player_copy)
        if self.review_scope != "selected_moment_vod":
            raise ValueError("L5 restoration applies only to selected-moment VOD credits")
        if self.event_type not in {"credit_released", "credit_refunded", "credit_restored"}:
            raise ValueError("failed or declined review outcomes must release or restore credit")
        if self.quantity_delta <= 0:
            raise ValueError("restoration rules add a credit back to the user")
        if self.consumes_credit or self.publishes_usable_review:
            raise ValueError("restoration outcomes cannot consume credit or publish a review")
        _reject_layer_5_forbidden_copy(self.player_copy)


@dataclass(frozen=True, slots=True)
class Layer5RiotDisclaimerSurface:
    surface_key: Layer5RiotDisclaimerSurfaceKey
    copy_text: str
    visible_before_checkout: bool = True
    visible_on_billing_page: bool = True
    visible_on_vod_or_report_surface: bool = True
    riot_endorsement_claimed: bool = False

    def __post_init__(self) -> None:
        _require_allowed("surface_key", self.surface_key, LAYER_5_RIOT_DISCLAIMER_SURFACE_KEYS)
        _require_non_empty("copy_text", self.copy_text)
        if (
            not self.visible_before_checkout
            or not self.visible_on_billing_page
            or not self.visible_on_vod_or_report_surface
        ):
            raise ValueError("Riot disclaimers must be visible on billing and review surfaces")
        if self.riot_endorsement_claimed:
            raise ValueError("Riot disclaimer surfaces cannot claim Riot endorsement")
        normalized_copy = self.copy_text.casefold()
        if "riot games" not in normalized_copy or "does not endorse" not in normalized_copy:
            raise ValueError("Riot disclaimer copy must name Riot Games and no endorsement")
        _reject_layer_5_forbidden_copy(self.copy_text)


@dataclass(frozen=True, slots=True)
class Layer5PrivacyControlSurface:
    right_key: str
    copy_text: str
    available_to_free_tier: bool = True
    available_to_paid_tiers: bool = True
    requires_subscription: bool = False
    synchronous_deletion_effect: bool = True

    def __post_init__(self) -> None:
        _require_allowed("right_key", self.right_key, NON_PAYWALLED_PRIVACY_RIGHTS)
        _require_non_empty("copy_text", self.copy_text)
        if (
            not self.available_to_free_tier
            or not self.available_to_paid_tiers
            or self.requires_subscription
        ):
            raise ValueError("privacy controls are available to all tiers without subscription")
        if (
            self.right_key
            in {
                "report_deletion",
                "vod_deletion",
                "chat_deletion",
                "share_link_revocation",
            }
            and not self.synchronous_deletion_effect
        ):
            raise ValueError("deletion and revocation controls must disable retrieval immediately")
        _reject_layer_5_forbidden_copy(self.copy_text)


@dataclass(frozen=True, slots=True)
class Layer5VodChatConsentSurface:
    consent_key: Layer5ConsentSurfaceKey
    copy_text: str
    requires_explicit_opt_in: bool = True
    withdrawal_available: bool = True
    stores_user_consent_event: bool = True
    active_match_use_allowed: bool = False
    server_secret_exposed: bool = False
    opens_unscoped_chat: bool = False
    player_pov_claim_allowed_from_replay: bool = False

    def __post_init__(self) -> None:
        _require_allowed("consent_key", self.consent_key, LAYER_5_CONSENT_SURFACE_KEYS)
        _require_non_empty("copy_text", self.copy_text)
        if (
            not self.requires_explicit_opt_in
            or not self.withdrawal_available
            or not self.stores_user_consent_event
        ):
            raise ValueError("VOD/chat consent requires opt-in, withdrawal, and an audit event")
        if self.active_match_use_allowed:
            raise ValueError("VOD/chat consent cannot allow active-match use")
        if self.server_secret_exposed:
            raise ValueError("consent surfaces cannot expose server secrets")
        if self.opens_unscoped_chat:
            raise ValueError("chat consent cannot open unscoped or generic chat")
        if self.player_pov_claim_allowed_from_replay:
            raise ValueError("replay-world VOD consent cannot authorize player-POV claims")
        _reject_layer_5_forbidden_copy(self.copy_text)


@dataclass(frozen=True, slots=True)
class Layer5CoherenceGate:
    native_capture_enabled: bool = False
    full_game_vod_enabled: bool = False
    full_replay_automation_enabled: bool = False
    full_history_chat_enabled: bool = False
    role_expansion_enabled: bool = False
    broad_dashboard_enabled: bool = False
    paid_privacy_controls_only: bool = False

    def __post_init__(self) -> None:
        if (
            self.native_capture_enabled
            or self.full_game_vod_enabled
            or self.full_replay_automation_enabled
            or self.full_history_chat_enabled
            or self.role_expansion_enabled
            or self.broad_dashboard_enabled
        ):
            raise ValueError(
                "L5 cannot expose future native, full-game, chat, role, or dashboard paths"
            )
        if self.paid_privacy_controls_only:
            raise ValueError("privacy controls cannot be gated behind payment")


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


def record_beta_readiness_measurement(
    *,
    id: str,
    tenant_id: str,
    user_id: str,
    metric_key: BetaReadinessMetricKey,
    source_table: BetaReadinessEventSource,
    source_record_id: str,
    numerator: int = 1,
    denominator: int = 1,
    related_report_id: str | None = None,
    related_source_session_id: str | None = None,
    related_replay_render_job_id: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> BetaReadinessMeasurementEvent:
    return BetaReadinessMeasurementEvent(
        id=id,
        tenant_id=tenant_id,
        user_id=user_id,
        metric_key=metric_key,
        source_table=source_table,
        source_record_id=source_record_id,
        numerator=numerator,
        denominator=denominator,
        related_report_id=related_report_id,
        related_source_session_id=related_source_session_id,
        related_replay_render_job_id=related_replay_render_job_id,
        metadata=MappingProxyType(dict(metadata or {})),
    )


def build_beta_readiness_report(
    events: tuple[BetaReadinessMeasurementEvent, ...],
    *,
    tenant_id: str,
    user_id: str,
) -> BetaReadinessReport:
    _require_non_empty("tenant_id", tenant_id)
    _require_non_empty("user_id", user_id)
    rows: list[BetaReadinessMetricRow] = []

    for metric_key in sorted(BETA_READINESS_METRICS):
        source_table = BETA_READINESS_METRIC_SOURCES[metric_key]
        scoped_events = tuple(
            event
            for event in events
            if event.tenant_id == tenant_id
            and event.user_id == user_id
            and event.metric_key == metric_key
        )
        rows.append(
            BetaReadinessMetricRow(
                metric_key=metric_key,
                source_table=source_table,
                numerator=sum(event.numerator for event in scoped_events),
                denominator=sum(event.denominator for event in scoped_events),
                observed_event_count=len(scoped_events),
                source_record_ids=tuple(event.source_record_id for event in scoped_events),
            )
        )

    return BetaReadinessReport(tenant_id=tenant_id, user_id=user_id, rows=tuple(rows))


def require_complete_beta_readiness_report(report: BetaReadinessReport) -> None:
    if not report.complete:
        missing_metrics = ", ".join(report.missing_metric_keys)
        raise ValueError(f"beta readiness metrics missing source data: {missing_metrics}")


def layer_5_plan_limits() -> tuple[Layer5PlanLimit, ...]:
    return (
        Layer5PlanLimit(
            plan_key="free_coach_memo",
            report_depth="free_coach_memo",
            monthly_timeline_report_limit=1,
            free_coach_card_limit_weekly=1,
            current_habit_enabled=True,
            mistake_memory_enabled=False,
            selected_moment_vod_credits_monthly=0,
            selected_moment_vod_addon_allowed=False,
        ),
        Layer5PlanLimit(
            plan_key="core_habit_coach",
            report_depth="core_habit_coach",
            monthly_timeline_report_limit=None,
            free_coach_card_limit_weekly=0,
            current_habit_enabled=True,
            mistake_memory_enabled=True,
            selected_moment_vod_credits_monthly=0,
            selected_moment_vod_addon_allowed=True,
        ),
        Layer5PlanLimit(
            plan_key="vod_review_pass",
            report_depth="selected_moment_vod_review",
            monthly_timeline_report_limit=0,
            free_coach_card_limit_weekly=0,
            current_habit_enabled=True,
            mistake_memory_enabled=False,
            selected_moment_vod_credits_monthly=1,
            selected_moment_vod_addon_allowed=False,
        ),
        Layer5PlanLimit(
            plan_key="pro_review_credits",
            report_depth="selected_moment_vod_review",
            monthly_timeline_report_limit=None,
            free_coach_card_limit_weekly=0,
            current_habit_enabled=True,
            mistake_memory_enabled=True,
            selected_moment_vod_credits_monthly=4,
            selected_moment_vod_addon_allowed=True,
        ),
    )


def layer_5_report_caps() -> tuple[Layer5ReportCap, ...]:
    return (
        Layer5ReportCap(
            cap_key="free_coach_memo",
            report_depth="free_coach_memo",
            min_major_findings=1,
            max_major_findings=1,
            primary_finding_count=1,
            positive_behavior_count=1,
            habit_count=1,
            low_impact_extras_moved_to_notes=True,
        ),
        Layer5ReportCap(
            cap_key="core_habit_coach",
            report_depth="core_habit_coach",
            min_major_findings=3,
            max_major_findings=6,
            primary_finding_count=1,
            positive_behavior_count=1,
            habit_count=1,
            low_impact_extras_moved_to_notes=True,
        ),
        Layer5ReportCap(
            cap_key="selected_moment_vod_review",
            report_depth="selected_moment_vod_review",
            min_major_findings=1,
            max_major_findings=1,
            primary_finding_count=1,
            positive_behavior_count=1,
            habit_count=1,
            primary_clip_link_required=True,
            supporting_notes_tied_to_same_habit=True,
        ),
    )


def layer_5_selected_moment_credit_scope() -> frozenset[str]:
    return VOD_CREDIT_SCOPES


def create_layer_5_credit_ledger_entry(
    *,
    id: str,
    tenant_id: str,
    user_id: str,
    event_type: ReviewCreditEventType,
    reason_code: ReviewCreditReasonCode,
    quantity_delta: int,
    related_report_id: str | None = None,
    related_vod_analysis_job_id: str | None = None,
    related_replay_render_job_id: str | None = None,
    partial_result_accepted: bool | None = None,
    idempotency_key: str | None = None,
    source_session_state: str = "post_game_eligible",
    source_deleted: bool = False,
    evidence_source: ReviewCreditEvidenceSource = "not_applicable",
    player_pov_claimed_from_replay: bool = False,
    review_scope: ReviewScope = "selected_moment_vod",
) -> Layer5ReviewCreditLedgerEntry:
    return Layer5ReviewCreditLedgerEntry(
        id=id,
        tenant_id=tenant_id,
        user_id=user_id,
        event_type=event_type,
        reason_code=reason_code,
        review_scope=review_scope,
        quantity_delta=quantity_delta,
        related_report_id=related_report_id,
        related_vod_analysis_job_id=related_vod_analysis_job_id,
        related_replay_render_job_id=related_replay_render_job_id,
        partial_result_accepted=partial_result_accepted,
        idempotency_key=idempotency_key,
        source_session_state=source_session_state,
        source_deleted=source_deleted,
        evidence_source=evidence_source,
        player_pov_claimed_from_replay=player_pov_claimed_from_replay,
    )


def create_layer_5_credit_ledger_transition(
    *,
    existing_entries: Iterable[Layer5ReviewCreditLedgerEntry],
    id: str,
    tenant_id: str,
    user_id: str,
    idempotency_key: str,
    event_type: ReviewCreditEventType,
    reason_code: ReviewCreditReasonCode,
    quantity_delta: int,
    related_report_id: str | None = None,
    related_vod_analysis_job_id: str | None = None,
    related_replay_render_job_id: str | None = None,
    partial_result_accepted: bool | None = None,
    source_session_state: str = "post_game_eligible",
    source_deleted: bool = False,
    evidence_source: ReviewCreditEvidenceSource = "not_applicable",
    player_pov_claimed_from_replay: bool = False,
    review_scope: ReviewScope = "selected_moment_vod",
) -> Layer5ReviewCreditLedgerEntry:
    candidate = create_layer_5_credit_ledger_entry(
        id=id,
        tenant_id=tenant_id,
        user_id=user_id,
        event_type=event_type,
        reason_code=reason_code,
        quantity_delta=quantity_delta,
        related_report_id=related_report_id,
        related_vod_analysis_job_id=related_vod_analysis_job_id,
        related_replay_render_job_id=related_replay_render_job_id,
        partial_result_accepted=partial_result_accepted,
        idempotency_key=idempotency_key,
        source_session_state=source_session_state,
        source_deleted=source_deleted,
        evidence_source=evidence_source,
        player_pov_claimed_from_replay=player_pov_claimed_from_replay,
        review_scope=review_scope,
    )
    candidate_key = candidate.tenant_scoped_idempotency_key
    for existing_entry in existing_entries:
        if existing_entry.tenant_scoped_idempotency_key != candidate_key:
            continue
        if (
            existing_entry.event_type,
            existing_entry.reason_code,
            existing_entry.review_scope,
            existing_entry.quantity_delta,
            existing_entry.related_report_id,
            existing_entry.related_vod_analysis_job_id,
            existing_entry.related_replay_render_job_id,
            existing_entry.partial_result_accepted,
            existing_entry.source_session_state,
            existing_entry.source_deleted,
            existing_entry.evidence_source,
            existing_entry.player_pov_claimed_from_replay,
        ) != (
            candidate.event_type,
            candidate.reason_code,
            candidate.review_scope,
            candidate.quantity_delta,
            candidate.related_report_id,
            candidate.related_vod_analysis_job_id,
            candidate.related_replay_render_job_id,
            candidate.partial_result_accepted,
            candidate.source_session_state,
            candidate.source_deleted,
            candidate.evidence_source,
            candidate.player_pov_claimed_from_replay,
        ):
            raise ValueError("idempotent credit ledger transition payload mismatch")
        return existing_entry
    return candidate


def layer_5_billing_disclosure(plan_key: Layer5PlanKey) -> Layer5BillingDisclosure:
    return Layer5BillingDisclosure(
        plan_key=plan_key,
        visible_after_useful_habit=True,
        price_disclosed=True,
        renewal_disclosed=True,
        tier_limits_disclosed=True,
        vod_credit_policy_disclosed=True,
        cancellation_disclosed=True,
        refund_policy_disclosed=True,
        free_tier_available=True,
        privacy_rights_available_to_all_tiers=NON_PAYWALLED_PRIVACY_RIGHTS,
        riot_disclaimer_visible=True,
        vod_consent_required=True,
        chat_consent_required=True,
        copy_text=(
            "Free Coach Memo remains available. Paid plans disclose price, monthly renewal, "
            "tier limits, selected-moment VOD credits, cancellation, and refund or credit "
            "restoration terms before checkout. Privacy controls, deletion, export, unlinking, "
            "share-link revocation, and billing cancellation stay available to every tier. "
            "VOD review uses credits because video analysis is processed per selected-moment "
            "review. Failed technical jobs, failed quality gates, no-usable-review outcomes, "
            "and declined partial results restore the credit. Riot Games does not endorse this "
            "service, and VOD or chat use requires explicit consent."
        ),
    )


def layer_5_upgrade_prompts() -> tuple[Layer5UpgradePrompt, ...]:
    return (
        Layer5UpgradePrompt(
            prompt_key="add_selected_moment_evidence",
            trigger="missing_evidence",
            target_plan="vod_review_pass",
            copy_text=(
                "After this useful Coach Card and habit, add one selected-moment VOD credit "
                "when the remaining question is visible wave, spacing, or target-selection "
                "evidence."
            ),
        ),
        Layer5UpgradePrompt(
            prompt_key="continue_current_habit",
            trigger="habit_continuity",
            target_plan="core_habit_coach",
            copy_text=(
                "After this useful Coach Card and habit, continue tracking the same current "
                "habit across the next reviewed ranked games."
            ),
        ),
        Layer5UpgradePrompt(
            prompt_key="save_reviewed_evidence_followup",
            trigger="controlled_followup",
            target_plan="core_habit_coach",
            copy_text=(
                "After this useful Coach Card and habit, save interest in a later "
                "reviewed-evidence follow-up about this exact moment."
            ),
        ),
    )


def layer_5_credit_restoration_rules() -> tuple[Layer5CreditRestorationRule, ...]:
    return (
        Layer5CreditRestorationRule(
            outcome="technical_failure",
            event_type="credit_released",
            player_copy=(
                "If rendering, upload, analysis, or provider processing fails before a usable "
                "selected-moment review exists, release the held VOD credit."
            ),
        ),
        Layer5CreditRestorationRule(
            outcome="quality_gate_failed",
            event_type="credit_restored",
            player_copy=(
                "If quality gates block publication, restore the selected-moment VOD credit "
                "instead of charging for an unsafe review."
            ),
        ),
        Layer5CreditRestorationRule(
            outcome="no_usable_review",
            event_type="credit_restored",
            player_copy=(
                "If the evidence cannot produce a usable reviewed moment, restore the "
                "selected-moment VOD credit."
            ),
        ),
        Layer5CreditRestorationRule(
            outcome="partial_result_declined",
            event_type="credit_refunded",
            player_copy=(
                "If a limited partial result is offered and the player declines it, refund or "
                "restore the selected-moment VOD credit."
            ),
        ),
    )


def layer_5_riot_disclaimer_surfaces() -> tuple[Layer5RiotDisclaimerSurface, ...]:
    disclaimer = (
        "Riot Games does not endorse AI LoL Coach, and this service does not reflect "
        "Riot Games views."
    )
    return (
        Layer5RiotDisclaimerSurface(
            surface_key="billing_checkout",
            copy_text=disclaimer,
        ),
        Layer5RiotDisclaimerSurface(
            surface_key="vod_consent",
            copy_text=disclaimer,
        ),
        Layer5RiotDisclaimerSurface(
            surface_key="report_footer",
            copy_text=disclaimer,
        ),
    )


def layer_5_privacy_control_surfaces() -> tuple[Layer5PrivacyControlSurface, ...]:
    return tuple(
        Layer5PrivacyControlSurface(
            right_key=right_key,
            copy_text=f"{right_key.replace('_', ' ')} is available without a paid plan.",
        )
        for right_key in sorted(NON_PAYWALLED_PRIVACY_RIGHTS)
    )


def layer_5_vod_chat_consent_surfaces() -> tuple[Layer5VodChatConsentSurface, ...]:
    return (
        Layer5VodChatConsentSurface(
            consent_key="selected_moment_vod_processing",
            copy_text=(
                "Selected-moment VOD processing requires explicit consent before upload, "
                "analysis, clip storage, or private evidence retrieval."
            ),
        ),
        Layer5VodChatConsentSurface(
            consent_key="reviewed_evidence_chat",
            copy_text=(
                "Reviewed-evidence chat consent is required before any later scoped follow-up "
                "uses reviewed evidence, and it does not enable generic chat."
            ),
        ),
    )


def layer_5_stripe_contract(
    *,
    plan_key: Layer5PlanKey,
    stripe_customer_reference: str,
    idempotency_key: str,
    price_lookup_key: str,
    event_type: StripeBillingEventType,
    stripe_subscription_reference: str | None = None,
) -> Layer5StripeBillingContract:
    return Layer5StripeBillingContract(
        plan_key=plan_key,
        stripe_customer_reference=stripe_customer_reference,
        stripe_subscription_reference=stripe_subscription_reference,
        idempotency_key=idempotency_key,
        price_lookup_key=price_lookup_key,
        event_type=event_type,
    )


def layer_5_coherence_gate() -> Layer5CoherenceGate:
    return Layer5CoherenceGate()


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


def _find_forbidden_future_review_scope(value: Any) -> str | None:
    if isinstance(value, str):
        return value if value in FUTURE_REVIEW_SCOPES else None
    if isinstance(value, Mapping):
        mapping_value = cast(Mapping[Any, Any], value)
        for nested_value in mapping_value.values():
            forbidden = _find_forbidden_future_review_scope(nested_value)
            if forbidden is not None:
                return forbidden
        return None
    if isinstance(value, Iterable) and not isinstance(value, bytes):
        iterable_value = cast(Iterable[Any], value)
        for nested_value in iterable_value:
            forbidden = _find_forbidden_future_review_scope(nested_value)
            if forbidden is not None:
                return forbidden
    return None


def _reject_future_review_scope_metadata(metadata: Mapping[str, Any]) -> None:
    forbidden = _find_forbidden_future_review_scope(metadata)
    if forbidden is not None:
        raise ValueError(f"Layer 5 usage cannot meter future review scope: {forbidden}")


def _reject_layer_3_5_forbidden_copy(copy: str) -> None:
    normalized_copy = copy.casefold()
    for forbidden_phrase in FORBIDDEN_LAYER_3_5_COPY:
        if forbidden_phrase in normalized_copy:
            raise ValueError(f"Layer 3.5 copy cannot include {forbidden_phrase!r}")


def _reject_layer_5_forbidden_copy(copy: str) -> None:
    normalized_copy = copy.casefold()
    for forbidden_phrase in (
        "unlimited vod",
        "full-game",
        "native capture",
        "open coach chat",
        "live coaching",
        "broad dashboard",
    ):
        if forbidden_phrase in normalized_copy:
            raise ValueError(f"Layer 5 copy cannot include {forbidden_phrase!r}")
