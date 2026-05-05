from datetime import UTC, datetime

import pytest

from workers.active_match_lockout import WorkerActiveMatchLockoutError
from workers.source_lifecycle import WorkerSourceLifecycleError
from workers.video_probe import VodAssetOrigin
from workers.vod_segments import (
    AlignmentSource,
    AlignmentStatus,
    CitationMode,
    PersistedVodSegment,
    PlannedVodSegment,
    ReviewScope,
    VodSegmentPlanningInput,
    VodSegmentRetryAction,
    VodSegmentState,
    build_vod_segment_idempotency_key,
    build_vod_segment_key,
    decide_vod_segment_retry,
    plan_vod_segments,
)

pytestmark = pytest.mark.layer_3a

NOW = datetime(2026, 5, 5, tzinfo=UTC)


def segment_input(
    *,
    source_session_state: str = "processing",
    source_lifecycle_status: str = "published",
    retrieval_allowed: bool = True,
    model_context_allowed: bool = True,
    vod_analysis_job_id: str = "vod-job-1",
    vod_asset_id: str = "vod-asset-1",
    asset_origin: VodAssetOrigin = VodAssetOrigin.UPLOADED_PLAYER_POV_VOD,
    review_window_id: str = "review-window-1",
    video_start_ms: int = 25_000,
    video_end_ms: int = 70_000,
    game_start_ms: int | None = 815_000,
    game_end_ms: int | None = 860_000,
    alignment_source: AlignmentSource = AlignmentSource.RENDER_WORKER,
    alignment_status: AlignmentStatus = AlignmentStatus.HIGH,
    alignment_error_ms: int | None = 1_000,
    alignment_confidence: float = 0.95,
    citation_mode: CitationMode = CitationMode.GAME_AND_VIDEO_TIME,
    review_scope: ReviewScope = "selected_window",
    allow_full_game_analysis: bool = False,
) -> VodSegmentPlanningInput:
    return VodSegmentPlanningInput(
        tenant_id="tenant-a",
        user_id="user-a",
        source_session_id="source-session-1",
        source_session_state=source_session_state,
        source_object_id="source-object-1",
        source_lifecycle_status=source_lifecycle_status,
        retrieval_allowed=retrieval_allowed,
        model_context_allowed=model_context_allowed,
        vod_analysis_job_id=vod_analysis_job_id,
        vod_asset_id=vod_asset_id,
        asset_origin=asset_origin,
        review_window_id=review_window_id,
        review_scope=review_scope,
        selection_reason="primary_reviewed_moment",
        priority=1,
        video_start_ms=video_start_ms,
        video_end_ms=video_end_ms,
        game_start_ms=game_start_ms,
        game_end_ms=game_end_ms,
        alignment_source=alignment_source,
        alignment_status=alignment_status,
        alignment_error_ms=alignment_error_ms,
        alignment_confidence=alignment_confidence,
        citation_mode=citation_mode,
        segment_kind="primary_review_window",
        allow_full_game_analysis=allow_full_game_analysis,
        max_attempts=3,
    )


def planned_segment() -> tuple[PlannedVodSegment, ...]:
    return plan_vod_segments([segment_input()], now=NOW)


def test_segment_keys_are_deterministic_and_idempotency_uses_job_plus_key__T_L3A_SEC_027() -> None:
    first_input = segment_input()
    second_input = segment_input()

    first_key = build_vod_segment_key(first_input)
    second_key = build_vod_segment_key(second_input)
    planned = plan_vod_segments([first_input], now=NOW)[0]

    assert first_key == second_key
    assert planned.segment_key == first_key
    assert planned.idempotency_key == build_vod_segment_idempotency_key("vod-job-1", first_key)
    assert planned.idempotency_key == f"vod-job-1:{first_key}"
    assert planned.state == VodSegmentState.QUEUED
    assert planned.analysis_allowed
    assert planned.cost_increment_allowed
    assert planned.post_game_only
    assert planned.source_retrieval_allowed
    assert planned.alignment_source == AlignmentSource.RENDER_WORKER
    assert planned.alignment_status == AlignmentStatus.HIGH
    assert planned.alignment_error_ms == 1_000
    assert planned.alignment_confidence == 0.95
    assert planned.citation_mode == CitationMode.GAME_AND_VIDEO_TIME
    assert planned.state_transition_anchors == ("ST-§10.0-SEG-002",)

    changed_range_key = build_vod_segment_key(segment_input(video_end_ms=71_000))
    assert changed_range_key != first_key

    serialized = planned.as_dict()
    serialized_text = str(serialized)
    for secret_name in ("RIOT_API_KEY", "SUPABASE_SERVICE_ROLE_KEY", "OPENAI_API_KEY"):
        if secret_name in serialized_text:
            raise AssertionError(f"{secret_name} must not appear in segment planning output")


