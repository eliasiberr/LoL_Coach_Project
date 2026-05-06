from collections.abc import Iterable, Mapping
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from re import IGNORECASE, Pattern, compile
from statistics import median
from typing import Literal

from pydantic import BaseModel, Field


class RenderHostHealth(StrEnum):
    READY = "ready"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


class RenderPhase(StrEnum):
    WORKER_PREFLIGHT = "worker_preflight"
    FETCHING_REPLAY = "fetching_replay"
    ENVIRONMENT_PREPARING = "environment_preparing"
    CLIENT_LAUNCHING = "client_launching"
    REPLAY_LOADING = "replay_loading"
    REPLAY_API_READY = "replay_api_ready"
    SEEKING_WINDOW = "seeking_window"
    RECORDING_WINDOW = "recording_window"
    UPLOADING_RENDERED_ARTIFACT = "uploading_rendered_artifact"
    VERIFYING_RENDERED_ARTIFACT = "verifying_rendered_artifact"


class FallbackOption(StrEnum):
    TIMELINE_ONLY_REVIEW = "timeline_only_review"
    MANUAL_VIDEO_UPLOAD = "manual_video_upload"
    RETRY_COMPATIBLE_ENVIRONMENT = "retry_compatible_environment"


class RenderFailureCode(StrEnum):
    INVALID_REPLAY = "invalid_replay"
    REPLAY_HASH_MISMATCH = "replay_hash_mismatch"
    REPLAY_UPLOAD_INCOMPLETE = "replay_upload_incomplete"
    REPLAY_METADATA_UNREADABLE = "replay_metadata_unreadable"
    MATCH_LINK_FAILED = "match_link_failed"
    TARGET_PARTICIPANT_NOT_FOUND = "target_participant_not_found"
    UNSUPPORTED_PATCH = "unsupported_patch"
    PATCH_ENVIRONMENT_MISSING = "patch_environment_missing"
    CLIENT_INSTALL_UNAVAILABLE = "client_install_unavailable"
    CLIENT_LAUNCH_FAILED = "client_launch_failed"
    CLIENT_AUTH_REQUIRED = "client_auth_required"
    CLIENT_TERMS_OR_UPDATE_BLOCKED = "client_terms_or_update_blocked"
    CLIENT_UPDATE_IN_PROGRESS = "client_update_in_progress"
    ANTI_CHEAT_OR_POLICY_BLOCKED = "anti_cheat_or_policy_blocked"
    REPLAY_API_DISABLED = "replay_api_disabled"
    REPLAY_API_UNAVAILABLE = "replay_api_unavailable"
    REPLAY_API_SCHEMA_CHANGED = "replay_api_schema_changed"
    REPLAY_LOAD_FAILED = "replay_load_failed"
    REPLAY_SEEK_FAILED = "replay_seek_failed"
    RECORDING_START_FAILED = "recording_start_failed"
    RECORDING_POLL_TIMEOUT = "recording_poll_timeout"
    RECORDING_OUTPUT_MISSING = "recording_output_missing"
    RECORDING_CODEC_UNSUPPORTED = "recording_codec_unsupported"
    RENDER_OUTPUT_CORRUPT = "render_output_corrupt"
    RENDER_OUTPUT_TOO_LARGE = "render_output_too_large"
    UPLOAD_FAILED = "upload_failed"
    CHECKSUM_MISMATCH = "checksum_mismatch"
    ALIGNMENT_LOW = "alignment_low"
    CAPACITY_UNAVAILABLE = "capacity_unavailable"
    WORKER_PREEMPTED = "worker_preempted"
    WORKER_UNHEALTHY = "worker_unhealthy"
    BUDGET_EXCEEDED = "budget_exceeded"
    USER_CANCELLED = "user_cancelled"
    SOURCE_DELETED = "source_deleted"


REQUIRED_RENDER_FAILURE_CODES: tuple[RenderFailureCode, ...] = tuple(RenderFailureCode)


class ReplayControlOperation(StrEnum):
    GET_PLAYBACK_STATE = "get_playback_state"
    SEEK_TO_TIMESTAMP = "seek_to_timestamp"
    SET_CAMERA_RENDER_SETTINGS = "set_camera_render_settings"


