"""Layer 4 mistake-memory promotion policy constants."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from types import MappingProxyType
from typing import Literal

SupportLabel = Literal[
    "vod_confirmed",
    "timeline_supported",
    "local_log_supported",
    "stat_inferred",
    "knowledge_based",
    "limited_data",
]
FindingFeedbackValue = Literal[
    "useful",
    "obvious",
    "wrong",
    "too_generic",
    "needs_video",
    "not_actionable",
]
PromotionState = Literal[
    "watchlist_pattern",
    "active_pattern",
    "current_focus_habit",
    "one_game_focus_habit",
    "positive_strength_pattern",
]
HabitAttemptStatus = Literal["not_observed", "succeeded", "repeated", "unclear", "needs_vod"]
HabitKind = Literal["current_focus_habit", "one_game_focus_habit"]
HabitStatus = Literal["active", "completed", "expired", "replaced"]

L4_MEMORY_POLICY_VERSION = "l4.memory-policy.v1"
L4_PRACTICE_HABIT_SCHEMA_VERSION = "practice_habit.v1"
L4_HABIT_ATTEMPT_SCHEMA_VERSION = "habit_attempt.v1"
L4_MISTAKE_PATTERN_SCHEMA_VERSION = "mistake_pattern.v1"
L4_MISTAKE_PATTERN_OCCURRENCE_SCHEMA_VERSION = "mistake_pattern_occurrence.v1"
L4_USER_FEEDBACK_SCHEMA_VERSION = "user_feedback_on_finding.v1"

OCCURRENCE_BASE_WEIGHTS: MappingProxyType[str, Decimal] = MappingProxyType(
    {
        "vod_confirmed": Decimal("1.00"),
        "local_log_supported": Decimal("0.90"),
        "timeline_supported": Decimal("0.70"),
        "stat_inferred": Decimal("0.25"),
        "limited_data": Decimal("0.15"),
        "knowledge_based": Decimal("0.00"),
    }
)
STAT_INFERRED_ACTIVE_CAP = Decimal("0.50")
LIMITED_DATA_ACTIVE_CAP = Decimal("0.30")
NEEDS_VIDEO_WEIGHT_CAP = Decimal("0.25")
WRONG_DISPUTE_WEIGHT = Decimal("0.00")
TIMELINE_OR_BETTER_SUPPORT_LABELS = frozenset(
    {"vod_confirmed", "timeline_supported", "local_log_supported"}
)
HABIT_ATTEMPT_STATUSES: tuple[HabitAttemptStatus, ...] = (
    "not_observed",
    "succeeded",
    "repeated",
    "unclear",
    "needs_vod",
)
HABIT_KINDS: tuple[HabitKind, ...] = ("current_focus_habit", "one_game_focus_habit")
HABIT_STATUSES: tuple[HabitStatus, ...] = ("active", "completed", "expired", "replaced")


@dataclass(frozen=True, slots=True)
class PromotionThreshold:
    state: PromotionState
    weighted_score: Decimal
    unique_matches: int
    eligible_occurrences: int
    timeline_or_better_occurrences: int
    stat_inferred_cap: Decimal | None = None
    limited_data_cap: Decimal | None = None
    requires_observable_success_metric: bool = False
    blocks_unresolved_wrong_dispute: bool = False


@dataclass(frozen=True, slots=True)
class PracticeHabitAssignment:
    id: str
    tenant_id: str
    user_id: str
    source_finding_id: str
    habit_kind: HabitKind
    cue: str
    action: str
    target_window: str
    success_metric: str
    evidence_requirement: str
    source_support_label: SupportLabel
    status: HabitStatus = "active"
    attempt_window_count: int = 3
    pattern_id: str | None = None
    created_from_report_id: str | None = None
    subject_verified: bool = True
    manual_preview_subject: bool = False
    schema_version: str = L4_PRACTICE_HABIT_SCHEMA_VERSION

    def __post_init__(self) -> None:
        for field_name, value in (
            ("id", self.id),
            ("tenant_id", self.tenant_id),
            ("user_id", self.user_id),
            ("source_finding_id", self.source_finding_id),
            ("cue", self.cue),
            ("action", self.action),
            ("target_window", self.target_window),
            ("success_metric", self.success_metric),
            ("evidence_requirement", self.evidence_requirement),
        ):
            _require_non_empty(field_name, value)
        _require_allowed("habit_kind", self.habit_kind, HABIT_KINDS)
        _require_allowed("status", self.status, HABIT_STATUSES)
        _require_allowed(
            "source_support_label", self.source_support_label, tuple(OCCURRENCE_BASE_WEIGHTS)
        )
        if self.attempt_window_count != 3:
            raise ValueError("Layer 4 habits must track exactly the next three ranked games")
        if not self.subject_verified or self.manual_preview_subject:
            raise ValueError(
                "manual-preview or unverified subjects cannot create durable habit memory"
            )
        if self.source_support_label in {"knowledge_based", "limited_data"}:
            raise ValueError(
                "durable habits need timeline/VOD/local evidence, not weak-only support"
            )
        if (
            self.habit_kind == "one_game_focus_habit"
            and self.source_support_label != "vod_confirmed"
        ):
            raise ValueError("one-game focus habits require a critical vod_confirmed source")
        _reject_vague_habit_text(self.cue)
        _reject_vague_habit_text(self.action)
        _reject_vague_habit_text(self.success_metric)


@dataclass(frozen=True, slots=True)
class HabitAttempt:
    id: str
    tenant_id: str
    user_id: str
    practice_habit_id: str
    attempt_number: int
    status: HabitAttemptStatus
    riot_match_id: str | None = None
    evidence_item_id: str | None = None
    finding_id: str | None = None
    judged_at: datetime | None = None
    schema_version: str = L4_HABIT_ATTEMPT_SCHEMA_VERSION

    def __post_init__(self) -> None:
        for field_name, value in (
            ("id", self.id),
            ("tenant_id", self.tenant_id),
            ("user_id", self.user_id),
            ("practice_habit_id", self.practice_habit_id),
        ):
            _require_non_empty(field_name, value)
        _require_allowed("status", self.status, HABIT_ATTEMPT_STATUSES)
        if self.attempt_number < 1 or self.attempt_number > 3:
            raise ValueError("habit attempts are limited to attempts 1 through 3")
        if self.status in {"succeeded", "repeated"} and (
            not self.riot_match_id or not self.evidence_item_id or not self.finding_id
        ):
            raise ValueError("judged habit attempts require match, finding, and evidence refs")
        if self.status == "needs_vod" and not self.riot_match_id:
            raise ValueError("needs_vod habit attempts must point at the ranked match to review")


@dataclass(frozen=True, slots=True)
class PromotionCandidate:
    weighted_score: Decimal
    unique_matches: int
    eligible_occurrences: int
    timeline_or_better_occurrences: int
    stat_inferred_contribution: Decimal = Decimal("0")
    limited_data_contribution: Decimal = Decimal("0")
    has_observable_success_metric: bool = True
    unresolved_wrong_dispute: bool = False
    single_critical_vod_confirmed: bool = False


PROMOTION_THRESHOLDS: tuple[PromotionThreshold, ...] = (
    PromotionThreshold(
        state="watchlist_pattern",
        weighted_score=Decimal("1.40"),
        unique_matches=2,
        eligible_occurrences=2,
        timeline_or_better_occurrences=1,
    ),
    PromotionThreshold(
        state="active_pattern",
        weighted_score=Decimal("2.20"),
        unique_matches=3,
        eligible_occurrences=3,
        timeline_or_better_occurrences=2,
        stat_inferred_cap=STAT_INFERRED_ACTIVE_CAP,
        limited_data_cap=LIMITED_DATA_ACTIVE_CAP,
    ),
    PromotionThreshold(
        state="current_focus_habit",
        weighted_score=Decimal("2.20"),
        unique_matches=3,
        eligible_occurrences=3,
        timeline_or_better_occurrences=2,
        stat_inferred_cap=STAT_INFERRED_ACTIVE_CAP,
        limited_data_cap=LIMITED_DATA_ACTIVE_CAP,
        requires_observable_success_metric=True,
        blocks_unresolved_wrong_dispute=True,
    ),
    PromotionThreshold(
        state="one_game_focus_habit",
        weighted_score=Decimal("1.00"),
        unique_matches=1,
        eligible_occurrences=1,
        timeline_or_better_occurrences=1,
        requires_observable_success_metric=True,
    ),
    PromotionThreshold(
        state="positive_strength_pattern",
        weighted_score=Decimal("2.40"),
        unique_matches=3,
        eligible_occurrences=3,
        timeline_or_better_occurrences=2,
    ),
)


def create_practice_habit_assignment(
    *,
    id: str,
    tenant_id: str,
    user_id: str,
    source_finding_id: str,
    cue: str,
    action: str,
    success_metric: str,
    evidence_requirement: str,
    source_support_label: SupportLabel,
    target_window: str = "next_three_ranked_games",
    habit_kind: HabitKind = "current_focus_habit",
    pattern_id: str | None = None,
    created_from_report_id: str | None = None,
    subject_verified: bool = True,
    manual_preview_subject: bool = False,
) -> PracticeHabitAssignment:
    return PracticeHabitAssignment(
        id=id,
        tenant_id=tenant_id,
        user_id=user_id,
        source_finding_id=source_finding_id,
        habit_kind=habit_kind,
        cue=cue,
        action=action,
        target_window=target_window,
        success_metric=success_metric,
        evidence_requirement=evidence_requirement,
        source_support_label=source_support_label,
        pattern_id=pattern_id,
        created_from_report_id=created_from_report_id,
        subject_verified=subject_verified,
        manual_preview_subject=manual_preview_subject,
    )


def create_next_three_habit_attempts(
    habit: PracticeHabitAssignment,
) -> tuple[HabitAttempt, HabitAttempt, HabitAttempt]:
    return (
        HabitAttempt(
            id=f"{habit.id}-attempt-1",
            tenant_id=habit.tenant_id,
            user_id=habit.user_id,
            practice_habit_id=habit.id,
            attempt_number=1,
            status="not_observed",
        ),
        HabitAttempt(
            id=f"{habit.id}-attempt-2",
            tenant_id=habit.tenant_id,
            user_id=habit.user_id,
            practice_habit_id=habit.id,
            attempt_number=2,
            status="not_observed",
        ),
        HabitAttempt(
            id=f"{habit.id}-attempt-3",
            tenant_id=habit.tenant_id,
            user_id=habit.user_id,
            practice_habit_id=habit.id,
            attempt_number=3,
            status="not_observed",
        ),
    )


def record_habit_attempt(
    *,
    id: str,
    tenant_id: str,
    user_id: str,
    practice_habit_id: str,
    attempt_number: int,
    status: HabitAttemptStatus,
    riot_match_id: str | None = None,
    evidence_item_id: str | None = None,
    finding_id: str | None = None,
    judged_at: datetime | None = None,
) -> HabitAttempt:
    return HabitAttempt(
        id=id,
        tenant_id=tenant_id,
        user_id=user_id,
        practice_habit_id=practice_habit_id,
        attempt_number=attempt_number,
        status=status,
        riot_match_id=riot_match_id,
        evidence_item_id=evidence_item_id,
        finding_id=finding_id,
        judged_at=judged_at,
    )


def qualifies_for_promotion(candidate: PromotionCandidate, state: PromotionState) -> bool:
    threshold = _promotion_threshold(state)
    if state == "one_game_focus_habit":
        return candidate.single_critical_vod_confirmed and candidate.has_observable_success_metric
    if candidate.weighted_score < threshold.weighted_score:
        return False
    if candidate.unique_matches < threshold.unique_matches:
        return False
    if candidate.eligible_occurrences < threshold.eligible_occurrences:
        return False
    if candidate.timeline_or_better_occurrences < threshold.timeline_or_better_occurrences:
        return False
    if (
        threshold.stat_inferred_cap is not None
        and candidate.stat_inferred_contribution > threshold.stat_inferred_cap
    ):
        return False
    if (
        threshold.limited_data_cap is not None
        and candidate.limited_data_contribution > threshold.limited_data_cap
    ):
        return False
    if threshold.requires_observable_success_metric and not candidate.has_observable_success_metric:
        return False
    return not (threshold.blocks_unresolved_wrong_dispute and candidate.unresolved_wrong_dispute)


def summarize_attempt_window(attempts: tuple[HabitAttempt, ...]) -> str:
    if len(attempts) != 3:
        raise ValueError("Layer 4 progress summaries require exactly three attempts")
    if any(attempt.status == "repeated" for attempt in attempts):
        return "regressed"
    if sum(attempt.status == "succeeded" for attempt in attempts) >= 2:
        return "graduated"
    if any(attempt.status == "needs_vod" for attempt in attempts):
        return "needs_vod"
    if all(attempt.status == "not_observed" for attempt in attempts):
        return "not_observed"
    return "unclear"


def occurrence_weight(
    support_label: SupportLabel,
    *,
    limited_data: bool = False,
    feedback_value: FindingFeedbackValue | None = None,
) -> Decimal:
    if feedback_value == "wrong":
        return WRONG_DISPUTE_WEIGHT
    if feedback_value == "needs_video":
        return min(OCCURRENCE_BASE_WEIGHTS[support_label], NEEDS_VIDEO_WEIGHT_CAP)
    if limited_data:
        return min(OCCURRENCE_BASE_WEIGHTS[support_label], OCCURRENCE_BASE_WEIGHTS["limited_data"])
    return OCCURRENCE_BASE_WEIGHTS[support_label]


def _promotion_threshold(state: PromotionState) -> PromotionThreshold:
    for threshold in PROMOTION_THRESHOLDS:
        if threshold.state == state:
            return threshold
    raise ValueError(f"unknown promotion state {state!r}")


def _require_non_empty(field_name: str, value: str) -> None:
    if not value.strip():
        raise ValueError(f"{field_name} is required")


def _require_allowed(field_name: str, value: str, allowed: tuple[str, ...]) -> None:
    if value not in allowed:
        allowed_values = ", ".join(sorted(allowed))
        raise ValueError(f"{field_name} must be one of {allowed_values}")


def _reject_vague_habit_text(value: str) -> None:
    if value.strip().casefold() in {"play safer", "die less", "farm better", "position better"}:
        raise ValueError("habit text must be an observable cue, action, or success metric")
