from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from hashlib import sha256
from hmac import compare_digest
from pathlib import Path
from re import IGNORECASE, Pattern, compile
from statistics import median
from subprocess import CalledProcessError, TimeoutExpired, run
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
REAL_RENDER_ENVIRONMENT_FAMILY = "current_patch_render_host"
ACTIVE_RENDER_ENVIRONMENT_IMAGE = "lol-coach-replay-renderer:current-patch-na1"
ACTIVE_RENDER_ENVIRONMENT_VERSION = "current-patch-na1-v1"
REPLAY_API_BASE_URL = "https://127.0.0.1:2999/replay"
RENDER_HOST_STANDING_CONSTRAINTS: tuple[str, ...] = (
    "FR-CC-001",
    "FR-CC-003",
    "FR-CC-004",
    "FR-CC-008",
    "FR-CC-010",
)
SELECTED_WINDOW_REPLAY_CONTROL_OPERATIONS: tuple[ReplayControlOperation, ...] = (
    ReplayControlOperation.GET_PLAYBACK_STATE,
    ReplayControlOperation.SEEK_TO_TIMESTAMP,
    ReplayControlOperation.SET_CAMERA_RENDER_SETTINGS,
)
RENDERED_OUTPUT_STORAGE_BUCKET = "rendered-assets"
RENDERED_OUTPUT_CONTENT_TYPES = {"video/webm": "webm", "video/mp4": "mp4"}
REAL_CANARY_DURATION_TOLERANCE_MS = 1000
MINIMUM_REAL_CANARY_ALIGNMENT_CONFIDENCE = 0.75
PREFLIGHT_FAILURE_CODE_BY_REASON: dict[str, RenderFailureCode] = {
    "replay_control_disabled": RenderFailureCode.REPLAY_API_DISABLED,
    "replay_api_unreachable": RenderFailureCode.REPLAY_API_UNAVAILABLE,
    "replay_api_schema_changed": RenderFailureCode.REPLAY_API_SCHEMA_CHANGED,
    "playback_state_detection_unsupported": RenderFailureCode.REPLAY_API_SCHEMA_CHANGED,
    "seek_to_timestamp_unsupported": RenderFailureCode.REPLAY_SEEK_FAILED,
    "camera_render_settings_unsupported": RenderFailureCode.REPLAY_API_SCHEMA_CHANGED,
    "recording_path_not_writable": RenderFailureCode.RECORDING_OUTPUT_MISSING,
}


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
    local_recording_path_ref: str = Field(min_length=1)
    replay_api_base_url: str = Field(min_length=1)
    replay_api_schema_hash: str = Field(min_length=1)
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

    @property
    def not_ready_reasons(self) -> tuple[str, ...]:
        reasons: list[str] = []
        if not self.replay_control_enabled:
            reasons.append("replay_control_disabled")
        if not self.replay_api_reachable:
            reasons.append("replay_api_unreachable")
        if not self.replay_api_schema_compatible:
            reasons.append("replay_api_schema_changed")
        if not self.playback_state_detection_supported:
            reasons.append("playback_state_detection_unsupported")
        if not self.seek_to_timestamp_supported:
            reasons.append("seek_to_timestamp_unsupported")
        if not self.camera_render_settings_supported:
            reasons.append("camera_render_settings_unsupported")
        if not self.recording_path_writable:
            reasons.append("recording_path_not_writable")
        return tuple(reasons)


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
            and self.max_concurrency == 1
            and requested_environment_family in self.supported_environment_families
            and platform_route in self.supported_platform_routes
            and regional_route in self.supported_regional_routes
            and required_client_version in self.supported_client_versions
            and required_patch_line in self.supported_patch_lines
            and render_profile_id in self.supported_profiles
        )


class RenderEnvironmentReadinessArtifact(BaseModel):
    schema_version: Literal["render_environment_readiness.v1"] = "render_environment_readiness.v1"
    layer: Literal["L3B"] = "L3B"
    active_environment_family: str
    supported_environment_families: tuple[str, ...]
    active_environment_image: str
    active_environment_version: str
    active_environment_slots: int
    render_profile_id: str
    render_profile_resolution: str
    render_profile_fps: int
    render_profile_codec: str
    render_profile_audio_enabled: bool
    hard_concurrency_cap: int
    platform_route: str
    regional_route: str
    supported_platform_routes: tuple[str, ...]
    supported_regional_routes: tuple[str, ...]
    patch_policy: Literal["current_patch_only"] = "current_patch_only"
    supported_patch_lines: tuple[str, ...]
    supported_client_versions: tuple[str, ...]
    compatibility_matrix_basis: Literal["actual_replay_client_compatibility"] = (
        "actual_replay_client_compatibility"
    )
    replay_api_model: Literal["local_running_replay_client_api"] = "local_running_replay_client_api"
    rofl_input_model: Literal["requires_compatible_replay_client"] = (
        "requires_compatible_replay_client"
    )
    fallback_options: tuple[FallbackOption, ...]
    readiness_gate_passed: bool
    readiness_blockers: tuple[str, ...]
    runtime_support_checks_required: tuple[str, ...]
    tdd_ids: tuple[str, ...]
    compliance_constraints: tuple[str, ...]
    post_game_only: bool = True
    selected_window_only: bool = True
    server_side_only: bool = True
    full_game_rendering_allowed: bool = False
    multi_window_bundles_allowed: bool = False
    old_patch_archive_allowed: bool = False
    public_sla_promised: bool = False
    live_client_control_allowed: bool = False
    native_capture_required: bool = False
    player_pov_claims_supported: bool = False