CURRENT_PATCH_LINE = "current_patch"
SUPPORTED_PLATFORM_ROUTE = "na1"
SUPPORTED_REGIONAL_ROUTE = "americas"
SUPPORTED_ENVIRONMENT_FAMILY = "mock_replay_control"
ACTIVE_RENDER_ENVIRONMENT_IMAGE = "lol-coach-replay-renderer:current-patch-na1"
ACTIVE_RENDER_ENVIRONMENT_VERSION = "current-patch-na1-v1"
REPLAY_API_BASE_URL = "https://127.0.0.1:2999/replay"
SELECTED_WINDOW_REPLAY_CONTROL_OPERATIONS: tuple[ReplayControlOperation, ...] = (
    ReplayControlOperation.GET_PLAYBACK_STATE,
    ReplayControlOperation.SEEK_TO_TIMESTAMP,
    ReplayControlOperation.SET_CAMERA_RENDER_SETTINGS,
)
RENDERED_OUTPUT_STORAGE_BUCKET = "rendered-assets"
RENDERED_OUTPUT_CONTENT_TYPES = {"video/webm": "webm", "video/mp4": "mp4"}


class RenderProfile(BaseModel):
    profile_id: str
    resolution: str
    fps: int
    codec: str
    audio: bool
    camera_mode: Literal["directed", "champion_follow", "world"]
    hud_mode: Literal["minimal", "full"]
    max_render_wall_clock_seconds: int


class ReplayControlPreflight(BaseModel):
    replay_control_enabled: bool
    replay_api_reachable: bool
    replay_api_schema_compatible: bool
    playback_state_detection_supported: bool
    seek_to_timestamp_supported: bool
    camera_render_settings_supported: bool
    recording_path_writable: bool
    local_recording_path_ref: str
    replay_api_base_url: str
    replay_api_schema_hash: str
    supported_operations: tuple[ReplayControlOperation, ...]

    @property
    def ready_for_lease(self) -> bool:
        return (
            self.replay_control_enabled
            and self.replay_api_reachable
            and self.replay_api_schema_compatible
            and self.playback_state_detection_supported
            and self.seek_to_timestamp_supported
            and self.camera_render_settings_supported
            and self.recording_path_writable
        )


class RenderHostCapabilities(BaseModel):
    service: Literal["mock-render-worker"] = "mock-render-worker"
    layer: Literal["L3B"] = "L3B"
    environment_family: str
    supported_environment_families: tuple[str, ...]
    platform_route: str
    regional_route: str
    supported_platform_routes: tuple[str, ...]
    supported_regional_routes: tuple[str, ...]
    active_environment_image: str
    active_environment_version: str
    active_environment_slots: int
    supported_client_versions: tuple[str, ...]
    supported_patch_lines: tuple[str, ...]
    supported_profiles: tuple[str, ...]
    render_profiles: tuple[RenderProfile, ...]
    max_concurrency: int
    health: RenderHostHealth
    preflight: ReplayControlPreflight

    def can_accept_lease_for(
        self,
        *,
        required_client_version: str,
        render_profile_id: str,
        required_patch_line: str = CURRENT_PATCH_LINE,
        platform_route: str = SUPPORTED_PLATFORM_ROUTE,
        regional_route: str = SUPPORTED_REGIONAL_ROUTE,
        environment_family: str | None = None,
    ) -> bool:
        requested_environment_family = environment_family or self.environment_family
        return (
            self.health == RenderHostHealth.READY
            and self.preflight.ready_for_lease
            and self.active_environment_slots == 1
            and requested_environment_family in self.supported_environment_families
            and platform_route in self.supported_platform_routes
            and regional_route in self.supported_regional_routes
            and required_client_version in self.supported_client_versions
            and required_patch_line in self.supported_patch_lines
            and render_profile_id in self.supported_profiles
        )


class RenderLeasePreview(BaseModel):
    lease_id: str | None
    accepted: bool
    expires_at: datetime | None
    blocked_reason: str | None
    fallback_options: tuple[FallbackOption, ...]


class RenderLeaseExpiryDecision(BaseModel):
    job_id: str
    lease_id: str
    expired_at: datetime
    attempt_count: int
    max_attempts: int
    current_status: str
    next_status: Literal["queued", "failed_final", "source_deleted"]
    retry_allowed: bool
    lease_released: bool
    fallback_options: tuple[FallbackOption, ...]
    post_game_only: bool = True
    billing_decision_allowed: bool = False
    secrets_exposed: bool = False


class RenderHeartbeatEvent(BaseModel):
    job_id: str
    lease_id: str
    phase: RenderPhase
    worker_id_ref: str
    emitted_at: datetime
    lease_expires_at: datetime


class SelectedWindowRenderControlPlan(BaseModel):
    job_id: str
    lease_id: str
    replay_input_ref: str
    output_recording_ref: str
    target_participant_puuid: str
    selected_window_start_ms: int
    selected_window_end_ms: int
    capture_duration_ms: int
    replay_control_operations: tuple[str, ...]
    phases: tuple[RenderPhase, ...]
    selected_window_only: bool = True
    server_side_only: bool = True
    full_game_rendering_allowed: bool = False
    live_client_control_allowed: bool = False
    native_capture_required: bool = False
    user_local_recording_required: bool = False
    local_path_exposed: bool = False
    secrets_exposed: bool = False


