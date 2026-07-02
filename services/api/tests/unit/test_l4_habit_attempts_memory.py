from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal
from typing import cast

import pytest

from app.memory_policy import (
    FINDING_FEEDBACK_VALUES,
    HABIT_ATTEMPT_STATUSES,
    L4_COMPLIANCE_GATE_IDS,
    L4_VERTICAL_QA_GATE_IDS,
    MEMORY_CONTEXT_SURFACES,
    OCCURRENCE_BASE_WEIGHTS,
    ROLE_RANK_HABIT_PATTERN_KEYS,
    FindingFeedbackValue,
    MemoryEligibleFindingOccurrence,
    MistakeMemoryEvidenceRecord,
    PatternLifecycleState,
    PromotionCandidate,
    PromotionState,
    SupportLabel,
    apply_finding_feedback_to_memory_occurrences,
    apply_mistake_memory_control,
    build_cited_pattern_memory_context,
    create_next_three_habit_attempts,
    create_practice_habit_assignment,
    export_mistake_memory_evidence,
    initial_role_rank_habit_patterns,
    inspect_mistake_memory_evidence,
    l4_habit_attempt_qa_gate,
    normalize_role_rank_habit_pattern_key,
    occurrence_weight,
    promotion_candidate_from_memory_eligible_findings,
    propagate_source_deletion_to_mistake_memory,
    qualifies_for_promotion,
    record_habit_attempt,
    record_user_finding_feedback,
    role_rank_habit_pattern_definition,
    select_current_focus_habit,
    summarize_attempt_window,
    validate_l4_report_memory_habit_quality,
    validate_next_three_habit_attempt_window,
)
from app.riot import (
    L4_MANUAL_PREVIEW_DURABLE_FEATURE_SURFACES,
    ManualPreviewDurableFeatureSurface,
    NormalizedMatchParticipantRow,
    NormalizedMatchRow,
    NormalizedUserMatchSubjectRow,
    RiotApiError,
    RiotVerificationLevel,
    UserMatchSubjectScope,
    build_user_match_subject_row,
    evaluate_l4_manual_preview_durable_feature_gates,
    evaluate_manual_preview_durable_feature_gate,
    evaluate_saved_profile_account_link_gate,
)
from app.role_expansion import RankBandKey, RankContextSource, RoleKey

pytestmark = pytest.mark.layer_4

L4_TIMELINE_ONLY_MEMORY_PROMOTION_TDD_ID = "T-L4-IT-004"


def _habit():
    return create_practice_habit_assignment(
        id="habit-dragon-reset-sync",
        tenant_id="tenant-1",
        user_id="user-1",
        source_finding_id="finding-1",
        pattern_id="pattern-dragon-reset-sync",
        created_from_report_id="report-1",
        cue="Dragon is spawning and bot wave is already secured.",
        action="Recall with support before walking back to the objective.",
        success_metric="Enter the next dragon fight on the same reset timer as support.",
        evidence_requirement=(
            "Judge from the next three ranked ADC matches with verified rank context."
        ),
        source_support_label="timeline_supported",
        role="adc",
        rank_band="gold_platinum_emerald",
        rank_context_source="verified_riot_ranked_tier",
        habit_pattern_key="adc_reset_before_objective",
    )


def _subject_row(
    *,
    verification_level: str,
    subject_scope: str,
    ownership_verified: bool,
    durable_features_allowed: bool,
    riot_account_profile_id: str | None,
    riot_account_link_id: str | None,
) -> NormalizedUserMatchSubjectRow:
    return NormalizedUserMatchSubjectRow(
        id=f"subject-{verification_level}",
        tenant_id="tenant-1",
        user_id="user-1",
        riot_account_profile_id=riot_account_profile_id,
        riot_account_link_id=riot_account_link_id,
        manual_lookup_session_id="manual-1"
        if verification_level == RiotVerificationLevel.MANUAL_PREVIEW.value
        else None,
        riot_match_id="NA1_8001",
        participant_id=3,
        puuid="subject-puuid",
        subject_scope=subject_scope,
        verification_level=verification_level,
        ownership_verified=ownership_verified,
        ownership_claim_allowed=ownership_verified,
        durable_features_allowed=durable_features_allowed,
        memory_allowed=durable_features_allowed,
        private_chat_allowed=durable_features_allowed,
        paid_history_allowed=durable_features_allowed,
        share_profile_allowed=durable_features_allowed,
        retention_expires_at="2026-05-07T00:00:00+00:00"
        if verification_level == RiotVerificationLevel.MANUAL_PREVIEW.value
        else None,
    )


PROMOTION_STATES_TO_CHECK: tuple[PromotionState, ...] = (
    "watchlist_pattern",
    "active_pattern",
    "current_focus_habit",
    "one_game_focus_habit",
    "positive_strength_pattern",
)


def _history_occurrence(
    history_name: str,
    occurrence_number: int,
    support_label: SupportLabel,
    *,
    feedback_value: FindingFeedbackValue | None = None,
    limited_data: bool = False,
    source_deleted: bool = False,
    ranked_game_index: int | None = None,
    same_role_or_champion_family: bool = True,
    evidence_backed_repeatable_cue: bool = False,
    role: str = "adc",
    rank_band: str = "gold_platinum_emerald",
    rank_context_source: str = "verified_riot_ranked_tier",
    habit_pattern_key: str = "adc_reset_before_objective",
) -> MemoryEligibleFindingOccurrence:
    return MemoryEligibleFindingOccurrence(
        finding_id=f"{history_name}-finding-{occurrence_number}",
        riot_match_id=f"NA1_{history_name}_{occurrence_number}",
        support_label=support_label,
        memory_eligible=True,
        feedback_value=feedback_value,
        source_deleted_at=datetime(2026, 5, 6, tzinfo=UTC) if source_deleted else None,
        limited_data=limited_data,
        ranked_game_index=ranked_game_index or occurrence_number,
        same_role_or_champion_family=same_role_or_champion_family,
        evidence_backed_repeatable_cue=evidence_backed_repeatable_cue,
        role=cast(RoleKey, role),
        rank_band=cast(RankBandKey, rank_band),
        rank_context_source=cast(RankContextSource, rank_context_source),
        habit_pattern_key=habit_pattern_key,
    )


def _qualified_promotion_states(candidate: PromotionCandidate) -> tuple[PromotionState, ...]:
    return tuple(
        state for state in PROMOTION_STATES_TO_CHECK if qualifies_for_promotion(candidate, state)
    )


def _memory_record(
    *,
    occurrence_id: str = "occurrence-reset-1",
    tenant_id: str = "tenant-1",
    user_id: str = "user-1",
    pattern_id: str = "pattern-reset",
    finding_id: str = "finding-reset-1",
    claim_id: str = "claim-reset-1",
    evidence_item_id: str = "evidence-reset-1",
    riot_match_id: str = "NA1_9001",
    source_report_id: str = "report-reset-1",
    lifecycle_state: str = "active_pattern",
    support_label: str = "timeline_supported",
    role: str = "adc",
    rank_band: str = "gold_platinum_emerald",
    rank_context_source: str = "verified_riot_ranked_tier",
    pattern_key: str = "adc_reset_before_objective",
    retrieval_enabled: bool = True,
    memory_eligible: bool = True,
    model_context_enabled: bool = True,
    source_deleted_at: datetime | None = None,
) -> MistakeMemoryEvidenceRecord:
    return MistakeMemoryEvidenceRecord(
        occurrence_id=occurrence_id,
        tenant_id=tenant_id,
        user_id=user_id,
        pattern_id=pattern_id,
        pattern_key=pattern_key,
        lifecycle_state=cast(PatternLifecycleState, lifecycle_state),
        finding_id=finding_id,
        claim_id=claim_id,
        evidence_item_id=evidence_item_id,
        riot_match_id=riot_match_id,
        support_label=cast(SupportLabel, support_label),
        role=cast(RoleKey, role),
        rank_band=cast(RankBandKey, rank_band),
        rank_context_source=cast(RankContextSource, rank_context_source),
        retrieval_enabled=retrieval_enabled,
        memory_eligible=memory_eligible,
        model_context_enabled=model_context_enabled,
        source_report_id=source_report_id,
        source_deleted_at=source_deleted_at,
    )


def test_initial_role_rank_habit_categories_cover_all_roles__T_L4_UT_127():
    patterns = initial_role_rank_habit_patterns()

    if tuple(pattern.pattern_key for pattern in patterns) != ROLE_RANK_HABIT_PATTERN_KEYS:
        raise AssertionError("role/rank habit patterns must expose canonical keys in order")
    if {pattern.role for pattern in patterns} != {"top", "jungle", "mid", "adc", "support"}:
        raise AssertionError("role/rank habit patterns must cover all five roles")
    expected_categories = {
        "top_habit",
        "jungle_habit",
        "mid_habit",
        "adc_habit",
        "support_habit",
    }
    if {pattern.category for pattern in patterns} != expected_categories:
        raise AssertionError("role/rank habit categories must remain role-specific")
    if not all(
        pattern.rank_bands
        == (
            "iron_bronze_silver",
            "gold_platinum_emerald",
            "diamond_master",
            "grandmaster_challenger",
        )
        for pattern in patterns
    ):
        raise AssertionError("role/rank habit patterns must cover all rank-depth bands")
    if not all(pattern.support_floor == "timeline_supported" for pattern in patterns):
        raise AssertionError("habit memory requires timeline-or-better support by default")
    forbidden_support_label = "_".join(("confirmed", "from", "vod"))
    if not all(forbidden_support_label not in pattern.pattern_key for pattern in patterns):
        raise AssertionError("pattern keys must not imply VOD confirmation without evidence")
    adc_reset_action = role_rank_habit_pattern_definition("adc_reset_before_objective").habit_action
    expected_adc_reset_actions = {
        "Recall or ping off the fight before the wave locks you in place."
    }
    if adc_reset_action not in expected_adc_reset_actions:
        raise AssertionError("ADC reset pattern must keep its role-specific habit action")


