from datetime import datetime
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.active_match_lockout import (
    ActiveMatchLockoutError,
    assert_post_game_source_session,
    post_game_http_exception,
)
from app.coach_notebook import build_coach_minute_notebook
from app.model_synthesis import (
    build_model_synthesis_report_section,
    generate_model_coach_card_payload,
)
from app.render_status import (
    RenderFailureCode,
    RenderLeasePhase,
    RenderStatusContractError,
    RenderWorkerHealth,
    build_render_heartbeat_receipt,
    build_render_status_snapshot,
    detect_patch_client_compatibility,
    evaluate_replay_control_readiness,
    map_render_failure_to_user_message,
    plan_render_worker_pool_environment,
    plan_rendered_replay_output_upload,
    plan_replay_render_job_orchestration,
    plan_selected_window_replay_launch_control,
    preview_render_queue_admission,
    preview_render_worker_lease,
    preview_render_worker_lifecycle,
    private_beta_render_notice,
    private_beta_render_profile,
    register_render_worker_capabilities,
    render_failure_code_values,
)
from app.review_window_selection import (
    MAX_REVIEW_WINDOW_CANDIDATES,
    ReviewWindowCandidate,
    ReviewWindowSelectionContractError,
    evaluate_review_window_evidence_compatibility,
    select_review_window_for_vod_processing,
)
from app.riot import (
    MIN_REVIEWABLE_GAME_DURATION_SECONDS,
    DerivedMatchCandidate,
    RiotApiError,
    RiotPlatformRoute,
    RiotVerificationLevel,
    analyze_l2_basic_stat_timeline,
    build_manual_lookup_preview,
    derive_l1_metrics_and_review_windows,
    fetch_verified_rank_context,
    generate_l2_adc_win_condition_note,
    generate_l2_reviewed_moment_context_notes,
    generate_timeline_candidate_claims,
    import_match_detail_and_timeline,
    import_match_list,
    import_ranked_match_summaries,
    l1_riot_readiness,
    normalize_match_detail_subject_rows,
    pick_compact_eligible_matches,
    resolve_riot_id_to_puuid,
    synthesize_timeline_coach_card_report,
    track_l2_cs_min_phases,
)
from app.settings import ApiSettings
from app.source_lifecycle import (
    SourceLifecycleError,
    SourceLifecycleRegistry,
    SourceLineageEdge,
    SourceObjectKind,
    SourceObjectRecord,
    build_vod_replay_deletion_summary,
    deletion_propagation_object_kind_values,
    has_vod_replay_deletion_surface,
)
from app.storage_contract import (
    FallbackVideoReason,
    RedactedSharingState,
    StorageContractError,
    UploadIntentKind,
    UploadRetentionPolicy,
    create_fallback_video_upload_path,
    create_private_upload_intent,
    private_bucket_policy_values,
)
from app.tenant import TenantScope, tenant_scope_from_headers
from app.vod_observations import (
    VodObservationValidationError,
    get_vod_observation_evidence,
    merge_vod_observations_into_notebook,
    store_vod_observation_evidence,
)
from app.vod_review_jobs import (
    VodReviewJobError,
    claim_next_vod_review_job,
    get_vod_review_job,
    mark_vod_review_job_ready,
    request_vod_review_job,
    update_vod_review_job_progress,
)


class SourceDeletionObjectInput(BaseModel):
    source_object_id: str = Field(min_length=1)
    object_kind: SourceObjectKind


class SourceDeletionRequest(BaseModel):
    source_object_id: str = Field(min_length=1)
    source_object_kind: SourceObjectKind = SourceObjectKind.SOURCE_SESSION
    deletion_request_id: str = Field(min_length=1)
    descendants: list[SourceDeletionObjectInput] = Field(default_factory=lambda: [])


class ReportExportRequest(BaseModel):
    export_request_id: str = Field(min_length=1)
    report_ids: list[str] = Field(min_length=1, max_length=25)


class ManualLookupPreviewRequest(BaseModel):
    manual_lookup_session_id: str = Field(min_length=1)
    game_name: str = Field(min_length=1, max_length=80)
    tag_line: str = Field(min_length=1, max_length=32)
    platform_route: RiotPlatformRoute


class PuuidResolutionRequest(BaseModel):
    game_name: str = Field(min_length=1, max_length=80)
    tag_line: str = Field(min_length=1, max_length=32)
    platform_route: RiotPlatformRoute


class VerifiedRankContextRequest(BaseModel):
    puuid: str = Field(min_length=1, max_length=128)
    platform_route: RiotPlatformRoute


class MatchListImportRequest(BaseModel):
    puuid: str = Field(min_length=1, max_length=128)
    platform_route: RiotPlatformRoute
    start: int = Field(default=0, ge=0)
    count: int = Field(default=20, ge=1, le=100)
    queue: int | None = Field(default=420)
    # Riot match-v5 `type` filter; "ranked" covers Solo/Duo (420) + Flex (440)
    # in one recency-ordered list. Callers wanting both queues send
    # queue=None + queue_type="ranked".
    queue_type: Literal["ranked", "normal", "tourney", "tutorial"] | None = Field(default=None)


class RankedMatchSummariesRequest(BaseModel):
    puuid: str = Field(min_length=1, max_length=128)
    platform_route: RiotPlatformRoute
    # Mirrors the Riot client's 20-game match history page.
    count: int = Field(default=20, ge=1, le=20)


class MatchDetailTimelineImportRequest(BaseModel):
    riot_match_id: str = Field(min_length=1, max_length=128)
    platform_route: RiotPlatformRoute
    source_session_id: str = Field(min_length=1, max_length=128)


class NormalizedMatchSubjectRowsRequest(BaseModel):
    match_detail_payload: dict[str, object]
    platform_route: RiotPlatformRoute
    subject_puuid: str = Field(min_length=1, max_length=128)
    verification_level: RiotVerificationLevel = RiotVerificationLevel.MANUAL_PREVIEW
    manual_lookup_session_id: str | None = Field(default=None, max_length=128)
    riot_account_profile_id: str | None = Field(default=None, max_length=128)
    riot_account_link_id: str | None = Field(default=None, max_length=128)
    rank_tier: str | None = Field(default=None, max_length=32)
    rank_context_source: str | None = Field(default=None, max_length=48)


class DerivedReviewWindowsRequest(BaseModel):
    match_detail_payload: dict[str, object]
    timeline_payload: dict[str, object]
    platform_route: RiotPlatformRoute
    subject_puuid: str = Field(min_length=1, max_length=128)
    source_session_id: str = Field(min_length=1, max_length=128)
    source_session_state: str = Field(min_length=1, max_length=48)
    verification_level: RiotVerificationLevel = RiotVerificationLevel.MANUAL_PREVIEW
    manual_lookup_session_id: str | None = Field(default=None, max_length=128)
    rank_tier: str | None = Field(default=None, max_length=32)
    rank_context_source: str | None = Field(default=None, max_length=48)
    source_object_id: str | None = Field(default=None, max_length=128)
    synthesis_mode: Literal["deterministic", "model_with_fallback"] = "deterministic"
    # Report tier: "auto" keeps the legacy behavior (merge VOD evidence when it
    # happens to exist), "general" is the overview tier (post-game data only,
    # no VOD review), "deep" is the in-depth tier (requires stored VOD
    # observation evidence and runs the v8 subject-centric deep synthesis with
    # the replay_review section).
    analysis_depth: Literal["auto", "general", "deep"] = "auto"


class CompactEligibleMatchPickerRequest(BaseModel):
    candidates: list[DerivedReviewWindowsRequest] = Field(min_length=1, max_length=10)
    limit: int = Field(default=3, ge=1, le=5)


class VodReplayUploadIntentRequest(BaseModel):
    source_session_id: str = Field(min_length=1, max_length=128)
    source_session_state: str = Field(min_length=1, max_length=48)
    intent_kind: UploadIntentKind
    review_scope: str = Field(min_length=1, max_length=48)
    original_filename: str = Field(min_length=1, max_length=260)
    content_type: str = Field(min_length=1, max_length=160)
    byte_size: int = Field(gt=0)
    checksum_sha256: str = Field(min_length=64, max_length=64)
    processing_consent_confirmed: bool
    retention_policy: UploadRetentionPolicy
    audio_processing_allowed: bool = False
    redacted_sharing_state: RedactedSharingState = RedactedSharingState.REDACTED_COPY_REQUIRED