class RenderedOutputUploadPlan(BaseModel):
    job_id: str
    lease_id: str
    rendered_output_ref: str
    storage_object_ref: str
    upload_intent_ref: str
    storage_bucket: str
    storage_privacy_class: Literal["private_generated"] = "private_generated"
    content_type: str
    container: str
    byte_size: int
    checksum_sha256: str
    upload_operations: tuple[str, ...]
    phases: tuple[RenderPhase, ...]
    selected_window_only: bool = True
    server_side_only: bool = True
    private_by_default: bool = True
    upload_allowed: bool = True
    private_storage_write_allowed: bool = True
    checksum_verification_required: bool = True
    public_acl_allowed: bool = False
    share_link_allowed: bool = False
    signed_put_url_exposed: bool = False
    local_path_exposed: bool = False
    secrets_exposed: bool = False


class RedactedDiagnosticLog(BaseModel):
    event_name: str
    phase: RenderPhase
    severity: Literal["info", "warning", "error"]
    message: str
    fields: dict[str, str] = Field(default_factory=dict)
    retention_policy: Literal["private_render_diagnostics"] = "private_render_diagnostics"


class RenderFailureReport(BaseModel):
    failure_code: RenderFailureCode
    render_job_status: str
    user_message: str
    next_actions: tuple[str, ...]
    fallback_options: tuple[FallbackOption, ...]
    retry_allowed: bool
    wait_for_capacity_allowed: bool
    review_unit_consumed: bool = False
    review_unit_restored: bool = True
    vod_evidence_available: bool = False
    evidence_writes_allowed: bool = False
    model_context_allowed: bool = False
    post_game_only: bool = True
    selected_window_only: bool = True
    billing_decision_allowed: bool = False
    secrets_exposed: bool = False


class PatchRolloverCanaryGateDecision(BaseModel):
    gate_name: Literal["patch_rollover_render_canary"] = "patch_rollover_render_canary"
    layer: Literal["L3B"] = "L3B"
    current_patch_render_passed: bool
    patch_rollover_observed: bool
    old_patch_replay_failed_safely: bool
    old_patch_replay_failure_code: RenderFailureCode | None
    old_patch_replay_status: str | None
    old_patch_review_unit_restored: bool
    old_patch_fallback_options: tuple[FallbackOption, ...]
    selected_window_public_beta_allowed: bool
    public_vod_cta_scope: Literal["selected_window_visual_confirmation_only"] = (
        "selected_window_visual_confirmation_only"
    )
    old_patch_archive_allowed: bool = False
    full_game_rendering_allowed: bool = False
    broad_vod_promises_allowed: bool = False
    blocking_reasons: tuple[str, ...]


RENDER_SUCCESS_STATES: tuple[str, ...] = ("completed",)
RENDER_PARTIAL_STATES: tuple[str, ...] = ("completed_partial",)
RENDER_FAILURE_STATES: tuple[str, ...] = (
    "needs_supported_environment",
    "needs_user_fallback_video",
    "failed_final",
    "cancelled",
    "source_deleted",
)
RENDER_METRIC_TERMINAL_STATES: tuple[str, ...] = (
    *RENDER_SUCCESS_STATES,
    *RENDER_PARTIAL_STATES,
    *RENDER_FAILURE_STATES,
)


class RenderJobMetricSample(BaseModel):
    job_id: str
    patch_line: str = Field(min_length=1)
    client_version: str = Field(min_length=1)
    environment_family: str = Field(min_length=1)
    status: str = Field(min_length=1)
    queued_at: datetime | None = None
    leased_at: datetime | None = None
    completed_at: datetime | None = None
    alignment_confidence: float | None = Field(default=None, ge=0.0, le=1.0)


class RenderSuccessRateMetric(BaseModel):
    metric_name: Literal["render_success_rate_by_patch_environment"] = (
        "render_success_rate_by_patch_environment"
    )
    patch_line: str
    client_version: str
    environment_family: str
    total_terminal_jobs: int
    successful_jobs: int
    partial_jobs: int
    failed_jobs: int
    success_rate: float


class RenderQueueAgeMetric(BaseModel):
    metric_name: Literal["median_render_queue_age_seconds"] = "median_render_queue_age_seconds"
    patch_line: str
    client_version: str
    environment_family: str
    observed_jobs: int
    median_queue_age_seconds: float