def test_l4_vertical_habit_attempt_qa_gate_names_required_gates__T_L4_E2E_001():
    payload = l4_habit_attempt_qa_gate()
    required_gate_ids = cast(tuple[str, ...], payload["required_gate_ids"])
    compliance_gate_ids = cast(tuple[str, ...], payload["compliance_gate_ids"])
    hard_blocks = cast(dict[str, str], payload["hard_blocks"])
    habit_contract = cast(dict[str, object], payload["habit_contract"])
    quality_check_contract = cast(dict[str, object], payload["quality_check_contract"])

    if payload["status"] != "ready_for_habit_attempt_qa":
        raise AssertionError("Layer 4 QA gate must expose habit-attempt readiness")
    if not bool(payload["post_game_only"]):
        raise AssertionError("Layer 4 QA gate must stay post-game-only")
    if required_gate_ids != L4_VERTICAL_QA_GATE_IDS:
        raise AssertionError("Layer 4 QA gate must expose the complete required gate set")
    if compliance_gate_ids != L4_COMPLIANCE_GATE_IDS:
        raise AssertionError("Layer 4 QA gate must expose the complete compliance gate set")
    for gate_id in (
        "T-L4-UT-126",
        "T-L4-E2E-001",
        "T-L4-CC-005",
        "T-L4-CC-006",
        "T-L4-CC-007",
        "T-L4-CC-008",
        "T-L4-CC-009",
        "T-L4-CC-010",
        "T-L4-CC-011",
        "T-L4-CC-012",
        "T-L4-CC-013",
        "T-L4-CC-014",
        "T-L4-UT-128",
        "T-L4-IT-900",
        "T-L4-IT-901",
        "T-L4-UT-140",
        "T-L4-UT-141",
        "T-L4-UT-142",
    ):
        if gate_id not in required_gate_ids:
            raise AssertionError(f"Layer 4 QA gate is missing {gate_id}")

    if payload["habit_attempt_statuses"] != HABIT_ATTEMPT_STATUSES:
        raise AssertionError("Layer 4 QA gate must expose canonical habit statuses")
    if habit_contract["active_habit_count"] != 1:
        raise AssertionError("Layer 4 QA gate must keep one active habit")
    if habit_contract["attempt_window"] != "next_three_ranked_games":
        raise AssertionError("Layer 4 QA gate must track the next three ranked games")
    if habit_contract["attempt_window_count"] != 3:
        raise AssertionError("Layer 4 QA gate must require exactly three attempts")
    if habit_contract["full_pattern_promotion"] != "can_mature_after_attempt_loop":
        raise AssertionError("Layer 4 QA gate must defer mature pattern promotion")
    expected_hard_blocks = {
        "live_coaching": "blocked_before_model_or_report_generation",
        "client_side_riot_keys": "backend_settings_only",
        "cross_tenant_memory": "tenant_user_scope_required_before_retrieval",
        "deleted_source_retrieval": "source_lifecycle_synchronous_disablement",
        "manual_preview_durable_features": "manual_preview_not_durable",
        "active_match_generation": "active_match_lockout",
        "unsupported_evidence_spine": "finding_claim_evidence_refs_required",
        "legacy_support_labels": "canonical_labels_only",
        "quality_gate_publication": "blocking_quality_check_row_required",
        "replay_world_player_pov": "replay_world_vod_not_player_pov",
    }
    for block_name, expected_value in expected_hard_blocks.items():
        if hard_blocks[block_name] != expected_value:
            raise AssertionError(f"Layer 4 QA gate has wrong hard block for {block_name}")
    if not bool(quality_check_contract["auditable_quality_check_rows_required"]):
        raise AssertionError("Layer 4 QA gate must require auditable quality check rows")
    if quality_check_contract["invalid_publication_status"] != "blocked":
        raise AssertionError("Layer 4 QA gate must block invalid publication")
    if not bool(quality_check_contract["retry_or_retract_required"]):
        raise AssertionError("Layer 4 QA gate must require retry or retraction")
    if payload["future_surfaces_enabled"] != ():
        raise AssertionError("Layer 4 QA gate must not enable future surfaces")


def test_role_rank_pattern_normalization_maps_by_role__T_L4_UT_130():
    normalization_cases = {
        ("side_lane_objective", "top"): "top_reset_or_hover_before_objective",
        ("reset_before_objective", "jungle"): "jungle_reset_before_spawn_timer",
        ("roam reset", "mid"): "mid_push_or_reset_before_roam",
        ("late_recall_before_objective", "marksman"): "adc_reset_before_objective",
        ("vision_before_objective", "support"): "support_setup_vision_before_objective",
    }
    for (raw_pattern_key, role), expected_pattern_key in normalization_cases.items():
        normalized_pattern_key = normalize_role_rank_habit_pattern_key(
            raw_pattern_key,
            role=role,
        )
        if normalized_pattern_key != expected_pattern_key:
            raise AssertionError(
                f"expected {raw_pattern_key!r} for {role!r} to normalize to "
                f"{expected_pattern_key!r}, got {normalized_pattern_key!r}"
            )

    with pytest.raises(ValueError, match="habit pattern key must match"):
        normalize_role_rank_habit_pattern_key("adc_reset_before_objective", role="jungle")

    with pytest.raises(ValueError, match="unknown role/rank habit pattern"):
        normalize_role_rank_habit_pattern_key("bad_wave_roam", role="ADC")


def test_thin_habit_assignment_persists_three_ranked_attempt_slots__T_L4_UT_126_and_IT_009():
    habit = _habit()
    attempts = create_next_three_habit_attempts(habit)

    assert habit.status == "active"
    assert habit.habit_kind == "current_focus_habit"
    assert habit.pattern_id == "pattern-dragon-reset-sync"
    assert habit.attempt_window_count == 3
    assert habit.target_window == "next_three_ranked_games"
    assert habit.schema_version == "practice_habit.v1"
    assert [attempt.attempt_number for attempt in attempts] == [1, 2, 3]
    assert {attempt.status for attempt in attempts} == {"not_observed"}
    assert {attempt.tenant_id for attempt in attempts} == {habit.tenant_id}
    assert {attempt.user_id for attempt in attempts} == {habit.user_id}


def test_habit_attempt_status_contract_covers_all_l4_statuses__T_L4_UT_128():
    judged_at = datetime(2026, 5, 6, tzinfo=UTC)
    status_attempt_numbers = {
        "not_observed": 1,
        "succeeded": 2,
        "repeated": 3,
        "unclear": 1,
        "needs_vod": 2,
    }
    attempts = {
        status: record_habit_attempt(
            id=f"attempt-{status}",
            tenant_id="tenant-1",
            user_id="user-1",
            practice_habit_id="habit-1",
            attempt_number=status_attempt_numbers[status],
            status=status,
            riot_match_id="NA1_1001" if status != "not_observed" else None,
            finding_id=f"finding-{status}" if status in {"succeeded", "repeated"} else None,
            evidence_item_id=f"evidence-{status}" if status in {"succeeded", "repeated"} else None,
            judged_at=judged_at if status != "not_observed" else None,
        )
        for status in HABIT_ATTEMPT_STATUSES
    }

    assert attempts["not_observed"].judged_at is None
    assert attempts["succeeded"].evidence_item_id == "evidence-succeeded"
    assert attempts["repeated"].finding_id == "finding-repeated"
    assert attempts["needs_vod"].riot_match_id == "NA1_1001"

    with pytest.raises(ValueError, match="attempts 1 through 3"):
        record_habit_attempt(
            id="attempt-4",
            tenant_id="tenant-1",
            user_id="user-1",
            practice_habit_id="habit-1",
            attempt_number=4,
            status="not_observed",
        )

    with pytest.raises(ValueError, match="require match, finding, and evidence refs"):
        record_habit_attempt(
            id="attempt-repeated-missing-evidence",
            tenant_id="tenant-1",
            user_id="user-1",
            practice_habit_id="habit-1",
            attempt_number=1,
            status="repeated",
            riot_match_id="NA1_1002",
            judged_at=judged_at,
        )

    with pytest.raises(ValueError, match="ranked match and judged_at refs"):
        record_habit_attempt(
            id="attempt-unclear-missing-judgement",
            tenant_id="tenant-1",
            user_id="user-1",
            practice_habit_id="habit-1",
            attempt_number=1,
            status="unclear",
            riot_match_id="NA1_1003",
        )


def test_next_three_ranked_habit_attempt_window_is_strict__T_L4_UT_135():
    habit = _habit()
    judged_at = datetime(2026, 5, 6, tzinfo=UTC)
    attempts = (
        record_habit_attempt(
            id="attempt-window-1",
            tenant_id=habit.tenant_id,
            user_id=habit.user_id,
            practice_habit_id=habit.id,
            attempt_number=1,
            status="succeeded",
            riot_match_id="NA1_2001",
            evidence_item_id="evidence-window-1",
            finding_id="finding-window-1",
            judged_at=judged_at,
        ),
        record_habit_attempt(
            id="attempt-window-2",
            tenant_id=habit.tenant_id,
            user_id=habit.user_id,
            practice_habit_id=habit.id,
            attempt_number=2,
            status="unclear",
            riot_match_id="NA1_2002",
            judged_at=judged_at,
        ),
        record_habit_attempt(
            id="attempt-window-3",
            tenant_id=habit.tenant_id,
            user_id=habit.user_id,
            practice_habit_id=habit.id,
            attempt_number=3,
            status="needs_vod",
            riot_match_id="NA1_2003",
            judged_at=judged_at,
        ),
    )

    assert validate_next_three_habit_attempt_window(habit, attempts) == attempts

    with pytest.raises(ValueError, match="exactly three attempts"):
        validate_next_three_habit_attempt_window(habit, attempts[:2])

    with pytest.raises(ValueError, match="ordered attempts 1, 2, and 3"):
        validate_next_three_habit_attempt_window(habit, (attempts[1], attempts[0], attempts[2]))

    duplicate_match_attempt = record_habit_attempt(
        id="attempt-window-duplicate",
        tenant_id=habit.tenant_id,
        user_id=habit.user_id,
        practice_habit_id=habit.id,
        attempt_number=3,
        status="needs_vod",
        riot_match_id="NA1_2002",
        judged_at=judged_at,
    )
    with pytest.raises(ValueError, match="distinct ranked games"):
        validate_next_three_habit_attempt_window(
            habit, (attempts[0], attempts[1], duplicate_match_attempt)
        )


