from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Final, Literal

from workers.active_match_lockout import assert_worker_post_game_job
from workers.source_lifecycle import require_worker_source_retrieval_allowed
from workers.tenant_scope import WorkerTenantScope, require_worker_tenant_scope
from workers.video_probe import VodAssetOrigin

VOD_SEGMENT_JOB_KIND: Final[str] = "vod_replay_analysis_scheduling"
VOD_SEGMENT_KEY_VERSION: Final[str] = "vod-segment-key-v1"
VOD_SEGMENT_ID_VERSION: Final[str] = "vod-segment-id-v1"
VOD_SEGMENT_OBSERVATION_EVIDENCE_ID_VERSION: Final[str] = "vod-segment-observation-evidence-id-v1"
VOD_SEGMENT_OBSERVATION_SCHEMA_VERSION: Final[str] = "vod-segment-observation-v1"
VOD_SEGMENT_OBSERVATION_EVIDENCE_TYPE: Final[str] = "vod_segment_observation"

ReviewScope = Literal["selected_window"]
VodEvidenceScope = Literal["replay_world_vod", "uploaded_player_pov_vod"]
PlayerVisibilityScope = Literal["player_visible", "world_visible"]
CameraPerspective = Literal["replay_world_vod", "uploaded_player_pov_vod"]
SupportLabel = Literal[
    "vod_confirmed",
    "timeline_supported",
    "local_log_supported",
    "stat_inferred",
    "knowledge_based",
    "limited_data",
]
CANONICAL_SUPPORT_LABELS: Final[tuple[str, ...]] = (
    "vod_confirmed",
    "timeline_supported",
    "local_log_supported",
    "stat_inferred",
    "knowledge_based",
    "limited_data",
)
LEGACY_SUPPORT_LABELS: Final[tuple[str, ...]] = (
    "confirmed_from_vod",
    "supported_by_timeline",
    "inferred_from_stats",
)
VOD_EVIDENCE_SCOPES: Final[tuple[str, ...]] = ("replay_world_vod", "uploaded_player_pov_vod")
PLAYER_VISIBILITY_SCOPES: Final[tuple[str, ...]] = ("player_visible", "world_visible")
CAMERA_PERSPECTIVES: Final[tuple[str, ...]] = ("replay_world_vod", "uploaded_player_pov_vod")


class AlignmentSource(StrEnum):
    RENDER_WORKER = "render_worker"
    MANUAL_UPLOAD = "manual_upload"
    TIMELINE_ANCHOR = "timeline_anchor"
    UNKNOWN = "unknown"