class RenderAlignmentConfidenceMetric(BaseModel):
    metric_name: Literal["render_alignment_confidence_distribution"] = (
        "render_alignment_confidence_distribution"
    )
    patch_line: str
    client_version: str
    environment_family: str
    observed_outputs: int
    high_confidence_jobs: int
    medium_confidence_jobs: int
    low_confidence_jobs: int
    unaligned_jobs: int
    vod_confirmed_eligible_jobs: int
    minimum_vod_confirmed_alignment_confidence: float = 0.75


FORBIDDEN_LOG_PATTERNS: tuple[Pattern[str], ...] = (
    compile(r"https?://[^\s]+", IGNORECASE),
    compile(r"riot[_-]?api[_-]?key\s*[:=]\s*[^\s]+", IGNORECASE),
    compile(r"rgapi-[a-z0-9_-]+", IGNORECASE),
    compile(r"input_signed_get_url\s*[:=]\s*[^\s]+", IGNORECASE),
    compile(r"callback_auth\s*[:=]\s*[^\s]+", IGNORECASE),
    compile(r"chat[_-]?text\s*[:=].+", IGNORECASE),
)


def default_render_host_capabilities() -> RenderHostCapabilities:
    profile = RenderProfile(
        profile_id="current_patch_720p30",
        resolution="1280x720",
        fps=30,
        codec="webm_vp9",
        audio=False,
        camera_mode="champion_follow",
        hud_mode="minimal",
        max_render_wall_clock_seconds=300,
    )
    preflight = ReplayControlPreflight(
        replay_control_enabled=True,
        replay_api_reachable=True,
        replay_api_schema_compatible=True,
        playback_state_detection_supported=True,
        seek_to_timestamp_supported=True,
        camera_render_settings_supported=True,
        recording_path_writable=True,
        local_recording_path_ref="render_worker_local_review_folder",
        replay_api_base_url=REPLAY_API_BASE_URL,
        replay_api_schema_hash="replay-api-schema-v1",
        supported_operations=SELECTED_WINDOW_REPLAY_CONTROL_OPERATIONS,
    )
    return RenderHostCapabilities(
        environment_family=SUPPORTED_ENVIRONMENT_FAMILY,
        supported_environment_families=(SUPPORTED_ENVIRONMENT_FAMILY,),
        platform_route=SUPPORTED_PLATFORM_ROUTE,
        regional_route=SUPPORTED_REGIONAL_ROUTE,
        supported_platform_routes=(SUPPORTED_PLATFORM_ROUTE,),
        supported_regional_routes=(SUPPORTED_REGIONAL_ROUTE,),
        active_environment_image=ACTIVE_RENDER_ENVIRONMENT_IMAGE,
        active_environment_version=ACTIVE_RENDER_ENVIRONMENT_VERSION,
        active_environment_slots=1,
        supported_client_versions=(CURRENT_PATCH_LINE,),
        supported_patch_lines=(CURRENT_PATCH_LINE,),
        supported_profiles=(profile.profile_id,),
        render_profiles=(profile,),
        max_concurrency=1,
        health=RenderHostHealth.READY,
        preflight=preflight,
    )


def preview_lease(
    capabilities: RenderHostCapabilities,
    *,
    job_id: str,
    required_client_version: str,
    render_profile_id: str,
    required_patch_line: str = CURRENT_PATCH_LINE,
    platform_route: str = SUPPORTED_PLATFORM_ROUTE,
    regional_route: str = SUPPORTED_REGIONAL_ROUTE,
    now: datetime | None = None,
) -> RenderLeasePreview:
    timestamp = now if now is not None else datetime.now(UTC)
    if capabilities.can_accept_lease_for(
        required_client_version=required_client_version,
        required_patch_line=required_patch_line,
        platform_route=platform_route,
        regional_route=regional_route,
        render_profile_id=render_profile_id,
    ):
        return RenderLeasePreview(
            lease_id=f"lease:{job_id}:{capabilities.environment_family}",
            accepted=True,
            expires_at=timestamp + timedelta(minutes=2),
            blocked_reason=None,
            fallback_options=(),
        )

    return RenderLeasePreview(
        lease_id=None,
        accepted=False,
        expires_at=None,
        blocked_reason="render_environment_not_compatible_or_ready",
        fallback_options=(
            FallbackOption.TIMELINE_ONLY_REVIEW,
            FallbackOption.MANUAL_VIDEO_UPLOAD,
            FallbackOption.RETRY_COMPATIBLE_ENVIRONMENT,
        ),
    )