def test_persistent_memory_contract_includes_finding_feedback__T_L4_IT_010():
    feedback = record_user_finding_feedback(
        id="feedback-1",
        tenant_id="tenant-1",
        user_id="user-1",
        finding_id="finding-1",
        feedback_value="useful",
        feedback_note="The reset cue matched the replay review.",
    )

    assert FINDING_FEEDBACK_VALUES == (
        "useful",
        "obvious",
        "wrong",
        "too_generic",
        "needs_video",
        "not_actionable",
    )
    assert feedback.schema_version == "user_feedback_on_finding.v1"
    assert feedback.feedback_value == "useful"
    assert feedback.feedback_note == "The reset cue matched the replay review."

    with pytest.raises(ValueError, match="feedback_value must be one of"):
        record_user_finding_feedback(
            id="feedback-invalid",
            tenant_id="tenant-1",
            user_id="user-1",
            finding_id="finding-1",
            feedback_value=cast(FindingFeedbackValue, "liked_it"),
        )


def test_finding_feedback_statuses_cover_basic_layer4_contract__T_L4_UT_129():
    resolved_at = datetime(2026, 5, 6, tzinfo=UTC)
    feedback_by_status = {
        status: record_user_finding_feedback(
            id=f"feedback-{status}",
            tenant_id="tenant-1",
            user_id="user-1",
            finding_id=f"finding-{status}",
            feedback_value=status,
            feedback_note=f"Feedback note for {status.replace('_', ' ')}.",
        )
        for status in FINDING_FEEDBACK_VALUES
    }

    assert tuple(feedback_by_status) == FINDING_FEEDBACK_VALUES
    assert {feedback.feedback_value for feedback in feedback_by_status.values()} == set(
        FINDING_FEEDBACK_VALUES
    )
    assert {feedback.schema_version for feedback in feedback_by_status.values()} == {
        "user_feedback_on_finding.v1"
    }
    assert feedback_by_status["wrong"].dispute_resolved_at is None

    resolved_wrong_feedback = record_user_finding_feedback(
        id="feedback-wrong-resolved",
        tenant_id="tenant-1",
        user_id="user-1",
        finding_id="finding-wrong",
        feedback_value="wrong",
        feedback_note="The cited event described a different fight.",
        dispute_resolved_at=resolved_at,
    )
    assert resolved_wrong_feedback.dispute_resolved_at == resolved_at

    with pytest.raises(ValueError, match="feedback_note is required"):
        record_user_finding_feedback(
            id="feedback-empty-note",
            tenant_id="tenant-1",
            user_id="user-1",
            finding_id="finding-1",
            feedback_value="too_generic",
            feedback_note=" ",
        )

    with pytest.raises(ValueError, match="500 characters or fewer"):
        record_user_finding_feedback(
            id="feedback-long-note",
            tenant_id="tenant-1",
            user_id="user-1",
            finding_id="finding-1",
            feedback_value="not_actionable",
            feedback_note="x" * 501,
        )


def test_feedback_recalculates_before_memory_use__T_L4_SEC_008():
    feedback_records = tuple(
        record_user_finding_feedback(
            id=f"feedback-{status}",
            tenant_id="tenant-1",
            user_id="user-1",
            finding_id=f"finding-{status}",
            feedback_value=status,
            dispute_resolved_at=datetime(2026, 5, 6, tzinfo=UTC) if status == "wrong" else None,
        )
        for status in FINDING_FEEDBACK_VALUES
    )
    base_occurrences = tuple(
        MemoryEligibleFindingOccurrence(
            finding_id=f"finding-{status}",
            claim_id=f"claim-{status}",
            evidence_item_id=f"evidence-{status}",
            riot_match_id=f"NA1_feedback_{index}",
            support_label="vod_confirmed",
            memory_eligible=True,
        )
        for index, status in enumerate(FINDING_FEEDBACK_VALUES, start=1)
    )
    cross_user_feedback = record_user_finding_feedback(
        id="feedback-cross-user",
        tenant_id="tenant-1",
        user_id="user-2",
        finding_id="finding-useful",
        feedback_value="wrong",
    )

    adjusted_occurrences = apply_finding_feedback_to_memory_occurrences(
        base_occurrences,
        (*feedback_records, cross_user_feedback),
        tenant_id="tenant-1",
        user_id="user-1",
    )
    candidate = promotion_candidate_from_memory_eligible_findings(adjusted_occurrences)
    context_occurrences = build_cited_pattern_memory_context(
        adjusted_occurrences,
        tenant_id="tenant-1",
        user_id="user-1",
        pattern_id="pattern-feedback",
        pattern_key="adc_reset_before_objective",
        lifecycle_state="watchlist_pattern",
        summary="Feedback-adjusted reset pattern.",
    )

    weights_by_finding = {
        occurrence.finding_id: occurrence_weight(
            occurrence.support_label,
            feedback_value=occurrence.feedback_value,
        )
        for occurrence in adjusted_occurrences
    }
    context_finding_ids = {context.finding_id for context in context_occurrences}
    useful_occurrence = next(
        occurrence
        for occurrence in adjusted_occurrences
        if occurrence.finding_id == "finding-useful"
    )
    not_actionable_occurrence = next(
        occurrence
        for occurrence in adjusted_occurrences
        if occurrence.finding_id == "finding-not_actionable"
    )

    if useful_occurrence.feedback_value != "useful":
        raise AssertionError("cross-user feedback must not override scoped useful feedback")
    if weights_by_finding["finding-wrong"] != Decimal("0.00"):
        raise AssertionError("wrong feedback must remove the occurrence from promotion")
    if "finding-wrong" in context_finding_ids:
        raise AssertionError("wrong feedback must remove report/chat memory context")
    if weights_by_finding["finding-needs_video"] != Decimal("0.25"):
        raise AssertionError("needs_video feedback must cap occurrence weight")
    if candidate.weighted_score != Decimal("4.25"):
        raise AssertionError("feedback-adjusted promotion score must be recalculated")
    if candidate.eligible_occurrences != 5:
        raise AssertionError("feedback-adjusted promotion must drop zero-weight occurrences")
    if not_actionable_occurrence.has_observable_success_metric:
        raise AssertionError("not_actionable feedback must clear current-focus observability")
    if qualifies_for_promotion(candidate, "current_focus_habit"):
        raise AssertionError("not_actionable feedback must block current focus promotion")
    if not qualifies_for_promotion(candidate, "watchlist_pattern"):
        raise AssertionError("not_actionable feedback may remain watchlist context")
    if not qualifies_for_promotion(candidate, "active_pattern"):
        raise AssertionError("remaining strong evidence should stay active after recalculation")
    for finding_id in (
        "finding-useful",
        "finding-obvious",
        "finding-too_generic",
        "finding-needs_video",
        "finding-not_actionable",
    ):
        if finding_id not in context_finding_ids:
            raise AssertionError(f"{finding_id} should remain available for cited memory context")


def test_one_game_focus_habit_stays_separate_from_recurring_patterns__T_L4_UT_133():
    one_game_habit = create_practice_habit_assignment(
        id="habit-one-game-vod",
        tenant_id="tenant-1",
        user_id="user-1",
        source_finding_id="finding-critical-vod",
        cue="Dragon is spawning and the replay clip shows late reset timing.",
        action="Reset with support before walking back to the objective.",
        success_metric="Enter the next dragon fight on the same reset timer as support.",
        evidence_requirement="Judge from the next three ranked ADC matches.",
        source_support_label="vod_confirmed",
        habit_kind="one_game_focus_habit",
    )

    assert one_game_habit.pattern_id is None
    assert one_game_habit.habit_kind == "one_game_focus_habit"
    assert one_game_habit.attempt_window_count == 3

    with pytest.raises(ValueError, match="must not be labeled as recurring patterns"):
        create_practice_habit_assignment(
            id="habit-one-game-linked",
            tenant_id="tenant-1",
            user_id="user-1",
            source_finding_id="finding-critical-vod",
            pattern_id="pattern-recurring",
            cue="Dragon is spawning and the replay clip shows late reset timing.",
            action="Reset with support before walking back to the objective.",
            success_metric="Enter the next dragon fight on the same reset timer as support.",
            evidence_requirement="Judge from the next three ranked ADC matches.",
            source_support_label="vod_confirmed",
            habit_kind="one_game_focus_habit",
        )

    with pytest.raises(ValueError, match="must link to a durable mistake pattern"):
        create_practice_habit_assignment(
            id="habit-current-unlinked",
            tenant_id="tenant-1",
            user_id="user-1",
            source_finding_id="finding-1",
            cue="Dragon is spawning and bot wave is already secured.",
            action="Recall with support before walking back to the objective.",
            success_metric="Enter the next dragon fight on the same reset timer as support.",
            evidence_requirement="Judge from the next three ranked ADC matches.",
            source_support_label="timeline_supported",
        )


