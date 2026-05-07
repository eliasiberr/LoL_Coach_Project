"""Layer 11 auto-capture and full replay automation contracts."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from typing import Literal

from app.active_match_lockout import ActiveMatchLockoutError, assert_post_game_source_session
from app.tenant import TenantScope, assert_tenant_match

Layer11Tier = Literal["free", "core", "pro"]
AutomationUploadState = Literal["queued_locally", "accepted_post_game", "duplicate", "blocked"]
AutomationBlockedResource = Literal[
    "layer_11_entry",
    "native_capture_settings",
    "full_game_replay_render",
    "replay_folder_detection",
    "segment_recording",
    "upload_queue",
    "match_vod_link",
    "replay_post_game_feature_flag",
    "auto_record_upload_consent",
    "post_game_upload_analysis",
    "tenant_scope",
    "source_deletion",
    "secrets",
    "evidence_spine",
    "quality_gate",
    "replay_world_vod",
]


@dataclass(frozen=True, slots=True)
class Layer11AutomationViolation:
    check_id: str
    error_code: str
    reason: str
    blocked_resource: AutomationBlockedResource | str

    def as_quality_check_row(self) -> dict[str, str]:
        return {
            "check_id": self.check_id,
            "status": "blocked",
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_resource": self.blocked_resource,
        }


class Layer11AutomationError(ValueError):
    def __init__(self, violation: Layer11AutomationViolation) -> None:
        super().__init__(violation.reason)
        self.violation = violation


@dataclass(frozen=True, slots=True)
class Layer11EntryProof:
    selected_window_rendering_proven: bool
    layer_9_vod_depth_proven: bool
    native_capture_entry_passed: bool
    pro_or_vod_tier: bool
    cost_reliable: bool
    storage_reliable: bool
    patch_compatibility_proven: bool
    alignment_reliable: bool
    policy_approved: bool
    deletion_semantics_proven: bool
    ux_proven: bool


@dataclass(frozen=True, slots=True)
class NativeCaptureAutomationSettings:
    tier: Layer11Tier
    replay_folder_detection_enabled: bool
    configured_replay_folders: tuple[str, ...]
    explicit_replay_folder_consent: bool
    auto_record_enabled: bool
    auto_upload_enabled: bool
    auto_record_consent: bool
    auto_upload_consent: bool
    post_game_feature_flag_enabled: bool
    live_analysis_enabled: bool = False
    broad_folder_scan_enabled: bool = False
    contains_riot_api_key: bool = False
    contains_server_secret: bool = False


@dataclass(frozen=True, slots=True)
class ReplaySegmentWindow:
    segment_id: str
    start_seconds: int
    end_seconds: int
    reason: str

    def __post_init__(self) -> None:
        _require_non_empty("segment_id", self.segment_id)
        _require_non_empty("reason", self.reason)
        if self.start_seconds < 0 or self.end_seconds <= self.start_seconds:
            raise ValueError("segment windows require positive duration")


@dataclass(frozen=True, slots=True)
class SegmentRecordingPlan:
    source_session_state: str
    match_id: str
    full_game_replay: bool
    windows: tuple[ReplaySegmentWindow, ...]
    render_worker_profile: str
    cost_budget_minutes: int

    def __post_init__(self) -> None:
        _require_non_empty("match_id", self.match_id)
        _require_non_empty("render_worker_profile", self.render_worker_profile)
        _require_non_empty_tuple("windows", self.windows)
        if self.cost_budget_minutes <= 0:
            raise ValueError("segment recording requires a positive cost budget")


@dataclass(frozen=True, slots=True)
class UploadQueueItem:
    tenant_id: str
    user_id: str
    resource_tenant_id: str
    resource_user_id: str
    source_session_state: str
    client_session_id: str
    match_id: str
    checksum_sha256: str
    auto_upload_consent: bool
    source_deleted_at: str | None = None
    contains_secret: bool = False


@dataclass(frozen=True, slots=True)
class UploadQueueDecision:
    upload_state: AutomationUploadState
    idempotency_key: str
    analysis_enqueued: bool
    quality_checks: tuple[dict[str, str], ...]


@dataclass(frozen=True, slots=True)
class MatchVodLinkSignal:
    puuid_match: bool
    match_id_match: bool
    observed_start_end_match: bool
    duration_match: bool
    patch_match: bool
    replay_checksum_match: bool


@dataclass(frozen=True, slots=True)
class MatchVodLinkDecision:
    confidence: float
    matched: bool
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ReplayPostGameFeatureFlag:
    flag_key: str
    enabled: bool
    pro_only: bool
    post_game_only: bool
    active_match_enabled: bool = False
    live_coaching_enabled: bool = False

    def __post_init__(self) -> None:
        _require_non_empty("flag_key", self.flag_key)
        if self.enabled and (not self.pro_only or not self.post_game_only):
            raise ValueError("L11 replay automation feature flags must be Pro and post-game only")
        if self.active_match_enabled or self.live_coaching_enabled:
            raise ValueError("L11 feature flags cannot enable active-match coaching")


@dataclass(frozen=True, slots=True)
class Layer11ComplianceBoundary:
    post_game_only: bool = True
    no_client_side_secrets: bool = True
    tenant_isolation_before_queueing: bool = True
    deletion_aware_before_upload_analysis: bool = True
    manual_preview_durable_features_blocked: bool = True
    active_match_lockout_before_analysis: bool = True
    evidence_spine_required: bool = True
    canonical_support_labels_only: bool = True
    quality_gates_block_publication: bool = True
    replay_world_vod_not_player_pov: bool = True


LAYER_11_BOUNDARY_CHECKS: tuple[tuple[str, str, str, AutomationBlockedResource], ...] = (
    ("post_game_only", "T-L11-CC-001", "post-game boundary", "post_game_upload_analysis"),
    ("no_client_side_secrets", "T-L11-CC-002", "server-side secrets", "secrets"),
    ("tenant_isolation_before_queueing", "T-L11-CC-003", "tenant isolation", "tenant_scope"),
    (
        "deletion_aware_before_upload_analysis",
        "T-L11-CC-004",
        "source deletion",
        "source_deletion",
    ),
    (
        "manual_preview_durable_features_blocked",
        "T-L11-CC-005",
        "manual-preview block",
        "layer_11_entry",
    ),
    (
        "active_match_lockout_before_analysis",
        "T-L11-CC-006",
        "active-match lockout",
        "post_game_upload_analysis",
    ),
    ("evidence_spine_required", "T-L11-CC-007", "evidence spine", "evidence_spine"),
    (
        "canonical_support_labels_only",
        "T-L11-CC-008",
        "canonical support labels",
        "quality_gate",
    ),
    (
        "quality_gates_block_publication",
        "T-L11-CC-009",
        "quality gates",
        "quality_gate",
    ),
    (
        "replay_world_vod_not_player_pov",
        "T-L11-CC-010",
        "replay-world VOD boundary",
        "replay_world_vod",
    ),
)


def validate_layer_11_entry_proof(
    proof: Layer11EntryProof,
) -> tuple[Layer11AutomationViolation, ...]:
    missing: list[str] = []
    for field_name in (
        "selected_window_rendering_proven",
        "layer_9_vod_depth_proven",
        "native_capture_entry_passed",
        "pro_or_vod_tier",
        "cost_reliable",
        "storage_reliable",
        "patch_compatibility_proven",
        "alignment_reliable",
        "policy_approved",
        "deletion_semantics_proven",
        "ux_proven",
    ):
        if not getattr(proof, field_name):
            missing.append(field_name)
    if not missing:
        return ()
    return (
        Layer11AutomationViolation(
            check_id="T-L11-PERF-001",
            error_code="layer_11_entry_proof_incomplete",
            reason=f"L11 automation requires proven prerequisites: {tuple(missing)}.",
            blocked_resource="layer_11_entry",
        ),
    )


def validate_full_game_replay_automation(
    proof: Layer11EntryProof,
) -> tuple[Layer11AutomationViolation, ...]:
    errors = list(validate_layer_11_entry_proof(proof))
    if errors:
        errors[0] = Layer11AutomationViolation(
            check_id="T-L11-SEC-001",
            error_code=errors[0].error_code,
            reason=errors[0].reason,
            blocked_resource="full_game_replay_render",
        )
    return tuple(errors)


def validate_native_capture_automation_settings(
    settings: NativeCaptureAutomationSettings,
) -> tuple[Layer11AutomationViolation, ...]:
    errors: list[Layer11AutomationViolation] = []
    if settings.tier != "pro":
        errors.append(
            Layer11AutomationViolation(
                check_id="T-L11-PERF-001",
                error_code="automation_requires_pro_or_vod_tier",
                reason="L11 capture-friction reduction is available only for Pro/VOD users.",
                blocked_resource="native_capture_settings",
            )
        )
    if settings.replay_folder_detection_enabled and (
        not settings.configured_replay_folders or not settings.explicit_replay_folder_consent
    ):
        errors.append(
            Layer11AutomationViolation(
                check_id="T-L11-SEC-002",
                error_code="replay_folder_detection_requires_explicit_consent",
                reason=(
                    "Replay-folder detection requires configured folders and explicit consent."
                ),
                blocked_resource="replay_folder_detection",
            )
        )
    if settings.broad_folder_scan_enabled:
        errors.append(
            Layer11AutomationViolation(
                check_id="T-L11-SEC-002",
                error_code="broad_replay_folder_scan_forbidden",
                reason="Replay automation may inspect only explicitly configured replay folders.",
                blocked_resource="replay_folder_detection",
            )
        )
    if settings.auto_record_enabled and not settings.auto_record_consent:
        errors.append(
            Layer11AutomationViolation(
                check_id="T-L11-SEC-003",
                error_code="auto_record_consent_missing",
                reason="Auto-record requires separate explicit consent.",
                blocked_resource="auto_record_upload_consent",
            )
        )
    if settings.auto_upload_enabled and not settings.auto_upload_consent:
        errors.append(
            Layer11AutomationViolation(
                check_id="T-L11-SEC-003",
                error_code="auto_upload_consent_missing",
                reason="Auto-upload requires separate explicit consent.",
                blocked_resource="auto_record_upload_consent",
            )
        )
    if settings.auto_upload_enabled and not settings.auto_record_enabled:
        errors.append(
            Layer11AutomationViolation(
                check_id="T-L11-SEC-003",
                error_code="auto_upload_requires_auto_record_setting",
                reason="Auto-upload must be separate from, and cannot bypass, auto-record consent.",
                blocked_resource="auto_record_upload_consent",
            )
        )
    if not settings.post_game_feature_flag_enabled or settings.live_analysis_enabled:
        errors.append(
            Layer11AutomationViolation(
                check_id="T-L11-IT-002",
                error_code="replay_post_game_feature_flag_invalid",
                reason="Replay automation must be behind a post-game-only feature flag.",
                blocked_resource="replay_post_game_feature_flag",
            )
        )
    if settings.contains_riot_api_key or settings.contains_server_secret:
        errors.append(
            Layer11AutomationViolation(
                check_id="T-L11-CC-002",
                error_code="native_automation_secret_exposure",
                reason=(
                    "Native automation settings must not contain Riot API keys or server secrets."
                ),
                blocked_resource="secrets",
            )
        )
    return tuple(errors)


def validate_segment_recording_plan(
    plan: SegmentRecordingPlan,
    proof: Layer11EntryProof,
) -> tuple[Layer11AutomationViolation, ...]:
    errors: list[Layer11AutomationViolation] = []
    try:
        assert_post_game_source_session(plan.source_session_state, operation="segment_recording")
    except ActiveMatchLockoutError as exc:
        errors.append(
            Layer11AutomationViolation(
                check_id="T-L11-IT-003",
                error_code=exc.violation.error_code,
                reason=exc.violation.reason,
                blocked_resource="segment_recording",
            )
        )
    if plan.full_game_replay:
        errors.extend(validate_full_game_replay_automation(proof))
    if not plan.windows:
        errors.append(
            Layer11AutomationViolation(
                check_id="T-L11-UT-001",
                error_code="segment_windows_required",
                reason="Segment recording requires explicit segment windows.",
                blocked_resource="segment_recording",
            )
        )
    return tuple(errors)


def enqueue_automation_upload(
    *,
    tenant_scope: TenantScope,
    item: UploadQueueItem,
    duplicate: bool = False,
) -> UploadQueueDecision:
    assert_tenant_match(
        tenant_scope,
        resource_tenant_id=item.resource_tenant_id,
        resource_user_id=item.resource_user_id,
        resource_name="automation_upload_queue",
    )
    idempotency_key = automation_upload_idempotency_key(item)
    quality_checks: list[dict[str, str]] = []
    if duplicate:
        return UploadQueueDecision(
            upload_state="duplicate",
            idempotency_key=idempotency_key,
            analysis_enqueued=False,
            quality_checks=(),
        )
    if item.contains_secret:
        quality_checks.append(
            Layer11AutomationViolation(
                check_id="T-L11-CC-002",
                error_code="upload_item_contains_secret",
                reason="Upload queue items must not contain server secrets.",
                blocked_resource="secrets",
            ).as_quality_check_row()
        )
    if item.source_deleted_at is not None:
        quality_checks.append(
            Layer11AutomationViolation(
                check_id="T-L11-CC-004",
                error_code="deleted_source_upload_blocked",
                reason="Deleted sources cannot be uploaded, analyzed, or retrieved.",
                blocked_resource="source_deletion",
            ).as_quality_check_row()
        )
    try:
        assert_post_game_source_session(
            item.source_session_state,
            operation="automation_upload_analysis",
        )
    except ActiveMatchLockoutError as exc:
        quality_checks.append(
            Layer11AutomationViolation(
                check_id="T-L11-IT-003",
                error_code=exc.violation.error_code,
                reason=exc.violation.reason,
                blocked_resource="post_game_upload_analysis",
            ).as_quality_check_row()
        )
        return UploadQueueDecision(
            upload_state="queued_locally",
            idempotency_key=idempotency_key,
            analysis_enqueued=False,
            quality_checks=tuple(quality_checks),
        )
    if not item.auto_upload_consent:
        quality_checks.append(
            Layer11AutomationViolation(
                check_id="T-L11-SEC-003",
                error_code="auto_upload_consent_missing",
                reason="Upload queue analysis requires explicit auto-upload consent.",
                blocked_resource="auto_record_upload_consent",
            ).as_quality_check_row()
        )
    if quality_checks:
        return UploadQueueDecision(
            upload_state="blocked",
            idempotency_key=idempotency_key,
            analysis_enqueued=False,
            quality_checks=tuple(quality_checks),
        )
    return UploadQueueDecision(
        upload_state="accepted_post_game",
        idempotency_key=idempotency_key,
        analysis_enqueued=True,
        quality_checks=(),
    )


def automation_upload_idempotency_key(item: UploadQueueItem) -> str:
    material = "|".join(
        (
            item.tenant_id.strip(),
            item.user_id.strip(),
            item.client_session_id.strip(),
            item.match_id.strip(),
            item.checksum_sha256.strip(),
        )
    )
    return sha256(material.encode("utf-8")).hexdigest()


def score_match_to_vod_link(signals: MatchVodLinkSignal) -> MatchVodLinkDecision:
    weights = {
        "puuid_match": 0.25,
        "match_id_match": 0.25,
        "observed_start_end_match": 0.15,
        "duration_match": 0.1,
        "patch_match": 0.1,
        "replay_checksum_match": 0.15,
    }
    reasons = tuple(field for field in weights if getattr(signals, field))
    confidence = round(
        sum(weight for field, weight in weights.items() if getattr(signals, field)),
        2,
    )
    return MatchVodLinkDecision(
        confidence=confidence,
        matched=confidence >= 0.8,
        reasons=reasons,
    )


def validate_replay_post_game_feature_flag(
    flag: ReplayPostGameFeatureFlag,
) -> tuple[Layer11AutomationViolation, ...]:
    errors: list[Layer11AutomationViolation] = []
    if flag.enabled and (not flag.pro_only or not flag.post_game_only):
        errors.append(
            Layer11AutomationViolation(
                check_id="T-L11-IT-002",
                error_code="feature_flag_not_pro_post_game_only",
                reason="Replay automation flag must be Pro-only and post-game-only.",
                blocked_resource="replay_post_game_feature_flag",
            )
        )
    if flag.active_match_enabled or flag.live_coaching_enabled:
        errors.append(
            Layer11AutomationViolation(
                check_id="T-L11-CC-001",
                error_code="feature_flag_enables_live_coaching",
                reason="Replay automation feature flags cannot enable live coaching.",
                blocked_resource="replay_post_game_feature_flag",
            )
        )
    return tuple(errors)


def validate_layer_11_compliance_boundary(
    boundary: Layer11ComplianceBoundary,
) -> tuple[Layer11AutomationViolation, ...]:
    errors: list[Layer11AutomationViolation] = []
    for field_name, check_id, label, blocked_resource in LAYER_11_BOUNDARY_CHECKS:
        if not getattr(boundary, field_name):
            errors.append(
                Layer11AutomationViolation(
                    check_id=check_id,
                    error_code=f"{field_name}_violated",
                    reason=f"L11 replay automation violates {label}.",
                    blocked_resource=blocked_resource,
                )
            )
    return tuple(errors)


def _require_non_empty(field_name: str, value: str) -> None:
    if not value.strip():
        raise ValueError(f"{field_name} is required")


def _require_non_empty_tuple(field_name: str, values: tuple[object, ...]) -> None:
    if not values:
        raise ValueError(f"{field_name} is required")
    for value in values:
        if isinstance(value, str) and not value.strip():
            raise ValueError(f"{field_name} cannot contain blank values")