class AlignmentStatus(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    UNALIGNED = "unaligned"


class CitationMode(StrEnum):
    GAME_AND_VIDEO_TIME = "game_and_video_time"
    APPROXIMATE_GAME_AND_VIDEO_TIME = "approximate_game_and_video_time"
    VIDEO_TIME_ONLY = "video_time_only"
    TIMELINE_ONLY = "timeline_only"


class VodSegmentState(StrEnum):
    CANDIDATE = "candidate"
    SELECTED = "selected"
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    SKIPPED_BUDGET = "skipped_budget"
    SKIPPED_DUPLICATE = "skipped_duplicate"
    FAILED_RETRYABLE = "failed_retryable"
    FAILED_FINAL = "failed_final"


class VodSegmentRetryAction(StrEnum):
    CREATE_SEGMENT = "create_segment"
    SKIP_DUPLICATE = "skip_duplicate"
    REUSE_SUCCEEDED_SEGMENT = "reuse_succeeded_segment"
    RETRY_SEGMENT = "retry_segment"
    WAIT_FOR_IN_PROGRESS_SEGMENT = "wait_for_in_progress_segment"
    MARK_FAILED_FINAL = "mark_failed_final"


@dataclass(frozen=True, slots=True)
class VodSegmentPlanningInput:
    tenant_id: str
    user_id: str
    source_session_id: str
    source_session_state: str
    source_object_id: str
    source_lifecycle_status: str
    retrieval_allowed: bool
    model_context_allowed: bool
    vod_analysis_job_id: str
    vod_asset_id: str
    asset_origin: VodAssetOrigin
    review_window_id: str
    review_scope: ReviewScope
    selection_reason: str
    priority: int
    video_start_ms: int
    video_end_ms: int
    game_start_ms: int | None = None
    game_end_ms: int | None = None
    alignment_source: AlignmentSource = AlignmentSource.RENDER_WORKER
    alignment_status: AlignmentStatus = AlignmentStatus.HIGH
    alignment_error_ms: int | None = 1_000
    alignment_confidence: float = 0.95
    citation_mode: CitationMode = CitationMode.GAME_AND_VIDEO_TIME
    segment_kind: str = "primary_review_window"
    allow_full_game_analysis: bool = False
    max_attempts: int = 3

    def worker_payload(self) -> dict[str, object]:
        return {
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
            "source_session_id": self.source_session_id,
            "source_session_state": self.source_session_state,
            "job_kind": VOD_SEGMENT_JOB_KIND,
            "source_object_id": self.source_object_id,
            "source_lifecycle_status": self.source_lifecycle_status,
            "retrieval_allowed": self.retrieval_allowed,
            "model_context_allowed": self.model_context_allowed,
        }


@dataclass(frozen=True, slots=True)
class SelectedWindowExtractionRequest:
    tenant_id: str
    user_id: str
    source_session_id: str
    source_session_state: str
    source_object_id: str
    source_lifecycle_status: str
    retrieval_allowed: bool
    model_context_allowed: bool
    vod_analysis_job_id: str
    vod_asset_id: str
    asset_origin: VodAssetOrigin
    selected_review_window_id: str
    video_duration_ms: int
    selected_video_start_ms: int
    selected_video_end_ms: int
    selected_game_start_ms: int | None = None
    selected_game_end_ms: int | None = None
    alignment_source: AlignmentSource = AlignmentSource.RENDER_WORKER
    alignment_status: AlignmentStatus = AlignmentStatus.HIGH
    alignment_error_ms: int | None = 1_000
    alignment_confidence: float = 0.95
    citation_mode: CitationMode = CitationMode.GAME_AND_VIDEO_TIME
    requested_review_scope: ReviewScope = "selected_window"
    requested_review_window_id: str | None = None
    requested_timestamp_ms: int | None = None
    allow_full_game_analysis: bool = False
    allow_multi_window_bundle: bool = False
    allow_user_requested_timestamp: bool = False
    priority: int = 1
    max_attempts: int = 3

    def to_segment_input(self) -> VodSegmentPlanningInput:
        return VodSegmentPlanningInput(
            tenant_id=self.tenant_id,
            user_id=self.user_id,
            source_session_id=self.source_session_id,
            source_session_state=self.source_session_state,
            source_object_id=self.source_object_id,
            source_lifecycle_status=self.source_lifecycle_status,
            retrieval_allowed=self.retrieval_allowed,
            model_context_allowed=self.model_context_allowed,
            vod_analysis_job_id=self.vod_analysis_job_id,
            vod_asset_id=self.vod_asset_id,
            asset_origin=self.asset_origin,
            review_window_id=self.selected_review_window_id,
            review_scope="selected_window",
            selection_reason="selected_window_extraction",
            priority=self.priority,
            video_start_ms=self.selected_video_start_ms,
            video_end_ms=self.selected_video_end_ms,
            game_start_ms=self.selected_game_start_ms,
            game_end_ms=self.selected_game_end_ms,
            alignment_source=self.alignment_source,
            alignment_status=self.alignment_status,
            alignment_error_ms=self.alignment_error_ms,
            alignment_confidence=self.alignment_confidence,
            citation_mode=self.citation_mode,
            segment_kind="selected_review_window",
            allow_full_game_analysis=False,
            max_attempts=self.max_attempts,
        )


@dataclass(frozen=True, slots=True)
class PlannedVodSegment:
    tenant_id: str
    user_id: str
    source_session_id: str
    vod_analysis_job_id: str
    vod_asset_id: str
    asset_origin: VodAssetOrigin
    review_window_id: str
    review_scope: ReviewScope
    state: VodSegmentState
    segment_key: str
    vod_segment_id: str
    idempotency_key: str
    selection_reason: str
    priority: int
    video_start_ms: int
    video_end_ms: int
    game_start_ms: int | None
    game_end_ms: int | None
    alignment_source: AlignmentSource
    alignment_status: AlignmentStatus
    alignment_error_ms: int | None
    alignment_confidence: float
    citation_mode: CitationMode
    segment_kind: str
    attempt_count: int
    max_attempts: int
    analysis_allowed: bool
    cost_increment_allowed: bool
    post_game_only: bool
    source_retrieval_allowed: bool
    state_transition_anchors: tuple[str, ...]
    created_at: datetime
    duplicate_of_segment_key: str | None = None
    retry_action: VodSegmentRetryAction = VodSegmentRetryAction.CREATE_SEGMENT

    def as_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["asset_origin"] = self.asset_origin.value
        payload["alignment_source"] = self.alignment_source.value
        payload["state"] = self.state.value
        payload["alignment_status"] = self.alignment_status.value
        payload["citation_mode"] = self.citation_mode.value
        payload["retry_action"] = self.retry_action.value
        payload["created_at"] = self.created_at.isoformat()
        return payload


@dataclass(frozen=True, slots=True)
class SelectedWindowExtractionPlan:
    tenant_id: str
    user_id: str
    vod_analysis_job_id: str
    vod_asset_id: str
    review_scope: ReviewScope
    selected_review_window_id: str
    selected_window_only: bool
    full_game_extraction_allowed: bool
    multi_window_bundle_allowed: bool
    user_requested_timestamp_allowed: bool
    video_duration_ms: int
    extracted_segments: tuple[PlannedVodSegment, ...]

    def as_dict(self) -> dict[str, object]:
        return {
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
            "vod_analysis_job_id": self.vod_analysis_job_id,
            "vod_asset_id": self.vod_asset_id,
            "review_scope": self.review_scope,
            "selected_review_window_id": self.selected_review_window_id,
            "selected_window_only": self.selected_window_only,
            "full_game_extraction_allowed": self.full_game_extraction_allowed,
            "multi_window_bundle_allowed": self.multi_window_bundle_allowed,
            "user_requested_timestamp_allowed": self.user_requested_timestamp_allowed,
            "video_duration_ms": self.video_duration_ms,
            "extracted_segments": tuple(segment.as_dict() for segment in self.extracted_segments),
        }


@dataclass(frozen=True, slots=True)
class VodObservationEvidenceContext:
    evidence_scope: VodEvidenceScope
    player_visibility: PlayerVisibilityScope
    camera_perspective: CameraPerspective
    camera_awareness_claims_supported: bool


@dataclass(frozen=True, slots=True)
class VodSegmentObservationInput:
    tenant_id: str
    user_id: str
    source_session_id: str
    source_session_state: str
    source_object_id: str
    source_lifecycle_status: str
    retrieval_allowed: bool
    model_context_allowed: bool
    riot_match_id: str
    user_match_subject_id: str
    planned_segment: PlannedVodSegment
    observation_payload_json: Mapping[str, object]
    summary: str
    support_label: str = "vod_confirmed"
    evidence_scope: VodEvidenceScope | None = None
    player_visibility: PlayerVisibilityScope | None = None
    camera_perspective: CameraPerspective | None = None
    camera_awareness_claims_supported: bool | None = None
    source_deleted_at: str | None = None

    def worker_payload(self) -> dict[str, object]:
        return {
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
            "source_session_id": self.source_session_id,
            "source_session_state": self.source_session_state,
            "job_kind": VOD_SEGMENT_JOB_KIND,
            "source_object_id": self.source_object_id,
            "source_lifecycle_status": self.source_lifecycle_status,
            "retrieval_allowed": self.retrieval_allowed,
            "model_context_allowed": self.model_context_allowed,
        }


@dataclass(frozen=True, slots=True)
class VodSegmentObservationEvidenceItem:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    user_match_subject_id: str
    source_object_id: str
    evidence_type: str
    support_label: str
    evidence_scope: VodEvidenceScope
    player_visibility: PlayerVisibilityScope
    camera_perspective: CameraPerspective
    camera_awareness_claims_supported: bool
    summary: str
    payload: Mapping[str, object]
    retrieval_allowed: bool
    source_deleted_at: str | None = None

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class PersistedVodSegment:
    tenant_id: str
    user_id: str
    vod_analysis_job_id: str
    vod_asset_id: str
    segment_key: str
    state: VodSegmentState
    attempt_count: int
    max_attempts: int
    observation_payload_json: Mapping[str, object] | None = None
    evidence_item_id: str | None = None
    finding_id: str | None = None
    claim_id: str | None = None
    last_error_code: str | None = None


@dataclass(frozen=True, slots=True)
class VodSegmentRetryDecision:
    tenant_id: str
    user_id: str
    vod_analysis_job_id: str
    vod_asset_id: str
    segment_key: str
    previous_state: VodSegmentState | None
    next_state: VodSegmentState
    action: VodSegmentRetryAction
    should_run_model: bool
    reuse_existing_output: bool
    cost_increment_allowed: bool
    next_attempt_count: int
    max_attempts: int
    evidence_item_id: str | None
    finding_id: str | None
    claim_id: str | None
    last_error_code: str | None
    state_transition_anchors: tuple[str, ...]

    def as_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["previous_state"] = (
            None if self.previous_state is None else self.previous_state.value
        )
        payload["next_state"] = self.next_state.value
        payload["action"] = self.action.value
        return payload


def plan_vod_segments(
    segment_inputs: Sequence[VodSegmentPlanningInput],
    *,
    now: datetime | None = None,
) -> tuple[PlannedVodSegment, ...]:
    planned_at = now if now is not None else datetime.now(UTC)
    seen_keys: set[str] = set()
    segments: list[PlannedVodSegment] = []

    for segment_input in segment_inputs:
        scope = _validated_scope(segment_input)
        _validate_selected_window(segment_input)
        segment_key = build_vod_segment_key(segment_input)
        duplicate = segment_key in seen_keys
        seen_keys.add(segment_key)
        state = VodSegmentState.SKIPPED_DUPLICATE if duplicate else VodSegmentState.QUEUED
        retry_action = (
            VodSegmentRetryAction.SKIP_DUPLICATE
            if duplicate
            else VodSegmentRetryAction.CREATE_SEGMENT
        )
        segments.append(
            PlannedVodSegment(
                tenant_id=scope.tenant_id,
                user_id=scope.user_id,
                source_session_id=segment_input.source_session_id,
                vod_analysis_job_id=segment_input.vod_analysis_job_id,
                vod_asset_id=segment_input.vod_asset_id,
                asset_origin=segment_input.asset_origin,
                review_window_id=segment_input.review_window_id,
                review_scope=segment_input.review_scope,
                state=state,
                segment_key=segment_key,
                vod_segment_id=build_vod_segment_id(segment_input, segment_key),
                idempotency_key=build_vod_segment_idempotency_key(
                    segment_input.vod_analysis_job_id,
                    segment_key,
                ),
                selection_reason=segment_input.selection_reason,
                priority=segment_input.priority,
                video_start_ms=segment_input.video_start_ms,
                video_end_ms=segment_input.video_end_ms,
                game_start_ms=segment_input.game_start_ms,
                game_end_ms=segment_input.game_end_ms,
                alignment_source=segment_input.alignment_source,
                alignment_status=segment_input.alignment_status,
                alignment_error_ms=segment_input.alignment_error_ms,
                alignment_confidence=segment_input.alignment_confidence,
                citation_mode=segment_input.citation_mode,
                segment_kind=segment_input.segment_kind,
                attempt_count=0,
                max_attempts=segment_input.max_attempts,
                analysis_allowed=not duplicate,
                cost_increment_allowed=not duplicate,
                post_game_only=True,
                source_retrieval_allowed=True,
                state_transition_anchors=(
                    ("ST-§10.0-SEG-002",) if not duplicate else ("ST-§10.0-SEG-TERMINAL",)
                ),
                created_at=planned_at,
                duplicate_of_segment_key=segment_key if duplicate else None,
                retry_action=retry_action,
            )
        )

    return tuple(segments)


def extract_selected_window_segments(
    extraction_requests: Sequence[SelectedWindowExtractionRequest],
    *,
    now: datetime | None = None,
) -> SelectedWindowExtractionPlan:
    if len(extraction_requests) != 1:
        raise ValueError("L3A extraction requires exactly one selected review window")
    request = extraction_requests[0]
    _validate_selected_window_extraction_request(request)
    extracted_segments = plan_vod_segments((request.to_segment_input(),), now=now)
    return SelectedWindowExtractionPlan(
        tenant_id=request.tenant_id,
        user_id=request.user_id,
        vod_analysis_job_id=request.vod_analysis_job_id,
        vod_asset_id=request.vod_asset_id,
        review_scope="selected_window",
        selected_review_window_id=request.selected_review_window_id,
        selected_window_only=True,
        full_game_extraction_allowed=False,
        multi_window_bundle_allowed=False,
        user_requested_timestamp_allowed=False,
        video_duration_ms=request.video_duration_ms,
        extracted_segments=extracted_segments,
    )


def decide_vod_segment_retry(
    planned_segment: PlannedVodSegment,
    existing_segment: PersistedVodSegment | None,
) -> VodSegmentRetryDecision:
    if existing_segment is None:
        return VodSegmentRetryDecision(
            tenant_id=planned_segment.tenant_id,
            user_id=planned_segment.user_id,
            vod_analysis_job_id=planned_segment.vod_analysis_job_id,
            vod_asset_id=planned_segment.vod_asset_id,
            segment_key=planned_segment.segment_key,
            previous_state=None,
            next_state=VodSegmentState.QUEUED,
            action=VodSegmentRetryAction.CREATE_SEGMENT,
            should_run_model=True,
            reuse_existing_output=False,
            cost_increment_allowed=True,
            next_attempt_count=0,
            max_attempts=planned_segment.max_attempts,
            evidence_item_id=None,
            finding_id=None,
            claim_id=None,
            last_error_code=None,
            state_transition_anchors=("ST-§10.0-SEG-002",),
        )

    _assert_existing_segment_matches_plan(planned_segment, existing_segment)

    if existing_segment.state == VodSegmentState.SUCCEEDED:
        if existing_segment.observation_payload_json is None:
            return _terminal_or_waiting_decision(
                planned_segment,
                existing_segment,
                next_state=VodSegmentState.FAILED_FINAL,
                action=VodSegmentRetryAction.MARK_FAILED_FINAL,
                last_error_code="succeeded_segment_missing_observation_payload",
            )
        return VodSegmentRetryDecision(
            tenant_id=planned_segment.tenant_id,
            user_id=planned_segment.user_id,
            vod_analysis_job_id=planned_segment.vod_analysis_job_id,
            vod_asset_id=planned_segment.vod_asset_id,
            segment_key=planned_segment.segment_key,
            previous_state=existing_segment.state,
            next_state=VodSegmentState.SUCCEEDED,
            action=VodSegmentRetryAction.REUSE_SUCCEEDED_SEGMENT,
            should_run_model=False,
            reuse_existing_output=True,
            cost_increment_allowed=False,
            next_attempt_count=existing_segment.attempt_count,
            max_attempts=existing_segment.max_attempts,
            evidence_item_id=existing_segment.evidence_item_id,
            finding_id=existing_segment.finding_id,
            claim_id=existing_segment.claim_id,
            last_error_code=None,
            state_transition_anchors=("ST-§10.0-SEG-004",),
        )

    if existing_segment.state in {VodSegmentState.QUEUED, VodSegmentState.RUNNING}:
        return _terminal_or_waiting_decision(
            planned_segment,
            existing_segment,
            next_state=existing_segment.state,
            action=VodSegmentRetryAction.WAIT_FOR_IN_PROGRESS_SEGMENT,
            last_error_code=None,
        )

    if existing_segment.state == VodSegmentState.FAILED_RETRYABLE:
        if existing_segment.attempt_count >= existing_segment.max_attempts:
            return _terminal_or_waiting_decision(
                planned_segment,
                existing_segment,
                next_state=VodSegmentState.FAILED_FINAL,
                action=VodSegmentRetryAction.MARK_FAILED_FINAL,
                last_error_code=existing_segment.last_error_code,
            )
        return VodSegmentRetryDecision(
            tenant_id=planned_segment.tenant_id,
            user_id=planned_segment.user_id,
            vod_analysis_job_id=planned_segment.vod_analysis_job_id,
            vod_asset_id=planned_segment.vod_asset_id,
            segment_key=planned_segment.segment_key,
            previous_state=existing_segment.state,
            next_state=VodSegmentState.QUEUED,
            action=VodSegmentRetryAction.RETRY_SEGMENT,
            should_run_model=True,
            reuse_existing_output=False,
            cost_increment_allowed=True,
            next_attempt_count=existing_segment.attempt_count + 1,
            max_attempts=existing_segment.max_attempts,
            evidence_item_id=None,
            finding_id=None,
            claim_id=None,
            last_error_code=existing_segment.last_error_code,
            state_transition_anchors=("ST-§10.0-SEG-002", "ST-§10.0-SEG-003"),
        )

    return _terminal_or_waiting_decision(
        planned_segment,
        existing_segment,
        next_state=existing_segment.state,
        action=VodSegmentRetryAction.MARK_FAILED_FINAL
        if existing_segment.state == VodSegmentState.FAILED_FINAL
        else VodSegmentRetryAction.SKIP_DUPLICATE,
        last_error_code=existing_segment.last_error_code,
    )


def build_vod_segment_observation_evidence_item(
    observation_input: VodSegmentObservationInput,
) -> VodSegmentObservationEvidenceItem:
    scope = _validated_observation_scope(observation_input)
    evidence_context = _validated_observation_evidence_context(observation_input)
    evidence_payload = _vod_observation_evidence_payload(
        observation_input,
        evidence_context,
    )
    evidence_item_id = build_vod_observation_evidence_item_id(
        observation_input,
        evidence_payload,
    )
    return VodSegmentObservationEvidenceItem(
        id=evidence_item_id,
        tenant_id=scope.tenant_id,
        user_id=scope.user_id,
        riot_match_id=observation_input.riot_match_id,
        user_match_subject_id=observation_input.user_match_subject_id,
        source_object_id=observation_input.source_object_id,
        evidence_type=VOD_SEGMENT_OBSERVATION_EVIDENCE_TYPE,
        support_label=observation_input.support_label,
        evidence_scope=evidence_context.evidence_scope,
        player_visibility=evidence_context.player_visibility,
        camera_perspective=evidence_context.camera_perspective,
        camera_awareness_claims_supported=evidence_context.camera_awareness_claims_supported,
        summary=observation_input.summary.strip(),
        payload=evidence_payload,
        retrieval_allowed=True,
        source_deleted_at=None,
    )


def build_vod_observation_evidence_item_id(
    observation_input: VodSegmentObservationInput,
    evidence_payload: Mapping[str, object],
) -> str:
    material = _stable_json(
        {
            "version": VOD_SEGMENT_OBSERVATION_EVIDENCE_ID_VERSION,
            "tenant_id": observation_input.tenant_id,
            "user_id": observation_input.user_id,
            "riot_match_id": observation_input.riot_match_id,
            "user_match_subject_id": observation_input.user_match_subject_id,
            "source_object_id": observation_input.source_object_id,
            "vod_segment_id": observation_input.planned_segment.vod_segment_id,
            "support_label": observation_input.support_label,
            "payload": evidence_payload,
        }
    )
    return f"evidence_item_{hashlib.sha256(material.encode('utf-8')).hexdigest()[:32]}"


def build_vod_segment_key(segment_input: VodSegmentPlanningInput) -> str:
    _validate_selected_window(segment_input)
    digest = hashlib.sha256(_stable_segment_material(segment_input).encode("utf-8")).hexdigest()
    return f"vodseg_{digest[:32]}"


def build_vod_segment_id(
    segment_input: VodSegmentPlanningInput,
    segment_key: str,
) -> str:
    material = _stable_json(
        {
            "version": VOD_SEGMENT_ID_VERSION,
            "tenant_id": segment_input.tenant_id,
            "user_id": segment_input.user_id,
            "vod_analysis_job_id": segment_input.vod_analysis_job_id,
            "segment_key": segment_key,
        }
    )
    return f"vod_segment_{hashlib.sha256(material.encode('utf-8')).hexdigest()[:32]}"


def build_vod_segment_idempotency_key(vod_analysis_job_id: str, segment_key: str) -> str:
    return f"{vod_analysis_job_id}:{segment_key}"


def _validated_scope(segment_input: VodSegmentPlanningInput) -> WorkerTenantScope:
    payload = segment_input.worker_payload()
    scope = require_worker_tenant_scope(payload)
    assert_worker_post_game_job(payload)
    require_worker_source_retrieval_allowed(
        scope,
        payload,
        resource_name="vod_segment_planning",
    )
    return scope


def _validated_observation_scope(
    observation_input: VodSegmentObservationInput,
) -> WorkerTenantScope:
    payload = observation_input.worker_payload()
    scope = require_worker_tenant_scope(payload)
    assert_worker_post_game_job(payload)
    require_worker_source_retrieval_allowed(
        scope,
        payload,
        resource_name="vod_segment_observation_evidence",
    )
    return scope


def _validate_selected_window(segment_input: VodSegmentPlanningInput) -> None:
    if segment_input.review_scope != "selected_window" or segment_input.allow_full_game_analysis:
        raise ValueError("L3A VOD analysis may only plan selected-window segments")
    if (
        segment_input.video_start_ms < 0
        or segment_input.video_end_ms <= segment_input.video_start_ms
    ):
        raise ValueError("video segment bounds must be positive and ordered")
    if (
        segment_input.game_start_ms is not None
        and segment_input.game_end_ms is not None
        and (
            segment_input.game_start_ms < 0
            or segment_input.game_end_ms <= segment_input.game_start_ms
        )
    ):
        raise ValueError("game segment bounds must be positive and ordered when present")
    if segment_input.max_attempts < 1:
        raise ValueError("VOD segment retry policy must allow at least one attempt")
    _validate_alignment_policy(segment_input)


def _validate_selected_window_extraction_request(
    request: SelectedWindowExtractionRequest,
) -> None:
    if request.requested_review_scope != "selected_window":
        raise ValueError("L3A segment extraction only accepts selected-window review scope")
    if request.allow_full_game_analysis:
        raise ValueError("L3A segment extraction must not enable full-game analysis")
    if request.allow_multi_window_bundle:
        raise ValueError("L3A segment extraction must not enable multi-window bundles")
    if request.allow_user_requested_timestamp or request.requested_timestamp_ms is not None:
        raise ValueError("L3A segment extraction must not accept arbitrary user timestamps")
    requested_review_window_id = request.requested_review_window_id
    if (
        requested_review_window_id is not None
        and requested_review_window_id != request.selected_review_window_id
    ):
        raise ValueError("requested review window must match the selected reviewed moment")
    if request.video_duration_ms <= 0:
        raise ValueError("selected-window extraction requires positive video duration")
    if (
        request.selected_video_start_ms < 0
        or request.selected_video_end_ms <= request.selected_video_start_ms
        or request.selected_video_end_ms > request.video_duration_ms
    ):
        raise ValueError("selected-window video bounds must fit inside the probed VOD duration")
    if (
        request.selected_game_start_ms is not None
        and request.selected_game_end_ms is not None
        and (
            request.selected_game_start_ms < 0
            or request.selected_game_end_ms <= request.selected_game_start_ms
        )
    ):
        raise ValueError("selected-window game bounds must be positive and ordered when present")


def _validated_observation_evidence_context(
    observation_input: VodSegmentObservationInput,
) -> VodObservationEvidenceContext:
    _validate_observation_segment(observation_input)
    evidence_scope = _observation_evidence_scope(observation_input)
    player_visibility = _observation_player_visibility(observation_input)
    camera_perspective = _observation_camera_perspective(observation_input)
    camera_awareness_claims_supported = _observation_camera_awareness_support(
        observation_input,
    )

    if evidence_scope not in VOD_EVIDENCE_SCOPES:
        raise ValueError("VOD observation evidence requires a valid evidence scope")
    if player_visibility not in PLAYER_VISIBILITY_SCOPES:
        raise ValueError("VOD observation evidence requires valid player visibility")
    if camera_perspective not in CAMERA_PERSPECTIVES:
        raise ValueError("VOD observation evidence requires a valid camera perspective")
    if camera_perspective != evidence_scope:
        raise ValueError("VOD observation camera perspective must match evidence scope")
    if evidence_scope != observation_input.planned_segment.asset_origin.value:
        raise ValueError("VOD observation evidence scope must match the VOD asset origin")
    if evidence_scope == "replay_world_vod" and player_visibility != "world_visible":
        raise ValueError("replay-world VOD observations must be world-visible evidence")
    if evidence_scope == "uploaded_player_pov_vod" and player_visibility != "player_visible":
        raise ValueError("uploaded player POV observations must be player-visible evidence")
    if camera_awareness_claims_supported and evidence_scope != "uploaded_player_pov_vod":
        raise ValueError("camera-awareness claims require uploaded player POV evidence")

    return VodObservationEvidenceContext(
        evidence_scope=evidence_scope,
        player_visibility=player_visibility,
        camera_perspective=camera_perspective,
        camera_awareness_claims_supported=camera_awareness_claims_supported,
    )


def _validate_observation_segment(observation_input: VodSegmentObservationInput) -> None:
    segment = observation_input.planned_segment
    if (
        observation_input.tenant_id != segment.tenant_id
        or observation_input.user_id != segment.user_id
    ):
        raise ValueError("VOD observation evidence must stay inside the segment tenant/user scope")
    if observation_input.source_deleted_at is not None:
        raise ValueError("deleted source observations cannot create evidence items")
    if not observation_input.riot_match_id.strip():
        raise ValueError("riot_match_id is required for VOD observation evidence")
    if not observation_input.user_match_subject_id.strip():
        raise ValueError("user_match_subject_id is required for VOD observation evidence")
    if not observation_input.source_object_id.strip():
        raise ValueError("source_object_id is required for VOD observation evidence")
    if segment.review_scope != "selected_window":
        raise ValueError("VOD observation evidence may only cite selected-window segments in L3A")
    if not segment.analysis_allowed:
        raise ValueError("skipped or duplicate VOD segments cannot create evidence items")
    if segment.state in {
        VodSegmentState.SKIPPED_BUDGET,
        VodSegmentState.SKIPPED_DUPLICATE,
        VodSegmentState.FAILED_RETRYABLE,
        VodSegmentState.FAILED_FINAL,
    }:
        raise ValueError("terminal failed or skipped VOD segments cannot create evidence items")
    if observation_input.support_label in LEGACY_SUPPORT_LABELS:
        raise ValueError("legacy support labels cannot be stored on VOD observation evidence")
    if observation_input.support_label not in CANONICAL_SUPPORT_LABELS:
        raise ValueError("VOD observation evidence requires a canonical support label")
    if not observation_input.summary.strip():
        raise ValueError("VOD observation evidence requires a user-facing summary")
    if len(observation_input.summary.strip()) > 240:
        raise ValueError("VOD observation evidence summary must fit evidence_items.summary")
    if not observation_input.observation_payload_json:
        raise ValueError("VOD observation evidence requires a non-empty observation payload")


def _observation_evidence_scope(
    observation_input: VodSegmentObservationInput,
) -> VodEvidenceScope:
    if observation_input.evidence_scope is not None:
        return observation_input.evidence_scope
    if observation_input.planned_segment.asset_origin == VodAssetOrigin.UPLOADED_PLAYER_POV_VOD:
        return "uploaded_player_pov_vod"
    return "replay_world_vod"


def _observation_player_visibility(
    observation_input: VodSegmentObservationInput,
) -> PlayerVisibilityScope:
    if observation_input.player_visibility is not None:
        return observation_input.player_visibility
    if _observation_evidence_scope(observation_input) == "uploaded_player_pov_vod":
        return "player_visible"
    return "world_visible"


def _observation_camera_perspective(
    observation_input: VodSegmentObservationInput,
) -> CameraPerspective:
    if observation_input.camera_perspective is not None:
        return observation_input.camera_perspective
    return _observation_evidence_scope(observation_input)


def _observation_camera_awareness_support(
    observation_input: VodSegmentObservationInput,
) -> bool:
    if observation_input.camera_awareness_claims_supported is not None:
        return observation_input.camera_awareness_claims_supported
    return _observation_evidence_scope(observation_input) == "uploaded_player_pov_vod"


def _vod_observation_evidence_payload(
    observation_input: VodSegmentObservationInput,
    evidence_context: VodObservationEvidenceContext,
) -> dict[str, object]:
    segment = observation_input.planned_segment
    return {
        "schema_version": VOD_SEGMENT_OBSERVATION_SCHEMA_VERSION,
        "vod_analysis_job_id": segment.vod_analysis_job_id,
        "vod_asset_id": segment.vod_asset_id,
        "vod_segment_id": segment.vod_segment_id,
        "segment_key": segment.segment_key,
        "asset_origin": segment.asset_origin.value,
        "evidence_scope": evidence_context.evidence_scope,
        "player_visibility": evidence_context.player_visibility,
        "camera_perspective": evidence_context.camera_perspective,
        "camera_awareness_claims_supported": evidence_context.camera_awareness_claims_supported,
        "player_pov_available": evidence_context.evidence_scope == "uploaded_player_pov_vod",
        "review_window_id": segment.review_window_id,
        "review_scope": segment.review_scope,
        "video_start_ms": segment.video_start_ms,
        "video_end_ms": segment.video_end_ms,
        "game_start_ms": segment.game_start_ms,
        "game_end_ms": segment.game_end_ms,
        "alignment_source": segment.alignment_source.value,
        "alignment_status": segment.alignment_status.value,
        "alignment_error_ms": segment.alignment_error_ms,
        "alignment_confidence": segment.alignment_confidence,
        "citation_mode": segment.citation_mode.value,
        "observation": dict(observation_input.observation_payload_json),
    }


def _validate_alignment_policy(segment_input: VodSegmentPlanningInput) -> None:
    if segment_input.alignment_confidence < 0 or segment_input.alignment_confidence > 1:
        raise ValueError("alignment confidence must be between 0 and 1")
    if segment_input.alignment_error_ms is not None and segment_input.alignment_error_ms < 0:
        raise ValueError("alignment estimated error must be non-negative when present")
    if segment_input.alignment_status == AlignmentStatus.HIGH:
        if segment_input.alignment_error_ms is None or segment_input.alignment_error_ms > 2_000:
            raise ValueError("high alignment requires estimated error <= 2000ms")
        if segment_input.citation_mode != CitationMode.GAME_AND_VIDEO_TIME:
            raise ValueError("high alignment must cite both game time and video time")
    if segment_input.alignment_status == AlignmentStatus.MEDIUM:
        if segment_input.alignment_error_ms is None or segment_input.alignment_error_ms > 7_000:
            raise ValueError("medium alignment requires estimated error <= 7000ms")
        if segment_input.citation_mode != CitationMode.APPROXIMATE_GAME_AND_VIDEO_TIME:
            raise ValueError("medium alignment must cite approximate game time and video time")
    if (
        segment_input.alignment_status == AlignmentStatus.LOW
        and segment_input.citation_mode != CitationMode.VIDEO_TIME_ONLY
    ):
        raise ValueError("low alignment may cite video time only")
    if segment_input.alignment_status == AlignmentStatus.UNALIGNED:
        if segment_input.citation_mode not in {
            CitationMode.VIDEO_TIME_ONLY,
            CitationMode.TIMELINE_ONLY,
        }:
            raise ValueError("unaligned segments may cite only video time or timeline context")
        if segment_input.game_start_ms is not None or segment_input.game_end_ms is not None:
            raise ValueError("unaligned VOD segments must not carry exact game-time bounds")


def _stable_segment_material(segment_input: VodSegmentPlanningInput) -> str:
    return _stable_json(
        {
            "version": VOD_SEGMENT_KEY_VERSION,
            "tenant_id": segment_input.tenant_id,
            "user_id": segment_input.user_id,
            "vod_asset_id": segment_input.vod_asset_id,
            "asset_origin": segment_input.asset_origin.value,
            "review_window_id": segment_input.review_window_id,
            "review_scope": segment_input.review_scope,
            "selection_reason": segment_input.selection_reason,
            "priority": segment_input.priority,
            "video_start_ms": segment_input.video_start_ms,
            "video_end_ms": segment_input.video_end_ms,
            "game_start_ms": segment_input.game_start_ms,
            "game_end_ms": segment_input.game_end_ms,
            "alignment_source": segment_input.alignment_source.value,
            "alignment_status": segment_input.alignment_status.value,
            "alignment_error_ms": segment_input.alignment_error_ms,
            "alignment_confidence": segment_input.alignment_confidence,
            "citation_mode": segment_input.citation_mode.value,
            "segment_kind": segment_input.segment_kind,
        }
    )


def _stable_json(payload: Mapping[str, object]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def _assert_existing_segment_matches_plan(
    planned_segment: PlannedVodSegment,
    existing_segment: PersistedVodSegment,
) -> None:
    if (
        planned_segment.tenant_id != existing_segment.tenant_id
        or planned_segment.user_id != existing_segment.user_id
        or planned_segment.vod_analysis_job_id != existing_segment.vod_analysis_job_id
        or planned_segment.vod_asset_id != existing_segment.vod_asset_id
        or planned_segment.segment_key != existing_segment.segment_key
    ):
        raise ValueError("existing VOD segment is outside the planned tenant/job/key scope")


def _terminal_or_waiting_decision(
    planned_segment: PlannedVodSegment,
    existing_segment: PersistedVodSegment,
    *,
    next_state: VodSegmentState,
    action: VodSegmentRetryAction,
    last_error_code: str | None,
) -> VodSegmentRetryDecision:
    return VodSegmentRetryDecision(
        tenant_id=planned_segment.tenant_id,
        user_id=planned_segment.user_id,
        vod_analysis_job_id=planned_segment.vod_analysis_job_id,
        vod_asset_id=planned_segment.vod_asset_id,
        segment_key=planned_segment.segment_key,
        previous_state=existing_segment.state,
        next_state=next_state,
        action=action,
        should_run_model=False,
        reuse_existing_output=False,
        cost_increment_allowed=False,
        next_attempt_count=existing_segment.attempt_count,
        max_attempts=existing_segment.max_attempts,
        evidence_item_id=None,
        finding_id=None,
        claim_id=None,
        last_error_code=last_error_code,
        state_transition_anchors=("ST-§10.0-SEG-TERMINAL",),
    )