def build_heartbeat_event(
    *,
    job_id: str,
    lease_id: str,
    phase: RenderPhase,
    worker_id_ref: str,
    now: datetime | None = None,
) -> RenderHeartbeatEvent:
    timestamp = now if now is not None else datetime.now(UTC)
    return RenderHeartbeatEvent(
        job_id=job_id,
        lease_id=lease_id,
        phase=phase,
        worker_id_ref=worker_id_ref,
        emitted_at=timestamp,
        lease_expires_at=timestamp + timedelta(minutes=2),
    )


def build_lease_expiry_decision(
    *,
    job_id: str,
    lease_id: str,
    current_status: str,
    attempt_count: int,
    max_attempts: int = 3,
    source_deleted: bool = False,
    now: datetime | None = None,
) -> RenderLeaseExpiryDecision:
    timestamp = now if now is not None else datetime.now(UTC)
    if attempt_count < 0:
        raise ValueError("attempt_count must be zero or greater")
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least one")

    retry_allowed = (not source_deleted) and attempt_count < max_attempts
    next_status: Literal["queued", "failed_final", "source_deleted"]
    if source_deleted:
        next_status = "source_deleted"
    elif retry_allowed:
        next_status = "queued"
    else:
        next_status = "failed_final"

    return RenderLeaseExpiryDecision(
        job_id=_portable_ref(job_id, field_name="job_id"),
        lease_id=_portable_ref(lease_id, field_name="lease_id"),
        expired_at=timestamp,
        attempt_count=attempt_count,
        max_attempts=max_attempts,
        current_status=_portable_ref(current_status, field_name="current_status"),
        next_status=next_status,
        retry_allowed=retry_allowed,
        lease_released=True,
        fallback_options=()
        if retry_allowed or source_deleted
        else (FallbackOption.MANUAL_VIDEO_UPLOAD,),
    )


def build_render_failure_report(failure_code: RenderFailureCode) -> RenderFailureReport:
    if failure_code in {
        RenderFailureCode.INVALID_REPLAY,
        RenderFailureCode.REPLAY_HASH_MISMATCH,
        RenderFailureCode.REPLAY_UPLOAD_INCOMPLETE,
        RenderFailureCode.REPLAY_METADATA_UNREADABLE,
        RenderFailureCode.MATCH_LINK_FAILED,
        RenderFailureCode.TARGET_PARTICIPANT_NOT_FOUND,
    }:
        return _failure_report(
            failure_code=failure_code,
            render_job_status="needs_user_fallback_video",
            user_message=(
                "Replay input could not be verified. Continue timeline-only or optionally "
                "upload fallback video for the same selected moment."
            ),
            next_actions=("continue_timeline_only", "upload_fallback_video", "delete_source"),
            retry_allowed=False,
            fallback_video_allowed=True,
        )
    if failure_code in {
        RenderFailureCode.UNSUPPORTED_PATCH,
        RenderFailureCode.PATCH_ENVIRONMENT_MISSING,
        RenderFailureCode.CLIENT_INSTALL_UNAVAILABLE,
        RenderFailureCode.CLIENT_AUTH_REQUIRED,
        RenderFailureCode.CLIENT_TERMS_OR_UPDATE_BLOCKED,
        RenderFailureCode.ANTI_CHEAT_OR_POLICY_BLOCKED,
    }:
        return _failure_report(
            failure_code=failure_code,
            render_job_status="needs_supported_environment",
            user_message=(
                "Replay playback is patch- and client-environment-bound. Rendering is paused; "
                "timeline-only review and fallback video stay optional."
            ),
            next_actions=("continue_timeline_only", "upload_fallback_video"),
            retry_allowed=False,
            fallback_video_allowed=True,
        )
    if failure_code == RenderFailureCode.CAPACITY_UNAVAILABLE:
        return _failure_report(
            failure_code=failure_code,
            render_job_status="queued",
            user_message="Render capacity is full. Wait or retry without consuming a review unit.",
            next_actions=("wait_for_capacity", "retry_render", "continue_timeline_only"),
            retry_allowed=True,
            wait_for_capacity_allowed=True,
        )
    if failure_code == RenderFailureCode.ALIGNMENT_LOW:
        return _failure_report(
            failure_code=failure_code,
            render_job_status="completed_partial",
            user_message=(
                "Clip alignment is too low for vod_confirmed claims; publish limited-data "
                "findings only unless timestamps are corrected."
            ),
            next_actions=("continue_limited_data", "retry_render", "upload_fallback_video"),
            retry_allowed=True,
            fallback_video_allowed=True,
        )
    if failure_code == RenderFailureCode.USER_CANCELLED:
        return _failure_report(
            failure_code=failure_code,
            render_job_status="cancelled",
            user_message="Rendering stopped and the replay source remains private and deletable.",
            next_actions=("continue_timeline_only", "delete_source"),
            retry_allowed=False,
            review_unit_restored=False,
        )
    if failure_code == RenderFailureCode.SOURCE_DELETED:
        return _failure_report(
            failure_code=failure_code,
            render_job_status="source_deleted",
            user_message="Source deletion disabled retrieval and render evidence immediately.",
            next_actions=("continue_timeline_only",),
            retry_allowed=False,
            review_unit_restored=False,
        )
    if failure_code in {
        RenderFailureCode.RENDER_OUTPUT_TOO_LARGE,
        RenderFailureCode.BUDGET_EXCEEDED,
    }:
        return _failure_report(
            failure_code=failure_code,
            render_job_status="failed_final",
            user_message="Rendering cannot finish within private beta limits.",
            next_actions=("continue_timeline_only", "upload_fallback_video"),
            retry_allowed=False,
            fallback_video_allowed=True,
        )
    return _failure_report(
        failure_code=failure_code,
        render_job_status="failed_retryable",
        user_message=(
            "The worker hit a technical render problem. Retry with redacted diagnostics, "
            "or continue without fabricated VOD evidence."
        ),
        next_actions=("retry_render", "continue_timeline_only", "upload_fallback_video"),
        retry_allowed=True,
        fallback_video_allowed=True,
    )


