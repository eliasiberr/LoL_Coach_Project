"""Render status and worker-lease contract helpers for selected-window replay VOD."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from hashlib import sha256
from typing import Final

from app.active_match_lockout import (
    ActiveMatchLockoutError,
    assert_post_game_source_session,
)
from app.replay_contract import (
    REPLAY_RENDER_JOB_STATES,
    STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS,
    assert_state_transition,
)
from app.tenant import TenantIsolationError, TenantScope, assert_tenant_match

DEFAULT_RENDER_LEASE_TTL_SECONDS: Final[int] = 120
MAX_RENDER_LEASE_TTL_SECONDS: Final[int] = 120
LEASEABLE_RENDER_JOB_STATES: Final[frozenset[str]] = frozenset({"queued"})
PORTABLE_WORKER_BINDING_KIND: Final[str] = "portable_render_worker"
PRIVATE_BETA_RENDER_PROFILE_ID: Final[str] = "current_patch_720p30"
PRIVATE_BETA_CLIENT_VERSION: Final[str] = "current_patch"
PRIVATE_BETA_MAX_RENDER_CONCURRENCY: Final[int] = 2
PRIVATE_BETA_DEFAULT_RENDER_CONCURRENCY: Final[int] = 2
RENDERED_OUTPUT_STORAGE_BUCKET: Final[str] = "rendered-assets"
RENDERED_OUTPUT_CONTENT_TYPES: Final[dict[str, str]] = {
    "video/webm": "webm",
    "video/mp4": "mp4",
}


class RenderWorkerHealth(StrEnum):
    READY = "ready"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


class RenderLeasePhase(StrEnum):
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


class RenderFallbackOption(StrEnum):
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


REQUIRED_RENDER_FAILURE_CODES: Final[tuple[RenderFailureCode, ...]] = tuple(RenderFailureCode)
_INPUT_FAILURE_CODES: Final[frozenset[RenderFailureCode]] = frozenset(
    {
        RenderFailureCode.INVALID_REPLAY,
        RenderFailureCode.REPLAY_HASH_MISMATCH,
        RenderFailureCode.REPLAY_UPLOAD_INCOMPLETE,
        RenderFailureCode.REPLAY_METADATA_UNREADABLE,
        RenderFailureCode.MATCH_LINK_FAILED,
        RenderFailureCode.TARGET_PARTICIPANT_NOT_FOUND,
    }
)
_ENVIRONMENT_FAILURE_CODES: Final[frozenset[RenderFailureCode]] = frozenset(
    {
        RenderFailureCode.UNSUPPORTED_PATCH,
        RenderFailureCode.PATCH_ENVIRONMENT_MISSING,
        RenderFailureCode.CLIENT_INSTALL_UNAVAILABLE,
        RenderFailureCode.CLIENT_AUTH_REQUIRED,
        RenderFailureCode.CLIENT_TERMS_OR_UPDATE_BLOCKED,
        RenderFailureCode.ANTI_CHEAT_OR_POLICY_BLOCKED,
    }
)
_RETRYABLE_RENDER_FAILURE_CODES: Final[frozenset[RenderFailureCode]] = frozenset(
    {
        RenderFailureCode.CLIENT_LAUNCH_FAILED,
        RenderFailureCode.CLIENT_UPDATE_IN_PROGRESS,
        RenderFailureCode.REPLAY_API_DISABLED,
        RenderFailureCode.REPLAY_API_UNAVAILABLE,
        RenderFailureCode.REPLAY_API_SCHEMA_CHANGED,
        RenderFailureCode.REPLAY_LOAD_FAILED,
        RenderFailureCode.REPLAY_SEEK_FAILED,
        RenderFailureCode.RECORDING_START_FAILED,
        RenderFailureCode.RECORDING_POLL_TIMEOUT,
        RenderFailureCode.RECORDING_OUTPUT_MISSING,
        RenderFailureCode.RECORDING_CODEC_UNSUPPORTED,
        RenderFailureCode.RENDER_OUTPUT_CORRUPT,
        RenderFailureCode.UPLOAD_FAILED,
        RenderFailureCode.CHECKSUM_MISMATCH,
        RenderFailureCode.WORKER_PREEMPTED,
        RenderFailureCode.WORKER_UNHEALTHY,
    }
)
_FINAL_RENDER_FAILURE_CODES: Final[frozenset[RenderFailureCode]] = frozenset(
    {
        RenderFailureCode.RENDER_OUTPUT_TOO_LARGE,
        RenderFailureCode.BUDGET_EXCEEDED,
    }
)
PREFLIGHT_FAILURE_CODE_BY_REASON: Final[dict[str, RenderFailureCode]] = {
    "render_worker_not_ready": RenderFailureCode.WORKER_UNHEALTHY,
    "replay_control_disabled": RenderFailureCode.REPLAY_API_DISABLED,
    "replay_api_unreachable": RenderFailureCode.REPLAY_API_UNAVAILABLE,
    "replay_api_schema_changed": RenderFailureCode.REPLAY_API_SCHEMA_CHANGED,
    "recording_path_not_writable": RenderFailureCode.RECORDING_OUTPUT_MISSING,
}


class RenderLeaseState(StrEnum):
    NOT_LEASED = "not_leased"
    LEASED = "leased"
    HEARTBEAT_RECEIVED = "heartbeat_received"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class RenderStatusContractError(ValueError):
    def __init__(
        self,
        *,
        error_code: str,
        reason: str,
        blocked_resource: str,
    ) -> None:
        super().__init__(reason)
        self.error_code = error_code
        self.reason = reason
        self.blocked_resource = blocked_resource

    def as_error_detail(self) -> dict[str, str]:
        return {
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_resource": self.blocked_resource,
        }


@dataclass(frozen=True, slots=True)
class RenderProfileContract:
    profile_id: str
    width_px: int
    height_px: int
    frame_rate_fps: int
    primary_container: str
    audio_enabled: bool
    selected_window_only: bool
    full_game_rendering_allowed: bool
    multi_window_bundle_allowed: bool
    old_patch_archive_allowed: bool
    public_sla_promise_allowed: bool
    mp4_policy: str
    replay_api_local_only: bool
    rofl_cloud_decoder_available: bool

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class RenderPrivateBetaNotice:
    title: str
    body: str
    processing_time_copy: str
    failure_copy: str
    fallback_video_copy: str
    public_sla_promise_allowed: bool = False
    instant_processing_promised: bool = False

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class PrivateBetaRenderCanaryEligibility:
    eligible: bool
    status: str
    blocking_reasons: tuple[str, ...]
    compatible_worker_refs: tuple[str, ...]
    active_render_jobs: int
    hard_concurrency_cap: int
    capacity_available: bool
    review_unit_state: str
    review_unit_action: str
    fallback_options: tuple[RenderFallbackOption, ...]
    riot_policy_reviewed: bool
    account_session_model_verified: bool
    host_runtime_ready: bool
    replay_api_ready: bool
    codec_storage_ready: bool
    credit_consumption_allowed: bool = False
    review_unit_consumed: bool = False
    fallback_video_allowed: bool = True
    timeline_only_allowed: bool = True
    ordinary_ci_blocked: bool = False
    post_game_only: bool = True
    selected_window_only: bool = True
    full_game_rendering_allowed: bool = False
    native_capture_required: bool = False
    public_sla_promise_allowed: bool = False
    billing_decision_allowed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["compatible_worker_refs"] = list(self.compatible_worker_refs)
        payload["blocking_reasons"] = list(self.blocking_reasons)
        payload["fallback_options"] = [option.value for option in self.fallback_options]
        return payload


@dataclass(frozen=True, slots=True)
class RenderQueueAdmission:
    accepted_for_lease: bool
    queue_required: bool
    active_render_jobs: int
    queued_render_jobs: int
    max_concurrency: int
    queue_depth_after_admission: int
    saturated: bool
    metric_name: str = "render_queue_saturation"

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class RenderJobOrchestrationPlan:
    render_job_id: str
    source_session_id: str
    replay_asset_id: str
    review_window_id: str
    match_id: str
    target_participant_puuid: str
    status: str
    required_client_version: str
    render_profile_id: str
    selected_window_start_ms: int
    selected_window_end_ms: int
    queue_admission: RenderQueueAdmission | None
    planned_transitions: tuple[str, ...]
    lease_preview_allowed: bool
    fallback_options: tuple[RenderFallbackOption, ...]
    tenant_filters: dict[str, str]
    retrieval_allowed: bool
    signed_url_allowed: bool
    evidence_writes_allowed: bool
    model_context_allowed: bool
    patch_client_compatibility: RenderPatchClientCompatibility | None = None
    post_game_only: bool = True
    selected_window_only: bool = True
    billing_decision_allowed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "render_job_id": self.render_job_id,
            "source_session_id": self.source_session_id,
            "replay_asset_id": self.replay_asset_id,
            "review_window_id": self.review_window_id,
            "match_id": self.match_id,
            "target_participant_puuid": self.target_participant_puuid,
            "status": self.status,
            "required_client_version": self.required_client_version,
            "render_profile_id": self.render_profile_id,
            "selected_window_start_ms": self.selected_window_start_ms,
            "selected_window_end_ms": self.selected_window_end_ms,
            "queue_admission": (
                self.queue_admission.as_dict() if self.queue_admission is not None else None
            ),
            "planned_transitions": list(self.planned_transitions),
            "lease_preview_allowed": self.lease_preview_allowed,
            "fallback_options": [option.value for option in self.fallback_options],
            "tenant_filters": self.tenant_filters,
            "retrieval_allowed": self.retrieval_allowed,
            "signed_url_allowed": self.signed_url_allowed,
            "evidence_writes_allowed": self.evidence_writes_allowed,
            "model_context_allowed": self.model_context_allowed,
            "patch_client_compatibility": (
                self.patch_client_compatibility.as_dict()
                if self.patch_client_compatibility is not None
                else None
            ),
            "post_game_only": self.post_game_only,
            "selected_window_only": self.selected_window_only,
            "billing_decision_allowed": self.billing_decision_allowed,
            "secrets_exposed": self.secrets_exposed,
        }


@dataclass(frozen=True, slots=True)
class RenderWorkerPoolPlan:
    pool_id: str
    source_session_id: str
    environment_family: str
    active_environment_ref: str
    required_client_version: str
    render_profile_id: str
    worker_count: int
    ready_worker_count: int
    degraded_worker_count: int
    unavailable_worker_count: int
    selected_worker_refs: tuple[str, ...]
    max_pool_concurrency: int
    hard_concurrency_cap: int
    active_render_jobs: int
    queued_render_jobs: int
    queue_admission: RenderQueueAdmission | None
    status: str
    lease_preview_allowed: bool
    fallback_options: tuple[RenderFallbackOption, ...]
    tenant_filters: dict[str, str]
    patch_client_compatibility: RenderPatchClientCompatibility | None = None
    post_game_only: bool = True
    selected_window_only: bool = True
    single_environment_active: bool = True
    local_path_required: bool = False
    billing_decision_allowed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "pool_id": self.pool_id,
            "source_session_id": self.source_session_id,
            "environment_family": self.environment_family,
            "active_environment_ref": self.active_environment_ref,
            "required_client_version": self.required_client_version,
            "render_profile_id": self.render_profile_id,
            "worker_count": self.worker_count,
            "ready_worker_count": self.ready_worker_count,
            "degraded_worker_count": self.degraded_worker_count,
            "unavailable_worker_count": self.unavailable_worker_count,
            "selected_worker_refs": list(self.selected_worker_refs),
            "max_pool_concurrency": self.max_pool_concurrency,
            "hard_concurrency_cap": self.hard_concurrency_cap,
            "active_render_jobs": self.active_render_jobs,
            "queued_render_jobs": self.queued_render_jobs,
            "queue_admission": (
                self.queue_admission.as_dict() if self.queue_admission is not None else None
            ),
            "status": self.status,
            "lease_preview_allowed": self.lease_preview_allowed,
            "fallback_options": [option.value for option in self.fallback_options],
            "tenant_filters": self.tenant_filters,
            "patch_client_compatibility": (
                self.patch_client_compatibility.as_dict()
                if self.patch_client_compatibility is not None
                else None
            ),
            "post_game_only": self.post_game_only,
            "selected_window_only": self.selected_window_only,
            "single_environment_active": self.single_environment_active,
            "local_path_required": self.local_path_required,
            "billing_decision_allowed": self.billing_decision_allowed,
            "secrets_exposed": self.secrets_exposed,
        }


@dataclass(frozen=True, slots=True)
class RenderWorkerCapabilities:
    worker_id_ref: str
    environment_family: str
    supported_client_versions: tuple[str, ...]
    supported_profiles: tuple[str, ...]
    max_concurrency: int
    health: RenderWorkerHealth
    replay_control_enabled: bool
    replay_api_reachable: bool
    replay_api_schema_compatible: bool

    @property
    def preflight_ready(self) -> bool:
        return (
            self.replay_control_enabled
            and self.replay_api_reachable
            and self.replay_api_schema_compatible
        )

    @property
    def preflight_not_ready_reasons(self) -> tuple[str, ...]:
        reasons: list[str] = []
        if self.health != RenderWorkerHealth.READY:
            reasons.append("render_worker_not_ready")
        if not self.replay_control_enabled:
            reasons.append("replay_control_disabled")
        if not self.replay_api_reachable:
            reasons.append("replay_api_unreachable")
        if not self.replay_api_schema_compatible:
            reasons.append("replay_api_schema_changed")
        return tuple(reasons)

    @property
    def preflight_failure_code(self) -> RenderFailureCode | None:
        if not self.preflight_not_ready_reasons:
            return None
        return PREFLIGHT_FAILURE_CODE_BY_REASON[self.preflight_not_ready_reasons[0]]

    def can_accept_lease_for(
        self,
        *,
        required_client_version: str,
        render_profile_id: str,
    ) -> bool:
        return (
            self.health == RenderWorkerHealth.READY
            and self.preflight_ready
            and required_client_version in self.supported_client_versions
            and render_profile_id in self.supported_profiles
        )

    def as_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["health"] = self.health.value
        payload["host_binding_kind"] = PORTABLE_WORKER_BINDING_KIND
        payload["local_path_required"] = False
        payload["secrets_exposed"] = False
        payload["hard_concurrency_cap"] = PRIVATE_BETA_MAX_RENDER_CONCURRENCY
        payload["preflight_not_ready_reasons"] = list(self.preflight_not_ready_reasons)
        payload["preflight_failure_code"] = (
            self.preflight_failure_code.value if self.preflight_failure_code is not None else None
        )
        return payload


@dataclass(frozen=True, slots=True)
class RenderPatchClientCompatibility:
    required_client_version: str
    render_profile_id: str
    environment_family: str
    compatible: bool
    status: str
    blocked_reason: str | None
    compatible_worker_refs: tuple[str, ...]
    incompatible_worker_refs: tuple[str, ...]
    preflight_blocked_worker_refs: tuple[str, ...]
    worker_failure_codes: dict[str, str]
    fallback_options: tuple[RenderFallbackOption, ...]
    current_patch_only: bool = True
    old_patch_archive_allowed: bool = False
    selected_window_only: bool = True
    public_sla_promise_allowed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "required_client_version": self.required_client_version,
            "render_profile_id": self.render_profile_id,
            "environment_family": self.environment_family,
            "compatible": self.compatible,
            "status": self.status,
            "blocked_reason": self.blocked_reason,
            "compatible_worker_refs": list(self.compatible_worker_refs),
            "incompatible_worker_refs": list(self.incompatible_worker_refs),
            "preflight_blocked_worker_refs": list(self.preflight_blocked_worker_refs),
            "worker_failure_codes": self.worker_failure_codes,
            "fallback_options": [option.value for option in self.fallback_options],
            "current_patch_only": self.current_patch_only,
            "old_patch_archive_allowed": self.old_patch_archive_allowed,
            "selected_window_only": self.selected_window_only,
            "public_sla_promise_allowed": self.public_sla_promise_allowed,
            "secrets_exposed": self.secrets_exposed,
        }


@dataclass(frozen=True, slots=True)
class L3BReviewOutcomePolicy:
    outcome: str
    completed_partial: bool
    limited_data: bool
    needs_more_context: bool
    usable_review_available: bool
    user_acceptance_required: bool
    review_unit_consumed: bool
    review_unit_restored: bool
    refund_required: bool
    memory_eligible: bool
    mistake_occurrence_written: bool
    next_actions: tuple[str, ...]
    post_game_only: bool = True
    selected_window_only: bool = True
    billing_decision_allowed: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class PatchRolloverRenderGate:
    gate_id: str
    current_patch_successful: bool
    old_replay_status: str
    public_expansion_allowed: bool
    review_unit_restored: bool
    fallback_options: tuple[RenderFallbackOption, ...]
    failure_code: RenderFailureCode | None
    reason_code: str
    post_game_only: bool = True
    selected_window_only: bool = True
    full_game_rendering_allowed: bool = False
    public_sla_promise_allowed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["failure_code"] = self.failure_code.value if self.failure_code is not None else None
        payload["fallback_options"] = [option.value for option in self.fallback_options]
        return payload


@dataclass(frozen=True, slots=True)
class RenderReplayControlReadiness:
    source_session_id: str
    worker_id_ref: str
    environment_family: str
    required_client_version: str
    render_profile_id: str
    recording_path_ref: str
    ready: bool
    status: str
    blocked_reason: str | None
    failure_code: RenderFailureCode | None
    not_ready_reasons: tuple[str, ...]
    replay_control_enabled: bool
    replay_api_reachable: bool
    replay_api_schema_compatible: bool
    recording_path_writable: bool
    patch_client_compatibility: RenderPatchClientCompatibility | None
    fallback_options: tuple[RenderFallbackOption, ...]
    tenant_filters: dict[str, str]
    post_game_only: bool = True
    selected_window_only: bool = True
    lease_preview_allowed: bool = False
    evidence_writes_allowed: bool = False
    billing_decision_allowed: bool = False
    local_path_exposed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "source_session_id": self.source_session_id,
            "worker_id_ref": self.worker_id_ref,
            "environment_family": self.environment_family,
            "required_client_version": self.required_client_version,
            "render_profile_id": self.render_profile_id,
            "recording_path_ref": self.recording_path_ref,
            "ready": self.ready,
            "status": self.status,
            "blocked_reason": self.blocked_reason,
            "failure_code": self.failure_code.value if self.failure_code is not None else None,
            "not_ready_reasons": list(self.not_ready_reasons),
            "replay_control_enabled": self.replay_control_enabled,
            "replay_api_reachable": self.replay_api_reachable,
            "replay_api_schema_compatible": self.replay_api_schema_compatible,
            "recording_path_writable": self.recording_path_writable,
            "patch_client_compatibility": (
                self.patch_client_compatibility.as_dict()
                if self.patch_client_compatibility is not None
                else None
            ),
            "fallback_options": [option.value for option in self.fallback_options],
            "tenant_filters": self.tenant_filters,
            "post_game_only": self.post_game_only,
            "selected_window_only": self.selected_window_only,
            "lease_preview_allowed": self.lease_preview_allowed,
            "evidence_writes_allowed": self.evidence_writes_allowed,
            "billing_decision_allowed": self.billing_decision_allowed,
            "local_path_exposed": self.local_path_exposed,
            "secrets_exposed": self.secrets_exposed,
        }


@dataclass(frozen=True, slots=True)
class RenderSelectedWindowControlPlan:
    render_job_id: str
    lease_id: str
    source_session_id: str
    replay_asset_id: str
    review_window_id: str
    target_participant_puuid: str
    input_replay_object_ref: str
    output_recording_ref: str
    selected_window_start_ms: int
    selected_window_end_ms: int
    capture_duration_ms: int
    status: str
    blocked_reason: str | None
    replay_control_operations: tuple[str, ...]
    planned_phases: tuple[RenderLeasePhase, ...]
    readiness: RenderReplayControlReadiness
    fallback_options: tuple[RenderFallbackOption, ...]
    tenant_filters: dict[str, str]
    retrieval_allowed: bool
    signed_url_allowed: bool
    recording_allowed: bool
    evidence_writes_allowed: bool
    model_context_allowed: bool
    post_game_only: bool = True
    server_side_only: bool = True
    selected_window_only: bool = True
    full_game_rendering_allowed: bool = False
    live_client_control_allowed: bool = False
    native_capture_required: bool = False
    user_local_recording_required: bool = False
    local_path_exposed: bool = False
    billing_decision_allowed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "render_job_id": self.render_job_id,
            "lease_id": self.lease_id,
            "source_session_id": self.source_session_id,
            "replay_asset_id": self.replay_asset_id,
            "review_window_id": self.review_window_id,
            "target_participant_puuid": self.target_participant_puuid,
            "input_replay_object_ref": self.input_replay_object_ref,
            "output_recording_ref": self.output_recording_ref,
            "selected_window_start_ms": self.selected_window_start_ms,
            "selected_window_end_ms": self.selected_window_end_ms,
            "capture_duration_ms": self.capture_duration_ms,
            "status": self.status,
            "blocked_reason": self.blocked_reason,
            "replay_control_operations": list(self.replay_control_operations),
            "planned_phases": [phase.value for phase in self.planned_phases],
            "readiness": self.readiness.as_dict(),
            "fallback_options": [option.value for option in self.fallback_options],
            "tenant_filters": self.tenant_filters,
            "retrieval_allowed": self.retrieval_allowed,
            "signed_url_allowed": self.signed_url_allowed,
            "recording_allowed": self.recording_allowed,
            "evidence_writes_allowed": self.evidence_writes_allowed,
            "model_context_allowed": self.model_context_allowed,
            "post_game_only": self.post_game_only,
            "server_side_only": self.server_side_only,
            "selected_window_only": self.selected_window_only,
            "full_game_rendering_allowed": self.full_game_rendering_allowed,
            "live_client_control_allowed": self.live_client_control_allowed,
            "native_capture_required": self.native_capture_required,
            "user_local_recording_required": self.user_local_recording_required,
            "local_path_exposed": self.local_path_exposed,
            "billing_decision_allowed": self.billing_decision_allowed,
            "secrets_exposed": self.secrets_exposed,
        }


@dataclass(frozen=True, slots=True)
class RenderedReplayOutputUploadPlan:
    render_job_id: str
    lease_id: str
    source_session_id: str
    replay_asset_id: str
    review_window_id: str
    vod_asset_id: str
    target_participant_puuid: str
    rendered_output_object_ref: str
    upload_intent_ref: str
    storage_bucket: str
    storage_privacy_class: str
    content_type: str
    container: str
    byte_size: int
    checksum_sha256: str
    selected_window_start_ms: int
    selected_window_end_ms: int
    status: str
    blocked_reason: str | None
    upload_operations: tuple[str, ...]
    planned_phases: tuple[RenderLeasePhase, ...]
    readiness: RenderReplayControlReadiness
    fallback_options: tuple[RenderFallbackOption, ...]
    tenant_filters: dict[str, str]
    retrieval_allowed: bool
    signed_url_allowed: bool
    upload_allowed: bool
    private_storage_write_allowed: bool
    checksum_verification_required: bool
    post_game_only: bool = True
    server_side_only: bool = True
    selected_window_only: bool = True
    private_by_default: bool = True
    public_acl_allowed: bool = False
    share_link_allowed: bool = False
    evidence_writes_allowed: bool = False
    model_context_allowed: bool = False
    signed_put_url_exposed: bool = False
    local_path_exposed: bool = False
    billing_decision_allowed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "render_job_id": self.render_job_id,
            "lease_id": self.lease_id,
            "source_session_id": self.source_session_id,
            "replay_asset_id": self.replay_asset_id,
            "review_window_id": self.review_window_id,
            "vod_asset_id": self.vod_asset_id,
            "target_participant_puuid": self.target_participant_puuid,
            "rendered_output_object_ref": self.rendered_output_object_ref,
            "upload_intent_ref": self.upload_intent_ref,
            "storage_bucket": self.storage_bucket,
            "storage_privacy_class": self.storage_privacy_class,
            "content_type": self.content_type,
            "container": self.container,
            "byte_size": self.byte_size,
            "checksum_sha256": self.checksum_sha256,
            "selected_window_start_ms": self.selected_window_start_ms,
            "selected_window_end_ms": self.selected_window_end_ms,
            "status": self.status,
            "blocked_reason": self.blocked_reason,
            "upload_operations": list(self.upload_operations),
            "planned_phases": [phase.value for phase in self.planned_phases],
            "readiness": self.readiness.as_dict(),
            "fallback_options": [option.value for option in self.fallback_options],
            "tenant_filters": self.tenant_filters,
            "retrieval_allowed": self.retrieval_allowed,
            "signed_url_allowed": self.signed_url_allowed,
            "upload_allowed": self.upload_allowed,
            "private_storage_write_allowed": self.private_storage_write_allowed,
            "checksum_verification_required": self.checksum_verification_required,
            "post_game_only": self.post_game_only,
            "server_side_only": self.server_side_only,
            "selected_window_only": self.selected_window_only,
            "private_by_default": self.private_by_default,
            "public_acl_allowed": self.public_acl_allowed,
            "share_link_allowed": self.share_link_allowed,
            "evidence_writes_allowed": self.evidence_writes_allowed,
            "model_context_allowed": self.model_context_allowed,
            "signed_put_url_exposed": self.signed_put_url_exposed,
            "local_path_exposed": self.local_path_exposed,
            "billing_decision_allowed": self.billing_decision_allowed,
            "secrets_exposed": self.secrets_exposed,
        }


@dataclass(frozen=True, slots=True)
class RenderLeasePreview:
    render_job_id: str
    accepted: bool
    lease_id: str | None
    status: str
    worker_lease_state: RenderLeaseState
    expires_at: datetime | None
    lease_ttl_seconds: int
    blocked_reason: str | None
    failure_code: RenderFailureCode | None
    preflight_not_ready_reasons: tuple[str, ...]
    retry_on_different_worker: bool
    fallback_options: tuple[RenderFallbackOption, ...]
    post_game_only: bool = True
    billing_decision_allowed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "render_job_id": self.render_job_id,
            "accepted": self.accepted,
            "lease_id": self.lease_id,
            "status": self.status,
            "worker_lease_state": self.worker_lease_state.value,
            "expires_at": self.expires_at.isoformat() if self.expires_at is not None else None,
            "lease_ttl_seconds": self.lease_ttl_seconds,
            "blocked_reason": self.blocked_reason,
            "failure_code": self.failure_code.value if self.failure_code is not None else None,
            "preflight_not_ready_reasons": list(self.preflight_not_ready_reasons),
            "retry_on_different_worker": self.retry_on_different_worker,
            "fallback_options": [option.value for option in self.fallback_options],
            "post_game_only": self.post_game_only,
            "billing_decision_allowed": self.billing_decision_allowed,
            "secrets_exposed": self.secrets_exposed,
        }


@dataclass(frozen=True, slots=True)
class RenderHeartbeatReceipt:
    render_job_id: str
    lease_id: str
    phase: RenderLeasePhase
    status: str
    worker_lease_state: RenderLeaseState
    emitted_at: datetime
    lease_expires_at: datetime
    post_game_only: bool = True
    evidence_writes_allowed: bool = True
    billing_decision_allowed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "render_job_id": self.render_job_id,
            "lease_id": self.lease_id,
            "phase": self.phase.value,
            "status": self.status,
            "worker_lease_state": self.worker_lease_state.value,
            "emitted_at": self.emitted_at.isoformat(),
            "lease_expires_at": self.lease_expires_at.isoformat(),
            "post_game_only": self.post_game_only,
            "evidence_writes_allowed": self.evidence_writes_allowed,
            "billing_decision_allowed": self.billing_decision_allowed,
            "secrets_exposed": self.secrets_exposed,
        }


@dataclass(frozen=True, slots=True)
class RenderStatusSnapshot:
    render_job_id: str
    status: str
    worker_lease_state: RenderLeaseState
    retrieval_allowed: bool
    signed_url_allowed: bool
    evidence_writes_allowed: bool
    model_context_allowed: bool
    source_deleted_at: datetime | None
    lease_expires_at: datetime | None
    phase_heartbeat_at: datetime | None
    post_game_only: bool = True
    billing_decision_allowed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "render_job_id": self.render_job_id,
            "status": self.status,
            "worker_lease_state": self.worker_lease_state.value,
            "retrieval_allowed": self.retrieval_allowed,
            "signed_url_allowed": self.signed_url_allowed,
            "evidence_writes_allowed": self.evidence_writes_allowed,
            "model_context_allowed": self.model_context_allowed,
            "source_deleted_at": (
                self.source_deleted_at.isoformat() if self.source_deleted_at is not None else None
            ),
            "lease_expires_at": (
                self.lease_expires_at.isoformat() if self.lease_expires_at is not None else None
            ),
            "phase_heartbeat_at": (
                self.phase_heartbeat_at.isoformat() if self.phase_heartbeat_at is not None else None
            ),
            "post_game_only": self.post_game_only,
            "billing_decision_allowed": self.billing_decision_allowed,
            "secrets_exposed": self.secrets_exposed,
        }


@dataclass(frozen=True, slots=True)
class RenderFailureMessageMapping:
    failure_code: RenderFailureCode
    render_job_status: str
    title: str
    message: str
    next_actions: tuple[str, ...]
    fallback_options: tuple[RenderFallbackOption, ...]
    retry_allowed: bool
    wait_for_capacity_allowed: bool
    timeline_only_allowed: bool
    fallback_video_allowed: bool
    delete_source_allowed: bool
    review_unit_consumed: bool
    review_unit_restored: bool
    vod_evidence_available: bool
    evidence_writes_allowed: bool = False
    model_context_allowed: bool = False
    post_game_only: bool = True
    selected_window_only: bool = True
    billing_decision_allowed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "failure_code": self.failure_code.value,
            "render_job_status": self.render_job_status,
            "title": self.title,
            "message": self.message,
            "next_actions": list(self.next_actions),
            "fallback_options": [option.value for option in self.fallback_options],
            "retry_allowed": self.retry_allowed,
            "wait_for_capacity_allowed": self.wait_for_capacity_allowed,
            "timeline_only_allowed": self.timeline_only_allowed,
            "fallback_video_allowed": self.fallback_video_allowed,
            "delete_source_allowed": self.delete_source_allowed,
            "review_unit_consumed": self.review_unit_consumed,
            "review_unit_restored": self.review_unit_restored,
            "vod_evidence_available": self.vod_evidence_available,
            "evidence_writes_allowed": self.evidence_writes_allowed,
            "model_context_allowed": self.model_context_allowed,
            "post_game_only": self.post_game_only,
            "selected_window_only": self.selected_window_only,
            "billing_decision_allowed": self.billing_decision_allowed,
            "secrets_exposed": self.secrets_exposed,
        }


@dataclass(frozen=True, slots=True)
class RenderWorkerLifecycleEvent:
    event_type: str
    render_job_id: str
    lease_id: str | None
    worker_id_ref: str
    phase: RenderLeasePhase | None
    status: str
    worker_lease_state: RenderLeaseState
    sequence: int
    emitted_at: datetime
    lease_expires_at: datetime | None
    tenant_filters: dict[str, str]
    retrieval_allowed: bool
    signed_url_allowed: bool
    evidence_writes_allowed: bool
    model_context_allowed: bool = False
    post_game_only: bool = True
    selected_window_only: bool = True
    billing_decision_allowed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "event_type": self.event_type,
            "render_job_id": self.render_job_id,
            "lease_id": self.lease_id,
            "worker_id_ref": self.worker_id_ref,
            "phase": self.phase.value if self.phase is not None else None,
            "status": self.status,
            "worker_lease_state": self.worker_lease_state.value,
            "sequence": self.sequence,
            "emitted_at": self.emitted_at.isoformat(),
            "lease_expires_at": (
                self.lease_expires_at.isoformat() if self.lease_expires_at is not None else None
            ),
            "tenant_filters": self.tenant_filters,
            "retrieval_allowed": self.retrieval_allowed,
            "signed_url_allowed": self.signed_url_allowed,
            "evidence_writes_allowed": self.evidence_writes_allowed,
            "model_context_allowed": self.model_context_allowed,
            "post_game_only": self.post_game_only,
            "selected_window_only": self.selected_window_only,
            "billing_decision_allowed": self.billing_decision_allowed,
            "secrets_exposed": self.secrets_exposed,
        }


@dataclass(frozen=True, slots=True)
class RenderWorkerLifecyclePreview:
    render_job_id: str
    source_session_id: str
    worker_id_ref: str
    status: str
    blocked_reason: str | None
    capabilities: RenderWorkerCapabilities
    lease: RenderLeasePreview
    heartbeat: RenderHeartbeatReceipt | None
    lease_expiry_snapshot: RenderStatusSnapshot
    events: tuple[RenderWorkerLifecycleEvent, ...]
    fallback_options: tuple[RenderFallbackOption, ...]
    tenant_filters: dict[str, str]
    retrieval_allowed: bool
    signed_url_allowed: bool
    evidence_writes_allowed: bool
    model_context_allowed: bool
    post_game_only: bool = True
    selected_window_only: bool = True
    live_surface_enabled: bool = False
    billing_decision_allowed: bool = False
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "render_job_id": self.render_job_id,
            "source_session_id": self.source_session_id,
            "worker_id_ref": self.worker_id_ref,
            "status": self.status,
            "blocked_reason": self.blocked_reason,
            "capabilities": self.capabilities.as_dict(),
            "lease": self.lease.as_dict(),
            "heartbeat": self.heartbeat.as_dict() if self.heartbeat is not None else None,
            "lease_expiry_snapshot": self.lease_expiry_snapshot.as_dict(),
            "events": [event.as_dict() for event in self.events],
            "fallback_options": [option.value for option in self.fallback_options],
            "tenant_filters": self.tenant_filters,
            "retrieval_allowed": self.retrieval_allowed,
            "signed_url_allowed": self.signed_url_allowed,
            "evidence_writes_allowed": self.evidence_writes_allowed,
            "model_context_allowed": self.model_context_allowed,
            "post_game_only": self.post_game_only,
            "selected_window_only": self.selected_window_only,
            "live_surface_enabled": self.live_surface_enabled,
            "billing_decision_allowed": self.billing_decision_allowed,
            "secrets_exposed": self.secrets_exposed,
        }


def register_render_worker_capabilities(
    *,
    worker_id_ref: str,
    environment_family: str,
    supported_client_versions: tuple[str, ...],
    supported_profiles: tuple[str, ...],
    max_concurrency: int,
    health: RenderWorkerHealth,
    replay_control_enabled: bool,
    replay_api_reachable: bool,
    replay_api_schema_compatible: bool,
) -> RenderWorkerCapabilities:
    return RenderWorkerCapabilities(
        worker_id_ref=_portable_ref(worker_id_ref, field_name="worker_id_ref"),
        environment_family=_portable_ref(environment_family, field_name="environment_family"),
        supported_client_versions=_non_empty_tuple(
            supported_client_versions,
            field_name="supported_client_versions",
        ),
        supported_profiles=_non_empty_tuple(supported_profiles, field_name="supported_profiles"),
        max_concurrency=_private_beta_concurrency(max_concurrency),
        health=health,
        replay_control_enabled=replay_control_enabled,
        replay_api_reachable=replay_api_reachable,
        replay_api_schema_compatible=replay_api_schema_compatible,
    )


def private_beta_render_profile() -> RenderProfileContract:
    return RenderProfileContract(
        profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        width_px=1280,
        height_px=720,
        frame_rate_fps=30,
        primary_container="webm",
        audio_enabled=False,
        selected_window_only=True,
        full_game_rendering_allowed=False,
        multi_window_bundle_allowed=False,
        old_patch_archive_allowed=False,
        public_sla_promise_allowed=False,
        mp4_policy="compatibility_required_only",
        replay_api_local_only=True,
        rofl_cloud_decoder_available=False,
    )


def private_beta_render_notice() -> RenderPrivateBetaNotice:
    return RenderPrivateBetaNotice(
        title="Replay rendering beta",
        body=(
            "Replay rendering is in private beta for one selected reviewed moment. "
            "The renderer plays a compatible post-game replay in a controlled render "
            "environment; a .rofl file is not decoded as cloud video."
        ),
        processing_time_copy=(
            "Processing may take a while when render capacity is full or the current "
            "patch environment is busy."
        ),
        failure_copy=(
            "If rendering fails for a technical reason, the review unit is restored "
            "and the Coach Card stays honest about missing visual evidence."
        ),
        fallback_video_copy=(
            "Fallback video upload is optional for the same selected window; you can "
            "also continue with a timeline-only review."
        ),
    )


def evaluate_private_beta_render_canary_eligibility(
    *,
    capabilities: tuple[RenderWorkerCapabilities, ...],
    riot_policy_reviewed: bool,
    account_session_model_verified: bool,
    host_runtime_ready: bool,
    replay_api_ready: bool,
    codec_storage_ready: bool,
    active_render_jobs: int,
) -> PrivateBetaRenderCanaryEligibility:
    if active_render_jobs < 0:
        raise RenderStatusContractError(
            error_code="invalid_render_capacity_count",
            reason="active render jobs must be zero or greater",
            blocked_resource="active_render_jobs",
        )
    if not capabilities:
        raise RenderStatusContractError(
            error_code="render_worker_pool_required",
            reason="private beta render canary eligibility requires worker capabilities",
            blocked_resource="render_worker_capabilities",
        )
    compatible_worker_refs = tuple(
        capability.worker_id_ref
        for capability in capabilities
        if capability.can_accept_lease_for(
            required_client_version=PRIVATE_BETA_CLIENT_VERSION,
            render_profile_id=PRIVATE_BETA_RENDER_PROFILE_ID,
        )
    )
    capacity_available = active_render_jobs < PRIVATE_BETA_MAX_RENDER_CONCURRENCY
    blockers: list[str] = []
    if not riot_policy_reviewed:
        blockers.append("riot_policy_not_reviewed")
    if not account_session_model_verified:
        blockers.append("account_session_model_not_verified")
    if not host_runtime_ready:
        blockers.append("host_runtime_not_ready")
    if not replay_api_ready:
        blockers.append("replay_api_not_ready")
    if not codec_storage_ready:
        blockers.append("codec_storage_not_ready")
    if not compatible_worker_refs:
        blockers.append("no_compatible_render_worker")
    if not capacity_available:
        blockers.append("capacity_unavailable")

    unique_blockers = tuple(dict.fromkeys(blockers))
    eligible = not unique_blockers
    return PrivateBetaRenderCanaryEligibility(
        eligible=eligible,
        status="eligible" if eligible else "not_ready",
        blocking_reasons=unique_blockers,
        compatible_worker_refs=compatible_worker_refs,
        active_render_jobs=active_render_jobs,
        hard_concurrency_cap=PRIVATE_BETA_MAX_RENDER_CONCURRENCY,
        capacity_available=capacity_available,
        review_unit_state="not_required_private_beta" if eligible else "released",
        review_unit_action=(
            "record_private_beta_usage_without_consumption" if eligible else "restore_review_unit"
        ),
        fallback_options=() if eligible else _render_fallback_options(),
        riot_policy_reviewed=riot_policy_reviewed,
        account_session_model_verified=account_session_model_verified,
        host_runtime_ready=host_runtime_ready,
        replay_api_ready=replay_api_ready,
        codec_storage_ready=codec_storage_ready,
    )


def render_failure_code_values() -> tuple[str, ...]:
    return tuple(code.value for code in REQUIRED_RENDER_FAILURE_CODES)


def map_render_failure_to_user_message(
    failure_code: RenderFailureCode | str,
) -> RenderFailureMessageMapping:
    code = _normalize_render_failure_code(failure_code)

    if code in _INPUT_FAILURE_CODES:
        return _render_failure_mapping(
            failure_code=code,
            render_job_status="needs_user_fallback_video",
            title="Replay file could not be used",
            message=(
                "This replay input could not be verified for the selected match. The timeline "
                "review can continue, and fallback video upload is optional for the same moment."
            ),
            next_actions=("continue_timeline_only", "upload_fallback_video", "delete_source"),
            retry_allowed=False,
            timeline_only_allowed=True,
            fallback_video_allowed=True,
            delete_source_allowed=True,
        )
    if code in _ENVIRONMENT_FAILURE_CODES:
        title = "Replay environment is not supported"
        message = (
            "League replay playback is patch- and client-environment-bound. This render is "
            "paused until a supported environment is available; fallback video or a "
            "timeline-only review stay optional."
        )
        if code == RenderFailureCode.UNSUPPORTED_PATCH:
            message = (
                "League replay playback is patch-bound, and this replay is not compatible "
                "with the current render environment. You can continue timeline-only or "
                "optionally upload fallback video for the same selected moment."
            )
        return _render_failure_mapping(
            failure_code=code,
            render_job_status="needs_supported_environment",
            title=title,
            message=message,
            next_actions=("continue_timeline_only", "upload_fallback_video"),
            retry_allowed=False,
            timeline_only_allowed=True,
            fallback_video_allowed=True,
        )
    if code == RenderFailureCode.CAPACITY_UNAVAILABLE:
        return _render_failure_mapping(
            failure_code=code,
            render_job_status="queued",
            title="Render capacity is full",
            message=(
                "All compatible replay render workers are busy. The render can wait or retry "
                "later without consuming a review unit."
            ),
            next_actions=("wait_for_capacity", "retry_render", "continue_timeline_only"),
            retry_allowed=True,
            wait_for_capacity_allowed=True,
            timeline_only_allowed=True,
        )
    if code == RenderFailureCode.ALIGNMENT_LOW:
        return _render_failure_mapping(
            failure_code=code,
            render_job_status="completed_partial",
            title="Clip alignment was low",
            message=(
                "The rendered clip could not be aligned confidently enough for "
                "vod_confirmed claims. Clip time and timeline facts must be cited separately, "
                "and any visual finding is limited-data only."
            ),
            next_actions=("continue_limited_data", "retry_render", "upload_fallback_video"),
            retry_allowed=True,
            timeline_only_allowed=True,
            fallback_video_allowed=True,
        )
    if code in _RETRYABLE_RENDER_FAILURE_CODES:
        return _render_failure_mapping(
            failure_code=code,
            render_job_status="failed_retryable",
            title="Replay render hit a technical problem",
            message=(
                "The render worker could not produce a trusted clip. Redacted diagnostics are "
                "kept for retry, and the Coach Card must not fabricate VOD evidence."
            ),
            next_actions=("retry_render", "continue_timeline_only", "upload_fallback_video"),
            retry_allowed=True,
            timeline_only_allowed=True,
            fallback_video_allowed=True,
        )
    if code in _FINAL_RENDER_FAILURE_CODES:
        return _render_failure_mapping(
            failure_code=code,
            render_job_status="failed_final",
            title="Replay render cannot finish within beta limits",
            message=(
                "This selected-window render exceeded the private beta safety or cost limits. "
                "The timeline review can continue, and fallback video upload is optional."
            ),
            next_actions=("continue_timeline_only", "upload_fallback_video"),
            retry_allowed=False,
            timeline_only_allowed=True,
            fallback_video_allowed=True,
        )
    if code == RenderFailureCode.USER_CANCELLED:
        return _render_failure_mapping(
            failure_code=code,
            render_job_status="cancelled",
            title="Replay render cancelled",
            message=(
                "The replay render was cancelled cleanly. The replay asset remains private "
                "and deletable."
            ),
            next_actions=("continue_timeline_only", "delete_source"),
            retry_allowed=False,
            timeline_only_allowed=True,
            delete_source_allowed=True,
            review_unit_restored=False,
        )
    return _render_failure_mapping(
        failure_code=code,
        render_job_status="source_deleted",
        title="Replay source deleted",
        message=(
            "The source was deleted, so retrieval, signed URLs, evidence writes, clips, and "
            "model context are disabled immediately."
        ),
        next_actions=("continue_timeline_only",),
        retry_allowed=False,
        timeline_only_allowed=True,
        delete_source_allowed=False,
        review_unit_restored=False,
    )


def detect_patch_client_compatibility(
    *,
    required_client_version: str,
    render_profile_id: str,
    capabilities: tuple[RenderWorkerCapabilities, ...],
    requested_environment_family: str | None = None,
) -> RenderPatchClientCompatibility:
    required_client_version = _portable_ref(
        required_client_version,
        field_name="required_client_version",
    )
    render_profile_id = _portable_ref(render_profile_id, field_name="render_profile_id")
    if not capabilities:
        raise RenderStatusContractError(
            error_code="render_worker_pool_required",
            reason="patch/client compatibility detection requires at least one worker capability",
            blocked_resource="render_worker_capabilities",
        )
    if render_profile_id != PRIVATE_BETA_RENDER_PROFILE_ID:
        raise RenderStatusContractError(
            error_code="unsupported_render_profile",
            reason="L3B compatibility detection only supports the private beta profile",
            blocked_resource="render_profile_id",
        )

    environment_family = _single_environment_family(
        capabilities,
        requested_environment_family=requested_environment_family,
    )
    preflight_blocked_worker_refs = tuple(
        capability.worker_id_ref
        for capability in capabilities
        if not capability.preflight_ready or capability.health != RenderWorkerHealth.READY
    )
    worker_failure_codes = {
        capability.worker_id_ref: capability.preflight_failure_code.value
        for capability in capabilities
        if capability.preflight_failure_code is not None
    }

    if required_client_version != PRIVATE_BETA_CLIENT_VERSION:
        return RenderPatchClientCompatibility(
            required_client_version=required_client_version,
            render_profile_id=render_profile_id,
            environment_family=environment_family,
            compatible=False,
            status="waiting_for_supported_environment",
            blocked_reason="unsupported_patch_or_client",
            compatible_worker_refs=(),
            incompatible_worker_refs=tuple(capability.worker_id_ref for capability in capabilities),
            preflight_blocked_worker_refs=preflight_blocked_worker_refs,
            worker_failure_codes=worker_failure_codes,
            fallback_options=_render_fallback_options(),
        )

    compatible_workers = tuple(
        capability
        for capability in capabilities
        if capability.can_accept_lease_for(
            required_client_version=required_client_version,
            render_profile_id=render_profile_id,
        )
    )
    compatible_worker_refs = tuple(worker.worker_id_ref for worker in compatible_workers)
    incompatible_worker_refs = tuple(
        capability.worker_id_ref
        for capability in capabilities
        if capability.worker_id_ref not in compatible_worker_refs
    )
    compatible = bool(compatible_worker_refs)
    blocked_reason = None
    if not compatible:
        blocked_reason = _first_preflight_blocked_reason(capabilities)
        if blocked_reason is None:
            blocked_reason = "render_environment_not_compatible_or_ready"

    return RenderPatchClientCompatibility(
        required_client_version=required_client_version,
        render_profile_id=render_profile_id,
        environment_family=environment_family,
        compatible=compatible,
        status="compatible" if compatible else "waiting_for_supported_environment",
        blocked_reason=blocked_reason,
        compatible_worker_refs=compatible_worker_refs,
        incompatible_worker_refs=incompatible_worker_refs,
        preflight_blocked_worker_refs=preflight_blocked_worker_refs,
        worker_failure_codes=worker_failure_codes,
        fallback_options=() if compatible else _render_fallback_options(),
    )


def l3b_review_outcome_policy(
    *,
    outcome: str,
    user_accepted: bool = False,
) -> L3BReviewOutcomePolicy:
    if outcome == "needs_more_context":
        return L3BReviewOutcomePolicy(
            outcome=outcome,
            completed_partial=False,
            limited_data=False,
            needs_more_context=True,
            usable_review_available=False,
            user_acceptance_required=False,
            review_unit_consumed=False,
            review_unit_restored=True,
            refund_required=True,
            memory_eligible=False,
            mistake_occurrence_written=False,
            next_actions=("retry_render", "upload_fallback_video", "continue_timeline_only"),
        )
    if outcome == "completed_partial":
        return L3BReviewOutcomePolicy(
            outcome=outcome,
            completed_partial=True,
            limited_data=False,
            needs_more_context=False,
            usable_review_available=True,
            user_acceptance_required=True,
            review_unit_consumed=user_accepted,
            review_unit_restored=not user_accepted,
            refund_required=not user_accepted,
            memory_eligible=user_accepted,
            mistake_occurrence_written=False,
            next_actions=("accept_partial_review", "retry_missing_window", "release_review_unit"),
        )
    if outcome == "limited_data":
        return L3BReviewOutcomePolicy(
            outcome=outcome,
            completed_partial=False,
            limited_data=True,
            needs_more_context=False,
            usable_review_available=True,
            user_acceptance_required=True,
            review_unit_consumed=user_accepted,
            review_unit_restored=not user_accepted,
            refund_required=not user_accepted,
            memory_eligible=False,
            mistake_occurrence_written=False,
            next_actions=("accept_limited_review", "retry_render", "upload_fallback_video"),
        )
    raise RenderStatusContractError(
        error_code="unsupported_l3b_review_outcome",
        reason=(
            "L3B review outcome policy supports needs_more_context, completed_partial, "
            "or limited_data."
        ),
        blocked_resource="l3b_review_outcome",
    )


def evaluate_patch_rollover_render_gate(
    *,
    current_patch_successful: bool,
    old_replay_status: str,
    public_expansion_requested: bool = True,
) -> PatchRolloverRenderGate:
    normalized_status = _portable_ref(old_replay_status, field_name="old_replay_status")
    rollover_passed = current_patch_successful and normalized_status == "unsupported_patch"
    return PatchRolloverRenderGate(
        gate_id="T-L3B-IT-028",
        current_patch_successful=current_patch_successful,
        old_replay_status=normalized_status,
        public_expansion_allowed=bool(public_expansion_requested and rollover_passed),
        review_unit_restored=normalized_status == "unsupported_patch",
        fallback_options=(
            (
                RenderFallbackOption.TIMELINE_ONLY_REVIEW,
                RenderFallbackOption.MANUAL_VIDEO_UPLOAD,
                RenderFallbackOption.RETRY_COMPATIBLE_ENVIRONMENT,
            )
            if normalized_status == "unsupported_patch"
            else ()
        ),
        failure_code=(
            RenderFailureCode.UNSUPPORTED_PATCH
            if normalized_status == "unsupported_patch"
            else None
        ),
        reason_code=(
            "patch_rollover_gate_passed"
            if rollover_passed
            else "patch_rollover_gate_blocks_public_expansion"
        ),
    )


def preview_render_queue_admission(
    *,
    capabilities: RenderWorkerCapabilities,
    active_render_jobs: int,
    queued_render_jobs: int,
) -> RenderQueueAdmission:
    if active_render_jobs < 0 or queued_render_jobs < 0:
        raise RenderStatusContractError(
            error_code="invalid_render_queue_counts",
            reason="render queue counts must be zero or greater",
            blocked_resource="render_queue_counts",
        )

    saturated = active_render_jobs >= capabilities.max_concurrency
    return RenderQueueAdmission(
        accepted_for_lease=not saturated,
        queue_required=saturated,
        active_render_jobs=active_render_jobs,
        queued_render_jobs=queued_render_jobs,
        max_concurrency=capabilities.max_concurrency,
        queue_depth_after_admission=queued_render_jobs + (1 if saturated else 0),
        saturated=saturated,
    )


def plan_replay_render_job_orchestration(
    *,
    scope: TenantScope,
    source_tenant_id: str,
    source_user_id: str,
    source_session_id: str,
    source_session_state: str,
    replay_asset_id: str,
    review_window_id: str,
    match_id: str,
    target_participant_puuid: str,
    selected_window_start_ms: int,
    selected_window_end_ms: int,
    required_client_version: str,
    render_profile_id: str,
    capabilities: RenderWorkerCapabilities,
    active_render_jobs: int,
    queued_render_jobs: int,
    source_deleted: bool = False,
    requested_review_scope: str = "selected_window",
    full_game_rendering_requested: bool = False,
    multi_window_bundle_requested: bool = False,
) -> RenderJobOrchestrationPlan:
    _require_post_game(source_session_state, blocked_resource="render_job_orchestration")
    _require_same_scope(
        scope,
        source_tenant_id=source_tenant_id,
        source_user_id=source_user_id,
        blocked_resource="replay_render_jobs.source_session_id",
    )
    source_session_id = _require_non_empty(source_session_id, field_name="source_session_id")
    replay_asset_id = _require_non_empty(replay_asset_id, field_name="replay_asset_id")
    review_window_id = _require_non_empty(review_window_id, field_name="review_window_id")
    match_id = _require_non_empty(match_id, field_name="match_id")
    target_participant_puuid = _require_non_empty(
        target_participant_puuid,
        field_name="target_participant_puuid",
    )
    required_client_version = _portable_ref(
        required_client_version,
        field_name="required_client_version",
    )
    render_profile_id = _portable_ref(render_profile_id, field_name="render_profile_id")
    _require_selected_window_request(
        requested_review_scope=requested_review_scope,
        full_game_rendering_requested=full_game_rendering_requested,
        multi_window_bundle_requested=multi_window_bundle_requested,
    )
    _require_selected_window_bounds(
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
    )

    render_job_id = _stable_render_job_id(
        scope=scope,
        source_session_id=source_session_id,
        replay_asset_id=replay_asset_id,
        review_window_id=review_window_id,
    )
    if source_deleted:
        return RenderJobOrchestrationPlan(
            render_job_id=render_job_id,
            source_session_id=source_session_id,
            replay_asset_id=replay_asset_id,
            review_window_id=review_window_id,
            match_id=match_id,
            target_participant_puuid=target_participant_puuid,
            status="source_deleted",
            required_client_version=required_client_version,
            render_profile_id=render_profile_id,
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            queue_admission=None,
            planned_transitions=("created", "source_deleted"),
            lease_preview_allowed=False,
            fallback_options=(),
            tenant_filters=scope.identity_filters(),
            retrieval_allowed=False,
            signed_url_allowed=False,
            evidence_writes_allowed=False,
            model_context_allowed=False,
        )

    if render_profile_id != PRIVATE_BETA_RENDER_PROFILE_ID:
        raise RenderStatusContractError(
            error_code="unsupported_render_profile",
            reason="L3B orchestration only supports the private beta selected-window profile",
            blocked_resource="render_profile_id",
        )
    patch_client_compatibility = detect_patch_client_compatibility(
        required_client_version=required_client_version,
        render_profile_id=render_profile_id,
        capabilities=(capabilities,),
    )

    assert_state_transition(
        STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS,
        "created",
        "render_planning",
    )
    assert_state_transition(
        STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS,
        "render_planning",
        "waiting_for_supported_environment",
    )

    if not patch_client_compatibility.compatible:
        return RenderJobOrchestrationPlan(
            render_job_id=render_job_id,
            source_session_id=source_session_id,
            replay_asset_id=replay_asset_id,
            review_window_id=review_window_id,
            match_id=match_id,
            target_participant_puuid=target_participant_puuid,
            status="waiting_for_supported_environment",
            required_client_version=required_client_version,
            render_profile_id=render_profile_id,
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            queue_admission=None,
            planned_transitions=(
                "created",
                "render_planning",
                "waiting_for_supported_environment",
            ),
            lease_preview_allowed=False,
            fallback_options=patch_client_compatibility.fallback_options,
            tenant_filters=scope.identity_filters(),
            retrieval_allowed=True,
            signed_url_allowed=True,
            evidence_writes_allowed=False,
            model_context_allowed=False,
            patch_client_compatibility=patch_client_compatibility,
        )

    admission = preview_render_queue_admission(
        capabilities=capabilities,
        active_render_jobs=active_render_jobs,
        queued_render_jobs=queued_render_jobs,
    )
    assert_state_transition(
        STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS,
        "waiting_for_supported_environment",
        "queued",
    )
    return RenderJobOrchestrationPlan(
        render_job_id=render_job_id,
        source_session_id=source_session_id,
        replay_asset_id=replay_asset_id,
        review_window_id=review_window_id,
        match_id=match_id,
        target_participant_puuid=target_participant_puuid,
        status="queued",
        required_client_version=required_client_version,
        render_profile_id=render_profile_id,
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
        queue_admission=admission,
        planned_transitions=(
            "created",
            "render_planning",
            "waiting_for_supported_environment",
            "queued",
        ),
        lease_preview_allowed=admission.accepted_for_lease,
        fallback_options=(),
        tenant_filters=scope.identity_filters(),
        retrieval_allowed=True,
        signed_url_allowed=True,
        evidence_writes_allowed=False,
        model_context_allowed=False,
        patch_client_compatibility=patch_client_compatibility,
    )


def plan_render_worker_pool_environment(
    *,
    scope: TenantScope,
    source_tenant_id: str,
    source_user_id: str,
    source_session_id: str,
    source_session_state: str,
    active_environment_ref: str,
    required_client_version: str,
    render_profile_id: str,
    capabilities: tuple[RenderWorkerCapabilities, ...],
    active_render_jobs: int,
    queued_render_jobs: int,
    source_deleted: bool = False,
    requested_environment_family: str | None = None,
) -> RenderWorkerPoolPlan:
    _require_post_game(source_session_state, blocked_resource="render_worker_pool")
    _require_same_scope(
        scope,
        source_tenant_id=source_tenant_id,
        source_user_id=source_user_id,
        blocked_resource="render_worker_pool.source_session_id",
    )
    source_session_id = _require_non_empty(source_session_id, field_name="source_session_id")
    active_environment_ref = _portable_ref(
        active_environment_ref,
        field_name="active_environment_ref",
    )
    required_client_version = _portable_ref(
        required_client_version,
        field_name="required_client_version",
    )
    render_profile_id = _portable_ref(render_profile_id, field_name="render_profile_id")
    if not capabilities:
        raise RenderStatusContractError(
            error_code="render_worker_pool_required",
            reason="render worker pool plan requires at least one registered worker capability",
            blocked_resource="render_worker_capabilities",
        )
    if render_profile_id != PRIVATE_BETA_RENDER_PROFILE_ID:
        raise RenderStatusContractError(
            error_code="unsupported_render_profile",
            reason="L3B worker pools only support the private beta selected-window profile",
            blocked_resource="render_profile_id",
        )

    environment_family = _single_environment_family(
        capabilities,
        requested_environment_family=requested_environment_family,
    )
    patch_client_compatibility = detect_patch_client_compatibility(
        required_client_version=required_client_version,
        render_profile_id=render_profile_id,
        capabilities=capabilities,
        requested_environment_family=requested_environment_family,
    )
    pool_id = _stable_pool_id(
        scope=scope,
        source_session_id=source_session_id,
        environment_family=environment_family,
        active_environment_ref=active_environment_ref,
    )
    ready_workers = tuple(
        capability
        for capability in capabilities
        if capability.worker_id_ref in patch_client_compatibility.compatible_worker_refs
    )
    degraded_worker_count = sum(
        1 for capability in capabilities if capability.health == RenderWorkerHealth.DEGRADED
    )
    unavailable_worker_count = sum(
        1 for capability in capabilities if capability.health == RenderWorkerHealth.UNAVAILABLE
    )

    if source_deleted:
        return _pool_plan(
            pool_id=pool_id,
            scope=scope,
            source_session_id=source_session_id,
            environment_family=environment_family,
            active_environment_ref=active_environment_ref,
            required_client_version=required_client_version,
            render_profile_id=render_profile_id,
            capabilities=capabilities,
            ready_workers=(),
            degraded_worker_count=degraded_worker_count,
            unavailable_worker_count=unavailable_worker_count,
            active_render_jobs=active_render_jobs,
            queued_render_jobs=queued_render_jobs,
            queue_admission=None,
            status="source_deleted",
            lease_preview_allowed=False,
            fallback_options=(),
            patch_client_compatibility=patch_client_compatibility,
        )

    if not ready_workers:
        return _pool_plan(
            pool_id=pool_id,
            scope=scope,
            source_session_id=source_session_id,
            environment_family=environment_family,
            active_environment_ref=active_environment_ref,
            required_client_version=required_client_version,
            render_profile_id=render_profile_id,
            capabilities=capabilities,
            ready_workers=ready_workers,
            degraded_worker_count=degraded_worker_count,
            unavailable_worker_count=unavailable_worker_count,
            active_render_jobs=active_render_jobs,
            queued_render_jobs=queued_render_jobs,
            queue_admission=None,
            status="waiting_for_supported_environment",
            lease_preview_allowed=False,
            fallback_options=patch_client_compatibility.fallback_options,
            patch_client_compatibility=patch_client_compatibility,
        )

    pool_capacity = min(
        sum(capability.max_concurrency for capability in ready_workers),
        PRIVATE_BETA_MAX_RENDER_CONCURRENCY,
    )
    synthetic_pool_capability = RenderWorkerCapabilities(
        worker_id_ref="private-beta-render-pool",
        environment_family=environment_family,
        supported_client_versions=(required_client_version,),
        supported_profiles=(render_profile_id,),
        max_concurrency=pool_capacity,
        health=RenderWorkerHealth.READY,
        replay_control_enabled=True,
        replay_api_reachable=True,
        replay_api_schema_compatible=True,
    )
    admission = preview_render_queue_admission(
        capabilities=synthetic_pool_capability,
        active_render_jobs=active_render_jobs,
        queued_render_jobs=queued_render_jobs,
    )
    return _pool_plan(
        pool_id=pool_id,
        scope=scope,
        source_session_id=source_session_id,
        environment_family=environment_family,
        active_environment_ref=active_environment_ref,
        required_client_version=required_client_version,
        render_profile_id=render_profile_id,
        capabilities=capabilities,
        ready_workers=ready_workers,
        degraded_worker_count=degraded_worker_count,
        unavailable_worker_count=unavailable_worker_count,
        active_render_jobs=active_render_jobs,
        queued_render_jobs=queued_render_jobs,
        queue_admission=admission,
        status="ready",
        lease_preview_allowed=admission.accepted_for_lease,
        fallback_options=(),
        patch_client_compatibility=patch_client_compatibility,
    )


def evaluate_replay_control_readiness(
    *,
    scope: TenantScope,
    source_tenant_id: str,
    source_user_id: str,
    source_session_id: str,
    source_session_state: str,
    required_client_version: str,
    render_profile_id: str,
    capabilities: RenderWorkerCapabilities,
    recording_path_ref: str,
    recording_path_writable: bool,
    source_deleted: bool = False,
) -> RenderReplayControlReadiness:
    _require_post_game(source_session_state, blocked_resource="replay_control_readiness")
    _require_same_scope(
        scope,
        source_tenant_id=source_tenant_id,
        source_user_id=source_user_id,
        blocked_resource="replay_control_readiness.source_session_id",
    )
    source_session_id = _require_non_empty(source_session_id, field_name="source_session_id")
    required_client_version = _portable_ref(
        required_client_version,
        field_name="required_client_version",
    )
    render_profile_id = _portable_ref(render_profile_id, field_name="render_profile_id")
    recording_path_ref = _portable_ref(recording_path_ref, field_name="recording_path_ref")
    compatibility: RenderPatchClientCompatibility | None = None

    if source_deleted:
        return _replay_control_readiness(
            scope=scope,
            source_session_id=source_session_id,
            capabilities=capabilities,
            required_client_version=required_client_version,
            render_profile_id=render_profile_id,
            recording_path_ref=recording_path_ref,
            recording_path_writable=recording_path_writable,
            ready=False,
            status="source_deleted",
            blocked_reason="source_deleted",
            fallback_options=(),
            patch_client_compatibility=None,
        )

    compatibility = detect_patch_client_compatibility(
        required_client_version=required_client_version,
        render_profile_id=render_profile_id,
        capabilities=(capabilities,),
        requested_environment_family=capabilities.environment_family,
    )
    blocked_reason = _replay_control_blocked_reason(
        capabilities=capabilities,
        compatibility=compatibility,
        recording_path_writable=recording_path_writable,
    )
    ready = blocked_reason is None

    return _replay_control_readiness(
        scope=scope,
        source_session_id=source_session_id,
        capabilities=capabilities,
        required_client_version=required_client_version,
        render_profile_id=render_profile_id,
        recording_path_ref=recording_path_ref,
        recording_path_writable=recording_path_writable,
        ready=ready,
        status="ready" if ready else "worker_preflight_blocked",
        blocked_reason=blocked_reason,
        fallback_options=() if ready else _render_fallback_options(),
        patch_client_compatibility=compatibility,
    )


def plan_selected_window_replay_launch_control(
    *,
    scope: TenantScope,
    source_tenant_id: str,
    source_user_id: str,
    source_session_id: str,
    source_session_state: str,
    render_job_id: str,
    lease_id: str,
    replay_asset_id: str,
    review_window_id: str,
    target_participant_puuid: str,
    input_replay_object_ref: str,
    output_recording_ref: str,
    selected_window_start_ms: int,
    selected_window_end_ms: int,
    required_client_version: str,
    render_profile_id: str,
    capabilities: RenderWorkerCapabilities,
    recording_path_ref: str,
    recording_path_writable: bool,
    current_status: str = "leased",
    source_deleted: bool = False,
    requested_review_scope: str = "selected_window",
    full_game_rendering_requested: bool = False,
    multi_window_bundle_requested: bool = False,
) -> RenderSelectedWindowControlPlan:
    _require_post_game(source_session_state, blocked_resource="selected_window_replay_control")
    _require_same_scope(
        scope,
        source_tenant_id=source_tenant_id,
        source_user_id=source_user_id,
        blocked_resource="selected_window_replay_control.source_session_id",
    )
    _assert_known_render_job_status(current_status)
    if current_status != "leased":
        raise RenderStatusContractError(
            error_code="render_job_not_leased",
            reason="selected-window replay control requires an active render worker lease",
            blocked_resource="replay_render_jobs.status",
        )
    _require_selected_window_request(
        requested_review_scope=requested_review_scope,
        full_game_rendering_requested=full_game_rendering_requested,
        multi_window_bundle_requested=multi_window_bundle_requested,
    )
    _require_selected_window_bounds(
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
    )
    source_session_id = _require_non_empty(source_session_id, field_name="source_session_id")
    render_job_id = _portable_ref(render_job_id, field_name="render_job_id")
    lease_id = _portable_ref(lease_id, field_name="lease_id")
    replay_asset_id = _portable_ref(replay_asset_id, field_name="replay_asset_id")
    review_window_id = _portable_ref(review_window_id, field_name="review_window_id")
    target_participant_puuid = _require_non_empty(
        target_participant_puuid,
        field_name="target_participant_puuid",
    )
    input_replay_object_ref = _portable_ref(
        input_replay_object_ref,
        field_name="input_replay_object_ref",
    )
    output_recording_ref = _portable_ref(
        output_recording_ref,
        field_name="output_recording_ref",
    )

    readiness = evaluate_replay_control_readiness(
        scope=scope,
        source_tenant_id=source_tenant_id,
        source_user_id=source_user_id,
        source_session_id=source_session_id,
        source_session_state=source_session_state,
        required_client_version=required_client_version,
        render_profile_id=render_profile_id,
        capabilities=capabilities,
        recording_path_ref=recording_path_ref,
        recording_path_writable=recording_path_writable,
        source_deleted=source_deleted,
    )
    if not readiness.ready:
        return RenderSelectedWindowControlPlan(
            render_job_id=render_job_id,
            lease_id=lease_id,
            source_session_id=source_session_id,
            replay_asset_id=replay_asset_id,
            review_window_id=review_window_id,
            target_participant_puuid=target_participant_puuid,
            input_replay_object_ref=input_replay_object_ref,
            output_recording_ref=output_recording_ref,
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            capture_duration_ms=selected_window_end_ms - selected_window_start_ms,
            status=readiness.status,
            blocked_reason=readiness.blocked_reason,
            replay_control_operations=(),
            planned_phases=(),
            readiness=readiness,
            fallback_options=readiness.fallback_options,
            tenant_filters=scope.identity_filters(),
            retrieval_allowed=not source_deleted,
            signed_url_allowed=not source_deleted,
            recording_allowed=False,
            evidence_writes_allowed=False,
            model_context_allowed=False,
        )

    return RenderSelectedWindowControlPlan(
        render_job_id=render_job_id,
        lease_id=lease_id,
        source_session_id=source_session_id,
        replay_asset_id=replay_asset_id,
        review_window_id=review_window_id,
        target_participant_puuid=target_participant_puuid,
        input_replay_object_ref=input_replay_object_ref,
        output_recording_ref=output_recording_ref,
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
        capture_duration_ms=selected_window_end_ms - selected_window_start_ms,
        status="selected_window_control_planned",
        blocked_reason=None,
        replay_control_operations=(
            "fetch_replay_object",
            "launch_rofl_replay",
            "wait_for_replay_api_ready",
            "seek_selected_window_start",
            "set_target_participant_camera",
            "record_selected_window",
            "stop_recording_at_window_end",
        ),
        planned_phases=(
            RenderLeasePhase.FETCHING_REPLAY,
            RenderLeasePhase.ENVIRONMENT_PREPARING,
            RenderLeasePhase.CLIENT_LAUNCHING,
            RenderLeasePhase.REPLAY_LOADING,
            RenderLeasePhase.REPLAY_API_READY,
            RenderLeasePhase.SEEKING_WINDOW,
            RenderLeasePhase.RECORDING_WINDOW,
        ),
        readiness=readiness,
        fallback_options=(),
        tenant_filters=scope.identity_filters(),
        retrieval_allowed=True,
        signed_url_allowed=True,
        recording_allowed=True,
        evidence_writes_allowed=False,
        model_context_allowed=False,
    )


def plan_rendered_replay_output_upload(
    *,
    scope: TenantScope,
    source_tenant_id: str,
    source_user_id: str,
    source_session_id: str,
    source_session_state: str,
    render_job_id: str,
    lease_id: str,
    replay_asset_id: str,
    review_window_id: str,
    target_participant_puuid: str,
    rendered_output_object_ref: str,
    selected_window_start_ms: int,
    selected_window_end_ms: int,
    required_client_version: str,
    render_profile_id: str,
    capabilities: RenderWorkerCapabilities,
    recording_path_ref: str,
    recording_path_writable: bool,
    content_type: str,
    byte_size: int,
    checksum_sha256: str,
    current_status: str = "rendering",
    source_deleted: bool = False,
    requested_review_scope: str = "selected_window",
    full_game_rendering_requested: bool = False,
    multi_window_bundle_requested: bool = False,
) -> RenderedReplayOutputUploadPlan:
    _require_post_game(source_session_state, blocked_resource="rendered_output_upload")
    _require_same_scope(
        scope,
        source_tenant_id=source_tenant_id,
        source_user_id=source_user_id,
        blocked_resource="rendered_output_upload.source_session_id",
    )
    _assert_known_render_job_status(current_status)
    if current_status not in {"rendering", "artifact_uploading"}:
        raise RenderStatusContractError(
            error_code="render_output_not_ready",
            reason="rendered output upload requires a rendering or artifact-uploading job",
            blocked_resource="replay_render_jobs.status",
        )
    _require_selected_window_request(
        requested_review_scope=requested_review_scope,
        full_game_rendering_requested=full_game_rendering_requested,
        multi_window_bundle_requested=multi_window_bundle_requested,
    )
    _require_selected_window_bounds(
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
    )
    source_session_id = _require_non_empty(source_session_id, field_name="source_session_id")
    render_job_id = _portable_ref(render_job_id, field_name="render_job_id")
    lease_id = _portable_ref(lease_id, field_name="lease_id")
    replay_asset_id = _portable_ref(replay_asset_id, field_name="replay_asset_id")
    review_window_id = _portable_ref(review_window_id, field_name="review_window_id")
    target_participant_puuid = _require_non_empty(
        target_participant_puuid,
        field_name="target_participant_puuid",
    )
    rendered_output_object_ref = _portable_ref(
        rendered_output_object_ref,
        field_name="rendered_output_object_ref",
    )
    content_type, container = _require_rendered_output_content_type(content_type)
    checksum_sha256 = _require_checksum_sha256(checksum_sha256)
    _require_positive_byte_size(byte_size)

    readiness = evaluate_replay_control_readiness(
        scope=scope,
        source_tenant_id=source_tenant_id,
        source_user_id=source_user_id,
        source_session_id=source_session_id,
        source_session_state=source_session_state,
        required_client_version=required_client_version,
        render_profile_id=render_profile_id,
        capabilities=capabilities,
        recording_path_ref=recording_path_ref,
        recording_path_writable=recording_path_writable,
        source_deleted=source_deleted,
    )
    if not readiness.ready:
        return _rendered_output_upload_plan(
            scope=scope,
            render_job_id=render_job_id,
            lease_id=lease_id,
            source_session_id=source_session_id,
            replay_asset_id=replay_asset_id,
            review_window_id=review_window_id,
            target_participant_puuid=target_participant_puuid,
            rendered_output_object_ref=rendered_output_object_ref,
            content_type=content_type,
            container=container,
            byte_size=byte_size,
            checksum_sha256=checksum_sha256,
            selected_window_start_ms=selected_window_start_ms,
            selected_window_end_ms=selected_window_end_ms,
            status=readiness.status,
            blocked_reason=readiness.blocked_reason,
            upload_operations=(),
            planned_phases=(),
            readiness=readiness,
            fallback_options=readiness.fallback_options,
            retrieval_allowed=not source_deleted,
            signed_url_allowed=not source_deleted,
            upload_allowed=False,
            private_storage_write_allowed=False,
        )

    planned_phases = (
        (RenderLeasePhase.UPLOADING_RENDERED_ARTIFACT, RenderLeasePhase.VERIFYING_RENDERED_ARTIFACT)
        if current_status == "rendering"
        else (RenderLeasePhase.VERIFYING_RENDERED_ARTIFACT,)
    )
    if current_status == "rendering":
        assert_state_transition(
            STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS,
            "rendering",
            "artifact_uploading",
        )
    assert_state_transition(
        STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS,
        "artifact_uploading",
        "artifact_verifying",
    )

    return _rendered_output_upload_plan(
        scope=scope,
        render_job_id=render_job_id,
        lease_id=lease_id,
        source_session_id=source_session_id,
        replay_asset_id=replay_asset_id,
        review_window_id=review_window_id,
        target_participant_puuid=target_participant_puuid,
        rendered_output_object_ref=rendered_output_object_ref,
        content_type=content_type,
        container=container,
        byte_size=byte_size,
        checksum_sha256=checksum_sha256,
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
        status="rendered_output_upload_ready",
        blocked_reason=None,
        upload_operations=(
            "compute_rendered_output_sha256",
            "upload_rendered_output_to_private_storage",
            "verify_private_storage_checksum",
        ),
        planned_phases=planned_phases,
        readiness=readiness,
        fallback_options=(),
        retrieval_allowed=True,
        signed_url_allowed=True,
        upload_allowed=True,
        private_storage_write_allowed=True,
    )


def preview_render_worker_lease(
    *,
    scope: TenantScope,
    source_session_id: str,
    source_session_state: str,
    render_job_id: str,
    current_status: str,
    required_client_version: str,
    render_profile_id: str,
    capabilities: RenderWorkerCapabilities,
    source_deleted: bool = False,
    now: datetime | None = None,
    ttl_seconds: int = DEFAULT_RENDER_LEASE_TTL_SECONDS,
) -> RenderLeasePreview:
    _require_post_game(source_session_state, blocked_resource="render_worker_lease")
    _require_non_empty(source_session_id, field_name="source_session_id")
    _assert_known_render_job_status(current_status)
    timestamp = now if now is not None else datetime.now(UTC)
    capped_ttl_seconds = min(max(ttl_seconds, 1), MAX_RENDER_LEASE_TTL_SECONDS)

    if source_deleted:
        return _blocked_lease(
            render_job_id=render_job_id,
            status="source_deleted",
            worker_lease_state=RenderLeaseState.CANCELLED,
            blocked_reason="source_deleted",
            lease_ttl_seconds=capped_ttl_seconds,
        )

    if current_status not in LEASEABLE_RENDER_JOB_STATES:
        return _blocked_lease(
            render_job_id=render_job_id,
            status=current_status,
            worker_lease_state=RenderLeaseState.NOT_LEASED,
            blocked_reason="render_job_not_queued",
            lease_ttl_seconds=capped_ttl_seconds,
        )

    if not capabilities.can_accept_lease_for(
        required_client_version=required_client_version,
        render_profile_id=render_profile_id,
    ):
        blocked_reason, failure_code, status = _lease_preflight_block(
            capabilities=capabilities,
            required_client_version=required_client_version,
            render_profile_id=render_profile_id,
        )
        return _blocked_lease(
            render_job_id=render_job_id,
            status=status,
            worker_lease_state=RenderLeaseState.NOT_LEASED,
            blocked_reason=blocked_reason,
            failure_code=failure_code,
            preflight_not_ready_reasons=capabilities.preflight_not_ready_reasons,
            retry_on_different_worker=failure_code
            in {
                RenderFailureCode.WORKER_UNHEALTHY,
                RenderFailureCode.REPLAY_API_DISABLED,
                RenderFailureCode.REPLAY_API_UNAVAILABLE,
                RenderFailureCode.REPLAY_API_SCHEMA_CHANGED,
            },
            lease_ttl_seconds=capped_ttl_seconds,
        )

    transition = assert_state_transition(
        STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS,
        current_status,
        "leased",
    )
    lease_id = _stable_lease_id(
        scope=scope,
        source_session_id=source_session_id,
        render_job_id=render_job_id,
        worker_id_ref=capabilities.worker_id_ref,
    )
    return RenderLeasePreview(
        render_job_id=render_job_id,
        accepted=True,
        lease_id=lease_id,
        status=transition.to_state,
        worker_lease_state=RenderLeaseState.LEASED,
        expires_at=timestamp + timedelta(seconds=capped_ttl_seconds),
        lease_ttl_seconds=capped_ttl_seconds,
        blocked_reason=None,
        failure_code=None,
        preflight_not_ready_reasons=(),
        retry_on_different_worker=False,
        fallback_options=(),
    )


def build_render_heartbeat_receipt(
    *,
    source_session_state: str,
    render_job_id: str,
    lease_id: str,
    current_status: str,
    phase: RenderLeasePhase,
    source_deleted: bool = False,
    now: datetime | None = None,
    ttl_seconds: int = DEFAULT_RENDER_LEASE_TTL_SECONDS,
) -> RenderHeartbeatReceipt:
    _require_post_game(source_session_state, blocked_resource="render_worker_heartbeat")
    _assert_known_render_job_status(current_status)
    timestamp = now if now is not None else datetime.now(UTC)
    capped_ttl_seconds = min(max(ttl_seconds, 1), MAX_RENDER_LEASE_TTL_SECONDS)

    if source_deleted:
        return RenderHeartbeatReceipt(
            render_job_id=render_job_id,
            lease_id=lease_id,
            phase=phase,
            status="source_deleted",
            worker_lease_state=RenderLeaseState.CANCELLED,
            emitted_at=timestamp,
            lease_expires_at=timestamp,
            evidence_writes_allowed=False,
        )

    next_status = _status_for_phase(phase)
    if next_status != current_status:
        assert_state_transition(
            STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS,
            current_status,
            next_status,
        )

    return RenderHeartbeatReceipt(
        render_job_id=render_job_id,
        lease_id=lease_id,
        phase=phase,
        status=next_status,
        worker_lease_state=RenderLeaseState.HEARTBEAT_RECEIVED,
        emitted_at=timestamp,
        lease_expires_at=timestamp + timedelta(seconds=capped_ttl_seconds),
    )


def build_render_status_snapshot(
    *,
    render_job_id: str,
    status: str,
    source_deleted_at: datetime | None = None,
    lease_expires_at: datetime | None = None,
    phase_heartbeat_at: datetime | None = None,
    now: datetime | None = None,
) -> RenderStatusSnapshot:
    _assert_known_render_job_status(status)
    timestamp = now if now is not None else datetime.now(UTC)
    source_deleted = source_deleted_at is not None or status == "source_deleted"
    effective_status = "source_deleted" if source_deleted else status
    worker_lease_state = _lease_state_for_status(
        status=effective_status,
        lease_expires_at=lease_expires_at,
        now=timestamp,
    )

    return RenderStatusSnapshot(
        render_job_id=render_job_id,
        status=effective_status,
        worker_lease_state=worker_lease_state,
        retrieval_allowed=not source_deleted,
        signed_url_allowed=not source_deleted,
        evidence_writes_allowed=not source_deleted
        and worker_lease_state != RenderLeaseState.EXPIRED,
        model_context_allowed=False,
        source_deleted_at=source_deleted_at,
        lease_expires_at=lease_expires_at,
        phase_heartbeat_at=phase_heartbeat_at,
    )


def preview_render_worker_lifecycle(
    *,
    scope: TenantScope,
    source_tenant_id: str,
    source_user_id: str,
    source_session_id: str,
    source_session_state: str,
    render_job_id: str,
    current_status: str,
    required_client_version: str,
    render_profile_id: str,
    capabilities: RenderWorkerCapabilities,
    phase: RenderLeasePhase = RenderLeasePhase.WORKER_PREFLIGHT,
    source_deleted: bool = False,
    now: datetime | None = None,
    ttl_seconds: int = DEFAULT_RENDER_LEASE_TTL_SECONDS,
) -> RenderWorkerLifecyclePreview:
    _require_post_game(source_session_state, blocked_resource="render_worker_lifecycle")
    _require_same_scope(
        scope,
        source_tenant_id=source_tenant_id,
        source_user_id=source_user_id,
        blocked_resource="render_worker_lifecycle.source_session_id",
    )
    source_session_id = _require_non_empty(source_session_id, field_name="source_session_id")
    render_job_id = _portable_ref(render_job_id, field_name="render_job_id")
    _assert_known_render_job_status(current_status)
    timestamp = now if now is not None else datetime.now(UTC)
    tenant_filters = scope.identity_filters()

    capability_event = _worker_lifecycle_event(
        event_type="capabilities_registered",
        render_job_id=render_job_id,
        lease_id=None,
        worker_id_ref=capabilities.worker_id_ref,
        phase=None,
        status=current_status,
        worker_lease_state=RenderLeaseState.NOT_LEASED,
        sequence=1,
        emitted_at=timestamp,
        lease_expires_at=None,
        tenant_filters=tenant_filters,
        retrieval_allowed=not source_deleted,
        signed_url_allowed=not source_deleted,
        evidence_writes_allowed=False,
    )
    lease = preview_render_worker_lease(
        scope=scope,
        source_session_id=source_session_id,
        source_session_state=source_session_state,
        render_job_id=render_job_id,
        current_status=current_status,
        required_client_version=required_client_version,
        render_profile_id=render_profile_id,
        capabilities=capabilities,
        source_deleted=source_deleted,
        now=timestamp,
        ttl_seconds=ttl_seconds,
    )

    if not lease.accepted or lease.lease_id is None or lease.expires_at is None:
        snapshot = build_render_status_snapshot(
            render_job_id=render_job_id,
            status=lease.status,
            source_deleted_at=timestamp if source_deleted else None,
            now=timestamp,
        )
        blocked_event = _worker_lifecycle_event(
            event_type="lease_cancelled" if source_deleted else "lease_blocked",
            render_job_id=render_job_id,
            lease_id=None,
            worker_id_ref=capabilities.worker_id_ref,
            phase=None,
            status=lease.status,
            worker_lease_state=lease.worker_lease_state,
            sequence=2,
            emitted_at=timestamp,
            lease_expires_at=None,
            tenant_filters=tenant_filters,
            retrieval_allowed=not source_deleted,
            signed_url_allowed=not source_deleted,
            evidence_writes_allowed=False,
        )
        return RenderWorkerLifecyclePreview(
            render_job_id=render_job_id,
            source_session_id=source_session_id,
            worker_id_ref=capabilities.worker_id_ref,
            status=lease.status,
            blocked_reason=lease.blocked_reason,
            capabilities=capabilities,
            lease=lease,
            heartbeat=None,
            lease_expiry_snapshot=snapshot,
            events=(capability_event, blocked_event),
            fallback_options=lease.fallback_options,
            tenant_filters=tenant_filters,
            retrieval_allowed=not source_deleted,
            signed_url_allowed=not source_deleted,
            evidence_writes_allowed=False,
            model_context_allowed=False,
        )

    lease_event = _worker_lifecycle_event(
        event_type="lease_acquired",
        render_job_id=render_job_id,
        lease_id=lease.lease_id,
        worker_id_ref=capabilities.worker_id_ref,
        phase=None,
        status=lease.status,
        worker_lease_state=RenderLeaseState.LEASED,
        sequence=2,
        emitted_at=timestamp,
        lease_expires_at=lease.expires_at,
        tenant_filters=tenant_filters,
        retrieval_allowed=True,
        signed_url_allowed=True,
        evidence_writes_allowed=False,
    )
    heartbeat = build_render_heartbeat_receipt(
        source_session_state=source_session_state,
        render_job_id=render_job_id,
        lease_id=lease.lease_id,
        current_status=lease.status,
        phase=phase,
        now=timestamp,
        ttl_seconds=ttl_seconds,
    )
    phase_event = _worker_lifecycle_event(
        event_type="phase_heartbeat_recorded",
        render_job_id=render_job_id,
        lease_id=lease.lease_id,
        worker_id_ref=capabilities.worker_id_ref,
        phase=heartbeat.phase,
        status=heartbeat.status,
        worker_lease_state=heartbeat.worker_lease_state,
        sequence=3,
        emitted_at=heartbeat.emitted_at,
        lease_expires_at=heartbeat.lease_expires_at,
        tenant_filters=tenant_filters,
        retrieval_allowed=True,
        signed_url_allowed=True,
        evidence_writes_allowed=True,
    )
    expiry_snapshot = build_render_status_snapshot(
        render_job_id=render_job_id,
        status=heartbeat.status,
        lease_expires_at=heartbeat.lease_expires_at,
        phase_heartbeat_at=heartbeat.emitted_at,
        now=heartbeat.lease_expires_at,
    )
    expiry_event = _worker_lifecycle_event(
        event_type="lease_expired",
        render_job_id=render_job_id,
        lease_id=lease.lease_id,
        worker_id_ref=capabilities.worker_id_ref,
        phase=heartbeat.phase,
        status=heartbeat.status,
        worker_lease_state=RenderLeaseState.EXPIRED,
        sequence=4,
        emitted_at=heartbeat.lease_expires_at,
        lease_expires_at=heartbeat.lease_expires_at,
        tenant_filters=tenant_filters,
        retrieval_allowed=True,
        signed_url_allowed=True,
        evidence_writes_allowed=False,
    )

    return RenderWorkerLifecyclePreview(
        render_job_id=render_job_id,
        source_session_id=source_session_id,
        worker_id_ref=capabilities.worker_id_ref,
        status=heartbeat.status,
        blocked_reason=None,
        capabilities=capabilities,
        lease=lease,
        heartbeat=heartbeat,
        lease_expiry_snapshot=expiry_snapshot,
        events=(capability_event, lease_event, phase_event, expiry_event),
        fallback_options=(),
        tenant_filters=tenant_filters,
        retrieval_allowed=True,
        signed_url_allowed=True,
        evidence_writes_allowed=True,
        model_context_allowed=False,
    )


def _blocked_lease(
    *,
    render_job_id: str,
    status: str,
    worker_lease_state: RenderLeaseState,
    blocked_reason: str,
    lease_ttl_seconds: int,
    failure_code: RenderFailureCode | None = None,
    preflight_not_ready_reasons: tuple[str, ...] = (),
    retry_on_different_worker: bool = False,
) -> RenderLeasePreview:
    return RenderLeasePreview(
        render_job_id=render_job_id,
        accepted=False,
        lease_id=None,
        status=status,
        worker_lease_state=worker_lease_state,
        expires_at=None,
        lease_ttl_seconds=lease_ttl_seconds,
        blocked_reason=blocked_reason,
        failure_code=failure_code,
        preflight_not_ready_reasons=preflight_not_ready_reasons,
        retry_on_different_worker=retry_on_different_worker,
        fallback_options=_render_fallback_options(),
    )


def _render_fallback_options() -> tuple[RenderFallbackOption, ...]:
    return (
        RenderFallbackOption.TIMELINE_ONLY_REVIEW,
        RenderFallbackOption.MANUAL_VIDEO_UPLOAD,
        RenderFallbackOption.RETRY_COMPATIBLE_ENVIRONMENT,
    )


def _first_preflight_blocked_reason(
    capabilities: tuple[RenderWorkerCapabilities, ...],
) -> str | None:
    for capability in capabilities:
        if capability.preflight_not_ready_reasons:
            return capability.preflight_not_ready_reasons[0]
    return None


def _lease_preflight_block(
    *,
    capabilities: RenderWorkerCapabilities,
    required_client_version: str,
    render_profile_id: str,
) -> tuple[str, RenderFailureCode, str]:
    if capabilities.preflight_not_ready_reasons:
        reason = capabilities.preflight_not_ready_reasons[0]
        return reason, PREFLIGHT_FAILURE_CODE_BY_REASON[reason], "worker_preflight_blocked"
    if required_client_version not in capabilities.supported_client_versions:
        return (
            "unsupported_patch_or_client",
            RenderFailureCode.UNSUPPORTED_PATCH,
            "waiting_for_supported_environment",
        )
    if render_profile_id not in capabilities.supported_profiles:
        return (
            "unsupported_render_profile",
            RenderFailureCode.PATCH_ENVIRONMENT_MISSING,
            "waiting_for_supported_environment",
        )
    return (
        "render_environment_not_compatible_or_ready",
        RenderFailureCode.PATCH_ENVIRONMENT_MISSING,
        "waiting_for_supported_environment",
    )


def _worker_lifecycle_event(
    *,
    event_type: str,
    render_job_id: str,
    lease_id: str | None,
    worker_id_ref: str,
    phase: RenderLeasePhase | None,
    status: str,
    worker_lease_state: RenderLeaseState,
    sequence: int,
    emitted_at: datetime,
    lease_expires_at: datetime | None,
    tenant_filters: dict[str, str],
    retrieval_allowed: bool,
    signed_url_allowed: bool,
    evidence_writes_allowed: bool,
) -> RenderWorkerLifecycleEvent:
    return RenderWorkerLifecycleEvent(
        event_type=event_type,
        render_job_id=render_job_id,
        lease_id=lease_id,
        worker_id_ref=worker_id_ref,
        phase=phase,
        status=status,
        worker_lease_state=worker_lease_state,
        sequence=sequence,
        emitted_at=emitted_at,
        lease_expires_at=lease_expires_at,
        tenant_filters=tenant_filters,
        retrieval_allowed=retrieval_allowed,
        signed_url_allowed=signed_url_allowed,
        evidence_writes_allowed=evidence_writes_allowed,
    )


def _status_for_phase(phase: RenderLeasePhase) -> str:
    if phase == RenderLeasePhase.WORKER_PREFLIGHT:
        return "worker_preflight"
    if phase in {
        RenderLeasePhase.FETCHING_REPLAY,
        RenderLeasePhase.ENVIRONMENT_PREPARING,
        RenderLeasePhase.CLIENT_LAUNCHING,
        RenderLeasePhase.REPLAY_LOADING,
        RenderLeasePhase.REPLAY_API_READY,
    }:
        return "worker_preflight"
    if phase in {RenderLeasePhase.SEEKING_WINDOW, RenderLeasePhase.RECORDING_WINDOW}:
        return "rendering"
    if phase == RenderLeasePhase.UPLOADING_RENDERED_ARTIFACT:
        return "artifact_uploading"
    return "artifact_verifying"


def _lease_state_for_status(
    *,
    status: str,
    lease_expires_at: datetime | None,
    now: datetime,
) -> RenderLeaseState:
    if status == "source_deleted":
        return RenderLeaseState.CANCELLED
    if lease_expires_at is None:
        return RenderLeaseState.NOT_LEASED
    if lease_expires_at <= now:
        return RenderLeaseState.EXPIRED
    return RenderLeaseState.LEASED


def _require_post_game(source_session_state: str, *, blocked_resource: str) -> None:
    try:
        assert_post_game_source_session(
            source_session_state,
            operation="vod_replay_analysis_scheduling",
        )
    except ActiveMatchLockoutError as exc:
        raise RenderStatusContractError(
            error_code=exc.violation.error_code,
            reason=exc.violation.reason,
            blocked_resource=blocked_resource,
        ) from exc


def _require_same_scope(
    scope: TenantScope,
    *,
    source_tenant_id: str,
    source_user_id: str,
    blocked_resource: str,
) -> None:
    try:
        assert_tenant_match(
            scope,
            resource_tenant_id=source_tenant_id,
            resource_user_id=source_user_id,
            resource_name=blocked_resource,
        )
    except TenantIsolationError as exc:
        raise RenderStatusContractError(
            error_code=exc.violation.error_code,
            reason=exc.violation.reason,
            blocked_resource=blocked_resource,
        ) from exc


def _require_selected_window_request(
    *,
    requested_review_scope: str,
    full_game_rendering_requested: bool,
    multi_window_bundle_requested: bool,
) -> None:
    if requested_review_scope != "selected_window":
        raise RenderStatusContractError(
            error_code="selected_window_scope_required",
            reason="L3B replay render orchestration only accepts selected-window review scope",
            blocked_resource="requested_review_scope",
        )
    if full_game_rendering_requested:
        raise RenderStatusContractError(
            error_code="full_game_rendering_blocked",
            reason="full-game replay rendering is outside the L3B private beta scope",
            blocked_resource="full_game_rendering_requested",
        )
    if multi_window_bundle_requested:
        raise RenderStatusContractError(
            error_code="multi_window_bundle_blocked",
            reason="multi-window replay render bundles are outside the L3B private beta scope",
            blocked_resource="multi_window_bundle_requested",
        )


def _require_selected_window_bounds(
    *,
    selected_window_start_ms: int,
    selected_window_end_ms: int,
) -> None:
    if selected_window_start_ms < 0 or selected_window_end_ms <= selected_window_start_ms:
        raise RenderStatusContractError(
            error_code="invalid_selected_window_bounds",
            reason="selected render window must have non-negative start and positive duration",
            blocked_resource="selected_window_ms",
        )


def _single_environment_family(
    capabilities: tuple[RenderWorkerCapabilities, ...],
    *,
    requested_environment_family: str | None,
) -> str:
    families = frozenset(capability.environment_family for capability in capabilities)
    if len(families) != 1:
        raise RenderStatusContractError(
            error_code="multiple_render_environments_blocked",
            reason="L3B private beta supports only one active render environment family",
            blocked_resource="environment_family",
        )
    environment_family = next(iter(families))
    if requested_environment_family is not None:
        requested = _portable_ref(
            requested_environment_family,
            field_name="requested_environment_family",
        )
        if requested != environment_family:
            raise RenderStatusContractError(
                error_code="render_environment_family_mismatch",
                reason="requested render environment does not match the active pool family",
                blocked_resource="requested_environment_family",
            )
    return environment_family


def _pool_plan(
    *,
    pool_id: str,
    scope: TenantScope,
    source_session_id: str,
    environment_family: str,
    active_environment_ref: str,
    required_client_version: str,
    render_profile_id: str,
    capabilities: tuple[RenderWorkerCapabilities, ...],
    ready_workers: tuple[RenderWorkerCapabilities, ...],
    degraded_worker_count: int,
    unavailable_worker_count: int,
    active_render_jobs: int,
    queued_render_jobs: int,
    queue_admission: RenderQueueAdmission | None,
    status: str,
    lease_preview_allowed: bool,
    fallback_options: tuple[RenderFallbackOption, ...],
    patch_client_compatibility: RenderPatchClientCompatibility | None = None,
) -> RenderWorkerPoolPlan:
    return RenderWorkerPoolPlan(
        pool_id=pool_id,
        source_session_id=source_session_id,
        environment_family=environment_family,
        active_environment_ref=active_environment_ref,
        required_client_version=required_client_version,
        render_profile_id=render_profile_id,
        worker_count=len(capabilities),
        ready_worker_count=len(ready_workers),
        degraded_worker_count=degraded_worker_count,
        unavailable_worker_count=unavailable_worker_count,
        selected_worker_refs=tuple(worker.worker_id_ref for worker in ready_workers),
        max_pool_concurrency=(
            queue_admission.max_concurrency if queue_admission is not None else 0
        ),
        hard_concurrency_cap=PRIVATE_BETA_MAX_RENDER_CONCURRENCY,
        active_render_jobs=active_render_jobs,
        queued_render_jobs=queued_render_jobs,
        queue_admission=queue_admission,
        status=status,
        lease_preview_allowed=lease_preview_allowed,
        fallback_options=fallback_options,
        tenant_filters=scope.identity_filters(),
        patch_client_compatibility=patch_client_compatibility,
    )


def _rendered_output_upload_plan(
    *,
    scope: TenantScope,
    render_job_id: str,
    lease_id: str,
    source_session_id: str,
    replay_asset_id: str,
    review_window_id: str,
    target_participant_puuid: str,
    rendered_output_object_ref: str,
    content_type: str,
    container: str,
    byte_size: int,
    checksum_sha256: str,
    selected_window_start_ms: int,
    selected_window_end_ms: int,
    status: str,
    blocked_reason: str | None,
    upload_operations: tuple[str, ...],
    planned_phases: tuple[RenderLeasePhase, ...],
    readiness: RenderReplayControlReadiness,
    fallback_options: tuple[RenderFallbackOption, ...],
    retrieval_allowed: bool,
    signed_url_allowed: bool,
    upload_allowed: bool,
    private_storage_write_allowed: bool,
) -> RenderedReplayOutputUploadPlan:
    return RenderedReplayOutputUploadPlan(
        render_job_id=render_job_id,
        lease_id=lease_id,
        source_session_id=source_session_id,
        replay_asset_id=replay_asset_id,
        review_window_id=review_window_id,
        vod_asset_id=_stable_rendered_vod_asset_id(
            scope=scope,
            source_session_id=source_session_id,
            render_job_id=render_job_id,
            review_window_id=review_window_id,
            checksum_sha256=checksum_sha256,
        ),
        target_participant_puuid=target_participant_puuid,
        rendered_output_object_ref=rendered_output_object_ref,
        upload_intent_ref=_stable_rendered_output_upload_intent_ref(
            scope=scope,
            render_job_id=render_job_id,
            rendered_output_object_ref=rendered_output_object_ref,
            checksum_sha256=checksum_sha256,
        ),
        storage_bucket=RENDERED_OUTPUT_STORAGE_BUCKET,
        storage_privacy_class="private_generated",
        content_type=content_type,
        container=container,
        byte_size=byte_size,
        checksum_sha256=checksum_sha256,
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
        status=status,
        blocked_reason=blocked_reason,
        upload_operations=upload_operations,
        planned_phases=planned_phases,
        readiness=readiness,
        fallback_options=fallback_options,
        tenant_filters=scope.identity_filters(),
        retrieval_allowed=retrieval_allowed,
        signed_url_allowed=signed_url_allowed,
        upload_allowed=upload_allowed,
        private_storage_write_allowed=private_storage_write_allowed,
        checksum_verification_required=upload_allowed,
    )


def _replay_control_readiness(
    *,
    scope: TenantScope,
    source_session_id: str,
    capabilities: RenderWorkerCapabilities,
    required_client_version: str,
    render_profile_id: str,
    recording_path_ref: str,
    recording_path_writable: bool,
    ready: bool,
    status: str,
    blocked_reason: str | None,
    fallback_options: tuple[RenderFallbackOption, ...],
    patch_client_compatibility: RenderPatchClientCompatibility | None,
) -> RenderReplayControlReadiness:
    not_ready_reasons = _replay_control_not_ready_reasons(
        capabilities=capabilities,
        blocked_reason=blocked_reason,
        recording_path_writable=recording_path_writable,
    )
    failure_code = (
        PREFLIGHT_FAILURE_CODE_BY_REASON[not_ready_reasons[0]] if not_ready_reasons else None
    )
    return RenderReplayControlReadiness(
        source_session_id=source_session_id,
        worker_id_ref=capabilities.worker_id_ref,
        environment_family=capabilities.environment_family,
        required_client_version=required_client_version,
        render_profile_id=render_profile_id,
        recording_path_ref=recording_path_ref,
        ready=ready,
        status=status,
        blocked_reason=blocked_reason,
        failure_code=failure_code,
        not_ready_reasons=not_ready_reasons,
        replay_control_enabled=capabilities.replay_control_enabled,
        replay_api_reachable=capabilities.replay_api_reachable,
        replay_api_schema_compatible=capabilities.replay_api_schema_compatible,
        recording_path_writable=recording_path_writable,
        patch_client_compatibility=patch_client_compatibility,
        fallback_options=fallback_options,
        tenant_filters=scope.identity_filters(),
        lease_preview_allowed=ready,
        evidence_writes_allowed=ready,
    )


def _replay_control_blocked_reason(
    *,
    capabilities: RenderWorkerCapabilities,
    compatibility: RenderPatchClientCompatibility,
    recording_path_writable: bool,
) -> str | None:
    if compatibility.blocked_reason == "unsupported_patch_or_client":
        return compatibility.blocked_reason
    if capabilities.health != RenderWorkerHealth.READY:
        return "render_worker_not_ready"
    if not capabilities.replay_control_enabled:
        return "replay_control_disabled"
    if not capabilities.replay_api_reachable:
        return "replay_api_unreachable"
    if not capabilities.replay_api_schema_compatible:
        return "replay_api_schema_changed"
    if not recording_path_writable:
        return "recording_path_not_writable"
    if not compatibility.compatible:
        return compatibility.blocked_reason or "render_environment_not_compatible_or_ready"
    return None


def _replay_control_not_ready_reasons(
    *,
    capabilities: RenderWorkerCapabilities,
    blocked_reason: str | None,
    recording_path_writable: bool,
) -> tuple[str, ...]:
    reasons = list(capabilities.preflight_not_ready_reasons)
    if not recording_path_writable:
        reasons.append("recording_path_not_writable")
    if blocked_reason is not None and blocked_reason in PREFLIGHT_FAILURE_CODE_BY_REASON:
        reasons.append(blocked_reason)
    return tuple(dict.fromkeys(reasons))


def _assert_known_render_job_status(status: str) -> None:
    if status not in REPLAY_RENDER_JOB_STATES:
        raise RenderStatusContractError(
            error_code="invalid_render_job_status",
            reason="render status must use the canonical replay_render_jobs state machine",
            blocked_resource="replay_render_jobs.status",
        )


def _normalize_render_failure_code(failure_code: RenderFailureCode | str) -> RenderFailureCode:
    if isinstance(failure_code, RenderFailureCode):
        return failure_code
    try:
        return RenderFailureCode(failure_code)
    except ValueError as exc:
        raise RenderStatusContractError(
            error_code="invalid_render_failure_code",
            reason="render failures must use the required L3B render failure enum",
            blocked_resource="replay_render_jobs.failure_code",
        ) from exc


def _render_failure_mapping(
    *,
    failure_code: RenderFailureCode,
    render_job_status: str,
    title: str,
    message: str,
    next_actions: tuple[str, ...],
    retry_allowed: bool,
    timeline_only_allowed: bool,
    fallback_video_allowed: bool = False,
    delete_source_allowed: bool = False,
    wait_for_capacity_allowed: bool = False,
    review_unit_restored: bool = True,
) -> RenderFailureMessageMapping:
    fallback_options: tuple[RenderFallbackOption, ...] = tuple(
        option
        for option, enabled in (
            (RenderFallbackOption.TIMELINE_ONLY_REVIEW, timeline_only_allowed),
            (RenderFallbackOption.MANUAL_VIDEO_UPLOAD, fallback_video_allowed),
            (RenderFallbackOption.RETRY_COMPATIBLE_ENVIRONMENT, retry_allowed),
        )
        if enabled
    )
    return RenderFailureMessageMapping(
        failure_code=failure_code,
        render_job_status=render_job_status,
        title=title,
        message=message,
        next_actions=next_actions,
        fallback_options=fallback_options,
        retry_allowed=retry_allowed,
        wait_for_capacity_allowed=wait_for_capacity_allowed,
        timeline_only_allowed=timeline_only_allowed,
        fallback_video_allowed=fallback_video_allowed,
        delete_source_allowed=delete_source_allowed,
        review_unit_consumed=False,
        review_unit_restored=review_unit_restored,
        vod_evidence_available=False,
    )


def _non_empty_tuple(values: tuple[str, ...], *, field_name: str) -> tuple[str, ...]:
    normalized = tuple(_portable_ref(value, field_name=field_name) for value in values)
    if not normalized:
        raise RenderStatusContractError(
            error_code="capability_value_required",
            reason=f"{field_name} must include at least one portable value",
            blocked_resource=field_name,
        )
    return normalized


def _private_beta_concurrency(value: int) -> int:
    if value < 1:
        raise RenderStatusContractError(
            error_code="invalid_worker_concurrency",
            reason="render worker max_concurrency must be at least 1",
            blocked_resource="max_concurrency",
        )
    if value > PRIVATE_BETA_MAX_RENDER_CONCURRENCY:
        raise RenderStatusContractError(
            error_code="render_concurrency_cap_exceeded",
            reason=(
                "private beta render workers may not advertise concurrency above "
                f"{PRIVATE_BETA_MAX_RENDER_CONCURRENCY}"
            ),
            blocked_resource="max_concurrency",
        )
    return value


def _require_rendered_output_content_type(content_type: str) -> tuple[str, str]:
    normalized = content_type.strip().lower()
    if normalized not in RENDERED_OUTPUT_CONTENT_TYPES:
        raise RenderStatusContractError(
            error_code="unsupported_render_output_content_type",
            reason="rendered replay outputs must be WebM or MP4 video files",
            blocked_resource="rendered_output.content_type",
        )
    return normalized, RENDERED_OUTPUT_CONTENT_TYPES[normalized]


def _require_checksum_sha256(checksum_sha256: str) -> str:
    normalized = checksum_sha256.strip().lower()
    if len(normalized) != 64 or any(char not in "0123456789abcdef" for char in normalized):
        raise RenderStatusContractError(
            error_code="invalid_rendered_output_checksum",
            reason="rendered replay output checksum must be a SHA-256 hex digest",
            blocked_resource="rendered_output.checksum_sha256",
        )
    return normalized


def _require_positive_byte_size(byte_size: int) -> None:
    if byte_size <= 0:
        raise RenderStatusContractError(
            error_code="invalid_rendered_output_size",
            reason="rendered replay output byte_size must be positive",
            blocked_resource="rendered_output.byte_size",
        )


def _portable_ref(value: str, *, field_name: str) -> str:
    normalized = _require_non_empty(value, field_name=field_name)
    if (
        normalized.startswith("/")
        or normalized.startswith("\\")
        or "://" in normalized
        or "\\" in normalized
    ):
        raise RenderStatusContractError(
            error_code="non_portable_worker_binding",
            reason=f"{field_name} must be a portable reference, not a host path or URL",
            blocked_resource=field_name,
        )
    return normalized


def _require_non_empty(value: str, *, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise RenderStatusContractError(
            error_code="contract_value_required",
            reason=f"{field_name} is required for render status contracts",
            blocked_resource=field_name,
        )
    return normalized


def _stable_lease_id(
    *,
    scope: TenantScope,
    source_session_id: str,
    render_job_id: str,
    worker_id_ref: str,
) -> str:
    digest = sha256(
        "|".join(
            (
                scope.tenant_id,
                scope.user_id,
                source_session_id,
                render_job_id,
                worker_id_ref,
            )
        ).encode("utf-8")
    ).hexdigest()[:24]
    return f"render-lease-{digest}"


def _stable_render_job_id(
    *,
    scope: TenantScope,
    source_session_id: str,
    replay_asset_id: str,
    review_window_id: str,
) -> str:
    digest = sha256(
        "|".join(
            (
                scope.tenant_id,
                scope.user_id,
                source_session_id,
                replay_asset_id,
                review_window_id,
            )
        ).encode("utf-8")
    ).hexdigest()[:24]
    return f"replay-render-job-{digest}"


def _stable_pool_id(
    *,
    scope: TenantScope,
    source_session_id: str,
    environment_family: str,
    active_environment_ref: str,
) -> str:
    digest = sha256(
        "|".join(
            (
                scope.tenant_id,
                scope.user_id,
                source_session_id,
                environment_family,
                active_environment_ref,
            )
        ).encode("utf-8")
    ).hexdigest()[:24]
    return f"render-worker-pool-{digest}"


def _stable_rendered_vod_asset_id(
    *,
    scope: TenantScope,
    source_session_id: str,
    render_job_id: str,
    review_window_id: str,
    checksum_sha256: str,
) -> str:
    digest = sha256(
        "|".join(
            (
                scope.tenant_id,
                scope.user_id,
                source_session_id,
                render_job_id,
                review_window_id,
                checksum_sha256,
            )
        ).encode("utf-8")
    ).hexdigest()[:24]
    return f"rendered-vod-asset-{digest}"


def _stable_rendered_output_upload_intent_ref(
    *,
    scope: TenantScope,
    render_job_id: str,
    rendered_output_object_ref: str,
    checksum_sha256: str,
) -> str:
    digest = sha256(
        "|".join(
            (
                scope.tenant_id,
                scope.user_id,
                render_job_id,
                rendered_output_object_ref,
                checksum_sha256,
            )
        ).encode("utf-8")
    ).hexdigest()[:24]
    return f"rendered-output-upload-{digest}"