def test_alignment_policy_derives_citation_boundaries__T_L3A_UT_101() -> None:
    high = plan_vod_segments(
        [
            segment_input(
                alignment_status=AlignmentStatus.HIGH,
                alignment_error_ms=2_000,
                alignment_confidence=0.91,
                citation_mode=CitationMode.GAME_AND_VIDEO_TIME,
            )
        ],
        now=NOW,
    )[0]
    medium = plan_vod_segments(
        [
            segment_input(
                alignment_status=AlignmentStatus.MEDIUM,
                alignment_error_ms=7_000,
                alignment_confidence=0.74,
                citation_mode=CitationMode.APPROXIMATE_GAME_AND_VIDEO_TIME,
            )
        ],
        now=NOW,
    )[0]
    low = plan_vod_segments(
        [
            segment_input(
                alignment_source=AlignmentSource.MANUAL_UPLOAD,
                alignment_status=AlignmentStatus.LOW,
                alignment_error_ms=9_000,
                alignment_confidence=0.42,
                citation_mode=CitationMode.VIDEO_TIME_ONLY,
            )
        ],
        now=NOW,
    )[0]
    unaligned = plan_vod_segments(
        [
            segment_input(
                alignment_source=AlignmentSource.UNKNOWN,
                alignment_status=AlignmentStatus.UNALIGNED,
                alignment_error_ms=None,
                alignment_confidence=0.0,
                citation_mode=CitationMode.TIMELINE_ONLY,
                game_start_ms=None,
                game_end_ms=None,
            )
        ],
        now=NOW,
    )[0]

    assert high.citation_mode == CitationMode.GAME_AND_VIDEO_TIME
    assert medium.citation_mode == CitationMode.APPROXIMATE_GAME_AND_VIDEO_TIME
    assert low.citation_mode == CitationMode.VIDEO_TIME_ONLY
    assert unaligned.citation_mode == CitationMode.TIMELINE_ONLY
    assert unaligned.game_start_ms is None
    assert unaligned.game_end_ms is None


def test_invalid_alignment_policy_blocks_exact_game_time_claims__T_L3A_UT_101() -> None:
    with pytest.raises(ValueError, match="high alignment"):
        plan_vod_segments(
            [segment_input(alignment_status=AlignmentStatus.HIGH, alignment_error_ms=2_001)],
            now=NOW,
        )
    with pytest.raises(ValueError, match="medium alignment"):
        plan_vod_segments(
            [
                segment_input(
                    alignment_status=AlignmentStatus.MEDIUM,
                    alignment_error_ms=7_001,
                    citation_mode=CitationMode.APPROXIMATE_GAME_AND_VIDEO_TIME,
                )
            ],
            now=NOW,
        )
    with pytest.raises(ValueError, match="low alignment"):
        plan_vod_segments(
            [
                segment_input(
                    alignment_status=AlignmentStatus.LOW,
                    citation_mode=CitationMode.GAME_AND_VIDEO_TIME,
                )
            ],
            now=NOW,
        )
    with pytest.raises(ValueError, match="must not carry exact game-time bounds"):
        plan_vod_segments(
            [
                segment_input(
                    alignment_status=AlignmentStatus.UNALIGNED,
                    citation_mode=CitationMode.TIMELINE_ONLY,
                )
            ],
            now=NOW,
        )


def test_segment_planning_deduplicates_same_window_before_processing__T_L3A_SEC_027() -> None:
    first, duplicate = plan_vod_segments([segment_input(), segment_input()], now=NOW)

    assert first.segment_key == duplicate.segment_key
    assert first.state == VodSegmentState.QUEUED
    assert first.retry_action == VodSegmentRetryAction.CREATE_SEGMENT
    assert first.analysis_allowed

    assert duplicate.state == VodSegmentState.SKIPPED_DUPLICATE
    assert duplicate.retry_action == VodSegmentRetryAction.SKIP_DUPLICATE
    assert duplicate.duplicate_of_segment_key == first.segment_key
    assert not duplicate.analysis_allowed
    assert not duplicate.cost_increment_allowed
    assert duplicate.state_transition_anchors == ("ST-§10.0-SEG-TERMINAL",)


def test_retry_reuses_successful_segment_without_new_model_or_cost__T_L3A_SEC_027() -> None:
    planned = planned_segment()[0]
    existing = PersistedVodSegment(
        tenant_id=planned.tenant_id,
        user_id=planned.user_id,
        vod_analysis_job_id=planned.vod_analysis_job_id,
        vod_asset_id=planned.vod_asset_id,
        segment_key=planned.segment_key,
        state=VodSegmentState.SUCCEEDED,
        attempt_count=1,
        max_attempts=3,
        observation_payload_json={"summary": "late rotation confirmed"},
        evidence_item_id="evidence-1",
        finding_id="finding-1",
        claim_id="claim-1",
    )

    decision = decide_vod_segment_retry(planned, existing)

    assert decision.action == VodSegmentRetryAction.REUSE_SUCCEEDED_SEGMENT
    assert decision.next_state == VodSegmentState.SUCCEEDED
    assert not decision.should_run_model
    assert decision.reuse_existing_output
    assert not decision.cost_increment_allowed
    assert decision.next_attempt_count == 1
    assert decision.evidence_item_id == "evidence-1"
    assert decision.finding_id == "finding-1"
    assert decision.claim_id == "claim-1"