def evaluate_patch_rollover_canary_gate(
    *,
    current_patch_render_passed: bool,
    patch_rollover_observed: bool,
    old_patch_replay_failure_code: RenderFailureCode | None,
    render_success_rate_gate_passed: bool,
    cost_gate_passed: bool,
    policy_gate_passed: bool,
) -> PatchRolloverCanaryGateDecision:
    old_patch_failure = (
        build_render_failure_report(old_patch_replay_failure_code)
        if old_patch_replay_failure_code is not None
        else None
    )
    old_patch_failed_safely = (
        old_patch_failure is not None
        and old_patch_failure.failure_code == RenderFailureCode.UNSUPPORTED_PATCH
        and old_patch_failure.render_job_status == "needs_supported_environment"
        and old_patch_failure.review_unit_restored
        and not old_patch_failure.review_unit_consumed
        and not old_patch_failure.vod_evidence_available
        and not old_patch_failure.evidence_writes_allowed
        and not old_patch_failure.model_context_allowed
        and FallbackOption.TIMELINE_ONLY_REVIEW in old_patch_failure.fallback_options
        and FallbackOption.MANUAL_VIDEO_UPLOAD in old_patch_failure.fallback_options
    )

    blocking_reasons: list[str] = []
    if not current_patch_render_passed:
        blocking_reasons.append("current_patch_render_not_successful")
    if not patch_rollover_observed:
        blocking_reasons.append("patch_rollover_not_observed")
    if not old_patch_failed_safely:
        blocking_reasons.append("old_patch_replay_not_rejected_safely")
    if not render_success_rate_gate_passed:
        blocking_reasons.append("render_success_rate_gate_not_passed")
    if not cost_gate_passed:
        blocking_reasons.append("render_cost_gate_not_passed")
    if not policy_gate_passed:
        blocking_reasons.append("render_policy_gate_not_passed")

    selected_window_public_beta_allowed = len(blocking_reasons) == 0
    return PatchRolloverCanaryGateDecision(
        current_patch_render_passed=current_patch_render_passed,
        patch_rollover_observed=patch_rollover_observed,
        old_patch_replay_failed_safely=old_patch_failed_safely,
        old_patch_replay_failure_code=old_patch_replay_failure_code,
        old_patch_replay_status=old_patch_failure.render_job_status
        if old_patch_failure is not None
        else None,
        old_patch_review_unit_restored=old_patch_failure.review_unit_restored
        if old_patch_failure is not None
        else False,
        old_patch_fallback_options=old_patch_failure.fallback_options
        if old_patch_failure is not None
        else (),
        selected_window_public_beta_allowed=selected_window_public_beta_allowed,
        blocking_reasons=tuple(blocking_reasons),
    )