class RenderLeasePreview(BaseModel):
    lease_id: str | None
    accepted: bool
    expires_at: datetime | None
    blocked_reason: str | None
    fallback_options: tuple[FallbackOption, ...]
    status: str
    failure_code: RenderFailureCode | None = None
    preflight_not_ready_reasons: tuple[str, ...] = ()
    retry_on_different_worker: bool = False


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


PrivateStoragePut = Callable[[RenderedOutputUploadPlan, Path], str]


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
    failure_code: RenderFailureCode | None = None
    queued_at: datetime | None = None
    leased_at: datetime | None = None
    completed_at: datetime | None = None
    alignment_confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    render_wall_clock_seconds: float | None = Field(default=None, ge=0.0)
    clip_duration_seconds: float | None = Field(default=None, gt=0.0)
    fallback_video_used: bool = False
    selected_window_only: bool = True
    private_storage_verified: bool = False
    sample_source: Literal[
        "durable_render_job", "mock_contract_fixture", "real_current_patch_canary"
    ] = "durable_render_job"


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


class RealCurrentPatchRenderCanaryResult(BaseModel):
    job_id: str
    status: Literal["passed", "skipped", "failed"]
    render_job_status: str
    patch_line: str
    client_version: str
    environment_family: str
    render_profile_id: str
    selected_window_start_ms: int
    selected_window_end_ms: int
    capability_reason: str | None = None
    failure_code: RenderFailureCode | None = None
    control_plan: SelectedWindowRenderControlPlan | None = None
    upload_plan: RenderedOutputUploadPlan | None = None
    metric_sample: RenderJobMetricSample | None = None
    output_byte_size: int | None = None
    output_checksum_sha256: str | None = None
    observed_duration_ms: int | None = None
    alignment_confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    private_storage_upload_verified: bool = False
    post_game_only: bool = True
    selected_window_only: bool = True
    server_side_only: bool = True
    real_render_host_required: bool = True
    mock_sample: bool = False
    mock_samples_allowed_for_beta_replay_proof: bool = False
    full_game_rendering_allowed: bool = False
    live_client_control_allowed: bool = False
    native_capture_required: bool = False
    user_local_recording_required: bool = False
    secrets_exposed: bool = False


class RenderCanaryMonitoringArtifact(BaseModel):
    schema_version: Literal["render_canary_monitoring.v1"] = "render_canary_monitoring.v1"
    observed_at: datetime
    patch_line: str
    client_version: str
    environment_family: str
    artifact_source: Literal["real_canary_job_samples", "mock_contract_fixture_samples"]
    sample_count: int
    real_canary_sample_count: int
    mock_sample_count: int
    sample_sources: tuple[str, ...]
    render_success_rate_by_patch_environment: RenderSuccessRateMetric | None = None
    median_render_queue_age_seconds: float | None = None
    render_alignment_confidence_distribution: RenderAlignmentConfidenceMetric | None = None
    failure_code_distribution: dict[str, int]
    fallback_video_rate: float
    render_wall_clock_seconds_per_clip_second: float | None = None
    private_storage_verified_samples: int
    beta_replay_proof_ready: bool
    mock_samples_allowed_for_beta_replay_proof: bool = False
    post_game_only: bool = True
    selected_window_only: bool = True
    full_game_rendering_allowed: bool = False
    live_client_control_allowed: bool = False


class PrivateRenderCanaryEligibilityArtifact(BaseModel):
    schema_version: Literal["private_render_canary_eligibility.v1"] = (
        "private_render_canary_eligibility.v1"
    )
    layer: Literal["L3B"] = "L3B"
    evaluated_at: datetime
    eligible: bool
    real_render_canary_allowed: bool
    blocking_reasons: tuple[str, ...]
    capability_reason: str | None
    active_environment_family: str
    active_environment_image: str
    active_environment_version: str
    render_profile_id: str
    render_profile_resolution: str
    render_profile_fps: int
    render_profile_codec: str
    render_profile_audio_enabled: bool
    max_selected_window_seconds: int
    target_participant_count: int
    active_render_jobs: int
    hard_concurrency_cap: int
    capacity_available: bool
    fallback_options: tuple[FallbackOption, ...]
    readiness_gate_passed: bool
    readiness_blockers: tuple[str, ...]
    riot_policy_reviewed: bool
    account_session_model_verified: bool
    real_render_host_configured: bool
    host_os_gpu_display_ready: bool
    tpm_requirement_satisfied: bool
    replay_api_ready: bool
    codec_recording_ready: bool
    camera_targeting_ready: bool
    private_storage_ready: bool
    tdd_ids: tuple[str, ...]
    compliance_constraints: tuple[str, ...]
    current_patch_only: bool = True
    selected_window_only: bool = True
    one_target_participant_only: bool = True
    one_render_profile_only: bool = True
    ordinary_ci_blocked: bool = False
    post_game_only: bool = True
    server_side_only: bool = True
    review_unit_consumed: bool = False
    review_unit_restored: bool = True
    credit_consumption_allowed: bool = False
    timeline_only_allowed: bool = True
    fallback_video_allowed: bool = True
    full_game_rendering_allowed: bool = False
    multi_window_bundles_allowed: bool = False
    old_patch_archive_allowed: bool = False
    public_sla_promised: bool = False
    live_client_control_allowed: bool = False
    native_capture_required: bool = False
    user_credentials_required: bool = False
    secrets_exposed: bool = False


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


