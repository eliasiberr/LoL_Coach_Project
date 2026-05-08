from datetime import UTC, datetime
from typing import cast

import pytest

from workers.active_match_lockout import WorkerActiveMatchLockoutError
from workers.source_lifecycle import WorkerSourceLifecycleError
from workers.video_probe import VodAssetOrigin
from workers.vod_segments import (
    AlignmentSource,
    AlignmentStatus,
    CameraPerspective,
    CitationMode,
    PersistedVodSegment,
    PlannedVodSegment,
    PlayerVisibilityScope,
    ReviewScope,
    SelectedWindowExtractionRequest,
    VodEvidenceScope,
    VodSegmentObservationInput,
    VodSegmentPlanningInput,
    VodSegmentRetryAction,
    VodSegmentState,
    build_vod_segment_idempotency_key,
    build_vod_segment_key,
    build_vod_segment_observation_evidence_item,
    decide_vod_segment_retry,
    extract_selected_window_segments,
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


def observation_input(
    *,
    planned: PlannedVodSegment | None = None,
    tenant_id: str = "tenant-a",
    user_id: str = "user-a",
    source_session_state: str = "processing",
    source_lifecycle_status: str = "published",
    retrieval_allowed: bool = True,
    model_context_allowed: bool = True,
    summary: str = "The uploaded VOD segment shows the selected reviewed moment.",
    support_label: str = "vod_confirmed",
    evidence_scope: VodEvidenceScope | None = None,
    player_visibility: PlayerVisibilityScope | None = None,
    camera_perspective: CameraPerspective | None = None,
    camera_awareness_claims_supported: bool | None = None,
    observation_payload_json: dict[str, object] | None = None,
    source_deleted_at: str | None = None,
) -> VodSegmentObservationInput:
    return VodSegmentObservationInput(
        tenant_id=tenant_id,
        user_id=user_id,
        source_session_id="source-session-1",
        source_session_state=source_session_state,
        source_object_id="source-object-1",
        source_lifecycle_status=source_lifecycle_status,
        retrieval_allowed=retrieval_allowed,
        model_context_allowed=model_context_allowed,
        riot_match_id="NA1_424242",
        user_match_subject_id="subject-1",
        planned_segment=planned or planned_segment()[0],
        observation_payload_json={
            "observed_event": "late_rotation",
            "visible_outcome": "arrived after fight started",
        }
        if observation_payload_json is None
        else observation_payload_json,
        summary=summary,
        support_label=support_label,
        evidence_scope=evidence_scope,
        player_visibility=player_visibility,
        camera_perspective=camera_perspective,
        camera_awareness_claims_supported=camera_awareness_claims_supported,
        source_deleted_at=source_deleted_at,
    )


def extraction_request(
    *,
    source_session_state: str = "processing",
    source_lifecycle_status: str = "published",
    retrieval_allowed: bool = True,
    model_context_allowed: bool = True,
    selected_review_window_id: str = "review-window-1",
    requested_review_scope: ReviewScope = "selected_window",
    requested_review_window_id: str | None = None,
    requested_timestamp_ms: int | None = None,
    video_duration_ms: int = 95_000,
    selected_video_start_ms: int = 25_000,
    selected_video_end_ms: int = 70_000,
    allow_full_game_analysis: bool = False,
    allow_multi_window_bundle: bool = False,
    allow_user_requested_timestamp: bool = False,
) -> SelectedWindowExtractionRequest:
    return SelectedWindowExtractionRequest(
        tenant_id="tenant-a",
        user_id="user-a",
        source_session_id="source-session-1",
        source_session_state=source_session_state,
        source_object_id="source-object-1",
        source_lifecycle_status=source_lifecycle_status,
        retrieval_allowed=retrieval_allowed,
        model_context_allowed=model_context_allowed,
        vod_analysis_job_id="vod-job-1",
        vod_asset_id="vod-asset-1",
        asset_origin=VodAssetOrigin.UPLOADED_PLAYER_POV_VOD,
        selected_review_window_id=selected_review_window_id,
        requested_review_scope=requested_review_scope,
        requested_review_window_id=requested_review_window_id,
        requested_timestamp_ms=requested_timestamp_ms,
        video_duration_ms=video_duration_ms,
        selected_video_start_ms=selected_video_start_ms,
        selected_video_end_ms=selected_video_end_ms,
        selected_game_start_ms=815_000,
        selected_game_end_ms=860_000,
        allow_full_game_analysis=allow_full_game_analysis,
        allow_multi_window_bundle=allow_multi_window_bundle,
        allow_user_requested_timestamp=allow_user_requested_timestamp,
    )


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


def test_selected_window_extraction_returns_exactly_one_planned_segment__T_L3A_UT_102() -> None:
    plan = extract_selected_window_segments([extraction_request()], now=NOW)

    if plan.review_scope != "selected_window":
        raise AssertionError("selected-window extraction plan must stay in selected_window scope")
    assert plan.selected_window_only
    assert not plan.full_game_extraction_allowed
    assert not plan.multi_window_bundle_allowed
    assert not plan.user_requested_timestamp_allowed
    assert len(plan.extracted_segments) == 1

    segment = plan.extracted_segments[0]
    assert segment.review_window_id == "review-window-1"
    if segment.review_scope != "selected_window":
        raise AssertionError(
            "selected-window extraction segment must stay in selected_window scope"
        )
    assert segment.selection_reason == "selected_window_extraction"
    assert segment.segment_kind == "selected_review_window"
    assert segment.video_start_ms == 25_000
    assert segment.video_end_ms == 70_000
    assert segment.game_start_ms == 815_000
    assert segment.game_end_ms == 860_000
    assert segment.analysis_allowed


def test_selected_window_extraction_rejects_future_scopes__T_L3A_UT_102() -> None:
    with pytest.raises(ValueError, match="exactly one selected review window"):
        extract_selected_window_segments(
            [extraction_request(), extraction_request(selected_review_window_id="review-window-2")],
            now=NOW,
        )
    with pytest.raises(ValueError, match="selected-window review scope"):
        extract_selected_window_segments(
            [extraction_request(requested_review_scope=cast(ReviewScope, "full_game"))],
            now=NOW,
        )
    with pytest.raises(ValueError, match="full-game analysis"):
        extract_selected_window_segments(
            [extraction_request(allow_full_game_analysis=True)],
            now=NOW,
        )
    with pytest.raises(ValueError, match="multi-window bundles"):
        extract_selected_window_segments(
            [extraction_request(allow_multi_window_bundle=True)],
            now=NOW,
        )
    with pytest.raises(ValueError, match="arbitrary user timestamps"):
        extract_selected_window_segments(
            [
                extraction_request(
                    allow_user_requested_timestamp=True,
                    requested_timestamp_ms=42_000,
                )
            ],
            now=NOW,
        )
    with pytest.raises(ValueError, match="must match the selected reviewed moment"):
        extract_selected_window_segments(
            [extraction_request(requested_review_window_id="review-window-other")],
            now=NOW,
        )


def test_selected_window_extraction_rejects_out_of_bounds_video_ranges__T_L3A_UT_102() -> None:
    with pytest.raises(ValueError, match="positive video duration"):
        extract_selected_window_segments([extraction_request(video_duration_ms=0)], now=NOW)
    with pytest.raises(ValueError, match="fit inside the probed VOD duration"):
        extract_selected_window_segments(
            [extraction_request(video_duration_ms=60_000, selected_video_end_ms=70_000)],
            now=NOW,
        )
    with pytest.raises(ValueError, match="fit inside the probed VOD duration"):
        extract_selected_window_segments(
            [extraction_request(selected_video_start_ms=70_000, selected_video_end_ms=70_000)],
            now=NOW,
        )


def test_selected_window_extraction_blocks_active_or_deleted_sources__T_L3A_UT_102() -> None:
    with pytest.raises(WorkerActiveMatchLockoutError) as active_error:
        extract_selected_window_segments(
            [extraction_request(source_session_state="unfinalized")],
            now=NOW,
        )
    assert active_error.value.violation.error_code == "not_yet_post_game"

    with pytest.raises(WorkerSourceLifecycleError) as deleted_error:
        extract_selected_window_segments(
            [
                extraction_request(
                    source_lifecycle_status="retrieval_disabled",
                    retrieval_allowed=False,
                    model_context_allowed=False,
                )
            ],
            now=NOW,
        )
    assert deleted_error.value.violation.error_code == "source_retrieval_disabled"


def test_segment_observation_builds_durable_evidence_item__T_L3A_UT_103() -> None:
    segment = planned_segment()[0]
    first = build_vod_segment_observation_evidence_item(
        observation_input(planned=segment),
    )
    second = build_vod_segment_observation_evidence_item(
        observation_input(planned=segment),
    )

    if first.tenant_id != segment.tenant_id or first.user_id != segment.user_id:
        raise AssertionError("VOD observation evidence must preserve segment tenant scope")
    if first.evidence_type != "vod_segment_observation":
        raise AssertionError("VOD segment observations must be stored as evidence_items")
    if first.support_label != "vod_confirmed":
        raise AssertionError("VOD observation evidence must use canonical support labels")
    if first.evidence_scope != "uploaded_player_pov_vod":
        raise AssertionError("uploaded player POV observations must expose player-POV scope")
    if first.player_visibility != "player_visible":
        raise AssertionError("uploaded player POV observations must be player-visible")
    if first.camera_perspective != "uploaded_player_pov_vod":
        raise AssertionError("camera perspective must match uploaded player POV evidence")
    if not first.camera_awareness_claims_supported:
        raise AssertionError("uploaded player POV must support camera-awareness claims")
    assert first.id == second.id
    assert first.riot_match_id == "NA1_424242"
    assert first.user_match_subject_id == "subject-1"
    assert first.source_object_id == "source-object-1"
    assert first.summary == "The uploaded VOD segment shows the selected reviewed moment."
    assert first.retrieval_allowed
    assert first.source_deleted_at is None
    assert first.payload["schema_version"] == "vod-segment-observation-v1"
    assert first.payload["vod_segment_id"] == segment.vod_segment_id
    assert first.payload["segment_key"] == segment.segment_key
    if first.payload["evidence_scope"] != "uploaded_player_pov_vod":
        raise AssertionError("VOD observation payload must carry player-POV evidence scope")
    if first.payload["player_visibility"] != "player_visible":
        raise AssertionError("VOD observation payload must carry player visibility")
    if first.payload["camera_perspective"] != "uploaded_player_pov_vod":
        raise AssertionError("VOD observation payload must carry camera perspective")
    first_camera_support = first.payload["camera_awareness_claims_supported"]
    if not isinstance(first_camera_support, bool) or not first_camera_support:
        raise AssertionError("VOD observation payload must carry camera-awareness support")
    first_player_pov_available = first.payload["player_pov_available"]
    if not isinstance(first_player_pov_available, bool) or not first_player_pov_available:
        raise AssertionError("VOD observation payload must identify player POV availability")
    if first.payload["review_scope"] != "selected_window":
        raise AssertionError("VOD observation evidence must stay in selected_window scope")
    assert first.payload["video_start_ms"] == 25_000
    assert first.payload["video_end_ms"] == 70_000
    assert first.payload["game_start_ms"] == 815_000
    assert first.payload["game_end_ms"] == 860_000
    assert first.payload["alignment_status"] == "high"
    assert first.payload["citation_mode"] == "game_and_video_time"
    assert first.payload["observation"] == {
        "observed_event": "late_rotation",
        "visible_outcome": "arrived after fight started",
    }


def test_segment_observation_rejects_out_of_scope_or_non_evidence_segments__T_L3A_UT_103() -> None:
    segment = planned_segment()[0]
    with pytest.raises(ValueError, match="tenant/user scope"):
        build_vod_segment_observation_evidence_item(
            observation_input(planned=segment, tenant_id="tenant-b"),
        )

    duplicate_segment = plan_vod_segments([segment_input(), segment_input()], now=NOW)[1]
    with pytest.raises(ValueError, match="cannot create evidence items"):
        build_vod_segment_observation_evidence_item(
            observation_input(planned=duplicate_segment),
        )

    with pytest.raises(ValueError, match="canonical support label"):
        build_vod_segment_observation_evidence_item(
            observation_input(support_label="_".join(("confirmed", "from", "vod"))),
        )

    with pytest.raises(ValueError, match="non-empty observation payload"):
        build_vod_segment_observation_evidence_item(
            observation_input(observation_payload_json={}),
        )


def test_segment_observation_blocks_active_or_deleted_sources__T_L3A_UT_103() -> None:
    with pytest.raises(WorkerActiveMatchLockoutError) as active_error:
        build_vod_segment_observation_evidence_item(
            observation_input(source_session_state="unfinalized"),
        )
    assert active_error.value.violation.error_code == "not_yet_post_game"

    with pytest.raises(WorkerSourceLifecycleError) as deleted_error:
        build_vod_segment_observation_evidence_item(
            observation_input(
                source_lifecycle_status="retrieval_disabled",
                retrieval_allowed=False,
                model_context_allowed=False,
                source_deleted_at="2026-05-05T09:00:00Z",
            ),
        )
    assert deleted_error.value.violation.error_code == "source_retrieval_disabled"


def test_vod_observations_record_scope_visibility_and_camera_perspective__T_L3A_UT_104() -> None:
    replay_segment = plan_vod_segments(
        [segment_input(asset_origin=VodAssetOrigin.REPLAY_WORLD_VOD)],
        now=NOW,
    )[0]
    replay_evidence = build_vod_segment_observation_evidence_item(
        observation_input(planned=replay_segment),
    )
    player_pov_segment = plan_vod_segments(
        [segment_input(asset_origin=VodAssetOrigin.UPLOADED_PLAYER_POV_VOD)],
        now=NOW,
    )[0]
    player_pov_evidence = build_vod_segment_observation_evidence_item(
        observation_input(planned=player_pov_segment),
    )

    if replay_evidence.evidence_scope != "replay_world_vod":
        raise AssertionError("replay-world VOD must expose replay_world_vod evidence scope")
    if replay_evidence.player_visibility != "world_visible":
        raise AssertionError("replay-world VOD must be world-visible evidence")
    if replay_evidence.camera_perspective != "replay_world_vod":
        raise AssertionError("replay-world VOD must not claim uploaded player POV perspective")
    if replay_evidence.camera_awareness_claims_supported:
        raise AssertionError("replay-world VOD must not support camera-awareness claims")
    replay_camera_support = replay_evidence.payload["camera_awareness_claims_supported"]
    if not isinstance(replay_camera_support, bool) or replay_camera_support:
        raise AssertionError("replay-world payload must block camera-awareness support")
    replay_player_pov_available = replay_evidence.payload["player_pov_available"]
    if not isinstance(replay_player_pov_available, bool) or replay_player_pov_available:
        raise AssertionError("replay-world payload must not claim player POV availability")

    if player_pov_evidence.evidence_scope != "uploaded_player_pov_vod":
        raise AssertionError("uploaded player POV must expose uploaded_player_pov_vod scope")
    if player_pov_evidence.player_visibility != "player_visible":
        raise AssertionError("uploaded player POV must be player-visible evidence")
    if player_pov_evidence.camera_perspective != "uploaded_player_pov_vod":
        raise AssertionError("uploaded player POV must expose camera perspective")
    if not player_pov_evidence.camera_awareness_claims_supported:
        raise AssertionError("uploaded player POV must support camera-awareness claims")
    player_pov_camera_support = player_pov_evidence.payload["camera_awareness_claims_supported"]
    if not isinstance(player_pov_camera_support, bool) or not player_pov_camera_support:
        raise AssertionError("player POV payload must support camera-awareness claims")
    player_pov_available = player_pov_evidence.payload["player_pov_available"]
    if not isinstance(player_pov_available, bool) or not player_pov_available:
        raise AssertionError("player POV payload must identify player POV availability")


def test_replay_world_vod_cannot_support_camera_awareness_claims__T_L3A_UT_104() -> None:
    replay_segment = plan_vod_segments(
        [segment_input(asset_origin=VodAssetOrigin.REPLAY_WORLD_VOD)],
        now=NOW,
    )[0]

    with pytest.raises(ValueError, match="camera-awareness claims require uploaded player POV"):
        build_vod_segment_observation_evidence_item(
            observation_input(
                planned=replay_segment,
                camera_awareness_claims_supported=True,
            ),
        )

    with pytest.raises(ValueError, match="evidence scope must match"):
        build_vod_segment_observation_evidence_item(
            observation_input(
                planned=replay_segment,
                evidence_scope="uploaded_player_pov_vod",
                player_visibility="player_visible",
                camera_perspective="uploaded_player_pov_vod",
            ),
        )

    with pytest.raises(ValueError, match="camera perspective must match"):
        build_vod_segment_observation_evidence_item(
            observation_input(
                planned=replay_segment,
                camera_perspective="uploaded_player_pov_vod",
            ),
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