class FallbackVideoUploadPathRequest(BaseModel):
    source_session_id: str = Field(min_length=1, max_length=128)
    source_session_state: str = Field(min_length=1, max_length=48)
    review_window_id: str = Field(min_length=1, max_length=128)
    fallback_reason: FallbackVideoReason
    original_filename: str = Field(min_length=1, max_length=260)
    content_type: str = Field(min_length=1, max_length=160)
    byte_size: int = Field(gt=0)
    checksum_sha256: str = Field(min_length=64, max_length=64)
    processing_consent_confirmed: bool
    retention_policy: UploadRetentionPolicy
    audio_processing_allowed: bool = False
    redacted_sharing_state: RedactedSharingState = RedactedSharingState.REDACTED_COPY_REQUIRED
    parent_replay_render_job_id: str | None = Field(default=None, max_length=128)
    parent_replay_render_status: str | None = Field(default=None, max_length=64)


class ReviewWindowSourceRequirementRequest(BaseModel):
    claim_class: str = Field(min_length=1, max_length=96)
    evidence_scope: str = Field(min_length=1, max_length=64)


class ReviewWindowSelectionCandidateRequest(BaseModel):
    review_window_id: str = Field(min_length=1, max_length=128)
    tenant_id: str = Field(min_length=1, max_length=128)
    user_id: str = Field(min_length=1, max_length=128)
    source_session_id: str = Field(min_length=1, max_length=128)
    match_id: str = Field(min_length=1, max_length=128)
    start_ms: int = Field(ge=0)
    end_ms: int = Field(gt=0)
    selection_reason: str = Field(min_length=1, max_length=400)
    support_label: str = Field(min_length=1, max_length=64)
    evidence_scope: str = Field(min_length=1, max_length=64)
    primary_evidence_item_id: str = Field(min_length=1, max_length=128)
    priority: int = Field(ge=0, le=100)
    role: str = Field(min_length=1, max_length=32)
    rank_band: str = Field(min_length=1, max_length=48)
    rank_context_source: str = Field(min_length=1, max_length=48)
    coaching_depth: str = Field(min_length=1, max_length=96)
    role_taxonomy_key: str = Field(min_length=1, max_length=128)
    habit_pattern_key: str = Field(min_length=1, max_length=128)
    source_requirements: list[ReviewWindowSourceRequirementRequest] = Field(
        min_length=1,
        max_length=10,
    )
    status: str = Field(default="candidate", min_length=1, max_length=48)

    def as_candidate(self) -> ReviewWindowCandidate:
        return ReviewWindowCandidate(
            review_window_id=self.review_window_id,
            tenant_id=self.tenant_id,
            user_id=self.user_id,
            source_session_id=self.source_session_id,
            match_id=self.match_id,
            start_ms=self.start_ms,
            end_ms=self.end_ms,
            selection_reason=self.selection_reason,
            support_label=self.support_label,
            evidence_scope=self.evidence_scope,
            primary_evidence_item_id=self.primary_evidence_item_id,
            priority=self.priority,
            role=self.role,
            rank_band=self.rank_band,
            rank_context_source=self.rank_context_source,
            coaching_depth=self.coaching_depth,
            role_taxonomy_key=self.role_taxonomy_key,
            habit_pattern_key=self.habit_pattern_key,
            source_requirements=tuple(
                evaluate_review_window_evidence_compatibility(
                    requirement.claim_class,
                    requirement.evidence_scope,
                )
                for requirement in self.source_requirements
            ),
            status=self.status,
        )


class ReviewWindowSelectionRequest(BaseModel):
    source_session_id: str = Field(min_length=1, max_length=128)
    source_session_state: str = Field(min_length=1, max_length=48)
    candidates: list[ReviewWindowSelectionCandidateRequest] = Field(
        min_length=1,
        max_length=MAX_REVIEW_WINDOW_CANDIDATES,
    )
    requested_review_window_id: str | None = Field(default=None, max_length=128)
    requested_review_scope: str = Field(default="selected_window", min_length=1, max_length=48)
    full_game_rendering_requested: bool = False
    native_capture_requested: bool = False


class RenderWorkerCapabilitiesRequest(BaseModel):
    worker_id_ref: str = Field(min_length=1, max_length=128)
    environment_family: str = Field(min_length=1, max_length=128)
    supported_client_versions: list[str] = Field(min_length=1, max_length=20)
    supported_profiles: list[str] = Field(min_length=1, max_length=20)
    max_concurrency: int = Field(ge=1, le=64)
    health: RenderWorkerHealth
    replay_control_enabled: bool
    replay_api_reachable: bool
    replay_api_schema_compatible: bool


class RenderLeasePreviewRequest(BaseModel):
    source_session_id: str = Field(min_length=1, max_length=128)
    source_session_state: str = Field(min_length=1, max_length=48)
    render_job_id: str = Field(min_length=1, max_length=128)
    current_status: str = Field(min_length=1, max_length=64)
    required_client_version: str = Field(min_length=1, max_length=128)
    render_profile_id: str = Field(min_length=1, max_length=128)
    capabilities: RenderWorkerCapabilitiesRequest
    source_deleted: bool = False


class RenderHeartbeatRequest(BaseModel):
    source_session_state: str = Field(min_length=1, max_length=48)
    render_job_id: str = Field(min_length=1, max_length=128)
    lease_id: str = Field(min_length=1, max_length=128)
    current_status: str = Field(min_length=1, max_length=64)
    phase: RenderLeasePhase
    source_deleted: bool = False


class RenderStatusSnapshotRequest(BaseModel):
    render_job_id: str = Field(min_length=1, max_length=128)
    status: str = Field(min_length=1, max_length=64)
    source_deleted_at: datetime | None = None
    lease_expires_at: datetime | None = None
    phase_heartbeat_at: datetime | None = None


class RenderFailureMappingRequest(BaseModel):
    failure_code: RenderFailureCode


class RenderWorkerLifecyclePreviewRequest(BaseModel):
    source_tenant_id: str = Field(min_length=1, max_length=128)
    source_user_id: str = Field(min_length=1, max_length=128)
    source_session_id: str = Field(min_length=1, max_length=128)
    source_session_state: str = Field(min_length=1, max_length=48)
    render_job_id: str = Field(min_length=1, max_length=128)
    current_status: str = Field(min_length=1, max_length=64)
    required_client_version: str = Field(min_length=1, max_length=128)
    render_profile_id: str = Field(min_length=1, max_length=128)
    capabilities: RenderWorkerCapabilitiesRequest
    phase: RenderLeasePhase = RenderLeasePhase.WORKER_PREFLIGHT
    source_deleted: bool = False
    ttl_seconds: int = Field(default=120, ge=1, le=120)


class RenderQueueAdmissionRequest(BaseModel):
    capabilities: RenderWorkerCapabilitiesRequest
    active_render_jobs: int = Field(ge=0)
    queued_render_jobs: int = Field(ge=0)


class RenderPatchClientCompatibilityRequest(BaseModel):
    required_client_version: str = Field(min_length=1, max_length=128)
    render_profile_id: str = Field(min_length=1, max_length=128)
    capabilities: list[RenderWorkerCapabilitiesRequest] = Field(min_length=1, max_length=8)
    requested_environment_family: str | None = Field(default=None, max_length=128)


class ReplayRenderJobOrchestrationRequest(BaseModel):
    source_tenant_id: str = Field(min_length=1, max_length=128)
    source_user_id: str = Field(min_length=1, max_length=128)
    source_session_id: str = Field(min_length=1, max_length=128)
    source_session_state: str = Field(min_length=1, max_length=48)
    replay_asset_id: str = Field(min_length=1, max_length=128)
    review_window_id: str = Field(min_length=1, max_length=128)
    match_id: str = Field(min_length=1, max_length=128)
    target_participant_puuid: str = Field(min_length=1, max_length=128)
    selected_window_start_ms: int = Field(ge=0)
    selected_window_end_ms: int = Field(gt=0)
    required_client_version: str = Field(min_length=1, max_length=128)
    render_profile_id: str = Field(min_length=1, max_length=128)
    capabilities: RenderWorkerCapabilitiesRequest
    active_render_jobs: int = Field(ge=0)
    queued_render_jobs: int = Field(ge=0)
    source_deleted: bool = False
    requested_review_scope: str = Field(default="selected_window", min_length=1, max_length=48)
    full_game_rendering_requested: bool = False
    multi_window_bundle_requested: bool = False


class RenderWorkerPoolPlanRequest(BaseModel):
    source_tenant_id: str = Field(min_length=1, max_length=128)
    source_user_id: str = Field(min_length=1, max_length=128)
    source_session_id: str = Field(min_length=1, max_length=128)
    source_session_state: str = Field(min_length=1, max_length=48)
    active_environment_ref: str = Field(min_length=1, max_length=128)
    required_client_version: str = Field(min_length=1, max_length=128)
    render_profile_id: str = Field(min_length=1, max_length=128)
    capabilities: list[RenderWorkerCapabilitiesRequest] = Field(min_length=1, max_length=8)
    active_render_jobs: int = Field(ge=0)
    queued_render_jobs: int = Field(ge=0)
    source_deleted: bool = False
    requested_environment_family: str | None = Field(default=None, max_length=128)