def build_render_environment_readiness_artifact(
    capabilities: RenderHostCapabilities,
) -> RenderEnvironmentReadinessArtifact:
    blockers: list[str] = []
    active_profile = capabilities.render_profiles[0] if capabilities.render_profiles else None
    if capabilities.supported_environment_families != (capabilities.environment_family,):
        blockers.append("not_exactly_one_supported_environment_family")
    if capabilities.active_environment_slots != 1:
        blockers.append("not_exactly_one_active_environment_image_version")
    if capabilities.max_concurrency != 1:
        blockers.append("not_single_concurrency_cap")
    if len(capabilities.render_profiles) != 1 or len(capabilities.supported_profiles) != 1:
        blockers.append("not_exactly_one_render_profile")
    elif active_profile is not None and capabilities.supported_profiles != (
        active_profile.profile_id,
    ):
        blockers.append("active_render_profile_not_supported")
    if active_profile is not None and (
        active_profile.profile_id != "current_patch_720p30"
        or active_profile.resolution != "1280x720"
        or active_profile.fps != 30
        or active_profile.codec != "webm_vp9"
        or active_profile.audio
    ):
        blockers.append("unsupported_private_beta_render_profile")
    if capabilities.supported_platform_routes != (capabilities.platform_route,):
        blockers.append("not_exactly_one_platform_route")
    if capabilities.supported_regional_routes != (capabilities.regional_route,):
        blockers.append("not_exactly_one_regional_route")
    if capabilities.supported_patch_lines != (CURRENT_PATCH_LINE,):
        blockers.append("not_current_patch_only")
    if capabilities.supported_client_versions != (CURRENT_PATCH_LINE,):
        blockers.append("not_current_client_only")
    if not capabilities.preflight.ready_for_lease:
        blockers.append("replay_control_preflight_not_ready")
        blockers.extend(capabilities.preflight.not_ready_reasons)
    if not capabilities.active_environment_image or not capabilities.active_environment_version:
        blockers.append("active_environment_image_or_version_missing")

    return RenderEnvironmentReadinessArtifact(
        active_environment_family=capabilities.environment_family,
        supported_environment_families=capabilities.supported_environment_families,
        active_environment_image=capabilities.active_environment_image,
        active_environment_version=capabilities.active_environment_version,
        active_environment_slots=capabilities.active_environment_slots,
        render_profile_id=active_profile.profile_id if active_profile is not None else "",
        render_profile_resolution=active_profile.resolution if active_profile is not None else "",
        render_profile_fps=active_profile.fps if active_profile is not None else 0,
        render_profile_codec=active_profile.codec if active_profile is not None else "",
        render_profile_audio_enabled=active_profile.audio if active_profile is not None else True,
        hard_concurrency_cap=capabilities.max_concurrency,
        platform_route=capabilities.platform_route,
        regional_route=capabilities.regional_route,
        supported_platform_routes=capabilities.supported_platform_routes,
        supported_regional_routes=capabilities.supported_regional_routes,
        supported_patch_lines=capabilities.supported_patch_lines,
        supported_client_versions=capabilities.supported_client_versions,
        fallback_options=(
            FallbackOption.TIMELINE_ONLY_REVIEW,
            FallbackOption.MANUAL_VIDEO_UPLOAD,
            FallbackOption.RETRY_COMPATIBLE_ENVIRONMENT,
        ),
        readiness_gate_passed=not blockers,
        readiness_blockers=tuple(blockers),
        runtime_support_checks_required=(
            "retail_windows_client_compatibility",
            "windows_server_feasibility",
            "macos_feasibility",
            "tpm_requirement",
            "gpu_display_requirement",
            "anti_cheat_behavior",
            "replay_api_schema_hash_stability",
            "recording_codec_behavior",
            "camera_targeting_reliability",
        ),
        tdd_ids=(
            "T-L3B-CT-001",
            "T-L3B-CT-002",
            "T-L3B-CT-003",
            "T-L3B-CT-007",
            "T-L3B-PERF-001",
            "T-L3B-PERF-002",
        ),
        compliance_constraints=RENDER_HOST_STANDING_CONSTRAINTS,
    )