def test_current_focus_habit_is_single_active_scoped_destination__T_L4_UT_134():
    current_focus = _habit()
    one_game_focus = create_practice_habit_assignment(
        id="habit-one-game-vod",
        tenant_id=current_focus.tenant_id,
        user_id=current_focus.user_id,
        source_finding_id="finding-critical-vod",
        cue="Dragon is spawning and the replay clip shows late reset timing.",
        action="Reset with support before walking back to the objective.",
        success_metric="Enter the next dragon fight on the same reset timer as support.",
        evidence_requirement="Judge from the next three ranked ADC matches.",
        source_support_label="vod_confirmed",
        habit_kind="one_game_focus_habit",
    )
    other_user_focus = create_practice_habit_assignment(
        id="habit-other-user",
        tenant_id=current_focus.tenant_id,
        user_id="user-2",
        source_finding_id="finding-other-user",
        pattern_id="pattern-other-user",
        cue="Dragon is spawning and bot wave is already secured.",
        action="Recall with support before walking back to the objective.",
        success_metric="Enter the next dragon fight on the same reset timer as support.",
        evidence_requirement="Judge from the next three ranked ADC matches.",
        source_support_label="timeline_supported",
    )
    expired_focus = create_practice_habit_assignment(
        id="habit-expired",
        tenant_id=current_focus.tenant_id,
        user_id=current_focus.user_id,
        source_finding_id="finding-expired",
        pattern_id="pattern-expired",
        cue="Dragon is spawning and bot wave is already secured.",
        action="Recall with support before walking back to the objective.",
        success_metric="Enter the next dragon fight on the same reset timer as support.",
        evidence_requirement="Judge from the next three ranked ADC matches.",
        source_support_label="timeline_supported",
        completed_at=datetime(2026, 5, 6, tzinfo=UTC),
        status="expired",
    )

    selected = select_current_focus_habit(
        (one_game_focus, other_user_focus, current_focus, expired_focus),
        tenant_id=current_focus.tenant_id,
        user_id=current_focus.user_id,
    )

    if selected != current_focus:
        raise AssertionError("current focus selection must return the scoped active habit")
    if (
        select_current_focus_habit(
            (one_game_focus, other_user_focus),
            tenant_id=current_focus.tenant_id,
            user_id=current_focus.user_id,
        )
        is not None
    ):
        raise AssertionError("one-game focus or cross-user habits cannot become current focus")

    duplicate_focus = create_practice_habit_assignment(
        id="habit-duplicate",
        tenant_id=current_focus.tenant_id,
        user_id=current_focus.user_id,
        source_finding_id="finding-duplicate",
        pattern_id="pattern-duplicate",
        cue="Dragon is spawning and bot wave is already secured.",
        action="Recall with support before walking back to the objective.",
        success_metric="Enter the next dragon fight on the same reset timer as support.",
        evidence_requirement="Judge from the next three ranked ADC matches.",
        source_support_label="timeline_supported",
    )
    with pytest.raises(ValueError, match="only one active current focus habit"):
        select_current_focus_habit(
            (current_focus, duplicate_focus),
            tenant_id=current_focus.tenant_id,
            user_id=current_focus.user_id,
        )


def test_report_quality_gates_block_memory_and_habit_publish_hazards__T_L4_UT_136():
    current_focus = _habit()
    attempts = create_next_three_habit_attempts(current_focus)

    passing_result = validate_l4_report_memory_habit_quality(
        tenant_id=current_focus.tenant_id,
        user_id=current_focus.user_id,
        primary_habits=(current_focus,),
        habit_attempt_windows=(attempts,),
        positive_behavior_support_label="timeline_supported",
        active_habits=(current_focus,),
    )
    if not passing_result.ok:
        raise AssertionError(f"expected valid Layer 4 report, got {passing_result.issues!r}")
    if passing_result.retry_actions:
        raise AssertionError("passing Layer 4 report should not request retry actions")

    duplicate_focus = create_practice_habit_assignment(
        id="habit-duplicate",
        tenant_id=current_focus.tenant_id,
        user_id=current_focus.user_id,
        source_finding_id="finding-duplicate",
        pattern_id="pattern-duplicate",
        cue="Dragon is spawning and bot wave is already secured.",
        action="Recall with support before walking back to the objective.",
        success_metric="Enter the next dragon fight on the same reset timer as support.",
        evidence_requirement="Judge from the next three ranked ADC matches.",
        source_support_label="timeline_supported",
    )
    blocked_result = validate_l4_report_memory_habit_quality(
        tenant_id=current_focus.tenant_id,
        user_id=current_focus.user_id,
        primary_habits=(current_focus, duplicate_focus),
        habit_attempt_windows=(attempts[:2],),
        positive_behavior_support_label=None,
        active_habits=(current_focus, duplicate_focus),
        secondary_habit_count=2,
    )
    error_codes = {issue.error_code for issue in blocked_result.issues}

    if blocked_result.ok:
        raise AssertionError("Layer 4 quality gates must block invalid memory/habit reports")
    for expected_error_code in (
        "multiple_primary_habits",
        "competing_secondary_habits",
        "missing_positive_behavior",
        "habit_window_invalid",
        "current_focus_not_primary",
    ):
        if expected_error_code not in error_codes:
            raise AssertionError(f"missing quality gate error {expected_error_code}")
    if "collapse_to_one_primary_habit" not in blocked_result.retry_actions:
        raise AssertionError("multiple primary habits should request a collapse retry")
    if "search_same_match_positive" not in blocked_result.retry_actions:
        raise AssertionError("missing positive behavior should request a positive search")


def test_promotion_policy_blocks_weak_or_unverified_memory__T_L4_CC_009_and_UT_122():
    with pytest.raises(ValueError, match="unverified subjects"):
        create_practice_habit_assignment(
            id="habit-manual-preview",
            tenant_id="tenant-1",
            user_id="user-1",
            source_finding_id="finding-1",
            cue="Dragon is spawning and bot wave is already secured.",
            action="Recall with support before walking back to the objective.",
            success_metric="Enter the next dragon fight on the same reset timer as support.",
            evidence_requirement="Judge from the next three ranked ADC matches.",
            source_support_label="timeline_supported",
            subject_verified=False,
            manual_preview_subject=True,
        )

    weak_volume = PromotionCandidate(
        weighted_score=Decimal("2.40"),
        unique_matches=10,
        eligible_occurrences=10,
        timeline_or_better_occurrences=0,
        stat_inferred_contribution=Decimal("1.00"),
        limited_data_contribution=Decimal("0.75"),
    )
    durable_focus = PromotionCandidate(
        weighted_score=Decimal("2.30"),
        unique_matches=3,
        eligible_occurrences=3,
        timeline_or_better_occurrences=2,
        stat_inferred_contribution=Decimal("0.50"),
        limited_data_contribution=Decimal("0.30"),
        has_observable_success_metric=True,
        last_seen_ranked_game_index=1,
        lane_state_clear=True,
        objective_timing_clear=True,
        resource_allocation_clear=True,
    )
    single_critical = PromotionCandidate(
        weighted_score=Decimal("1.00"),
        unique_matches=1,
        eligible_occurrences=1,
        timeline_or_better_occurrences=1,
        single_critical_vod_confirmed=True,
    )

    assert not qualifies_for_promotion(weak_volume, "current_focus_habit")
    assert qualifies_for_promotion(durable_focus, "current_focus_habit")
    assert qualifies_for_promotion(single_critical, "one_game_focus_habit")
    assert not qualifies_for_promotion(single_critical, "active_pattern")


def test_manual_preview_findings_cannot_create_l4_durable_features__T_L4_CC_004():
    manual_subject = _subject_row(
        verification_level=RiotVerificationLevel.MANUAL_PREVIEW.value,
        subject_scope=UserMatchSubjectScope.MANUAL_PREVIEW_TARGET.value,
        ownership_verified=False,
        durable_features_allowed=False,
        riot_account_profile_id=None,
        riot_account_link_id=None,
    )
    verified_subject = _subject_row(
        verification_level=RiotVerificationLevel.RSO_VERIFIED.value,
        subject_scope=UserMatchSubjectScope.VERIFIED_USER.value,
        ownership_verified=True,
        durable_features_allowed=True,
        riot_account_profile_id="profile-1",
        riot_account_link_id="link-1",
    )

    manual_decisions = evaluate_l4_manual_preview_durable_feature_gates(
        user_match_subject=manual_subject,
    )
    manual_surfaces = {decision.requested_surface for decision in manual_decisions}
    expected_surfaces = {surface.value for surface in L4_MANUAL_PREVIEW_DURABLE_FEATURE_SURFACES}

    assert manual_surfaces == expected_surfaces
    for decision in manual_decisions:
        assert not decision.allowed
        assert decision.reason_code == "manual_preview_not_durable"
        assert decision.no_durable_row_written
        assert decision.post_game_only
        assert decision.future_surfaces_enabled == ()

    for requested_surface in (
        ManualPreviewDurableFeatureSurface.MISTAKE_PATTERN_OCCURRENCE,
        ManualPreviewDurableFeatureSurface.ACTIVE_HABIT,
        ManualPreviewDurableFeatureSurface.PRIVATE_REVIEWED_HISTORY_CHAT,
        ManualPreviewDurableFeatureSurface.PAID_ACCOUNT_HISTORY,
        ManualPreviewDurableFeatureSurface.SHAREABLE_PROGRESS_PROFILE,
    ):
        verified_decision = evaluate_manual_preview_durable_feature_gate(
            user_match_subject=verified_subject,
            requested_surface=requested_surface,
        )
        assert verified_decision.allowed
        assert not verified_decision.no_durable_row_written

    with pytest.raises(ValueError, match="unverified subjects"):
        create_practice_habit_assignment(
            id="habit-manual-preview-l4-gate",
            tenant_id=manual_subject.tenant_id,
            user_id=manual_subject.user_id,
            source_finding_id="finding-manual-preview",
            cue="Dragon is spawning and bot wave is already secured.",
            action="Recall with support before walking back to the objective.",
            success_metric="Enter the next dragon fight on the same reset timer as support.",
            evidence_requirement="Judge from the next three ranked ADC matches.",
            source_support_label="timeline_supported",
            subject_verified=manual_subject.ownership_verified,
            manual_preview_subject=True,
        )


def test_pattern_promotion_requires_evidence_thresholds__T_L4_UT_131():
    below_threshold = promotion_candidate_from_memory_eligible_findings(
        (
            MemoryEligibleFindingOccurrence(
                finding_id="finding-timeline-1",
                riot_match_id="NA1_4001",
                support_label="timeline_supported",
                memory_eligible=True,
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-stat-1",
                riot_match_id="NA1_4002",
                support_label="stat_inferred",
                memory_eligible=True,
            ),
        )
    )
    active_candidate = promotion_candidate_from_memory_eligible_findings(
        (
            MemoryEligibleFindingOccurrence(
                finding_id="finding-timeline-1",
                riot_match_id="NA1_4001",
                support_label="timeline_supported",
                memory_eligible=True,
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-timeline-2",
                riot_match_id="NA1_4002",
                support_label="timeline_supported",
                memory_eligible=True,
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-vod-1",
                riot_match_id="NA1_4003",
                support_label="vod_confirmed",
                memory_eligible=True,
            ),
        )
    )

    assert below_threshold.weighted_score == Decimal("0.95")
    assert below_threshold.timeline_or_better_occurrences == 1
    assert not qualifies_for_promotion(below_threshold, "watchlist_pattern")
    assert not qualifies_for_promotion(below_threshold, "active_pattern")

    assert active_candidate.weighted_score == Decimal("2.40")
    assert active_candidate.unique_matches == 3
    assert active_candidate.timeline_or_better_occurrences == 3
    assert qualifies_for_promotion(active_candidate, "active_pattern")
    assert qualifies_for_promotion(active_candidate, "current_focus_habit")