class ReplayControlReadinessRequest(BaseModel):
    source_tenant_id: str = Field(min_length=1, max_length=128)
    source_user_id: str = Field(min_length=1, max_length=128)
    source_session_id: str = Field(min_length=1, max_length=128)
    source_session_state: str = Field(min_length=1, max_length=48)
    required_client_version: str = Field(min_length=1, max_length=128)
    render_profile_id: str = Field(min_length=1, max_length=128)
    capabilities: RenderWorkerCapabilitiesRequest
    recording_path_ref: str = Field(min_length=1, max_length=128)
    recording_path_writable: bool
    source_deleted: bool = False


class SelectedWindowReplayControlRequest(BaseModel):
    source_tenant_id: str = Field(min_length=1, max_length=128)
    source_user_id: str = Field(min_length=1, max_length=128)
    source_session_id: str = Field(min_length=1, max_length=128)
    source_session_state: str = Field(min_length=1, max_length=48)
    render_job_id: str = Field(min_length=1, max_length=128)
    lease_id: str = Field(min_length=1, max_length=128)
    replay_asset_id: str = Field(min_length=1, max_length=128)
    review_window_id: str = Field(min_length=1, max_length=128)
    target_participant_puuid: str = Field(min_length=1, max_length=128)
    input_replay_object_ref: str = Field(min_length=1, max_length=128)
    output_recording_ref: str = Field(min_length=1, max_length=128)
    selected_window_start_ms: int = Field(ge=0)
    selected_window_end_ms: int = Field(gt=0)
    required_client_version: str = Field(min_length=1, max_length=128)
    render_profile_id: str = Field(min_length=1, max_length=128)
    capabilities: RenderWorkerCapabilitiesRequest
    recording_path_ref: str = Field(min_length=1, max_length=128)
    recording_path_writable: bool
    current_status: str = Field(default="leased", min_length=1, max_length=64)
    source_deleted: bool = False
    requested_review_scope: str = Field(default="selected_window", min_length=1, max_length=48)
    full_game_rendering_requested: bool = False
    multi_window_bundle_requested: bool = False


class RenderedReplayOutputUploadRequest(BaseModel):
    source_tenant_id: str = Field(min_length=1, max_length=128)
    source_user_id: str = Field(min_length=1, max_length=128)
    source_session_id: str = Field(min_length=1, max_length=128)
    source_session_state: str = Field(min_length=1, max_length=48)
    render_job_id: str = Field(min_length=1, max_length=128)
    lease_id: str = Field(min_length=1, max_length=128)
    replay_asset_id: str = Field(min_length=1, max_length=128)
    review_window_id: str = Field(min_length=1, max_length=128)
    target_participant_puuid: str = Field(min_length=1, max_length=128)
    rendered_output_object_ref: str = Field(min_length=1, max_length=128)
    selected_window_start_ms: int = Field(ge=0)
    selected_window_end_ms: int = Field(gt=0)
    required_client_version: str = Field(min_length=1, max_length=128)
    render_profile_id: str = Field(min_length=1, max_length=128)
    capabilities: RenderWorkerCapabilitiesRequest
    recording_path_ref: str = Field(min_length=1, max_length=128)
    recording_path_writable: bool
    content_type: str = Field(min_length=1, max_length=160)
    byte_size: int = Field(gt=0)
    checksum_sha256: str = Field(min_length=64, max_length=64)
    current_status: str = Field(default="rendering", min_length=1, max_length=64)
    source_deleted: bool = False
    requested_review_scope: str = Field(default="selected_window", min_length=1, max_length=48)
    full_game_rendering_requested: bool = False
    multi_window_bundle_requested: bool = False


app = FastAPI(
    title="AI LoL Coach API",
    summary="Post-game reviewed moment coaching API shell.",
    version="0.1.0",
)


@app.exception_handler(Exception)
async def _unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    # The web layer renders {error_code, reason}; a bare 500 string body would
    # surface as an unexplained dead report. Never leak one.
    return JSONResponse(
        status_code=500,
        content={
            "error_code": "internal_error",
            "reason": (
                "the coaching backend hit an unexpected error while processing "
                f"this request ({type(exc).__name__}); retrying may succeed"
            ),
            "post_game_only": True,
        },
    )


def _assert_riot_post_game_request(
    request: DerivedReviewWindowsRequest,
    *,
    operation: str,
) -> None:
    try:
        assert_post_game_source_session(request.source_session_state, operation=operation)
    except ActiveMatchLockoutError as exc:
        raise post_game_http_exception(exc) from exc


@app.get("/health", tags=["ops"])
def health() -> dict[str, object]:
    settings = ApiSettings()
    return {
        "status": "ok",
        "service": "api",
        "layer": "L0",
        "dependencies": {
            "database_url_configured": bool(settings.database_url),
            "supabase_url_configured": bool(settings.supabase_url),
            "redis_url_configured": bool(settings.redis_url),
        },
        "secrets_exposed": False,
    }


@app.get("/riot/readiness", tags=["riot"])
def riot_readiness() -> dict[str, object]:
    return l1_riot_readiness()