def evaluate_private_render_canary_eligibility(
    *,
    capabilities: RenderHostCapabilities,
    riot_policy_reviewed: bool = False,
    account_session_model_verified: bool = False,
    real_render_host_configured: bool = True,
    host_os_gpu_display_ready: bool = False,
    tpm_requirement_satisfied: bool = False,
    codec_recording_ready: bool = False,
    camera_targeting_ready: bool = False,
    private_storage_ready: bool = False,
    active_render_jobs: int = 0,
    now: datetime | None = None,
) -> PrivateRenderCanaryEligibilityArtifact:
    if active_render_jobs < 0:
        raise ValueError("active_render_jobs must be zero or greater")
    readiness = build_render_environment_readiness_artifact(capabilities)
    active_profile = capabilities.render_profiles[0] if capabilities.render_profiles else None
    capacity_available = active_render_jobs < capabilities.max_concurrency
    replay_api_ready = capabilities.preflight.ready_for_lease
    blockers: list[str] = []
    if not riot_policy_reviewed:
        blockers.append("riot_policy_not_reviewed")
    if not account_session_model_verified:
        blockers.append("account_session_model_not_verified")
    if not real_render_host_configured:
        blockers.append("real_render_host_not_configured")
    if not host_os_gpu_display_ready:
        blockers.append("host_os_gpu_display_not_ready")
    if not tpm_requirement_satisfied:
        blockers.append("tpm_requirement_not_satisfied")
    if not replay_api_ready:
        blockers.append("replay_api_not_ready")
        blockers.extend(capabilities.preflight.not_ready_reasons)
    if not codec_recording_ready:
        blockers.append("codec_recording_not_ready")
    if not camera_targeting_ready:
        blockers.append("camera_targeting_not_ready")
    if not private_storage_ready:
        blockers.append("private_storage_not_ready")
    if not capacity_available:
        blockers.append("capacity_unavailable")
    if not readiness.readiness_gate_passed:
        blockers.extend(readiness.readiness_blockers)

    unique_blockers = tuple(dict.fromkeys(blockers))
    eligible = not unique_blockers
    return PrivateRenderCanaryEligibilityArtifact(
        evaluated_at=now if now is not None else datetime.now(UTC),
        eligible=eligible,
        real_render_canary_allowed=eligible,
        blocking_reasons=unique_blockers,
        capability_reason=", ".join(unique_blockers) if unique_blockers else None,
        active_environment_family=capabilities.environment_family,
        active_environment_image=capabilities.active_environment_image,
        active_environment_version=capabilities.active_environment_version,
        render_profile_id=active_profile.profile_id if active_profile is not None else "",
        render_profile_resolution=active_profile.resolution if active_profile is not None else "",
        render_profile_fps=active_profile.fps if active_profile is not None else 0,
        render_profile_codec=active_profile.codec if active_profile is not None else "",
        render_profile_audio_enabled=active_profile.audio if active_profile is not None else True,
        max_selected_window_seconds=75,
        target_participant_count=1,
        active_render_jobs=active_render_jobs,
        hard_concurrency_cap=capabilities.max_concurrency,
        capacity_available=capacity_available,
        fallback_options=()
        if eligible
        else (
            FallbackOption.TIMELINE_ONLY_REVIEW,
            FallbackOption.MANUAL_VIDEO_UPLOAD,
            FallbackOption.RETRY_COMPATIBLE_ENVIRONMENT,
        ),
        readiness_gate_passed=readiness.readiness_gate_passed,
        readiness_blockers=readiness.readiness_blockers,
        riot_policy_reviewed=riot_policy_reviewed,
        account_session_model_verified=account_session_model_verified,
        real_render_host_configured=real_render_host_configured,
        host_os_gpu_display_ready=host_os_gpu_display_ready,
        tpm_requirement_satisfied=tpm_requirement_satisfied,
        replay_api_ready=replay_api_ready,
        codec_recording_ready=codec_recording_ready,
        camera_targeting_ready=camera_targeting_ready,
        private_storage_ready=private_storage_ready,
        tdd_ids=(
            "T-L3B-IT-011",
            "T-L3B-IT-012",
            "T-L3B-IT-013",
            "T-L3B-IT-014",
            "T-L3B-IT-015",
            "T-L3B-IT-016",
            "T-L3B-IT-017",
            "T-L3B-IT-018",
            "T-L3B-PERF-009",
            "T-L3B-PERF-010",
            "T-L3B-PERF-011",
            "T-L3B-PERF-012",
            "T-L3B-PERF-013",
        ),
        compliance_constraints=RENDER_HOST_STANDING_CONSTRAINTS,
        review_unit_restored=not eligible,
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
    environment_family: str | None = None,
    now: datetime | None = None,
) -> RenderLeasePreview:
    timestamp = now if now is not None else datetime.now(UTC)
    if capabilities.can_accept_lease_for(
        required_client_version=required_client_version,
        required_patch_line=required_patch_line,
        platform_route=platform_route,
        regional_route=regional_route,
        render_profile_id=render_profile_id,
        environment_family=environment_family,
    ):
        return RenderLeasePreview(
            lease_id=f"lease:{job_id}:{capabilities.environment_family}",
            accepted=True,
            expires_at=timestamp + timedelta(minutes=2),
            blocked_reason=None,
            fallback_options=(),
            status="accepted",
        )

    blocked_reason, failure_code, status, preflight_reasons = _lease_block_details(
        capabilities=capabilities,
        required_client_version=required_client_version,
        required_patch_line=required_patch_line,
        platform_route=platform_route,
        regional_route=regional_route,
        environment_family=environment_family,
        render_profile_id=render_profile_id,
    )
    return RenderLeasePreview(
        lease_id=None,
        accepted=False,
        expires_at=None,
        blocked_reason=blocked_reason,
        fallback_options=(
            FallbackOption.TIMELINE_ONLY_REVIEW,
            FallbackOption.MANUAL_VIDEO_UPLOAD,
            FallbackOption.RETRY_COMPATIBLE_ENVIRONMENT,
        ),
        status=status,
        failure_code=failure_code,
        preflight_not_ready_reasons=preflight_reasons,
        retry_on_different_worker=failure_code
        in {
            RenderFailureCode.REPLAY_API_DISABLED,
            RenderFailureCode.REPLAY_API_UNAVAILABLE,
            RenderFailureCode.REPLAY_API_SCHEMA_CHANGED,
            RenderFailureCode.REPLAY_SEEK_FAILED,
            RenderFailureCode.RECORDING_OUTPUT_MISSING,
            RenderFailureCode.WORKER_UNHEALTHY,
            RenderFailureCode.CAPACITY_UNAVAILABLE,
        },
    )