def test_timeline_only_memory_promotion_requires_clarity_fields__T_L4_IT_004():
    assert L4_TIMELINE_ONLY_MEMORY_PROMOTION_TDD_ID == "T-L4-IT-004"

    clear_timeline_candidate = PromotionCandidate(
        weighted_score=Decimal("2.20"),
        unique_matches=3,
        eligible_occurrences=3,
        timeline_or_better_occurrences=3,
        last_seen_ranked_game_index=1,
        lane_state_clear=True,
        objective_timing_clear=True,
        resource_allocation_clear=True,
    )

    assert qualifies_for_promotion(clear_timeline_candidate, "active_pattern")
    assert qualifies_for_promotion(clear_timeline_candidate, "current_focus_habit")

    for clarity_field in (
        "lane_state_clear",
        "objective_timing_clear",
        "resource_allocation_clear",
    ):
        unclear_candidate = replace(clear_timeline_candidate, **{clarity_field: False})
        assert not qualifies_for_promotion(unclear_candidate, "active_pattern")
        assert not qualifies_for_promotion(unclear_candidate, "current_focus_habit")

    vod_supported_candidate = replace(
        clear_timeline_candidate,
        has_vod_or_local_log_support=True,
        lane_state_clear=False,
        objective_timing_clear=False,
        resource_allocation_clear=False,
    )
    assert qualifies_for_promotion(vod_supported_candidate, "active_pattern")
    assert qualifies_for_promotion(vod_supported_candidate, "current_focus_habit")

    local_log_supported_candidate = promotion_candidate_from_memory_eligible_findings(
        (
            MemoryEligibleFindingOccurrence(
                finding_id="finding-local-log",
                riot_match_id="NA1_4101",
                support_label="local_log_supported",
                memory_eligible=True,
                ranked_game_index=1,
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-timeline-unclear-1",
                riot_match_id="NA1_4102",
                support_label="timeline_supported",
                memory_eligible=True,
                ranked_game_index=2,
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-timeline-unclear-2",
                riot_match_id="NA1_4103",
                support_label="timeline_supported",
                memory_eligible=True,
                ranked_game_index=3,
            ),
        )
    )
    assert local_log_supported_candidate.has_vod_or_local_log_support
    assert not local_log_supported_candidate.lane_state_clear
    assert qualifies_for_promotion(local_log_supported_candidate, "active_pattern")
    assert qualifies_for_promotion(local_log_supported_candidate, "current_focus_habit")

    clear_timeline_from_findings = promotion_candidate_from_memory_eligible_findings(
        (
            MemoryEligibleFindingOccurrence(
                finding_id="finding-clear-timeline-1",
                riot_match_id="NA1_4201",
                support_label="timeline_supported",
                memory_eligible=True,
                ranked_game_index=1,
                lane_state_clear=True,
                objective_timing_clear=True,
                resource_allocation_clear=True,
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-clear-timeline-2",
                riot_match_id="NA1_4202",
                support_label="timeline_supported",
                memory_eligible=True,
                ranked_game_index=2,
                lane_state_clear=True,
                objective_timing_clear=True,
                resource_allocation_clear=True,
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-clear-timeline-3",
                riot_match_id="NA1_4203",
                support_label="timeline_supported",
                memory_eligible=True,
                ranked_game_index=3,
                lane_state_clear=True,
                objective_timing_clear=True,
                resource_allocation_clear=True,
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-clear-timeline-4",
                riot_match_id="NA1_4204",
                support_label="timeline_supported",
                memory_eligible=True,
                ranked_game_index=4,
                lane_state_clear=True,
                objective_timing_clear=True,
                resource_allocation_clear=True,
            ),
        )
    )
    assert clear_timeline_from_findings.timeline_or_better_occurrences == 4
    assert clear_timeline_from_findings.lane_state_clear
    assert clear_timeline_from_findings.objective_timing_clear
    assert clear_timeline_from_findings.resource_allocation_clear
    assert qualifies_for_promotion(clear_timeline_from_findings, "active_pattern")
    assert qualifies_for_promotion(clear_timeline_from_findings, "current_focus_habit")


def test_pattern_promotion_uses_only_memory_eligible_findings__T_L4_UT_132():
    candidate = promotion_candidate_from_memory_eligible_findings(
        (
            MemoryEligibleFindingOccurrence(
                finding_id="finding-timeline-1",
                riot_match_id="NA1_5001",
                support_label="timeline_supported",
                memory_eligible=True,
                claim_id="claim-timeline-1",
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-vod-1",
                riot_match_id="NA1_5002",
                support_label="vod_confirmed",
                memory_eligible=True,
                claim_id="claim-vod-1",
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-unpublished",
                riot_match_id="NA1_5003",
                support_label="vod_confirmed",
                memory_eligible=False,
                claim_id="claim-unpublished",
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-deleted-source",
                riot_match_id="NA1_5004",
                support_label="vod_confirmed",
                memory_eligible=True,
                claim_id="claim-deleted-source",
                source_deleted_at=datetime(2026, 5, 6, tzinfo=UTC),
            ),
        )
    )
    disputed_candidate = promotion_candidate_from_memory_eligible_findings(
        (
            MemoryEligibleFindingOccurrence(
                finding_id="finding-wrong",
                riot_match_id="NA1_5005",
                support_label="vod_confirmed",
                memory_eligible=True,
                feedback_value="wrong",
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-vod-2",
                riot_match_id="NA1_5006",
                support_label="vod_confirmed",
                memory_eligible=True,
            ),
        )
    )

    assert candidate.weighted_score == Decimal("1.70")
    assert candidate.eligible_occurrences == 2
    assert candidate.unique_matches == 2
    assert qualifies_for_promotion(candidate, "watchlist_pattern")
    assert not qualifies_for_promotion(candidate, "active_pattern")

    assert disputed_candidate.weighted_score == Decimal("1.00")
    assert disputed_candidate.eligible_occurrences == 1
    assert disputed_candidate.unresolved_wrong_dispute
    assert not qualifies_for_promotion(disputed_candidate, "current_focus_habit")


def test_promotion_threshold_table_exact_states_and_caps__T_L4_UT_140():
    watchlist_candidate = PromotionCandidate(
        weighted_score=Decimal("1.40"),
        unique_matches=2,
        eligible_occurrences=2,
        timeline_or_better_occurrences=1,
        last_seen_ranked_game_index=8,
    )
    active_candidate = PromotionCandidate(
        weighted_score=Decimal("2.20"),
        unique_matches=3,
        eligible_occurrences=3,
        timeline_or_better_occurrences=2,
        stat_inferred_contribution=Decimal("0.50"),
        limited_data_contribution=Decimal("0.30"),
        last_seen_ranked_game_index=6,
        lane_state_clear=True,
        objective_timing_clear=True,
        resource_allocation_clear=True,
    )
    current_focus_candidate = PromotionCandidate(
        weighted_score=Decimal("2.20"),
        unique_matches=3,
        eligible_occurrences=3,
        timeline_or_better_occurrences=2,
        stat_inferred_contribution=Decimal("0.50"),
        limited_data_contribution=Decimal("0.30"),
        is_highest_priority_cluster=True,
        last_seen_ranked_game_index=5,
        lane_state_clear=True,
        objective_timing_clear=True,
        resource_allocation_clear=True,
    )
    lower_priority_candidate = PromotionCandidate(
        weighted_score=Decimal("3.00"),
        unique_matches=4,
        eligible_occurrences=4,
        timeline_or_better_occurrences=4,
        is_highest_priority_cluster=False,
        last_seen_ranked_game_index=1,
    )
    stat_cap_breach = PromotionCandidate(
        weighted_score=Decimal("2.20"),
        unique_matches=3,
        eligible_occurrences=3,
        timeline_or_better_occurrences=2,
        stat_inferred_contribution=Decimal("0.51"),
        last_seen_ranked_game_index=1,
    )
    limited_cap_breach = PromotionCandidate(
        weighted_score=Decimal("2.20"),
        unique_matches=3,
        eligible_occurrences=3,
        timeline_or_better_occurrences=2,
        limited_data_contribution=Decimal("0.31"),
        last_seen_ranked_game_index=1,
    )

    if not qualifies_for_promotion(watchlist_candidate, "watchlist_pattern"):
        raise AssertionError("watchlist threshold must promote at exactly 1.40")
    if qualifies_for_promotion(watchlist_candidate, "active_pattern"):
        raise AssertionError("watchlist threshold must not promote as active")
    if not qualifies_for_promotion(active_candidate, "active_pattern"):
        raise AssertionError("active threshold must promote at exactly 2.20")
    if qualifies_for_promotion(active_candidate, "current_focus_habit"):
        raise AssertionError("current focus must require last seen within 5 ranked games")
    if not qualifies_for_promotion(current_focus_candidate, "current_focus_habit"):
        raise AssertionError("current focus must allow highest-priority recent active patterns")
    if qualifies_for_promotion(lower_priority_candidate, "current_focus_habit"):
        raise AssertionError("current focus must require the highest-priority habit cluster")
    if qualifies_for_promotion(stat_cap_breach, "active_pattern"):
        raise AssertionError("stat_inferred contribution above 0.50 must block active promotion")
    if qualifies_for_promotion(limited_cap_breach, "active_pattern"):
        raise AssertionError("limited_data contribution above 0.30 must block active promotion")