@app.post(
    "/riot/manual-lookup-sessions",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_manual_lookup_session(
    request: ManualLookupPreviewRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    preview = build_manual_lookup_preview(
        manual_lookup_session_id=request.manual_lookup_session_id,
        game_name=request.game_name,
        tag_line=request.tag_line,
        platform_route=request.platform_route,
    )
    return {
        "status": "preview_created",
        "layer": "L1",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **preview.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/puuid-resolutions",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def resolve_puuid(
    request: PuuidResolutionRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        resolution = resolve_riot_id_to_puuid(
            game_name=request.game_name,
            tag_line=request.tag_line,
            platform_route=request.platform_route,
        )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or status.HTTP_502_BAD_GATEWAY,
            detail={
                "error_code": "riot_puuid_resolution_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "status": "resolved_preview",
        "layer": "L1",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **resolution.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/verified-rank-contexts",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_verified_rank_context(
    request: VerifiedRankContextRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        rank_context = fetch_verified_rank_context(
            puuid=request.puuid,
            platform_route=request.platform_route,
        )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or status.HTTP_502_BAD_GATEWAY,
            detail={
                "error_code": "riot_verified_rank_context_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "status": "rank_context_resolved",
        "layer": "L1",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **rank_context.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/match-list-imports",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_match_list_import(
    request: MatchListImportRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        import_result = import_match_list(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            puuid=request.puuid,
            platform_route=request.platform_route,
            start=request.start,
            count=request.count,
            queue=request.queue,
            queue_type=request.queue_type,
        )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or status.HTTP_502_BAD_GATEWAY,
            detail={
                "error_code": "riot_match_list_import_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "layer": "L1",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **import_result.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


class VodObservationEvidenceRequest(BaseModel):
    # The full vod-observation-evidence-v1 payload from the replay worker.
    evidence: dict[str, object]


@app.post(
    "/vod-replay/vod-observation-evidence",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def create_vod_observation_evidence(
    request: VodObservationEvidenceRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        stored = store_vod_observation_evidence(request.evidence)
    except VodObservationValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "error_code": "vod_observation_evidence_invalid",
                "reason": exc.reason,
                "post_game_only": True,
            },
        ) from exc

    # A tracked in-depth analysis job for this match flips to ready.
    mark_vod_review_job_ready(
        str(request.evidence.get("riot_match_id", "")),
        str(request.evidence.get("subject_puuid", "")),
    )

    return {
        "layer": "L3",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "status": "vod_observation_evidence_stored",
        **stored,
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


class VodReviewRequest(BaseModel):
    riot_match_id: str = Field(min_length=1, max_length=128)
    subject_puuid: str = Field(min_length=1, max_length=128)
    subject_champion: str = Field(min_length=1, max_length=64)
    platform_route: RiotPlatformRoute
    # Match length from Riot data so the capture host can report an honest ETA.
    expected_game_duration_s: float | None = Field(default=None, ge=60, le=7200)


class VodReviewClaimRequest(BaseModel):
    worker_id: str = Field(min_length=1, max_length=128)


class VodReviewProgressRequest(BaseModel):
    riot_match_id: str = Field(min_length=1, max_length=128)
    subject_puuid: str = Field(min_length=1, max_length=128)
    status: str = Field(min_length=1, max_length=48)
    detail: str = Field(default="", max_length=400)
    progress: dict[str, object] = Field(default_factory=lambda: {})
    failure_code: str | None = Field(default=None, max_length=64)


def _vod_review_job_http_error(exc: VodReviewJobError) -> HTTPException:
    return HTTPException(
        status_code=(
            status.HTTP_404_NOT_FOUND
            if exc.error_code == "vod_review_job_not_found"
            else status.HTTP_422_UNPROCESSABLE_ENTITY
        ),
        detail={
            "error_code": exc.error_code,
            "reason": exc.reason,
            "post_game_only": True,
        },
    )


@app.post(
    "/vod-review/requests",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-review"],
)
def create_vod_review_request(
    request: VodReviewRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    evidence = get_vod_observation_evidence(request.riot_match_id, request.subject_puuid)
    try:
        job = request_vod_review_job(
            riot_match_id=request.riot_match_id,
            subject_puuid=request.subject_puuid,
            subject_champion=request.subject_champion,
            platform_route=request.platform_route.value,
            evidence_already_stored=evidence is not None,
            expected_game_duration_s=request.expected_game_duration_s,
        )
    except VodReviewJobError as exc:
        raise _vod_review_job_http_error(exc) from exc

    return {
        "layer": "L3",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "status": "vod_review_job_tracked",
        "job": job,
        "evidence_ready": evidence is not None,
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.get("/vod-review/status", tags=["vod-review"])
def get_vod_review_status(
    riot_match_id: str,
    subject_puuid: str,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    evidence = get_vod_observation_evidence(riot_match_id, subject_puuid)
    job = get_vod_review_job(riot_match_id, subject_puuid)
    return {
        "layer": "L3",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "status": "vod_review_status",
        "job": job,
        "evidence_ready": evidence is not None,
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/vod-review/claims",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-review"],
)
def create_vod_review_claim(
    request: VodReviewClaimRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        job = claim_next_vod_review_job(request.worker_id)
    except VodReviewJobError as exc:
        raise _vod_review_job_http_error(exc) from exc

    return {
        "layer": "L3",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "status": "vod_review_job_claimed" if job is not None else "no_requested_jobs",
        "job": job,
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/vod-review/progress",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-review"],
)
def create_vod_review_progress(
    request: VodReviewProgressRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        job = update_vod_review_job_progress(
            riot_match_id=request.riot_match_id,
            subject_puuid=request.subject_puuid,
            status=request.status,
            detail=request.detail,
            progress=request.progress,
            failure_code=request.failure_code,
        )
    except VodReviewJobError as exc:
        raise _vod_review_job_http_error(exc) from exc

    return {
        "layer": "L3",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "status": "vod_review_progress_recorded",
        "job": job,
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/ranked-match-summaries",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_ranked_match_summaries(
    request: RankedMatchSummariesRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        summaries_result = import_ranked_match_summaries(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            puuid=request.puuid,
            platform_route=request.platform_route,
            count=request.count,
        )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or status.HTTP_502_BAD_GATEWAY,
            detail={
                "error_code": "riot_ranked_match_summaries_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "layer": "L1",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **summaries_result.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/match-detail-timeline-imports",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_match_detail_timeline_import(
    request: MatchDetailTimelineImportRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        import_result = import_match_detail_and_timeline(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            source_session_id=request.source_session_id,
            riot_match_id=request.riot_match_id,
            platform_route=request.platform_route,
        )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or status.HTTP_502_BAD_GATEWAY,
            detail={
                "error_code": "riot_match_detail_timeline_import_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "layer": "L1",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **import_result.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/normalized-match-subjects",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_normalized_match_subject_rows(
    request: NormalizedMatchSubjectRowsRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        result = normalize_match_detail_subject_rows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_detail_payload=request.match_detail_payload,
            platform_route=request.platform_route,
            subject_puuid=request.subject_puuid,
            verification_level=request.verification_level,
            manual_lookup_session_id=request.manual_lookup_session_id,
            riot_account_profile_id=request.riot_account_profile_id,
            riot_account_link_id=request.riot_account_link_id,
            rank_tier=request.rank_tier,
            rank_context_source=request.rank_context_source,
        )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or 422,
            detail={
                "error_code": "riot_match_normalization_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "layer": "L1",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **result.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/derived-review-windows",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_derived_review_windows(
    request: DerivedReviewWindowsRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    _assert_riot_post_game_request(request, operation="coach_card_rendering")
    try:
        normalized_rows = normalize_match_detail_subject_rows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_detail_payload=request.match_detail_payload,
            platform_route=request.platform_route,
            subject_puuid=request.subject_puuid,
            verification_level=request.verification_level,
            manual_lookup_session_id=request.manual_lookup_session_id,
            rank_tier=request.rank_tier,
            rank_context_source=request.rank_context_source,
        )
        derived_result = derive_l1_metrics_and_review_windows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_row=normalized_rows.match,
            participants=normalized_rows.participants,
            user_match_subject=normalized_rows.user_match_subject,
            timeline_payload=request.timeline_payload,
            source_object_id=request.source_object_id,
        )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or 422,
            detail={
                "error_code": "riot_derived_review_windows_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "layer": "L1",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "normalized_rows": normalized_rows.as_dict(),
        **derived_result.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/cs-min-phase-trackers",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_cs_min_phase_tracker(
    request: DerivedReviewWindowsRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    _assert_riot_post_game_request(request, operation="coach_card_rendering")
    try:
        normalized_rows = normalize_match_detail_subject_rows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_detail_payload=request.match_detail_payload,
            platform_route=request.platform_route,
            subject_puuid=request.subject_puuid,
            verification_level=request.verification_level,
            manual_lookup_session_id=request.manual_lookup_session_id,
            rank_tier=request.rank_tier,
            rank_context_source=request.rank_context_source,
        )
        derived_result = derive_l1_metrics_and_review_windows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_row=normalized_rows.match,
            participants=normalized_rows.participants,
            user_match_subject=normalized_rows.user_match_subject,
            timeline_payload=request.timeline_payload,
            source_object_id=request.source_object_id,
        )
        tracker_result = track_l2_cs_min_phases(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            candidate=DerivedMatchCandidate(
                match=normalized_rows.match,
                participants=normalized_rows.participants,
                user_match_subject=normalized_rows.user_match_subject,
                derived_result=derived_result,
            ),
        )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or 422,
            detail={
                "error_code": "riot_cs_min_phase_tracker_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "layer": "L2",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "normalized_rows": normalized_rows.as_dict(),
        "derived_result": derived_result.as_dict(),
        **tracker_result.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/basic-stat-timeline-analysis",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_basic_stat_timeline_analysis(
    request: DerivedReviewWindowsRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    _assert_riot_post_game_request(request, operation="coach_card_rendering")
    try:
        normalized_rows = normalize_match_detail_subject_rows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_detail_payload=request.match_detail_payload,
            platform_route=request.platform_route,
            subject_puuid=request.subject_puuid,
            verification_level=request.verification_level,
            manual_lookup_session_id=request.manual_lookup_session_id,
            rank_tier=request.rank_tier,
            rank_context_source=request.rank_context_source,
        )
        derived_result = derive_l1_metrics_and_review_windows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_row=normalized_rows.match,
            participants=normalized_rows.participants,
            user_match_subject=normalized_rows.user_match_subject,
            timeline_payload=request.timeline_payload,
            source_object_id=request.source_object_id,
        )
        analysis_result = analyze_l2_basic_stat_timeline(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            candidate=DerivedMatchCandidate(
                match=normalized_rows.match,
                participants=normalized_rows.participants,
                user_match_subject=normalized_rows.user_match_subject,
                derived_result=derived_result,
            ),
        )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or 422,
            detail={
                "error_code": "riot_basic_stat_timeline_analysis_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "layer": "L2",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "normalized_rows": normalized_rows.as_dict(),
        "derived_result": derived_result.as_dict(),
        **analysis_result.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/adc-win-condition-notes",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_adc_win_condition_note(
    request: DerivedReviewWindowsRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    _assert_riot_post_game_request(request, operation="coach_card_rendering")
    try:
        normalized_rows = normalize_match_detail_subject_rows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_detail_payload=request.match_detail_payload,
            platform_route=request.platform_route,
            subject_puuid=request.subject_puuid,
            verification_level=request.verification_level,
            manual_lookup_session_id=request.manual_lookup_session_id,
            rank_tier=request.rank_tier,
            rank_context_source=request.rank_context_source,
        )
        derived_result = derive_l1_metrics_and_review_windows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_row=normalized_rows.match,
            participants=normalized_rows.participants,
            user_match_subject=normalized_rows.user_match_subject,
            timeline_payload=request.timeline_payload,
            source_object_id=request.source_object_id,
        )
        note_result = generate_l2_adc_win_condition_note(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            candidate=DerivedMatchCandidate(
                match=normalized_rows.match,
                participants=normalized_rows.participants,
                user_match_subject=normalized_rows.user_match_subject,
                derived_result=derived_result,
            ),
        )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or 422,
            detail={
                "error_code": "riot_adc_win_condition_note_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "layer": "L2",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "normalized_rows": normalized_rows.as_dict(),
        "derived_result": derived_result.as_dict(),
        **note_result.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/reviewed-moment-context-notes",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_reviewed_moment_context_notes(
    request: DerivedReviewWindowsRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    _assert_riot_post_game_request(request, operation="coach_card_rendering")
    try:
        normalized_rows = normalize_match_detail_subject_rows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_detail_payload=request.match_detail_payload,
            platform_route=request.platform_route,
            subject_puuid=request.subject_puuid,
            verification_level=request.verification_level,
            manual_lookup_session_id=request.manual_lookup_session_id,
            rank_tier=request.rank_tier,
            rank_context_source=request.rank_context_source,
        )
        derived_result = derive_l1_metrics_and_review_windows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_row=normalized_rows.match,
            participants=normalized_rows.participants,
            user_match_subject=normalized_rows.user_match_subject,
            timeline_payload=request.timeline_payload,
            source_object_id=request.source_object_id,
        )
        context_result = generate_l2_reviewed_moment_context_notes(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            candidate=DerivedMatchCandidate(
                match=normalized_rows.match,
                participants=normalized_rows.participants,
                user_match_subject=normalized_rows.user_match_subject,
                derived_result=derived_result,
            ),
            match_detail_payload=request.match_detail_payload,
        )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or 422,
            detail={
                "error_code": "riot_reviewed_moment_context_notes_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "layer": "L2",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "normalized_rows": normalized_rows.as_dict(),
        "derived_result": derived_result.as_dict(),
        **context_result.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/timeline-candidate-claims",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_timeline_candidate_claims(
    request: DerivedReviewWindowsRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    _assert_riot_post_game_request(request, operation="model_context_assembly")
    try:
        normalized_rows = normalize_match_detail_subject_rows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_detail_payload=request.match_detail_payload,
            platform_route=request.platform_route,
            subject_puuid=request.subject_puuid,
            verification_level=request.verification_level,
            manual_lookup_session_id=request.manual_lookup_session_id,
            rank_tier=request.rank_tier,
            rank_context_source=request.rank_context_source,
        )
        derived_result = derive_l1_metrics_and_review_windows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_row=normalized_rows.match,
            participants=normalized_rows.participants,
            user_match_subject=normalized_rows.user_match_subject,
            timeline_payload=request.timeline_payload,
            source_object_id=request.source_object_id,
        )
        candidate_result = generate_timeline_candidate_claims(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            candidate=DerivedMatchCandidate(
                match=normalized_rows.match,
                participants=normalized_rows.participants,
                user_match_subject=normalized_rows.user_match_subject,
                derived_result=derived_result,
            ),
        )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or 422,
            detail={
                "error_code": "riot_timeline_candidate_claims_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "layer": "L2",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "normalized_rows": normalized_rows.as_dict(),
        "derived_result": derived_result.as_dict(),
        **candidate_result.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/timeline-coach-card-reports",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_timeline_coach_card_report(
    request: DerivedReviewWindowsRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    _assert_riot_post_game_request(request, operation="report_generation")
    try:
        normalized_rows = normalize_match_detail_subject_rows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_detail_payload=request.match_detail_payload,
            platform_route=request.platform_route,
            subject_puuid=request.subject_puuid,
            verification_level=request.verification_level,
            manual_lookup_session_id=request.manual_lookup_session_id,
            rank_tier=request.rank_tier,
            rank_context_source=request.rank_context_source,
        )
        derived_result = derive_l1_metrics_and_review_windows(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            match_row=normalized_rows.match,
            participants=normalized_rows.participants,
            user_match_subject=normalized_rows.user_match_subject,
            timeline_payload=request.timeline_payload,
            source_object_id=request.source_object_id,
        )
        candidate = DerivedMatchCandidate(
            match=normalized_rows.match,
            participants=normalized_rows.participants,
            user_match_subject=normalized_rows.user_match_subject,
            derived_result=derived_result,
        )
        minute_notebook = build_coach_minute_notebook(
            match_detail_payload=request.match_detail_payload,
            timeline_payload=request.timeline_payload,
            subject_puuid=request.subject_puuid,
        )
        # Remakes/early surrenders skip the VOD requirement and the model call
        # entirely: the deterministic path blocks them with an honest
        # match_too_short_to_review gate instead of erroring or capturing.
        match_too_short = (
            normalized_rows.match.game_duration_seconds
            < MIN_REVIEWABLE_GAME_DURATION_SECONDS
        )
        vod_evidence = (
            None
            if request.analysis_depth == "general" or match_too_short
            else get_vod_observation_evidence(
                normalized_rows.match.riot_match_id,
                request.subject_puuid,
            )
        )
        if request.analysis_depth == "deep" and vod_evidence is None and not match_too_short:
            # The deep tier is defined by the VOD review; without evidence the
            # web app must drive the capture-host job flow first.
            job = get_vod_review_job(
                normalized_rows.match.riot_match_id, request.subject_puuid
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "error_code": "vod_evidence_missing",
                    "reason": (
                        "in-depth analysis requires stored VOD observation "
                        "evidence for this match; request a VOD review job and "
                        "wait for the capture host to finish"
                    ),
                    "vod_review_job": job,
                    "post_game_only": True,
                },
            )
        if vod_evidence is not None:
            minute_notebook = merge_vod_observations_into_notebook(
                minute_notebook, vod_evidence
            )
        model_synthesis_status = "deterministic_only"
        model_synthesis_fallback_reason: str | None = None
        if match_too_short:
            synthesis_result = synthesize_timeline_coach_card_report(
                tenant_id=scope.tenant_id,
                user_id=scope.user_id,
                candidate=candidate,
                minute_notebook=minute_notebook,
            )
            model_synthesis_status = "model_skipped_match_too_short"
        elif request.synthesis_mode == "model_with_fallback":
            claims_result = generate_timeline_candidate_claims(
                tenant_id=scope.tenant_id,
                user_id=scope.user_id,
                candidate=candidate,
            )
            if claims_result.status != "candidate_claims_validated":
                synthesis_result = synthesize_timeline_coach_card_report(
                    tenant_id=scope.tenant_id,
                    user_id=scope.user_id,
                    candidate=candidate,
                    minute_notebook=minute_notebook,
                )
                model_synthesis_status = "model_skipped_claims_blocked"
            else:
                context_result = generate_l2_reviewed_moment_context_notes(
                    tenant_id=scope.tenant_id,
                    user_id=scope.user_id,
                    candidate=candidate,
                    match_detail_payload=request.match_detail_payload,
                )
                outcome = generate_model_coach_card_payload(
                    candidate=candidate,
                    claims=claims_result.candidate_claims,
                    minute_notebook=minute_notebook,
                    context_notes=context_result.notes,
                    analysis_depth=request.analysis_depth,
                )
                if outcome.model_report_payload is None:
                    synthesis_result = synthesize_timeline_coach_card_report(
                        tenant_id=scope.tenant_id,
                        user_id=scope.user_id,
                        candidate=candidate,
                        candidate_claims=claims_result.candidate_claims,
                        context_notes=context_result.notes,
                        minute_notebook=minute_notebook,
                    )
                    model_synthesis_status = outcome.status
                    model_synthesis_fallback_reason = outcome.fallback_reason
                else:
                    model_section = build_model_synthesis_report_section(
                        outcome=outcome,
                        primary_support_label=(claims_result.candidate_claims[0].support_label),
                        visible_limits=claims_result.candidate_claims[0].visible_limits,
                    )
                    synthesis_result = synthesize_timeline_coach_card_report(
                        tenant_id=scope.tenant_id,
                        user_id=scope.user_id,
                        candidate=candidate,
                        candidate_claims=claims_result.candidate_claims,
                        model_report_payload=outcome.model_report_payload,
                        context_notes=context_result.notes,
                        model_output_exempt_sections=outcome.exempt_section_keys,
                        model_synthesis_section=model_section,
                        minute_notebook=minute_notebook,
                    )
                    if synthesis_result.coach_card_published:
                        model_synthesis_status = "model_synthesized"
                    else:
                        model_gate_blocked = any(
                            (check.error_code or "").startswith("model_output")
                            for check in synthesis_result.quality_checks
                        )
                        if model_gate_blocked:
                            synthesis_result = synthesize_timeline_coach_card_report(
                                tenant_id=scope.tenant_id,
                                user_id=scope.user_id,
                                candidate=candidate,
                                candidate_claims=claims_result.candidate_claims,
                                context_notes=context_result.notes,
                                minute_notebook=minute_notebook,
                            )
                            model_synthesis_status = "model_blocked_fell_back"
                            model_synthesis_fallback_reason = "model_output_quality_gate_blocked"
                        else:
                            model_synthesis_status = "blocked"
        else:
            synthesis_result = synthesize_timeline_coach_card_report(
                tenant_id=scope.tenant_id,
                user_id=scope.user_id,
                candidate=candidate,
                minute_notebook=minute_notebook,
            )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or 422,
            detail={
                "error_code": "riot_timeline_coach_card_report_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "layer": "L2",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "normalized_rows": normalized_rows.as_dict(),
        "derived_result": derived_result.as_dict(),
        **synthesis_result.as_dict(),
        "model_synthesis_status": model_synthesis_status,
        "model_synthesis_fallback_reason": model_synthesis_fallback_reason,
        "analysis_depth": request.analysis_depth,
        "vod_evidence_used": vod_evidence is not None,
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/riot/eligible-match-picks",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["riot"],
)
def create_compact_eligible_match_picks(
    request: CompactEligibleMatchPickerRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    candidates: list[DerivedMatchCandidate] = []
    try:
        for candidate_request in request.candidates:
            _assert_riot_post_game_request(candidate_request, operation="coach_card_rendering")
            normalized_rows = normalize_match_detail_subject_rows(
                tenant_id=scope.tenant_id,
                user_id=scope.user_id,
                match_detail_payload=candidate_request.match_detail_payload,
                platform_route=candidate_request.platform_route,
                subject_puuid=candidate_request.subject_puuid,
                verification_level=candidate_request.verification_level,
                manual_lookup_session_id=candidate_request.manual_lookup_session_id,
                rank_tier=candidate_request.rank_tier,
                rank_context_source=candidate_request.rank_context_source,
            )
            derived_result = derive_l1_metrics_and_review_windows(
                tenant_id=scope.tenant_id,
                user_id=scope.user_id,
                match_row=normalized_rows.match,
                participants=normalized_rows.participants,
                user_match_subject=normalized_rows.user_match_subject,
                timeline_payload=candidate_request.timeline_payload,
                source_object_id=candidate_request.source_object_id,
            )
            candidates.append(
                DerivedMatchCandidate(
                    match=normalized_rows.match,
                    participants=normalized_rows.participants,
                    user_match_subject=normalized_rows.user_match_subject,
                    derived_result=derived_result,
                )
            )

        picker_result = pick_compact_eligible_matches(
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
            candidates=tuple(candidates),
            limit=request.limit,
        )
    except RiotApiError as exc:
        raise HTTPException(
            status_code=exc.status_code or 422,
            detail={
                "error_code": "riot_eligible_match_picker_failed",
                "reason": str(exc),
                "post_game_only": True,
            },
        ) from exc

    return {
        "layer": "L1",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **picker_result.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/vod-replay/upload-intents",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def create_vod_replay_upload_intent(
    request: VodReplayUploadIntentRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        intent = create_private_upload_intent(
            scope=scope,
            source_session_id=request.source_session_id,
            source_session_state=request.source_session_state,
            intent_kind=request.intent_kind,
            review_scope=request.review_scope,
            original_filename=request.original_filename,
            content_type=request.content_type,
            byte_size=request.byte_size,
            checksum_sha256=request.checksum_sha256,
            processing_consent_confirmed=request.processing_consent_confirmed,
            retention_policy=request.retention_policy,
            audio_processing_allowed=request.audio_processing_allowed,
            redacted_sharing_state=request.redacted_sharing_state,
        )
    except StorageContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "upload_intent_created",
        "layer": "L3A",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **intent.as_dict(),
        "private_bucket_policies": private_bucket_policy_values(),
        "forbidden_surfaces_enabled": [],
    }


@app.post(
    "/vod-replay/fallback-video-upload-paths",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def create_vod_replay_fallback_video_upload_path(
    request: FallbackVideoUploadPathRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        fallback_path = create_fallback_video_upload_path(
            scope=scope,
            source_session_id=request.source_session_id,
            source_session_state=request.source_session_state,
            review_window_id=request.review_window_id,
            fallback_reason=request.fallback_reason,
            original_filename=request.original_filename,
            content_type=request.content_type,
            byte_size=request.byte_size,
            checksum_sha256=request.checksum_sha256,
            processing_consent_confirmed=request.processing_consent_confirmed,
            retention_policy=request.retention_policy,
            audio_processing_allowed=request.audio_processing_allowed,
            redacted_sharing_state=request.redacted_sharing_state,
            parent_replay_render_job_id=request.parent_replay_render_job_id,
            parent_replay_render_status=request.parent_replay_render_status,
        )
    except StorageContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "fallback_video_upload_path_created",
        "layer": "L3A",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **fallback_path.as_dict(),
        "private_bucket_policies": private_bucket_policy_values(),
        "forbidden_surfaces_enabled": [],
    }


@app.post(
    "/vod-replay/review-window-selections",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def create_vod_replay_review_window_selection(
    request: ReviewWindowSelectionRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        selection = select_review_window_for_vod_processing(
            scope=scope,
            source_session_id=request.source_session_id,
            source_session_state=request.source_session_state,
            candidates=tuple(candidate.as_candidate() for candidate in request.candidates),
            requested_review_window_id=request.requested_review_window_id,
            requested_review_scope=request.requested_review_scope,
            full_game_rendering_requested=request.full_game_rendering_requested,
            native_capture_requested=request.native_capture_requested,
        )
    except ReviewWindowSelectionContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "review_window_selection_created",
        "layer": "L3A",
        **selection.as_dict(),
        "forbidden_surfaces_enabled": [],
    }


@app.get("/vod-replay/private-beta-render-policy", tags=["vod-replay"])
def private_beta_render_policy(
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    return {
        "status": "private_beta_render_policy",
        "layer": "L3B",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "render_profile": private_beta_render_profile().as_dict(),
        "beta_notice": private_beta_render_notice().as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/vod-replay/render-worker-capabilities",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def create_render_worker_capabilities(
    request: RenderWorkerCapabilitiesRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        capabilities = register_render_worker_capabilities(
            worker_id_ref=request.worker_id_ref,
            environment_family=request.environment_family,
            supported_client_versions=tuple(request.supported_client_versions),
            supported_profiles=tuple(request.supported_profiles),
            max_concurrency=request.max_concurrency,
            health=request.health,
            replay_control_enabled=request.replay_control_enabled,
            replay_api_reachable=request.replay_api_reachable,
            replay_api_schema_compatible=request.replay_api_schema_compatible,
        )
    except RenderStatusContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "capabilities_registered",
        "layer": "L3A",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **capabilities.as_dict(),
        "forbidden_surfaces_enabled": [],
    }


@app.post(
    "/vod-replay/render-queue/admission-preview",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def preview_vod_replay_render_queue_admission(
    request: RenderQueueAdmissionRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        capabilities = register_render_worker_capabilities(
            worker_id_ref=request.capabilities.worker_id_ref,
            environment_family=request.capabilities.environment_family,
            supported_client_versions=tuple(request.capabilities.supported_client_versions),
            supported_profiles=tuple(request.capabilities.supported_profiles),
            max_concurrency=request.capabilities.max_concurrency,
            health=request.capabilities.health,
            replay_control_enabled=request.capabilities.replay_control_enabled,
            replay_api_reachable=request.capabilities.replay_api_reachable,
            replay_api_schema_compatible=request.capabilities.replay_api_schema_compatible,
        )
        admission = preview_render_queue_admission(
            capabilities=capabilities,
            active_render_jobs=request.active_render_jobs,
            queued_render_jobs=request.queued_render_jobs,
        )
    except RenderStatusContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "render_queue_admission_previewed",
        "layer": "L3B",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **admission.as_dict(),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post(
    "/vod-replay/render-patch-client-compatibility",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def preview_vod_replay_patch_client_compatibility(
    request: RenderPatchClientCompatibilityRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        capabilities = tuple(
            register_render_worker_capabilities(
                worker_id_ref=capability.worker_id_ref,
                environment_family=capability.environment_family,
                supported_client_versions=tuple(capability.supported_client_versions),
                supported_profiles=tuple(capability.supported_profiles),
                max_concurrency=capability.max_concurrency,
                health=capability.health,
                replay_control_enabled=capability.replay_control_enabled,
                replay_api_reachable=capability.replay_api_reachable,
                replay_api_schema_compatible=capability.replay_api_schema_compatible,
            )
            for capability in request.capabilities
        )
        compatibility = detect_patch_client_compatibility(
            required_client_version=request.required_client_version,
            render_profile_id=request.render_profile_id,
            capabilities=capabilities,
            requested_environment_family=request.requested_environment_family,
        )
    except RenderStatusContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "patch_client_compatibility_previewed",
        "layer": "L3B",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **compatibility.as_dict(),
        "forbidden_surfaces_enabled": [],
    }


@app.post(
    "/vod-replay/render-jobs/orchestration-preview",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def preview_vod_replay_render_job_orchestration(
    request: ReplayRenderJobOrchestrationRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        capabilities = register_render_worker_capabilities(
            worker_id_ref=request.capabilities.worker_id_ref,
            environment_family=request.capabilities.environment_family,
            supported_client_versions=tuple(request.capabilities.supported_client_versions),
            supported_profiles=tuple(request.capabilities.supported_profiles),
            max_concurrency=request.capabilities.max_concurrency,
            health=request.capabilities.health,
            replay_control_enabled=request.capabilities.replay_control_enabled,
            replay_api_reachable=request.capabilities.replay_api_reachable,
            replay_api_schema_compatible=request.capabilities.replay_api_schema_compatible,
        )
        plan = plan_replay_render_job_orchestration(
            scope=scope,
            source_tenant_id=request.source_tenant_id,
            source_user_id=request.source_user_id,
            source_session_id=request.source_session_id,
            source_session_state=request.source_session_state,
            replay_asset_id=request.replay_asset_id,
            review_window_id=request.review_window_id,
            match_id=request.match_id,
            target_participant_puuid=request.target_participant_puuid,
            selected_window_start_ms=request.selected_window_start_ms,
            selected_window_end_ms=request.selected_window_end_ms,
            required_client_version=request.required_client_version,
            render_profile_id=request.render_profile_id,
            capabilities=capabilities,
            active_render_jobs=request.active_render_jobs,
            queued_render_jobs=request.queued_render_jobs,
            source_deleted=request.source_deleted,
            requested_review_scope=request.requested_review_scope,
            full_game_rendering_requested=request.full_game_rendering_requested,
            multi_window_bundle_requested=request.multi_window_bundle_requested,
        )
    except RenderStatusContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "render_job_orchestration_previewed",
        "layer": "L3B",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **plan.as_dict(),
        "forbidden_surfaces_enabled": [],
    }


@app.post(
    "/vod-replay/render-worker-pool/plan-preview",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def preview_vod_replay_render_worker_pool_plan(
    request: RenderWorkerPoolPlanRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        capabilities = tuple(
            register_render_worker_capabilities(
                worker_id_ref=capability.worker_id_ref,
                environment_family=capability.environment_family,
                supported_client_versions=tuple(capability.supported_client_versions),
                supported_profiles=tuple(capability.supported_profiles),
                max_concurrency=capability.max_concurrency,
                health=capability.health,
                replay_control_enabled=capability.replay_control_enabled,
                replay_api_reachable=capability.replay_api_reachable,
                replay_api_schema_compatible=capability.replay_api_schema_compatible,
            )
            for capability in request.capabilities
        )
        plan = plan_render_worker_pool_environment(
            scope=scope,
            source_tenant_id=request.source_tenant_id,
            source_user_id=request.source_user_id,
            source_session_id=request.source_session_id,
            source_session_state=request.source_session_state,
            active_environment_ref=request.active_environment_ref,
            required_client_version=request.required_client_version,
            render_profile_id=request.render_profile_id,
            capabilities=capabilities,
            active_render_jobs=request.active_render_jobs,
            queued_render_jobs=request.queued_render_jobs,
            source_deleted=request.source_deleted,
            requested_environment_family=request.requested_environment_family,
        )
    except RenderStatusContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "render_worker_pool_plan_previewed",
        "layer": "L3B",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **plan.as_dict(),
        "forbidden_surfaces_enabled": [],
    }


@app.post(
    "/vod-replay/replay-control/readiness-preview",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def preview_vod_replay_control_readiness(
    request: ReplayControlReadinessRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        capabilities = register_render_worker_capabilities(
            worker_id_ref=request.capabilities.worker_id_ref,
            environment_family=request.capabilities.environment_family,
            supported_client_versions=tuple(request.capabilities.supported_client_versions),
            supported_profiles=tuple(request.capabilities.supported_profiles),
            max_concurrency=request.capabilities.max_concurrency,
            health=request.capabilities.health,
            replay_control_enabled=request.capabilities.replay_control_enabled,
            replay_api_reachable=request.capabilities.replay_api_reachable,
            replay_api_schema_compatible=request.capabilities.replay_api_schema_compatible,
        )
        readiness = evaluate_replay_control_readiness(
            scope=scope,
            source_tenant_id=request.source_tenant_id,
            source_user_id=request.source_user_id,
            source_session_id=request.source_session_id,
            source_session_state=request.source_session_state,
            required_client_version=request.required_client_version,
            render_profile_id=request.render_profile_id,
            capabilities=capabilities,
            recording_path_ref=request.recording_path_ref,
            recording_path_writable=request.recording_path_writable,
            source_deleted=request.source_deleted,
        )
    except RenderStatusContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "replay_control_readiness_previewed",
        "layer": "L3B",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **readiness.as_dict(),
        "forbidden_surfaces_enabled": [],
    }


@app.post(
    "/vod-replay/render-control/selected-window-preview",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def preview_vod_replay_selected_window_control(
    request: SelectedWindowReplayControlRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        capabilities = register_render_worker_capabilities(
            worker_id_ref=request.capabilities.worker_id_ref,
            environment_family=request.capabilities.environment_family,
            supported_client_versions=tuple(request.capabilities.supported_client_versions),
            supported_profiles=tuple(request.capabilities.supported_profiles),
            max_concurrency=request.capabilities.max_concurrency,
            health=request.capabilities.health,
            replay_control_enabled=request.capabilities.replay_control_enabled,
            replay_api_reachable=request.capabilities.replay_api_reachable,
            replay_api_schema_compatible=request.capabilities.replay_api_schema_compatible,
        )
        plan = plan_selected_window_replay_launch_control(
            scope=scope,
            source_tenant_id=request.source_tenant_id,
            source_user_id=request.source_user_id,
            source_session_id=request.source_session_id,
            source_session_state=request.source_session_state,
            render_job_id=request.render_job_id,
            lease_id=request.lease_id,
            replay_asset_id=request.replay_asset_id,
            review_window_id=request.review_window_id,
            target_participant_puuid=request.target_participant_puuid,
            input_replay_object_ref=request.input_replay_object_ref,
            output_recording_ref=request.output_recording_ref,
            selected_window_start_ms=request.selected_window_start_ms,
            selected_window_end_ms=request.selected_window_end_ms,
            required_client_version=request.required_client_version,
            render_profile_id=request.render_profile_id,
            capabilities=capabilities,
            recording_path_ref=request.recording_path_ref,
            recording_path_writable=request.recording_path_writable,
            current_status=request.current_status,
            source_deleted=request.source_deleted,
            requested_review_scope=request.requested_review_scope,
            full_game_rendering_requested=request.full_game_rendering_requested,
            multi_window_bundle_requested=request.multi_window_bundle_requested,
        )
    except RenderStatusContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "selected_window_replay_control_previewed",
        "layer": "L3B",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **plan.as_dict(),
        "forbidden_surfaces_enabled": [],
    }


@app.post(
    "/vod-replay/render-outputs/upload-preview",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def preview_vod_replay_rendered_output_upload(
    request: RenderedReplayOutputUploadRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        capabilities = register_render_worker_capabilities(
            worker_id_ref=request.capabilities.worker_id_ref,
            environment_family=request.capabilities.environment_family,
            supported_client_versions=tuple(request.capabilities.supported_client_versions),
            supported_profiles=tuple(request.capabilities.supported_profiles),
            max_concurrency=request.capabilities.max_concurrency,
            health=request.capabilities.health,
            replay_control_enabled=request.capabilities.replay_control_enabled,
            replay_api_reachable=request.capabilities.replay_api_reachable,
            replay_api_schema_compatible=request.capabilities.replay_api_schema_compatible,
        )
        plan = plan_rendered_replay_output_upload(
            scope=scope,
            source_tenant_id=request.source_tenant_id,
            source_user_id=request.source_user_id,
            source_session_id=request.source_session_id,
            source_session_state=request.source_session_state,
            render_job_id=request.render_job_id,
            lease_id=request.lease_id,
            replay_asset_id=request.replay_asset_id,
            review_window_id=request.review_window_id,
            target_participant_puuid=request.target_participant_puuid,
            rendered_output_object_ref=request.rendered_output_object_ref,
            selected_window_start_ms=request.selected_window_start_ms,
            selected_window_end_ms=request.selected_window_end_ms,
            required_client_version=request.required_client_version,
            render_profile_id=request.render_profile_id,
            capabilities=capabilities,
            recording_path_ref=request.recording_path_ref,
            recording_path_writable=request.recording_path_writable,
            content_type=request.content_type,
            byte_size=request.byte_size,
            checksum_sha256=request.checksum_sha256,
            current_status=request.current_status,
            source_deleted=request.source_deleted,
            requested_review_scope=request.requested_review_scope,
            full_game_rendering_requested=request.full_game_rendering_requested,
            multi_window_bundle_requested=request.multi_window_bundle_requested,
        )
    except RenderStatusContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "rendered_output_upload_previewed",
        "layer": "L3B",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **plan.as_dict(),
        "forbidden_surfaces_enabled": [],
    }


@app.post(
    "/vod-replay/render-leases/preview",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def preview_vod_replay_render_lease(
    request: RenderLeasePreviewRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        capabilities = register_render_worker_capabilities(
            worker_id_ref=request.capabilities.worker_id_ref,
            environment_family=request.capabilities.environment_family,
            supported_client_versions=tuple(request.capabilities.supported_client_versions),
            supported_profiles=tuple(request.capabilities.supported_profiles),
            max_concurrency=request.capabilities.max_concurrency,
            health=request.capabilities.health,
            replay_control_enabled=request.capabilities.replay_control_enabled,
            replay_api_reachable=request.capabilities.replay_api_reachable,
            replay_api_schema_compatible=request.capabilities.replay_api_schema_compatible,
        )
        lease = preview_render_worker_lease(
            scope=scope,
            source_session_id=request.source_session_id,
            source_session_state=request.source_session_state,
            render_job_id=request.render_job_id,
            current_status=request.current_status,
            required_client_version=request.required_client_version,
            render_profile_id=request.render_profile_id,
            capabilities=capabilities,
            source_deleted=request.source_deleted,
        )
    except RenderStatusContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "render_lease_previewed",
        "layer": "L3A",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **lease.as_dict(),
        "forbidden_surfaces_enabled": [],
    }


@app.post(
    "/vod-replay/render-heartbeats",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def create_vod_replay_render_heartbeat(
    request: RenderHeartbeatRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        heartbeat = build_render_heartbeat_receipt(
            source_session_state=request.source_session_state,
            render_job_id=request.render_job_id,
            lease_id=request.lease_id,
            current_status=request.current_status,
            phase=request.phase,
            source_deleted=request.source_deleted,
        )
    except RenderStatusContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "render_heartbeat_recorded",
        "layer": "L3A",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **heartbeat.as_dict(),
        "forbidden_surfaces_enabled": [],
    }


@app.post(
    "/vod-replay/render-statuses",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def create_vod_replay_render_status_snapshot(
    request: RenderStatusSnapshotRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        snapshot = build_render_status_snapshot(
            render_job_id=request.render_job_id,
            status=request.status,
            source_deleted_at=request.source_deleted_at,
            lease_expires_at=request.lease_expires_at,
            phase_heartbeat_at=request.phase_heartbeat_at,
        )
    except RenderStatusContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "render_status_recorded",
        "layer": "L3A",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **snapshot.as_dict(),
        "forbidden_surfaces_enabled": [],
    }


@app.post(
    "/vod-replay/render-failures/mapping",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def map_vod_replay_render_failure(
    request: RenderFailureMappingRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        mapping = map_render_failure_to_user_message(request.failure_code)
    except RenderStatusContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "render_failure_mapped",
        "layer": "L3B",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "required_failure_codes": list(render_failure_code_values()),
        **mapping.as_dict(),
        "forbidden_surfaces_enabled": [],
    }


@app.post(
    "/vod-replay/render-worker-lifecycle/preview",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["vod-replay"],
)
def preview_vod_replay_render_worker_lifecycle(
    request: RenderWorkerLifecyclePreviewRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    try:
        capabilities = register_render_worker_capabilities(
            worker_id_ref=request.capabilities.worker_id_ref,
            environment_family=request.capabilities.environment_family,
            supported_client_versions=tuple(request.capabilities.supported_client_versions),
            supported_profiles=tuple(request.capabilities.supported_profiles),
            max_concurrency=request.capabilities.max_concurrency,
            health=request.capabilities.health,
            replay_control_enabled=request.capabilities.replay_control_enabled,
            replay_api_reachable=request.capabilities.replay_api_reachable,
            replay_api_schema_compatible=request.capabilities.replay_api_schema_compatible,
        )
        lifecycle = preview_render_worker_lifecycle(
            scope=scope,
            source_tenant_id=request.source_tenant_id,
            source_user_id=request.source_user_id,
            source_session_id=request.source_session_id,
            source_session_state=request.source_session_state,
            render_job_id=request.render_job_id,
            current_status=request.current_status,
            required_client_version=request.required_client_version,
            render_profile_id=request.render_profile_id,
            capabilities=capabilities,
            phase=request.phase,
            source_deleted=request.source_deleted,
            ttl_seconds=request.ttl_seconds,
        )
    except RenderStatusContractError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.as_error_detail(),
        ) from exc

    return {
        "status": "render_worker_lifecycle_previewed",
        "layer": "L3B",
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        **lifecycle.as_dict(),
        "forbidden_surfaces_enabled": [],
    }


@app.get("/privacy/surfaces", tags=["privacy"])
def privacy_surfaces() -> dict[str, object]:
    return {
        "layer": "L0",
        "post_game_only": True,
        "controls": [
            {
                "id": "delete_reviewed_sources",
                "label": "Delete reviewed sources",
                "status": "available",
                "retrieval_disablement": "synchronous",
                "polished_sharing_export": False,
            },
            {
                "id": "request_report_export",
                "label": "Request report export",
                "status": "queued_shell",
                "request_type": "generated_reports",
                "artifact_generation": "not_started_l0_shell",
                "retrieval_disablement": "synchronous",
                "polished_sharing_export": False,
            },
            {
                "id": "privacy_settings",
                "label": "Privacy settings",
                "status": "available",
                "retrieval_disablement": "synchronous",
                "polished_sharing_export": False,
            },
        ],
        "riot_disclaimer": (
            "AI LoL Coach is not endorsed by Riot Games and does not reflect Riot Games "
            "or anyone officially involved in League of Legends."
        ),
        "riot_disclaimer_visible": True,
        "mvp_product_surfaces": ["web_home", "privacy_controls", "report_export_shell"],
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post("/privacy/report-exports", status_code=status.HTTP_202_ACCEPTED, tags=["privacy"])
def request_report_export(
    request: ReportExportRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    normalized_report_ids = [
        report_id.strip() for report_id in request.report_ids if report_id.strip()
    ]
    if not normalized_report_ids:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "error_code": "report_export_scope_required",
                "reason": "at least one generated report id is required for the export shell",
                "blocked_resource": "export_requests",
            },
        )

    return {
        "status": "queued",
        "layer": "L0",
        "post_game_only": True,
        "export_request_id": request.export_request_id,
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "request_type": "generated_reports",
        "report_ids": normalized_report_ids,
        "artifact_generation": "not_started_l0_shell",
        "download_url": None,
        "signed_url_allowed": False,
        "share_link_allowed": False,
        "polished_sharing_export": False,
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }


@app.post("/privacy/source-deletions", status_code=status.HTTP_202_ACCEPTED, tags=["privacy"])
def request_source_deletion(
    request: SourceDeletionRequest,
    scope: Annotated[TenantScope, Depends(tenant_scope_from_headers)],
) -> dict[str, object]:
    registry = SourceLifecycleRegistry()
    registry.add_object(
        SourceObjectRecord(
            source_object_id=request.source_object_id,
            object_kind=request.source_object_kind,
            tenant_id=scope.tenant_id,
            user_id=scope.user_id,
        )
    )

    parent_id = request.source_object_id
    for descendant in request.descendants:
        registry.add_object(
            SourceObjectRecord(
                source_object_id=descendant.source_object_id,
                object_kind=descendant.object_kind,
                tenant_id=scope.tenant_id,
                user_id=scope.user_id,
            )
        )
        registry.add_edge(
            SourceLineageEdge(
                parent_source_object_id=parent_id,
                child_source_object_id=descendant.source_object_id,
            )
        )
        parent_id = descendant.source_object_id

    try:
        disabled_records = registry.disable_source_for_deletion(
            request.source_object_id,
            deletion_request_id=request.deletion_request_id,
        )
    except SourceLifecycleError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.violation.as_error_detail(),
        ) from exc

    return {
        "status": "accepted",
        "layer": "L3A" if has_vod_replay_deletion_surface(disabled_records) else "L0",
        "post_game_only": True,
        "deletion_request_id": request.deletion_request_id,
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "retrieval_disablement": "synchronous",
        "async_cleanup_pending": True,
        "hard_delete_completed": False,
        "forbidden_surfaces_enabled": [],
        "propagation_object_kinds": deletion_propagation_object_kind_values(),
        "vod_replay_deletion": (
            build_vod_replay_deletion_summary(disabled_records)
            if has_vod_replay_deletion_surface(disabled_records)
            else None
        ),
        "disabled_count": len(disabled_records),
        "affected_objects": [
            {
                "source_object_id": record.source_object_id,
                "object_kind": record.object_kind.value,
                "retrieval_allowed": record.retrieval_allowed,
                "signed_url_allowed": record.signed_url_allowed,
                "share_link_allowed": record.share_link_allowed,
                "model_context_allowed": record.model_context_allowed,
                "memory_allowed": record.memory_allowed,
                "lifecycle_status": record.lifecycle_status.value,
                "source_deleted_at": (
                    record.source_deleted_at.isoformat()
                    if record.source_deleted_at is not None
                    else None
                ),
            }
            for record in disabled_records
        ],
    }