def _lease_block_details(
    *,
    capabilities: RenderHostCapabilities,
    required_client_version: str,
    required_patch_line: str,
    platform_route: str,
    regional_route: str,
    environment_family: str | None,
    render_profile_id: str,
) -> tuple[str, RenderFailureCode, str, tuple[str, ...]]:
    preflight_reasons = capabilities.preflight.not_ready_reasons
    if capabilities.health != RenderHostHealth.READY:
        return (
            "worker_unhealthy",
            RenderFailureCode.WORKER_UNHEALTHY,
            "worker_preflight_blocked",
            preflight_reasons,
        )
    if preflight_reasons:
        primary_reason = preflight_reasons[0]
        return (
            primary_reason,
            PREFLIGHT_FAILURE_CODE_BY_REASON[primary_reason],
            "worker_preflight_blocked",
            preflight_reasons,
        )
    if capabilities.active_environment_slots != 1 or capabilities.max_concurrency != 1:
        return (
            "capacity_unavailable",
            RenderFailureCode.CAPACITY_UNAVAILABLE,
            "queued",
            preflight_reasons,
        )
    requested_environment_family = environment_family or capabilities.environment_family
    if requested_environment_family not in capabilities.supported_environment_families:
        return (
            "patch_environment_missing",
            RenderFailureCode.PATCH_ENVIRONMENT_MISSING,
            "needs_supported_environment",
            preflight_reasons,
        )
    if (
        required_client_version not in capabilities.supported_client_versions
        or required_patch_line not in capabilities.supported_patch_lines
        or platform_route not in capabilities.supported_platform_routes
        or regional_route not in capabilities.supported_regional_routes
    ):
        return (
            "unsupported_patch",
            RenderFailureCode.UNSUPPORTED_PATCH,
            "needs_supported_environment",
            preflight_reasons,
        )
    if render_profile_id not in capabilities.supported_profiles:
        return (
            "unsupported_render_profile",
            RenderFailureCode.PATCH_ENVIRONMENT_MISSING,
            "needs_supported_environment",
            preflight_reasons,
        )
    return (
        "render_environment_not_compatible_or_ready",
        RenderFailureCode.PATCH_ENVIRONMENT_MISSING,
        "needs_supported_environment",
        preflight_reasons,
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
        secrets_exposed=False,
    )


def build_real_current_patch_canary_skip(
    *,
    job_id: str,
    capability_reason: str,
    selected_window_start_ms: int = 120000,
    selected_window_end_ms: int = 150000,
    patch_line: str = CURRENT_PATCH_LINE,
    client_version: str = CURRENT_PATCH_LINE,
    environment_family: str = REAL_RENDER_ENVIRONMENT_FAMILY,
    render_profile_id: str = "current_patch_720p30",
) -> RealCurrentPatchRenderCanaryResult:
    if not capability_reason.strip():
        raise ValueError("real render canary skips require an explicit capability reason")
    _require_real_render_environment(environment_family)
    return RealCurrentPatchRenderCanaryResult(
        job_id=_portable_ref(job_id, field_name="job_id"),
        status="skipped",
        render_job_status="needs_supported_environment",
        patch_line=patch_line,
        client_version=client_version,
        environment_family=environment_family,
        render_profile_id=render_profile_id,
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
        capability_reason=capability_reason.strip(),
    )