def test_occurrence_weight_table_by_support_label__T_L4_UT_141():
    rows: tuple[
        tuple[str, SupportLabel, bool, FindingFeedbackValue | None, Decimal],
        ...,
    ] = (
        ("vod", "vod_confirmed", False, None, Decimal("1.00")),
        ("local", "local_log_supported", False, None, Decimal("0.90")),
        ("timeline", "timeline_supported", False, None, Decimal("0.70")),
        ("stat", "stat_inferred", False, None, Decimal("0.25")),
        ("limited", "limited_data", False, None, Decimal("0.15")),
        ("knowledge_only", "knowledge_based", False, None, Decimal("0.00")),
        ("wrong", "vod_confirmed", False, "wrong", Decimal("0.00")),
        ("needs_video_local", "local_log_supported", False, "needs_video", Decimal("0.25")),
        ("limited_flag_timeline", "timeline_supported", True, None, Decimal("0.15")),
        ("needs_video_stat", "stat_inferred", False, "needs_video", Decimal("0.25")),
    )

    weighted_occurrences = tuple(
        MemoryEligibleFindingOccurrence(
            finding_id=f"finding-{name}",
            riot_match_id=f"NA1_7{index:03}",
            support_label=support_label,
            memory_eligible=True,
            feedback_value=feedback_value,
            limited_data=limited_data,
        )
        for index, (name, support_label, limited_data, feedback_value, _) in enumerate(
            rows, start=1
        )
    )
    candidate = promotion_candidate_from_memory_eligible_findings(weighted_occurrences)
    expected_score = sum((expected for *_, expected in rows), Decimal("0"))

    for _, support_label, limited_data, feedback_value, expected_weight in rows:
        if (
            occurrence_weight(
                support_label,
                limited_data=limited_data,
                feedback_value=feedback_value,
            )
            != expected_weight
        ):
            raise AssertionError(f"{support_label} occurrence weight changed")
    if candidate.weighted_score != expected_score:
        raise AssertionError("same-pattern synthetic findings changed total weight")
    if candidate.weighted_score != Decimal("3.65"):
        raise AssertionError("T-L4-UT-141 expected score must stay hand-authored")
    if candidate.eligible_occurrences != 8:
        raise AssertionError("zero-weight knowledge-only and wrong rows must not promote")
    if candidate.unique_matches != 8:
        raise AssertionError("only positive-weight recent matches should count")
    if candidate.timeline_or_better_occurrences != 5:
        raise AssertionError("timeline-or-better count should use canonical support labels")
    if candidate.stat_inferred_contribution != Decimal("0.50"):
        raise AssertionError("stat_inferred contribution should match capped rows")
    if candidate.limited_data_contribution != Decimal("0.30"):
        raise AssertionError("limited_data contribution should match weak context cap")
    if OCCURRENCE_BASE_WEIGHTS["knowledge_based"] != Decimal("0.00"):
        raise AssertionError("knowledge-only evidence must not create match-specific weight")
    with pytest.raises(ValueError, match="support_label must be one of"):
        occurrence_weight(cast(SupportLabel, "_".join(("confirmed", "from", "vod"))))


@pytest.mark.parametrize(
    (
        "history_name",
        "occurrences",
        "expected_score",
        "expected_unique_matches",
        "expected_eligible_occurrences",
        "expected_timeline_or_better",
        "expected_stat_contribution",
        "expected_limited_contribution",
        "expected_states",
    ),
    (
        (
            "single_vod_focus",
            (_history_occurrence("single_vod_focus", 1, "vod_confirmed"),),
            Decimal("1.00"),
            1,
            1,
            1,
            Decimal("0"),
            Decimal("0"),
            ("one_game_focus_habit",),
        ),
        (
            "two_timeline_watchlist",
            (
                _history_occurrence("two_timeline_watchlist", 1, "timeline_supported"),
                _history_occurrence("two_timeline_watchlist", 2, "timeline_supported"),
            ),
            Decimal("1.40"),
            2,
            2,
            2,
            Decimal("0"),
            Decimal("0"),
            ("watchlist_pattern",),
        ),
        (
            "three_timeline_under_active",
            (
                _history_occurrence("three_timeline_under_active", 1, "timeline_supported"),
                _history_occurrence("three_timeline_under_active", 2, "timeline_supported"),
                _history_occurrence("three_timeline_under_active", 3, "timeline_supported"),
            ),
            Decimal("2.10"),
            3,
            3,
            3,
            Decimal("0"),
            Decimal("0"),
            ("watchlist_pattern",),
        ),
        (
            "vod_timeline_active_current",
            (
                _history_occurrence("vod_timeline_active_current", 1, "vod_confirmed"),
                _history_occurrence("vod_timeline_active_current", 2, "timeline_supported"),
                _history_occurrence("vod_timeline_active_current", 3, "timeline_supported"),
            ),
            Decimal("2.40"),
            3,
            3,
            3,
            Decimal("0"),
            Decimal("0"),
            ("watchlist_pattern", "active_pattern", "current_focus_habit"),
        ),
        (
            "stale_active_not_current",
            (
                _history_occurrence(
                    "stale_active_not_current", 1, "vod_confirmed", ranked_game_index=6
                ),
                _history_occurrence(
                    "stale_active_not_current", 2, "timeline_supported", ranked_game_index=7
                ),
                _history_occurrence(
                    "stale_active_not_current", 3, "timeline_supported", ranked_game_index=8
                ),
            ),
            Decimal("2.40"),
            3,
            3,
            3,
            Decimal("0"),
            Decimal("0"),
            ("watchlist_pattern", "active_pattern"),
        ),
        (
            "stat_cap_blocks_active",
            (
                _history_occurrence("stat_cap_blocks_active", 1, "vod_confirmed"),
                _history_occurrence("stat_cap_blocks_active", 2, "vod_confirmed"),
                _history_occurrence("stat_cap_blocks_active", 3, "stat_inferred"),
                _history_occurrence("stat_cap_blocks_active", 4, "stat_inferred"),
                _history_occurrence("stat_cap_blocks_active", 5, "stat_inferred"),
            ),
            Decimal("2.75"),
            5,
            5,
            2,
            Decimal("0.75"),
            Decimal("0"),
            ("watchlist_pattern",),
        ),
        (
            "limited_cap_blocks_active",
            (
                _history_occurrence("limited_cap_blocks_active", 1, "vod_confirmed"),
                _history_occurrence("limited_cap_blocks_active", 2, "vod_confirmed"),
                _history_occurrence("limited_cap_blocks_active", 3, "limited_data"),
                _history_occurrence("limited_cap_blocks_active", 4, "limited_data"),
                _history_occurrence("limited_cap_blocks_active", 5, "limited_data"),
            ),
            Decimal("2.45"),
            5,
            5,
            2,
            Decimal("0"),
            Decimal("0.45"),
            ("watchlist_pattern",),
        ),
        (
            "wrong_feedback_recalculates",
            (
                _history_occurrence(
                    "wrong_feedback_recalculates",
                    1,
                    "vod_confirmed",
                    feedback_value="wrong",
                ),
                _history_occurrence("wrong_feedback_recalculates", 2, "timeline_supported"),
                _history_occurrence("wrong_feedback_recalculates", 3, "timeline_supported"),
                _history_occurrence("wrong_feedback_recalculates", 4, "local_log_supported"),
            ),
            Decimal("2.30"),
            3,
            3,
            3,
            Decimal("0"),
            Decimal("0"),
            ("watchlist_pattern", "active_pattern"),
        ),
        (
            "needs_video_caps_weight",
            (
                _history_occurrence(
                    "needs_video_caps_weight",
                    1,
                    "local_log_supported",
                    feedback_value="needs_video",
                ),
                _history_occurrence(
                    "needs_video_caps_weight",
                    2,
                    "local_log_supported",
                    feedback_value="needs_video",
                ),
                _history_occurrence(
                    "needs_video_caps_weight",
                    3,
                    "local_log_supported",
                    feedback_value="needs_video",
                ),
                _history_occurrence("needs_video_caps_weight", 4, "timeline_supported"),
                _history_occurrence("needs_video_caps_weight", 5, "timeline_supported"),
            ),
            Decimal("2.15"),
            5,
            5,
            5,
            Decimal("0"),
            Decimal("0"),
            ("watchlist_pattern",),
        ),
        (
            "deleted_cross_role_stale_recalc",
            (
                _history_occurrence("deleted_cross_role_stale_recalc", 1, "vod_confirmed"),
                _history_occurrence("deleted_cross_role_stale_recalc", 2, "timeline_supported"),
                _history_occurrence("deleted_cross_role_stale_recalc", 3, "local_log_supported"),
                _history_occurrence(
                    "deleted_cross_role_stale_recalc", 4, "vod_confirmed", source_deleted=True
                ),
                _history_occurrence(
                    "deleted_cross_role_stale_recalc",
                    5,
                    "vod_confirmed",
                    same_role_or_champion_family=False,
                ),
                _history_occurrence(
                    "deleted_cross_role_stale_recalc", 6, "vod_confirmed", ranked_game_index=11
                ),
            ),
            Decimal("2.60"),
            3,
            3,
            3,
            Decimal("0"),
            Decimal("0"),
            ("watchlist_pattern", "active_pattern", "current_focus_habit"),
        ),
    ),
    ids=(
        "single-vod-focus",
        "two-timeline-watchlist",
        "three-timeline-under-active",
        "vod-timeline-active-current",
        "stale-active-not-current",
        "stat-cap-blocks-active",
        "limited-cap-blocks-active",
        "wrong-feedback-recalculates",
        "needs-video-caps-weight",
        "deleted-cross-role-stale-recalc",
    ),
)
def test_ten_history_promotion_matrix_exact_scores_caps_and_states__T_L4_UT_142(
    history_name: str,
    occurrences: tuple[MemoryEligibleFindingOccurrence, ...],
    expected_score: Decimal,
    expected_unique_matches: int,
    expected_eligible_occurrences: int,
    expected_timeline_or_better: int,
    expected_stat_contribution: Decimal,
    expected_limited_contribution: Decimal,
    expected_states: tuple[PromotionState, ...],
):
    candidate = promotion_candidate_from_memory_eligible_findings(occurrences)

    if candidate.weighted_score != expected_score:
        raise AssertionError(f"{history_name} produced the wrong exact score")
    if candidate.unique_matches != expected_unique_matches:
        raise AssertionError(f"{history_name} counted the wrong unique matches")
    if candidate.eligible_occurrences != expected_eligible_occurrences:
        raise AssertionError(f"{history_name} counted the wrong eligible occurrences")
    if candidate.timeline_or_better_occurrences != expected_timeline_or_better:
        raise AssertionError(f"{history_name} counted the wrong strong evidence occurrences")
    if candidate.stat_inferred_contribution != expected_stat_contribution:
        raise AssertionError(f"{history_name} produced the wrong stat_inferred cap value")
    if candidate.limited_data_contribution != expected_limited_contribution:
        raise AssertionError(f"{history_name} produced the wrong limited_data cap value")
    if _qualified_promotion_states(candidate) != expected_states:
        raise AssertionError(f"{history_name} promoted to the wrong state set")