def build_selected_window_render_control_plan(
    *,
    job_id: str,
    lease_id: str,
    replay_input_ref: str,
    output_recording_ref: str,
    target_participant_puuid: str,
    selected_window_start_ms: int,
    selected_window_end_ms: int,
) -> SelectedWindowRenderControlPlan:
    if selected_window_start_ms < 0 or selected_window_end_ms <= selected_window_start_ms:
        raise ValueError("selected render window must have positive duration")
    portable_replay_ref = _portable_ref(replay_input_ref, field_name="replay_input_ref")
    portable_output_ref = _portable_ref(output_recording_ref, field_name="output_recording_ref")
    target_ref = _portable_ref(target_participant_puuid, field_name="target_participant_puuid")

    return SelectedWindowRenderControlPlan(
        job_id=_portable_ref(job_id, field_name="job_id"),
        lease_id=_portable_ref(lease_id, field_name="lease_id"),
        replay_input_ref=portable_replay_ref,
        output_recording_ref=portable_output_ref,
        target_participant_puuid=target_ref,
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
        capture_duration_ms=selected_window_end_ms - selected_window_start_ms,
        replay_control_operations=(
            "fetch_replay_object",
            "launch_rofl_replay",
            "wait_for_replay_api_ready",
            "seek_selected_window_start",
            "set_target_participant_camera",
            "record_selected_window",
            "stop_recording_at_window_end",
        ),
        phases=(
            RenderPhase.FETCHING_REPLAY,
            RenderPhase.ENVIRONMENT_PREPARING,
            RenderPhase.CLIENT_LAUNCHING,
            RenderPhase.REPLAY_LOADING,
            RenderPhase.REPLAY_API_READY,
            RenderPhase.SEEKING_WINDOW,
            RenderPhase.RECORDING_WINDOW,
        ),
    )


def build_rendered_output_upload_plan(
    *,
    job_id: str,
    lease_id: str,
    rendered_output_ref: str,
    storage_object_ref: str,
    content_type: str,
    byte_size: int,
    checksum_sha256: str,
) -> RenderedOutputUploadPlan:
    normalized_content_type = content_type.strip().lower()
    if normalized_content_type not in RENDERED_OUTPUT_CONTENT_TYPES:
        raise ValueError("rendered output must be video/webm or video/mp4")
    if byte_size <= 0:
        raise ValueError("rendered output byte_size must be positive")
    checksum = checksum_sha256.strip().lower()
    if len(checksum) != 64 or any(char not in "0123456789abcdef" for char in checksum):
        raise ValueError("rendered output checksum must be a SHA-256 hex digest")

    portable_job_id = _portable_ref(job_id, field_name="job_id")
    portable_storage_ref = _portable_ref(storage_object_ref, field_name="storage_object_ref")
    return RenderedOutputUploadPlan(
        job_id=portable_job_id,
        lease_id=_portable_ref(lease_id, field_name="lease_id"),
        rendered_output_ref=_portable_ref(rendered_output_ref, field_name="rendered_output_ref"),
        storage_object_ref=portable_storage_ref,
        upload_intent_ref=f"rendered-output-upload:{portable_job_id}:{portable_storage_ref}",
        storage_bucket=RENDERED_OUTPUT_STORAGE_BUCKET,
        content_type=normalized_content_type,
        container=RENDERED_OUTPUT_CONTENT_TYPES[normalized_content_type],
        byte_size=byte_size,
        checksum_sha256=checksum,
        upload_operations=(
            "compute_rendered_output_sha256",
            "upload_rendered_output_to_private_storage",
            "verify_private_storage_checksum",
        ),
        phases=(
            RenderPhase.UPLOADING_RENDERED_ARTIFACT,
            RenderPhase.VERIFYING_RENDERED_ARTIFACT,
        ),
    )


def build_redacted_diagnostic_log(
    *,
    event_name: str,
    phase: RenderPhase,
    severity: Literal["info", "warning", "error"],
    message: str,
    fields: Mapping[str, str] | None = None,
) -> RedactedDiagnosticLog:
    redacted_fields = {
        key: _redact_log_value(value)
        for key, value in (fields.items() if fields is not None else ())
    }
    return RedactedDiagnosticLog(
        event_name=event_name,
        phase=phase,
        severity=severity,
        message=_redact_log_value(message),
        fields=redacted_fields,
    )


def build_render_success_rate_metrics(
    samples: Iterable[RenderJobMetricSample],
) -> tuple[RenderSuccessRateMetric, ...]:
    grouped: dict[tuple[str, str, str], dict[str, int]] = {}
    for sample in samples:
        if sample.status not in RENDER_METRIC_TERMINAL_STATES:
            continue
        key = (sample.patch_line, sample.client_version, sample.environment_family)
        counts = grouped.setdefault(
            key,
            {"total": 0, "successful": 0, "partial": 0, "failed": 0},
        )
        counts["total"] += 1
        if sample.status in RENDER_SUCCESS_STATES:
            counts["successful"] += 1
        elif sample.status in RENDER_PARTIAL_STATES:
            counts["partial"] += 1
        else:
            counts["failed"] += 1

    return tuple(
        RenderSuccessRateMetric(
            patch_line=patch_line,
            client_version=client_version,
            environment_family=environment_family,
            total_terminal_jobs=counts["total"],
            successful_jobs=counts["successful"],
            partial_jobs=counts["partial"],
            failed_jobs=counts["failed"],
            success_rate=counts["successful"] / counts["total"],
        )
        for (patch_line, client_version, environment_family), counts in sorted(grouped.items())
    )