def execute_real_current_patch_render_canary(
    *,
    job_id: str,
    replay_input_path: Path,
    replay_input_ref: str,
    target_participant_puuid: str,
    selected_window_start_ms: int,
    selected_window_end_ms: int,
    render_command: Sequence[str],
    rendered_output_path: Path,
    storage_object_ref: str,
    private_storage_put: PrivateStoragePut,
    eligibility: PrivateRenderCanaryEligibilityArtifact | None = None,
    observed_duration_ms: int = 30000,
    alignment_confidence: float = 0.0,
    content_type: str = "video/webm",
    patch_line: str = CURRENT_PATCH_LINE,
    client_version: str = CURRENT_PATCH_LINE,
    environment_family: str = REAL_RENDER_ENVIRONMENT_FAMILY,
    render_profile_id: str = "current_patch_720p30",
    source_session_finalized: bool = True,
    queued_at: datetime | None = None,
    leased_at: datetime | None = None,
    timeout_seconds: int = 300,
) -> RealCurrentPatchRenderCanaryResult:
    _require_real_render_environment(environment_family)
    if not source_session_finalized:
        raise ValueError("real render canary requires a finalized post-game source session")
    if eligibility is not None and not eligibility.eligible:
        return build_real_current_patch_canary_skip(
            job_id=job_id,
            capability_reason=eligibility.capability_reason
            or "private render canary eligibility is not ready",
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            patch_line=patch_line,
            client_version=client_version,
            environment_family=environment_family,
            render_profile_id=render_profile_id,
        )
    if not render_command:
        return build_real_current_patch_canary_skip(
            job_id=job_id,
            capability_reason="real render command is not configured",
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            patch_line=patch_line,
            client_version=client_version,
            environment_family=environment_family,
            render_profile_id=render_profile_id,
        )

    portable_job_id = _portable_ref(job_id, field_name="job_id")
    lease_id = f"lease:{portable_job_id}:{environment_family}"
    control_plan = build_selected_window_render_control_plan(
        job_id=portable_job_id,
        lease_id=lease_id,
        replay_input_ref=replay_input_ref,
        output_recording_ref=f"real-current-patch-output:{portable_job_id}",
        target_participant_puuid=target_participant_puuid,
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
    )
    if not replay_input_path.exists() or replay_input_path.suffix.lower() != ".rofl":
        return _failed_real_canary_result(
            job_id=portable_job_id,
            patch_line=patch_line,
            client_version=client_version,
            environment_family=environment_family,
            render_profile_id=render_profile_id,
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            failure_code=RenderFailureCode.INVALID_REPLAY,
            control_plan=control_plan,
            observed_duration_ms=observed_duration_ms,
            alignment_confidence=alignment_confidence,
        )

    started_at = datetime.now(UTC)
    prepared_command = _format_real_render_command(
        render_command,
        replay_input_path=replay_input_path,
        rendered_output_path=rendered_output_path,
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
        target_participant_puuid=target_participant_puuid,
    )
    try:
        run(prepared_command, check=True, timeout=timeout_seconds)
    except TimeoutExpired:
        return _failed_real_canary_result(
            job_id=portable_job_id,
            patch_line=patch_line,
            client_version=client_version,
            environment_family=environment_family,
            render_profile_id=render_profile_id,
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            failure_code=RenderFailureCode.RECORDING_POLL_TIMEOUT,
            control_plan=control_plan,
            observed_duration_ms=observed_duration_ms,
            alignment_confidence=alignment_confidence,
        )
    except (CalledProcessError, OSError):
        return _failed_real_canary_result(
            job_id=portable_job_id,
            patch_line=patch_line,
            client_version=client_version,
            environment_family=environment_family,
            render_profile_id=render_profile_id,
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            failure_code=RenderFailureCode.CLIENT_LAUNCH_FAILED,
            control_plan=control_plan,
            observed_duration_ms=observed_duration_ms,
            alignment_confidence=alignment_confidence,
        )

    completed_at = datetime.now(UTC)
    if not rendered_output_path.exists():
        return _failed_real_canary_result(
            job_id=portable_job_id,
            patch_line=patch_line,
            client_version=client_version,
            environment_family=environment_family,
            render_profile_id=render_profile_id,
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            failure_code=RenderFailureCode.RECORDING_OUTPUT_MISSING,
            control_plan=control_plan,
            observed_duration_ms=observed_duration_ms,
            alignment_confidence=alignment_confidence,
        )

    output_bytes = rendered_output_path.read_bytes()
    if not output_bytes:
        return _failed_real_canary_result(
            job_id=portable_job_id,
            patch_line=patch_line,
            client_version=client_version,
            environment_family=environment_family,
            render_profile_id=render_profile_id,
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            failure_code=RenderFailureCode.RENDER_OUTPUT_CORRUPT,
            control_plan=control_plan,
            observed_duration_ms=observed_duration_ms,
            alignment_confidence=alignment_confidence,
        )
    checksum = sha256(output_bytes).hexdigest()
    upload_plan = build_rendered_output_upload_plan(
        job_id=portable_job_id,
        lease_id=lease_id,
        rendered_output_ref=control_plan.output_recording_ref,
        storage_object_ref=storage_object_ref,
        content_type=content_type,
        byte_size=len(output_bytes),
        checksum_sha256=checksum,
    )
    expected_duration_ms = selected_window_end_ms - selected_window_start_ms
    if abs(observed_duration_ms - expected_duration_ms) > REAL_CANARY_DURATION_TOLERANCE_MS:
        return _failed_real_canary_result(
            job_id=portable_job_id,
            patch_line=patch_line,
            client_version=client_version,
            environment_family=environment_family,
            render_profile_id=render_profile_id,
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            failure_code=RenderFailureCode.ALIGNMENT_LOW,
            control_plan=control_plan,
            upload_plan=upload_plan,
            output_byte_size=len(output_bytes),
            output_checksum_sha256=checksum,
            observed_duration_ms=observed_duration_ms,
            alignment_confidence=alignment_confidence,
        )
    if alignment_confidence < MINIMUM_REAL_CANARY_ALIGNMENT_CONFIDENCE:
        return _failed_real_canary_result(
            job_id=portable_job_id,
            patch_line=patch_line,
            client_version=client_version,
            environment_family=environment_family,
            render_profile_id=render_profile_id,
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            failure_code=RenderFailureCode.ALIGNMENT_LOW,
            control_plan=control_plan,
            upload_plan=upload_plan,
            output_byte_size=len(output_bytes),
            output_checksum_sha256=checksum,
            observed_duration_ms=observed_duration_ms,
            alignment_confidence=alignment_confidence,
        )

    stored_checksum = private_storage_put(upload_plan, rendered_output_path).strip().lower()
    if not compare_digest(stored_checksum, checksum):
        return _failed_real_canary_result(
            job_id=portable_job_id,
            patch_line=patch_line,
            client_version=client_version,
            environment_family=environment_family,
            render_profile_id=render_profile_id,
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            failure_code=RenderFailureCode.CHECKSUM_MISMATCH,
            control_plan=control_plan,
            upload_plan=upload_plan,
            output_byte_size=len(output_bytes),
            output_checksum_sha256=checksum,
            observed_duration_ms=observed_duration_ms,
            alignment_confidence=alignment_confidence,
        )

    metric_sample = RenderJobMetricSample(
        job_id=portable_job_id,
        patch_line=patch_line,
        client_version=client_version,
        environment_family=environment_family,
        status="completed",
        queued_at=queued_at,
        leased_at=leased_at,
        completed_at=completed_at,
        alignment_confidence=alignment_confidence,
        render_wall_clock_seconds=(completed_at - started_at).total_seconds(),
        clip_duration_seconds=observed_duration_ms / 1000,
        private_storage_verified=True,
        sample_source="real_current_patch_canary",
    )
    return RealCurrentPatchRenderCanaryResult(
        job_id=portable_job_id,
        status="passed",
        render_job_status="completed",
        patch_line=patch_line,
        client_version=client_version,
        environment_family=environment_family,
        render_profile_id=render_profile_id,
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
        control_plan=control_plan,
        upload_plan=upload_plan,
        metric_sample=metric_sample,
        output_byte_size=len(output_bytes),
        output_checksum_sha256=checksum,
        observed_duration_ms=observed_duration_ms,
        alignment_confidence=alignment_confidence,
        private_storage_upload_verified=True,
    )