def test_source_deletion_scope_and_recency_recalculate_candidate__T_L4_SEC_012():
    candidate = promotion_candidate_from_memory_eligible_findings(
        (
            MemoryEligibleFindingOccurrence(
                finding_id="finding-timeline-recent",
                riot_match_id="NA1_6001",
                support_label="timeline_supported",
                memory_eligible=True,
                ranked_game_index=1,
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-vod-recent",
                riot_match_id="NA1_6002",
                support_label="vod_confirmed",
                memory_eligible=True,
                ranked_game_index=2,
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-stat-recent",
                riot_match_id="NA1_6003",
                support_label="stat_inferred",
                memory_eligible=True,
                ranked_game_index=3,
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-deleted",
                riot_match_id="NA1_6004",
                support_label="vod_confirmed",
                memory_eligible=True,
                ranked_game_index=4,
                source_deleted_at=datetime(2026, 5, 6, tzinfo=UTC),
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-cross-role",
                riot_match_id="NA1_6005",
                support_label="vod_confirmed",
                memory_eligible=True,
                ranked_game_index=5,
                same_role_or_champion_family=False,
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-too-old",
                riot_match_id="NA1_6006",
                support_label="local_log_supported",
                memory_eligible=True,
                ranked_game_index=11,
            ),
        )
    )

    if candidate.weighted_score != Decimal("1.95"):
        raise AssertionError("deleted, stale, or cross-role occurrences changed weighted score")
    if candidate.unique_matches != 3:
        raise AssertionError("candidate should count only three eligible recent matches")
    if candidate.eligible_occurrences != 3:
        raise AssertionError("candidate should count exactly three eligible occurrences")
    if candidate.timeline_or_better_occurrences != 2:
        raise AssertionError("candidate should keep two timeline-or-better occurrences")
    if candidate.stat_inferred_contribution != Decimal("0.25"):
        raise AssertionError("candidate should retain only the recent stat contribution")
    if candidate.last_seen_ranked_game_index != 1:
        raise AssertionError("candidate should preserve the most recent eligible occurrence")
    if not qualifies_for_promotion(candidate, "watchlist_pattern"):
        raise AssertionError("recalculated candidate should remain watchlist-eligible")
    if qualifies_for_promotion(candidate, "active_pattern"):
        raise AssertionError("deleted/stale/cross-role evidence must prevent active promotion")


def test_role_rank_pattern_grouping_blocks_unrelated_overpromotion__T_L4_UT_143():
    candidate = promotion_candidate_from_memory_eligible_findings(
        (
            _history_occurrence("adc-reset", 1, "timeline_supported"),
            _history_occurrence("adc-reset", 2, "timeline_supported"),
            _history_occurrence(
                "jungle-reset",
                1,
                "vod_confirmed",
                role="jungle",
                habit_pattern_key="jungle_reset_before_spawn_timer",
            ),
            _history_occurrence(
                "jungle-reset",
                2,
                "local_log_supported",
                role="jungle",
                habit_pattern_key="jungle_reset_before_spawn_timer",
            ),
            _history_occurrence(
                "adc-elite",
                1,
                "vod_confirmed",
                rank_band="diamond_master",
            ),
        )
    )

    if candidate.role != "jungle":
        raise AssertionError("highest compatible memory group should be jungle")
    if candidate.rank_band != "gold_platinum_emerald":
        raise AssertionError("memory grouping must preserve the selected rank band")
    if candidate.habit_pattern_key != "jungle_reset_before_spawn_timer":
        raise AssertionError("memory grouping must preserve the selected habit key")
    if candidate.weighted_score != Decimal("1.90"):
        raise AssertionError("cross-role or cross-rank evidence must not inflate score")
    if candidate.eligible_occurrences != 2:
        raise AssertionError("only compatible jungle occurrences should be counted")
    if not qualifies_for_promotion(candidate, "watchlist_pattern"):
        raise AssertionError("compatible jungle evidence should still reach watchlist")
    if qualifies_for_promotion(candidate, "active_pattern"):
        raise AssertionError("unrelated role/rank evidence must not overpromote active memory")

    adc_candidate = promotion_candidate_from_memory_eligible_findings(
        (
            _history_occurrence("adc-reset", 1, "timeline_supported"),
            _history_occurrence("adc-reset", 2, "timeline_supported"),
            _history_occurrence("adc-reset", 3, "timeline_supported"),
        ),
        role="adc",
        rank_band="gold_platinum_emerald",
        rank_context_source="verified_riot_ranked_tier",
        habit_pattern_key="adc_reset_before_objective",
    )

    if adc_candidate.weighted_score != Decimal("2.10"):
        raise AssertionError("explicit ADC filter should count only ADC reset evidence")
    if adc_candidate.eligible_occurrences != 3:
        raise AssertionError("explicit ADC filter should keep three compatible occurrences")
    if qualifies_for_promotion(adc_candidate, "active_pattern"):
        raise AssertionError("timeline-only ADC evidence without clarity must not become active")


def test_unverified_and_unknown_rank_context_stays_separate__T_L4_UT_144():
    verified_candidate = promotion_candidate_from_memory_eligible_findings(
        (
            _history_occurrence("verified", 1, "vod_confirmed"),
            _history_occurrence("verified", 2, "timeline_supported"),
            _history_occurrence("verified", 3, "timeline_supported"),
            _history_occurrence(
                "declared",
                1,
                "vod_confirmed",
                rank_context_source="user_declared_unverified",
            ),
            _history_occurrence(
                "unknown",
                1,
                "vod_confirmed",
                rank_context_source="unknown",
            ),
        )
    )

    if not verified_candidate.rank_context_verified:
        raise AssertionError("verified candidate must expose verified rank context")
    if verified_candidate.rank_source_limit is not None:
        raise AssertionError("verified rank context should not carry an uncertainty limit")
    if verified_candidate.weighted_score != Decimal("2.40"):
        raise AssertionError("declared or unknown rank evidence must not inflate verified score")
    if verified_candidate.eligible_occurrences != 3:
        raise AssertionError("verified candidate should count only verified occurrences")
    if not qualifies_for_promotion(verified_candidate, "active_pattern"):
        raise AssertionError("verified compatible evidence should reach active memory")

    declared_candidate = promotion_candidate_from_memory_eligible_findings(
        (
            _history_occurrence(
                "declared",
                1,
                "vod_confirmed",
                rank_context_source="user_declared_unverified",
            ),
            _history_occurrence(
                "declared",
                2,
                "local_log_supported",
                rank_context_source="user_declared_unverified",
            ),
        ),
        rank_context_source="user_declared_unverified",
    )

    if declared_candidate.rank_context_verified:
        raise AssertionError("user-declared rank context must not masquerade as verified")
    if declared_candidate.rank_source_limit is None:
        raise AssertionError("user-declared rank context must expose a memory limit")
    if declared_candidate.weighted_score != Decimal("1.90"):
        raise AssertionError("declared rank context should only group with declared rank context")
    if not qualifies_for_promotion(declared_candidate, "watchlist_pattern"):
        raise AssertionError("isolated declared-rank memory can still reach watchlist")


def test_memory_context_is_cited_pattern_evidence_not_uncited_model_memory__T_L4_UT_138():
    contexts = build_cited_pattern_memory_context(
        (
            MemoryEligibleFindingOccurrence(
                finding_id="finding-reset-1",
                claim_id="claim-reset-1",
                evidence_item_id="evidence-reset-1",
                riot_match_id="NA1_7001",
                support_label="timeline_supported",
                memory_eligible=True,
            ),
            MemoryEligibleFindingOccurrence(
                finding_id="finding-reset-deleted",
                claim_id="claim-reset-deleted",
                evidence_item_id="evidence-reset-deleted",
                riot_match_id="NA1_7002",
                support_label="vod_confirmed",
                memory_eligible=True,
                source_deleted_at=datetime(2026, 5, 6, tzinfo=UTC),
            ),
        ),
        tenant_id="tenant-1",
        user_id="user-1",
        pattern_id="pattern-reset",
        pattern_key="adc_reset_before_objective",
        lifecycle_state="active_pattern",
        summary="Repeated late reset before dragon setup.",
        source_report_id="report-reset-1",
    )

    assert len(contexts) == 1
    context = contexts[0]
    assert context.finding_id == "finding-reset-1"
    assert context.claim_id == "claim-reset-1"
    assert context.evidence_item_id == "evidence-reset-1"
    assert context.source_report_id == "report-reset-1"
    assert context.surfaces == MEMORY_CONTEXT_SURFACES
    assert context.lifecycle_state == "active_pattern"

    with pytest.raises(ValueError, match="finding, claim, and evidence refs"):
        build_cited_pattern_memory_context(
            (
                MemoryEligibleFindingOccurrence(
                    finding_id="finding-uncited",
                    riot_match_id="NA1_7003",
                    support_label="timeline_supported",
                    memory_eligible=True,
                ),
            ),
            tenant_id="tenant-1",
            user_id="user-1",
            pattern_id="pattern-reset",
            pattern_key="adc_reset_before_objective",
            lifecycle_state="active_pattern",
            summary="This cannot enter model context without citations.",
        )

    with pytest.raises(ValueError, match="active cited pattern state"):
        build_cited_pattern_memory_context(
            (
                MemoryEligibleFindingOccurrence(
                    finding_id="finding-archived",
                    claim_id="claim-archived",
                    evidence_item_id="evidence-archived",
                    riot_match_id="NA1_7004",
                    support_label="timeline_supported",
                    memory_eligible=True,
                ),
            ),
            tenant_id="tenant-1",
            user_id="user-1",
            pattern_id="pattern-reset",
            pattern_key="adc_reset_before_objective",
            lifecycle_state="source_removed",
            summary="Deleted source memory must not be retrieved.",
        )