def test_success_without_observation_payload_is_not_reused__T_L3A_SEC_027() -> None:
    planned = planned_segment()[0]
    existing = PersistedVodSegment(
        tenant_id=planned.tenant_id,
        user_id=planned.user_id,
        vod_analysis_job_id=planned.vod_analysis_job_id,
        vod_asset_id=planned.vod_asset_id,
        segment_key=planned.segment_key,
        state=VodSegmentState.SUCCEEDED,
        attempt_count=1,
        max_attempts=3,
    )

    decision = decide_vod_segment_retry(planned, existing)

    assert decision.action == VodSegmentRetryAction.MARK_FAILED_FINAL
    assert decision.next_state == VodSegmentState.FAILED_FINAL
    assert not decision.should_run_model
    assert not decision.reuse_existing_output
    assert not decision.cost_increment_allowed
    assert decision.last_error_code == "succeeded_segment_missing_observation_payload"


def test_retryable_failure_increments_attempt_until_max__T_L3A_SEC_027() -> None:
    planned = planned_segment()[0]
    existing = PersistedVodSegment(
        tenant_id=planned.tenant_id,
        user_id=planned.user_id,
        vod_analysis_job_id=planned.vod_analysis_job_id,
        vod_asset_id=planned.vod_asset_id,
        segment_key=planned.segment_key,
        state=VodSegmentState.FAILED_RETRYABLE,
        attempt_count=1,
        max_attempts=3,
        last_error_code="model_timeout",
    )

    decision = decide_vod_segment_retry(planned, existing)

    assert decision.action == VodSegmentRetryAction.RETRY_SEGMENT
    assert decision.next_state == VodSegmentState.QUEUED
    assert decision.should_run_model
    assert decision.cost_increment_allowed
    assert decision.next_attempt_count == 2
    assert decision.evidence_item_id is None
    assert decision.finding_id is None
    assert decision.claim_id is None
    assert decision.last_error_code == "model_timeout"


def test_retryable_failure_at_max_becomes_final_without_evidence_refs__T_L3A_SEC_027() -> None:
    planned = planned_segment()[0]
    existing = PersistedVodSegment(
        tenant_id=planned.tenant_id,
        user_id=planned.user_id,
        vod_analysis_job_id=planned.vod_analysis_job_id,
        vod_asset_id=planned.vod_asset_id,
        segment_key=planned.segment_key,
        state=VodSegmentState.FAILED_RETRYABLE,
        attempt_count=3,
        max_attempts=3,
        last_error_code="budget_exhausted",
    )

    decision = decide_vod_segment_retry(planned, existing)

    assert decision.action == VodSegmentRetryAction.MARK_FAILED_FINAL
    assert decision.next_state == VodSegmentState.FAILED_FINAL
    assert not decision.should_run_model
    assert not decision.reuse_existing_output
    assert not decision.cost_increment_allowed
    assert decision.evidence_item_id is None
    assert decision.finding_id is None
    assert decision.claim_id is None
    assert decision.last_error_code == "budget_exhausted"


def test_active_or_deleted_source_blocks_segment_planning__T_L3A_SEC_027() -> None:
    with pytest.raises(WorkerActiveMatchLockoutError) as active_error:
        plan_vod_segments([segment_input(source_session_state="unfinalized")], now=NOW)
    assert active_error.value.violation.error_code == "not_yet_post_game"

    with pytest.raises(WorkerSourceLifecycleError) as deleted_error:
        plan_vod_segments(
            [
                segment_input(
                    source_lifecycle_status="retrieval_disabled",
                    retrieval_allowed=False,
                    model_context_allowed=False,
                )
            ],
            now=NOW,
        )
    assert deleted_error.value.violation.error_code == "source_retrieval_disabled"


def test_l3a_rejects_full_game_segments_and_keeps_replay_world_distinct__T_L3A_SEC_027() -> None:
    with pytest.raises(ValueError, match="selected-window"):
        plan_vod_segments(
            [
                segment_input(
                    review_scope="selected_window",
                    allow_full_game_analysis=True,
                )
            ],
            now=NOW,
        )

    replay_segment = plan_vod_segments(
        [segment_input(asset_origin=VodAssetOrigin.REPLAY_WORLD_VOD)],
        now=NOW,
    )[0]
    pov_segment = plan_vod_segments(
        [segment_input(asset_origin=VodAssetOrigin.UPLOADED_PLAYER_POV_VOD)],
        now=NOW,
    )[0]

    assert replay_segment.asset_origin == VodAssetOrigin.REPLAY_WORLD_VOD
    assert pov_segment.asset_origin == VodAssetOrigin.UPLOADED_PLAYER_POV_VOD
    assert replay_segment.segment_key != pov_segment.segment_key