def real_canary_satisfies_beta_replay_proof(
    result: RealCurrentPatchRenderCanaryResult,
) -> bool:
    return (
        result.status == "passed"
        and result.environment_family != SUPPORTED_ENVIRONMENT_FAMILY
        and result.private_storage_upload_verified
        and result.upload_plan is not None
        and result.metric_sample is not None
        and render_job_metric_sample_satisfies_beta_replay_proof(result.metric_sample)
    )


def render_job_metric_sample_satisfies_beta_replay_proof(sample: RenderJobMetricSample) -> bool:
    return (
        sample.sample_source == "real_current_patch_canary"
        and sample.environment_family != SUPPORTED_ENVIRONMENT_FAMILY
        and sample.status == "completed"
        and sample.selected_window_only
        and sample.private_storage_verified
        and not sample.fallback_video_used
    )


def build_render_canary_monitoring_artifact(
    samples: Iterable[RenderJobMetricSample],
    *,
    observed_at: datetime,
    patch_line: str = CURRENT_PATCH_LINE,
    client_version: str = CURRENT_PATCH_LINE,
    environment_family: str = REAL_RENDER_ENVIRONMENT_FAMILY,
) -> RenderCanaryMonitoringArtifact:
    scoped_samples = tuple(
        sample
        for sample in samples
        if sample.patch_line == patch_line
        and sample.client_version == client_version
        and sample.environment_family == environment_family
    )
    success_metric = _single_metric_or_none(build_render_success_rate_metrics(scoped_samples))
    queue_metric = _single_metric_or_none(
        build_render_queue_age_metrics(scoped_samples, observed_at=observed_at)
    )
    alignment_metric = _single_metric_or_none(build_alignment_confidence_metrics(scoped_samples))
    failure_code_distribution: dict[str, int] = {}
    render_wall_clock_seconds = 0.0
    clip_seconds = 0.0
    for sample in scoped_samples:
        if sample.failure_code is not None:
            failure_code_distribution[sample.failure_code.value] = (
                failure_code_distribution.get(sample.failure_code.value, 0) + 1
            )
        if sample.render_wall_clock_seconds is not None:
            render_wall_clock_seconds += sample.render_wall_clock_seconds
            if sample.clip_duration_seconds is not None:
                clip_seconds += sample.clip_duration_seconds

    sample_count = len(scoped_samples)
    real_sample_count = sum(
        1 for sample in scoped_samples if sample.sample_source == "real_current_patch_canary"
    )
    mock_sample_count = sum(
        1 for sample in scoped_samples if sample.sample_source == "mock_contract_fixture"
    )
    fallback_count = sum(1 for sample in scoped_samples if sample.fallback_video_used)
    private_storage_verified_samples = sum(
        1 for sample in scoped_samples if sample.private_storage_verified
    )

    return RenderCanaryMonitoringArtifact(
        observed_at=observed_at,
        patch_line=patch_line,
        client_version=client_version,
        environment_family=environment_family,
        artifact_source=(
            "real_canary_job_samples"
            if real_sample_count > 0 and real_sample_count >= mock_sample_count
            else "mock_contract_fixture_samples"
        ),
        sample_count=sample_count,
        real_canary_sample_count=real_sample_count,
        mock_sample_count=mock_sample_count,
        sample_sources=tuple(sorted({sample.sample_source for sample in scoped_samples})),
        render_success_rate_by_patch_environment=success_metric,
        median_render_queue_age_seconds=(
            queue_metric.median_queue_age_seconds if queue_metric is not None else None
        ),
        render_alignment_confidence_distribution=alignment_metric,
        failure_code_distribution=failure_code_distribution,
        fallback_video_rate=(fallback_count / sample_count if sample_count else 0.0),
        render_wall_clock_seconds_per_clip_second=(
            render_wall_clock_seconds / clip_seconds if clip_seconds else None
        ),
        private_storage_verified_samples=private_storage_verified_samples,
        beta_replay_proof_ready=any(
            render_job_metric_sample_satisfies_beta_replay_proof(sample)
            for sample in scoped_samples
        ),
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


def _redact_log_value(value: str) -> str:
    redacted_value = value
    for pattern in FORBIDDEN_LOG_PATTERNS:
        redacted_value = pattern.sub("[redacted]", redacted_value)
    return redacted_value


def _single_metric_or_none[MetricT](metrics: tuple[MetricT, ...]) -> MetricT | None:
    return metrics[0] if metrics else None


def _format_real_render_command(
    command: Sequence[str],
    *,
    replay_input_path: Path,
    rendered_output_path: Path,
    selected_window_start_ms: int,
    selected_window_end_ms: int,
    target_participant_puuid: str,
) -> tuple[str, ...]:
    return tuple(
        arg.format(
            replay_input_path=str(replay_input_path),
            rendered_output_path=str(rendered_output_path),
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            target_participant_puuid=target_participant_puuid,
        )
        for arg in command
    )


def _require_real_render_environment(environment_family: str) -> None:
    if environment_family == SUPPORTED_ENVIRONMENT_FAMILY:
        raise ValueError("mock_replay_control cannot satisfy real current-patch canary proof")
    _portable_ref(environment_family, field_name="environment_family")


def _failed_real_canary_result(
    *,
    job_id: str,
    patch_line: str,
    client_version: str,
    environment_family: str,
    render_profile_id: str,
    selected_window_start_ms: int,
    selected_window_end_ms: int,
    failure_code: RenderFailureCode,
    control_plan: SelectedWindowRenderControlPlan | None = None,
    upload_plan: RenderedOutputUploadPlan | None = None,
    output_byte_size: int | None = None,
    output_checksum_sha256: str | None = None,
    observed_duration_ms: int | None = None,
    alignment_confidence: float | None = None,
) -> RealCurrentPatchRenderCanaryResult:
    failure_report = build_render_failure_report(failure_code)
    return RealCurrentPatchRenderCanaryResult(
        job_id=job_id,
        status="failed",
        render_job_status=failure_report.render_job_status,
        patch_line=patch_line,
        client_version=client_version,
        environment_family=environment_family,
        render_profile_id=render_profile_id,
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
        failure_code=failure_code,
        control_plan=control_plan,
        upload_plan=upload_plan,
        output_byte_size=output_byte_size,
        output_checksum_sha256=output_checksum_sha256,
        observed_duration_ms=observed_duration_ms,
        alignment_confidence=alignment_confidence,
    )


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