def test_memory_evidence_controls_inspect_export_and_delete__T_L4_SEC_013():
    controlled_at = datetime(2026, 5, 6, tzinfo=UTC)
    active_record = _memory_record()
    cross_user_record = _memory_record(
        occurrence_id="occurrence-other-user",
        user_id="user-2",
        finding_id="finding-other-user",
        claim_id="claim-other-user",
        evidence_item_id="evidence-other-user",
        riot_match_id="NA1_9002",
    )

    inspected_records = inspect_mistake_memory_evidence(
        (cross_user_record, active_record),
        tenant_id="tenant-1",
        user_id="user-1",
    )
    active_only_records = inspect_mistake_memory_evidence(
        (cross_user_record, active_record),
        tenant_id="tenant-1",
        user_id="user-1",
        include_disabled=False,
    )

    assert inspected_records == (active_record,)
    assert active_only_records == (active_record,)

    archived_records = apply_mistake_memory_control(
        (cross_user_record, active_record),
        tenant_id="tenant-1",
        user_id="user-1",
        action="archive",
        controlled_at=controlled_at,
        pattern_id="pattern-reset",
    )
    reset_records = apply_mistake_memory_control(
        (cross_user_record, active_record),
        tenant_id="tenant-1",
        user_id="user-1",
        action="reset",
        controlled_at=controlled_at,
    )

    assert len(archived_records) == 1
    archived_record = archived_records[0]
    assert archived_record.lifecycle_state == "archived"
    assert archived_record.archived_at == controlled_at
    assert not archived_record.retrieval_enabled
    assert not archived_record.memory_eligible
    assert not archived_record.model_context_enabled
    if len(reset_records) != 1:
        raise AssertionError("reset control must affect exactly one scoped record")
    reset_record = reset_records[0]
    reset_snapshot = (
        reset_record.reset_at.isoformat() if reset_record.reset_at is not None else None,
        reset_record.lifecycle_state,
    )
    expected_reset_snapshot = (controlled_at.isoformat(), "archived")
    if reset_snapshot not in (expected_reset_snapshot,):
        raise AssertionError(
            "reset control must disable the pattern as archived with reset timestamp"
        )

    deleted_records = propagate_source_deletion_to_mistake_memory(
        (cross_user_record, active_record),
        tenant_id="tenant-1",
        user_id="user-1",
        deleted_at=controlled_at,
        evidence_item_ids=("evidence-reset-1",),
    )
    assert len(deleted_records) == 1
    deleted_record = deleted_records[0]
    assert deleted_record.lifecycle_state == "source_removed"
    assert deleted_record.source_deleted_at == controlled_at
    assert not deleted_record.retrieval_enabled
    assert not deleted_record.memory_eligible
    assert not deleted_record.model_context_enabled

    with pytest.raises(ValueError, match="requires finding, evidence, or report refs"):
        propagate_source_deletion_to_mistake_memory(
            (active_record,),
            tenant_id="tenant-1",
            user_id="user-1",
            deleted_at=controlled_at,
        )

    with pytest.raises(ValueError, match="at least one eligible cited occurrence"):
        build_cited_pattern_memory_context(
            (
                MemoryEligibleFindingOccurrence(
                    finding_id=deleted_record.finding_id,
                    claim_id=deleted_record.claim_id,
                    evidence_item_id=deleted_record.evidence_item_id,
                    riot_match_id=deleted_record.riot_match_id,
                    support_label=deleted_record.support_label,
                    memory_eligible=deleted_record.memory_eligible,
                    source_deleted_at=deleted_record.source_deleted_at,
                ),
            ),
            tenant_id="tenant-1",
            user_id="user-1",
            pattern_id=deleted_record.pattern_id,
            pattern_key=deleted_record.pattern_key,
            lifecycle_state="active_pattern",
            summary="Deleted source memory must not enter retrieval context.",
        )

    habit = _habit()
    attempts = create_next_three_habit_attempts(habit)
    feedback = record_user_finding_feedback(
        id="feedback-reset-1",
        tenant_id="tenant-1",
        user_id="user-1",
        finding_id=active_record.finding_id,
        feedback_value="useful",
    )
    export_package = export_mistake_memory_evidence(
        tenant_id="tenant-1",
        user_id="user-1",
        evidence_records=(cross_user_record, active_record, deleted_record),
        practice_habits=(habit,),
        habit_attempts=attempts,
        finding_feedback=(feedback,),
        generated_at=controlled_at,
    )
    export_payload = export_package.as_dict()

    assert export_package.post_game_only
    assert export_package.includes_disabled_memory
    assert tuple(record.occurrence_id for record in export_package.evidence_records) == (
        active_record.occurrence_id,
        deleted_record.occurrence_id,
    )
    assert export_payload["practice_habit_ids"] == (habit.id,)
    assert export_payload["habit_attempt_ids"] == tuple(attempt.id for attempt in attempts)
    assert export_payload["finding_feedback_ids"] == (feedback.id,)


def test_verified_account_link_gate_for_saved_profiles__T_L4_UT_139():
    manual_subject = _subject_row(
        verification_level=RiotVerificationLevel.MANUAL_PREVIEW.value,
        subject_scope=UserMatchSubjectScope.MANUAL_PREVIEW_TARGET.value,
        ownership_verified=False,
        durable_features_allowed=False,
        riot_account_profile_id=None,
        riot_account_link_id=None,
    )
    missing_link_subject = _subject_row(
        verification_level=RiotVerificationLevel.RSO_VERIFIED.value,
        subject_scope=UserMatchSubjectScope.VERIFIED_USER.value,
        ownership_verified=True,
        durable_features_allowed=True,
        riot_account_profile_id="profile-1",
        riot_account_link_id=None,
    )
    verified_subject = _subject_row(
        verification_level=RiotVerificationLevel.APPROVED_VERIFIED.value,
        subject_scope=UserMatchSubjectScope.VERIFIED_USER.value,
        ownership_verified=True,
        durable_features_allowed=True,
        riot_account_profile_id="profile-1",
        riot_account_link_id="link-1",
    )

    manual_decision = evaluate_saved_profile_account_link_gate(user_match_subject=manual_subject)
    missing_link_decision = evaluate_saved_profile_account_link_gate(
        user_match_subject=missing_link_subject
    )
    verified_decision = evaluate_saved_profile_account_link_gate(
        user_match_subject=verified_subject
    )

    if manual_decision.allowed:
        raise AssertionError("manual-preview subjects cannot create saved profiles")
    if manual_decision.reason_code != "manual_preview_not_saved_profile_eligible":
        raise AssertionError("manual-preview saved profile gate returned the wrong reason")
    if not manual_decision.no_saved_profile_row_written:
        raise AssertionError("manual-preview gate must not write a saved profile row")
    if missing_link_decision.allowed:
        raise AssertionError("verified subjects without links cannot create saved profiles")
    if missing_link_decision.reason_code != "missing_verified_account_link":
        raise AssertionError("missing-link saved profile gate returned the wrong reason")
    if not missing_link_decision.no_saved_profile_row_written:
        raise AssertionError("missing-link gate must not write a saved profile row")
    if not verified_decision.allowed:
        raise AssertionError("verified linked subjects should pass saved profile gate")
    if verified_decision.reason_code != "verified_account_link_saved_profile_allowed":
        raise AssertionError("verified saved profile gate returned the wrong reason")
    if verified_decision.no_saved_profile_row_written:
        raise AssertionError(
            "verified linked subjects should be allowed to write saved profile row"
        )

    match_row = NormalizedMatchRow(
        riot_match_id="NA1_8001",
        platform_route="na1",
        regional_route="americas",
        queue_scope="ranked_solo_duo",
        game_version="16.9.1",
        game_creation_ms=1_775_000_000_000,
        game_duration_seconds=1800,
        ended_at="2026-05-06T17:00:00+00:00",
    )
    participant_row = NormalizedMatchParticipantRow(
        id="participant-3",
        riot_match_id="NA1_8001",
        participant_id=3,
        puuid="subject-puuid",
        riot_id_game_name="ArcBolt",
        riot_id_tag_line="NA1",
        team_id=100,
        champion_id=222,
        champion_name="Jinx",
        team_position="BOTTOM",
        individual_position="BOTTOM",
        win=True,
        kills=8,
        deaths=2,
        assists=7,
    )
    with pytest.raises(RiotApiError, match="user_riot_account_link_id"):
        build_user_match_subject_row(
            tenant_id="tenant-1",
            user_id="user-1",
            match_row=match_row,
            participant_row=participant_row,
            verification_level=RiotVerificationLevel.RSO_VERIFIED,
            riot_account_profile_id="profile-1",
            riot_account_link_id=None,
        )


def test_attempt_window_summary_graduates_regresses_or_requests_vod__T_L4_UT_049_and_050():
    succeeded = record_habit_attempt(
        id="attempt-success-1",
        tenant_id="tenant-1",
        user_id="user-1",
        practice_habit_id="habit-1",
        attempt_number=1,
        status="succeeded",
        riot_match_id="NA1_1001",
        finding_id="finding-success-1",
        evidence_item_id="evidence-success-1",
        judged_at=datetime(2026, 5, 6, tzinfo=UTC),
    )
    second_success = record_habit_attempt(
        id="attempt-success-2",
        tenant_id="tenant-1",
        user_id="user-1",
        practice_habit_id="habit-1",
        attempt_number=2,
        status="succeeded",
        riot_match_id="NA1_1002",
        finding_id="finding-success-2",
        evidence_item_id="evidence-success-2",
        judged_at=datetime(2026, 5, 6, tzinfo=UTC),
    )
    repeated = record_habit_attempt(
        id="attempt-repeat",
        tenant_id="tenant-1",
        user_id="user-1",
        practice_habit_id="habit-1",
        attempt_number=3,
        status="repeated",
        riot_match_id="NA1_1003",
        finding_id="finding-repeat",
        evidence_item_id="evidence-repeat",
        judged_at=datetime(2026, 5, 6, tzinfo=UTC),
    )
    needs_vod = record_habit_attempt(
        id="attempt-needs-vod",
        tenant_id="tenant-1",
        user_id="user-1",
        practice_habit_id="habit-1",
        attempt_number=3,
        status="needs_vod",
        riot_match_id="NA1_1004",
        judged_at=datetime(2026, 5, 6, tzinfo=UTC),
    )

    assert summarize_attempt_window((succeeded, second_success, needs_vod)) == "graduated"
    assert summarize_attempt_window((succeeded, second_success, repeated)) == "regressed"
    assert summarize_attempt_window((succeeded, needs_vod, needs_vod)) == "needs_vod"