def build_render_queue_age_metrics(
    samples: Iterable[RenderJobMetricSample],
    *,
    observed_at: datetime,
) -> tuple[RenderQueueAgeMetric, ...]:
    grouped: dict[tuple[str, str, str], list[float]] = {}
    for sample in samples:
        if sample.queued_at is None:
            continue
        queue_exit = sample.leased_at if sample.leased_at is not None else observed_at
        queue_age_seconds = (queue_exit - sample.queued_at).total_seconds()
        if queue_age_seconds < 0:
            continue
        key = (sample.patch_line, sample.client_version, sample.environment_family)
        grouped.setdefault(key, []).append(queue_age_seconds)

    return tuple(
        RenderQueueAgeMetric(
            patch_line=patch_line,
            client_version=client_version,
            environment_family=environment_family,
            observed_jobs=len(queue_ages),
            median_queue_age_seconds=float(median(queue_ages)),
        )
        for (patch_line, client_version, environment_family), queue_ages in sorted(grouped.items())
    )


def build_alignment_confidence_metrics(
    samples: Iterable[RenderJobMetricSample],
) -> tuple[RenderAlignmentConfidenceMetric, ...]:
    grouped: dict[tuple[str, str, str], dict[str, int]] = {}
    for sample in samples:
        if sample.alignment_confidence is None:
            continue
        key = (sample.patch_line, sample.client_version, sample.environment_family)
        counts = grouped.setdefault(
            key,
            {
                "observed": 0,
                "high": 0,
                "medium": 0,
                "low": 0,
                "unaligned": 0,
                "vod_confirmed_eligible": 0,
            },
        )
        counts["observed"] += 1
        if sample.alignment_confidence >= 0.90:
            counts["high"] += 1
            counts["vod_confirmed_eligible"] += 1
        elif sample.alignment_confidence >= 0.75:
            counts["medium"] += 1
            counts["vod_confirmed_eligible"] += 1
        elif sample.alignment_confidence >= 0.50:
            counts["low"] += 1
        else:
            counts["unaligned"] += 1

    return tuple(
        RenderAlignmentConfidenceMetric(
            patch_line=patch_line,
            client_version=client_version,
            environment_family=environment_family,
            observed_outputs=counts["observed"],
            high_confidence_jobs=counts["high"],
            medium_confidence_jobs=counts["medium"],
            low_confidence_jobs=counts["low"],
            unaligned_jobs=counts["unaligned"],
            vod_confirmed_eligible_jobs=counts["vod_confirmed_eligible"],
        )
        for (patch_line, client_version, environment_family), counts in sorted(grouped.items())
    )


def _redact_log_value(value: str) -> str:
    redacted_value = value
    for pattern in FORBIDDEN_LOG_PATTERNS:
        redacted_value = pattern.sub("[redacted]", redacted_value)
    return redacted_value


def _portable_ref(value: str, *, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise ValueError(f"{field_name} is required")
    if (
        normalized.startswith("/")
        or normalized.startswith("\\")
        or "://" in normalized
        or "\\" in normalized
    ):
        raise ValueError(f"{field_name} must be a portable reference")
    return normalized


def _failure_report(
    *,
    failure_code: RenderFailureCode,
    render_job_status: str,
    user_message: str,
    next_actions: tuple[str, ...],
    retry_allowed: bool,
    fallback_video_allowed: bool = False,
    wait_for_capacity_allowed: bool = False,
    review_unit_restored: bool = True,
) -> RenderFailureReport:
    fallback_options: tuple[FallbackOption, ...] = tuple(
        option
        for option, enabled in (
            (FallbackOption.TIMELINE_ONLY_REVIEW, True),
            (FallbackOption.MANUAL_VIDEO_UPLOAD, fallback_video_allowed),
            (FallbackOption.RETRY_COMPATIBLE_ENVIRONMENT, retry_allowed),
        )
        if enabled
    )
    return RenderFailureReport(
        failure_code=failure_code,
        render_job_status=render_job_status,
        user_message=user_message,
        next_actions=next_actions,
        fallback_options=fallback_options,
        retry_allowed=retry_allowed,
        wait_for_capacity_allowed=wait_for_capacity_allowed,
        review_unit_restored=review_unit_restored,
    )
