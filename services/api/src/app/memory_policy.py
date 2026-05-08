"""Layer 4 mistake-memory promotion policy constants."""

from __future__ import annotations

from dataclasses import dataclass, replace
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
PatternLifecycleState = Literal[
    "candidate",
    "watchlist_pattern",
    "active_pattern",
    "current_focus_habit",
    "one_game_focus_habit",
    "positive_strength_pattern",
    "archived",
    "source_removed",
]
PatternPolarity = Literal["mistake", "positive_strength"]
MemoryContextSurface = Literal["future_report", "controlled_reviewed_moment_chat"]
MistakeMemoryControlAction = Literal["archive", "reset"]
AdcBetaPatternKey = Literal[
    "adc_death_before_objective",
    "adc_unsafe_fight_entry",
    "adc_farm_drop_after_lane",
    "adc_bad_reset_before_fight",
    "adc_disciplined_fight_entry_positive",
]
HabitAttemptStatus = Literal["not_observed", "succeeded", "repeated", "unclear", "needs_vod"]
HabitKind = Literal["current_focus_habit", "one_game_focus_habit"]
HabitStatus = Literal["active", "completed", "expired", "replaced"]
L4ReportQualityGateStatus = Literal["pass", "blocked"]
L4ReportQualityGateErrorCode = Literal[
    "missing_primary_habit",
    "multiple_primary_habits",
    "competing_secondary_habits",
    "missing_positive_behavior",
    "weak_positive_behavior",
    "weak_primary_habit_evidence",
    "habit_window_invalid",
    "current_focus_not_primary",
]

L4_MEMORY_POLICY_VERSION = "l4.memory-policy.v1"
L4_PRACTICE_HABIT_SCHEMA_VERSION = "practice_habit.v1"
L4_HABIT_ATTEMPT_SCHEMA_VERSION = "habit_attempt.v1"
L4_MISTAKE_PATTERN_SCHEMA_VERSION = "mistake_pattern.v1"
L4_MISTAKE_PATTERN_OCCURRENCE_SCHEMA_VERSION = "mistake_pattern_occurrence.v1"
L4_USER_FEEDBACK_SCHEMA_VERSION = "user_feedback_on_finding.v1"
RECENT_MATCH_PROMOTION_WINDOW = 10
CURRENT_FOCUS_RECENCY_WINDOW = 5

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
STRONG_MEMORY_SUPPORT_LABELS = frozenset({"vod_confirmed", "local_log_supported"})
TIMELINE_CLARITY_REQUIRED_PROMOTION_STATES = frozenset({"active_pattern", "current_focus_habit"})
HABIT_ATTEMPT_STATUSES: tuple[HabitAttemptStatus, ...] = (
    "not_observed",
    "succeeded",
    "repeated",
    "unclear",
    "needs_vod",
)
HABIT_KINDS: tuple[HabitKind, ...] = ("current_focus_habit", "one_game_focus_habit")
HABIT_STATUSES: tuple[HabitStatus, ...] = ("active", "completed", "expired", "replaced")
MEMORY_CONTEXT_SURFACES: tuple[MemoryContextSurface, ...] = (
    "future_report",
    "controlled_reviewed_moment_chat",
)
PATTERN_LIFECYCLE_STATES: tuple[PatternLifecycleState, ...] = (
    "candidate",
    "watchlist_pattern",
    "active_pattern",
    "current_focus_habit",
    "one_game_focus_habit",
    "positive_strength_pattern",
    "archived",
    "source_removed",
)
FINDING_FEEDBACK_VALUES: tuple[FindingFeedbackValue, ...] = (
    "useful",
    "obvious",
    "wrong",
    "too_generic",
    "needs_video",
    "not_actionable",
)
ADC_BETA_PATTERN_KEYS: tuple[AdcBetaPatternKey, ...] = (
    "adc_death_before_objective",
    "adc_unsafe_fight_entry",
    "adc_farm_drop_after_lane",
    "adc_bad_reset_before_fight",
    "adc_disciplined_fight_entry_positive",
)
L4_COMPLIANCE_GATE_IDS: tuple[str, ...] = (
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
)
L4_VERTICAL_QA_GATE_IDS: tuple[str, ...] = (
    "T-L4-UT-126",
    "T-L4-E2E-001",
    *L4_COMPLIANCE_GATE_IDS,
    "T-L4-UT-128",
    "T-L4-IT-900",
    "T-L4-IT-901",
    "T-L4-UT-140",
    "T-L4-UT-141",
    "T-L4-UT-142",
)


@dataclass(frozen=True, slots=True)
class AdcBetaPatternDefinition:
    pattern_key: AdcBetaPatternKey
    title: str
    polarity: PatternPolarity
    category: str
    habit_cue: str
    habit_action: str
    success_metric: str
    support_floor: SupportLabel = "timeline_supported"

    def __post_init__(self) -> None:
        _require_allowed("pattern_key", self.pattern_key, ADC_BETA_PATTERN_KEYS)
        _require_allowed("polarity", self.polarity, ("mistake", "positive_strength"))
        _require_non_empty("title", self.title)
        _require_non_empty("category", self.category)
        _require_non_empty("habit_cue", self.habit_cue)
        _require_non_empty("habit_action", self.habit_action)
        _require_non_empty("success_metric", self.success_metric)
        _require_allowed("support_floor", self.support_floor, tuple(OCCURRENCE_BASE_WEIGHTS))
        _reject_vague_habit_text(self.habit_cue)
        _reject_vague_habit_text(self.habit_action)
        _reject_vague_habit_text(self.success_metric)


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
    requires_highest_priority_cluster: bool = False
    max_last_seen_ranked_game_index: int | None = None
    requires_evidence_backed_repeatable_cue: bool = False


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
    completed_at: datetime | None = None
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
        if self.habit_kind == "current_focus_habit" and not self.pattern_id:
            raise ValueError("current focus habits must link to a durable mistake pattern")
        if self.habit_kind == "one_game_focus_habit" and self.pattern_id:
            raise ValueError("one-game focus habits must not be labeled as recurring patterns")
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
class UserFindingFeedback:
    id: str
    tenant_id: str
    user_id: str
    finding_id: str
    feedback_value: FindingFeedbackValue
    feedback_note: str | None = None
    dispute_resolved_at: datetime | None = None
    schema_version: str = L4_USER_FEEDBACK_SCHEMA_VERSION

    def __post_init__(self) -> None:
        for field_name, value in (
            ("id", self.id),
            ("tenant_id", self.tenant_id),
            ("user_id", self.user_id),
            ("finding_id", self.finding_id),
        ):
            _require_non_empty(field_name, value)
        _require_allowed("feedback_value", self.feedback_value, FINDING_FEEDBACK_VALUES)
        if self.feedback_note is not None:
            _require_non_empty("feedback_note", self.feedback_note)
            if len(self.feedback_note) > 500:
                raise ValueError("feedback_note must be 500 characters or fewer")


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
        if self.status != "not_observed" and (not self.riot_match_id or not self.judged_at):
            raise ValueError("observed habit attempts require ranked match and judged_at refs")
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
    is_highest_priority_cluster: bool = True
    last_seen_ranked_game_index: int | None = None
    has_evidence_backed_repeatable_cue: bool = True
    has_vod_or_local_log_support: bool = False
    lane_state_clear: bool = False
    objective_timing_clear: bool = False
    resource_allocation_clear: bool = False


@dataclass(frozen=True, slots=True)
class MemoryEligibleFindingOccurrence:
    finding_id: str
    riot_match_id: str
    support_label: SupportLabel
    memory_eligible: bool
    claim_id: str | None = None
    evidence_item_id: str | None = None
    feedback_value: FindingFeedbackValue | None = None
    feedback_resolved_at: datetime | None = None
    source_deleted_at: datetime | None = None
    limited_data: bool = False
    has_observable_success_metric: bool = True
    ranked_game_index: int = 1
    same_role_or_champion_family: bool = True
    evidence_backed_repeatable_cue: bool = True
    lane_state_clear: bool = False
    objective_timing_clear: bool = False
    resource_allocation_clear: bool = False

    def __post_init__(self) -> None:
        _require_non_empty("finding_id", self.finding_id)
        _require_non_empty("riot_match_id", self.riot_match_id)
        _require_allowed("support_label", self.support_label, tuple(OCCURRENCE_BASE_WEIGHTS))
        if self.ranked_game_index < 1:
            raise ValueError("ranked_game_index must be 1 or greater")
        if self.claim_id is not None:
            _require_non_empty("claim_id", self.claim_id)
        if self.evidence_item_id is not None:
            _require_non_empty("evidence_item_id", self.evidence_item_id)
        if self.feedback_value is not None:
            _require_allowed("feedback_value", self.feedback_value, FINDING_FEEDBACK_VALUES)


@dataclass(frozen=True, slots=True)
class CitedPatternMemoryContext:
    tenant_id: str
    user_id: str
    pattern_id: str
    pattern_key: AdcBetaPatternKey
    lifecycle_state: PatternLifecycleState
    finding_id: str
    claim_id: str
    evidence_item_id: str
    support_label: SupportLabel
    summary: str
    surfaces: tuple[MemoryContextSurface, ...]
    source_report_id: str | None = None
    schema_version: str = L4_MISTAKE_PATTERN_OCCURRENCE_SCHEMA_VERSION

    def __post_init__(self) -> None:
        for field_name, value in (
            ("tenant_id", self.tenant_id),
            ("user_id", self.user_id),
            ("pattern_id", self.pattern_id),
            ("finding_id", self.finding_id),
            ("claim_id", self.claim_id),
            ("evidence_item_id", self.evidence_item_id),
            ("summary", self.summary),
        ):
            _require_non_empty(field_name, value)
        if self.source_report_id is not None:
            _require_non_empty("source_report_id", self.source_report_id)
        _require_allowed("pattern_key", self.pattern_key, ADC_BETA_PATTERN_KEYS)
        _require_allowed("lifecycle_state", self.lifecycle_state, PATTERN_LIFECYCLE_STATES)
        _require_allowed("support_label", self.support_label, tuple(OCCURRENCE_BASE_WEIGHTS))
        if self.lifecycle_state in {"candidate", "archived", "source_removed"}:
            raise ValueError("memory context requires an active cited pattern state")
        if self.support_label in {"knowledge_based", "limited_data"}:
            raise ValueError("memory context requires cited timeline/VOD/local/stat evidence")
        if not self.surfaces:
            raise ValueError("memory context must name at least one cited retrieval surface")
        for surface in self.surfaces:
            _require_allowed("surface", surface, MEMORY_CONTEXT_SURFACES)


@dataclass(frozen=True, slots=True)
class MistakeMemoryEvidenceRecord:
    occurrence_id: str
    tenant_id: str
    user_id: str
    pattern_id: str
    pattern_key: AdcBetaPatternKey
    lifecycle_state: PatternLifecycleState
    finding_id: str
    claim_id: str
    evidence_item_id: str
    riot_match_id: str
    support_label: SupportLabel
    retrieval_enabled: bool = True
    memory_eligible: bool = True
    model_context_enabled: bool = True
    source_report_id: str | None = None
    source_deleted_at: datetime | None = None
    archived_at: datetime | None = None
    reset_at: datetime | None = None
    schema_version: str = L4_MISTAKE_PATTERN_OCCURRENCE_SCHEMA_VERSION

    def __post_init__(self) -> None:
        for field_name, value in (
            ("occurrence_id", self.occurrence_id),
            ("tenant_id", self.tenant_id),
            ("user_id", self.user_id),
            ("pattern_id", self.pattern_id),
            ("finding_id", self.finding_id),
            ("claim_id", self.claim_id),
            ("evidence_item_id", self.evidence_item_id),
            ("riot_match_id", self.riot_match_id),
        ):
            _require_non_empty(field_name, value)
        if self.source_report_id is not None:
            _require_non_empty("source_report_id", self.source_report_id)
        _require_allowed("pattern_key", self.pattern_key, ADC_BETA_PATTERN_KEYS)
        _require_allowed("lifecycle_state", self.lifecycle_state, PATTERN_LIFECYCLE_STATES)
        _require_allowed("support_label", self.support_label, tuple(OCCURRENCE_BASE_WEIGHTS))
        if self.source_deleted_at is not None and (
            self.retrieval_enabled or self.memory_eligible or self.model_context_enabled
        ):
            raise ValueError("deleted-source memory must disable retrieval and model context")
        if self.lifecycle_state == "source_removed" and self.source_deleted_at is None:
            raise ValueError("source_removed memory must preserve the source deletion timestamp")
        if self.lifecycle_state in {"archived", "source_removed"} and (
            self.retrieval_enabled or self.memory_eligible or self.model_context_enabled
        ):
            raise ValueError("archived or source-removed memory cannot remain retrievable")

    def as_export_row(self) -> dict[str, object]:
        return {
            "occurrence_id": self.occurrence_id,
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
            "pattern_id": self.pattern_id,
            "pattern_key": self.pattern_key,
            "lifecycle_state": self.lifecycle_state,
            "finding_id": self.finding_id,
            "claim_id": self.claim_id,
            "evidence_item_id": self.evidence_item_id,
            "riot_match_id": self.riot_match_id,
            "support_label": self.support_label,
            "retrieval_enabled": self.retrieval_enabled,
            "memory_eligible": self.memory_eligible,
            "model_context_enabled": self.model_context_enabled,
            "source_report_id": self.source_report_id,
            "source_deleted_at": self.source_deleted_at.isoformat()
            if self.source_deleted_at is not None
            else None,
            "archived_at": self.archived_at.isoformat() if self.archived_at is not None else None,
            "reset_at": self.reset_at.isoformat() if self.reset_at is not None else None,
            "schema_version": self.schema_version,
        }


@dataclass(frozen=True, slots=True)
class MistakeMemoryExportPackage:
    tenant_id: str
    user_id: str
    evidence_records: tuple[MistakeMemoryEvidenceRecord, ...]
    practice_habits: tuple[PracticeHabitAssignment, ...]
    habit_attempts: tuple[HabitAttempt, ...]
    finding_feedback: tuple[UserFindingFeedback, ...]
    generated_at: datetime
    schema_version: str = L4_MEMORY_POLICY_VERSION
    post_game_only: bool = True
    includes_disabled_memory: bool = True

    def __post_init__(self) -> None:
        _require_non_empty("tenant_id", self.tenant_id)
        _require_non_empty("user_id", self.user_id)
        for record in self.evidence_records:
            _assert_memory_scope(record, tenant_id=self.tenant_id, user_id=self.user_id)
        for habit in self.practice_habits:
            _assert_habit_scope(habit, tenant_id=self.tenant_id, user_id=self.user_id)
        for attempt in self.habit_attempts:
            _assert_attempt_scope(attempt, tenant_id=self.tenant_id, user_id=self.user_id)
        for feedback in self.finding_feedback:
            _assert_feedback_scope(feedback, tenant_id=self.tenant_id, user_id=self.user_id)

    def as_dict(self) -> dict[str, object]:
        return {
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
            "schema_version": self.schema_version,
            "post_game_only": self.post_game_only,
            "includes_disabled_memory": self.includes_disabled_memory,
            "generated_at": self.generated_at.isoformat(),
            "evidence_records": tuple(record.as_export_row() for record in self.evidence_records),
            "practice_habit_ids": tuple(habit.id for habit in self.practice_habits),
            "habit_attempt_ids": tuple(attempt.id for attempt in self.habit_attempts),
            "finding_feedback_ids": tuple(feedback.id for feedback in self.finding_feedback),
        }


@dataclass(frozen=True, slots=True)
class L4ReportQualityGateIssue:
    check_id: str
    gate_class: str
    error_code: L4ReportQualityGateErrorCode
    reason: str
    blocking: bool = True


@dataclass(frozen=True, slots=True)
class L4ReportQualityGateResult:
    status: L4ReportQualityGateStatus
    issues: tuple[L4ReportQualityGateIssue, ...]
    retry_actions: tuple[str, ...]

    @property
    def ok(self) -> bool:
        return self.status == "pass"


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
        requires_highest_priority_cluster=True,
        max_last_seen_ranked_game_index=CURRENT_FOCUS_RECENCY_WINDOW,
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
        requires_evidence_backed_repeatable_cue=True,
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
    completed_at: datetime | None = None,
    subject_verified: bool = True,
    manual_preview_subject: bool = False,
    status: HabitStatus = "active",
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
        status=status,
        pattern_id=pattern_id,
        created_from_report_id=created_from_report_id,
        completed_at=completed_at,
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


def select_current_focus_habit(
    habits: tuple[PracticeHabitAssignment, ...],
    *,
    tenant_id: str,
    user_id: str,
) -> PracticeHabitAssignment | None:
    _require_non_empty("tenant_id", tenant_id)
    _require_non_empty("user_id", user_id)

    current_focus_habits = tuple(
        habit
        for habit in habits
        if habit.tenant_id == tenant_id
        and habit.user_id == user_id
        and habit.status == "active"
        and habit.habit_kind == "current_focus_habit"
    )
    if len(current_focus_habits) > 1:
        raise ValueError("only one active current focus habit can be primary")
    return current_focus_habits[0] if current_focus_habits else None


def validate_next_three_habit_attempt_window(
    habit: PracticeHabitAssignment,
    attempts: tuple[HabitAttempt, ...],
) -> tuple[HabitAttempt, HabitAttempt, HabitAttempt]:
    if len(attempts) != habit.attempt_window_count:
        raise ValueError("Layer 4 habit windows must contain exactly three attempts")
    if [attempt.attempt_number for attempt in attempts] != [1, 2, 3]:
        raise ValueError("habit attempt windows must be ordered attempts 1, 2, and 3")
    if any(attempt.practice_habit_id != habit.id for attempt in attempts):
        raise ValueError("habit attempt windows cannot mix practice habits")
    if any(
        attempt.tenant_id != habit.tenant_id or attempt.user_id != habit.user_id
        for attempt in attempts
    ):
        raise ValueError("habit attempt windows cannot cross tenant or user boundaries")

    observed_match_ids = [
        attempt.riot_match_id
        for attempt in attempts
        if attempt.status != "not_observed" and attempt.riot_match_id is not None
    ]
    if len(observed_match_ids) != len(set(observed_match_ids)):
        raise ValueError("next-three habit attempts must refer to distinct ranked games")
    return (attempts[0], attempts[1], attempts[2])


def validate_l4_report_memory_habit_quality(
    *,
    tenant_id: str,
    user_id: str,
    primary_habits: tuple[PracticeHabitAssignment, ...],
    habit_attempt_windows: tuple[tuple[HabitAttempt, ...], ...],
    positive_behavior_support_label: SupportLabel | None,
    active_habits: tuple[PracticeHabitAssignment, ...] = (),
    secondary_habit_count: int = 0,
) -> L4ReportQualityGateResult:
    _require_non_empty("tenant_id", tenant_id)
    _require_non_empty("user_id", user_id)
    issues: list[L4ReportQualityGateIssue] = []
    retry_actions: list[str] = []

    if len(primary_habits) == 0:
        issues.append(
            _l4_report_quality_issue(
                "publication_constraints",
                "missing_primary_habit",
                "Layer 4 reports must publish exactly one primary practice habit.",
            )
        )
        retry_actions.append("regenerate_primary_habit")
    elif len(primary_habits) > 1:
        issues.append(
            _l4_report_quality_issue(
                "publication_constraints",
                "multiple_primary_habits",
                "Layer 4 reports cannot publish competing primary practice habits.",
            )
        )
        retry_actions.append("collapse_to_one_primary_habit")
    if secondary_habit_count > 1:
        issues.append(
            _l4_report_quality_issue(
                "publication_constraints",
                "competing_secondary_habits",
                "Layer 4 reports may include at most one non-competing secondary habit.",
            )
        )
        retry_actions.append("collapse_secondary_habits")
    if positive_behavior_support_label is None:
        issues.append(
            _l4_report_quality_issue(
                "positive_evidence",
                "missing_positive_behavior",
                "Layer 4 reports must include one evidenced positive behavior to repeat.",
            )
        )
        retry_actions.append("search_same_match_positive")
    elif positive_behavior_support_label in {"knowledge_based", "limited_data"}:
        issues.append(
            _l4_report_quality_issue(
                "positive_evidence",
                "weak_positive_behavior",
                "Positive behavior must be supported by timeline, VOD, or local evidence.",
            )
        )
        retry_actions.append("downgrade_or_regenerate_positive_behavior")

    try:
        active_current_focus = select_current_focus_habit(
            active_habits or primary_habits,
            tenant_id=tenant_id,
            user_id=user_id,
        )
    except ValueError as exc:
        active_current_focus = None
        issues.append(
            _l4_report_quality_issue(
                "publication_constraints",
                "current_focus_not_primary",
                str(exc),
            )
        )
        retry_actions.append("promote_current_focus_habit")
    if len(primary_habits) == 1:
        primary_habit = primary_habits[0]
        if primary_habit.tenant_id != tenant_id or primary_habit.user_id != user_id:
            issues.append(
                _l4_report_quality_issue(
                    "tenant_scope",
                    "current_focus_not_primary",
                    "Primary habit must belong to the requested tenant and user.",
                )
            )
            retry_actions.append("reload_scoped_current_habit")
        if primary_habit.source_support_label in {"knowledge_based", "limited_data"}:
            issues.append(
                _l4_report_quality_issue(
                    "evidence_strength",
                    "weak_primary_habit_evidence",
                    "Primary habit cannot be backed only by knowledge or limited data.",
                )
            )
            retry_actions.append("downgrade_or_regenerate_primary_habit")
        if (
            primary_habit.habit_kind == "current_focus_habit"
            and active_current_focus != primary_habit
        ):
            issues.append(
                _l4_report_quality_issue(
                    "publication_constraints",
                    "current_focus_not_primary",
                    "The active current focus habit must be the report's primary habit.",
                )
            )
            retry_actions.append("promote_current_focus_habit")

    for attempts in habit_attempt_windows:
        try:
            matching_habit = _practice_habit_for_attempts(primary_habits, attempts)
            validate_next_three_habit_attempt_window(matching_habit, attempts)
        except ValueError as exc:
            issues.append(
                _l4_report_quality_issue(
                    "habit_attempt_window",
                    "habit_window_invalid",
                    str(exc),
                )
            )
            retry_actions.append("repair_habit_attempt_window")

    return L4ReportQualityGateResult(
        status="blocked" if issues else "pass",
        issues=tuple(issues),
        retry_actions=tuple(dict.fromkeys(retry_actions)),
    )


def record_user_finding_feedback(
    *,
    id: str,
    tenant_id: str,
    user_id: str,
    finding_id: str,
    feedback_value: FindingFeedbackValue,
    feedback_note: str | None = None,
    dispute_resolved_at: datetime | None = None,
) -> UserFindingFeedback:
    return UserFindingFeedback(
        id=id,
        tenant_id=tenant_id,
        user_id=user_id,
        finding_id=finding_id,
        feedback_value=feedback_value,
        feedback_note=feedback_note,
        dispute_resolved_at=dispute_resolved_at,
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


def apply_finding_feedback_to_memory_occurrences(
    occurrences: tuple[MemoryEligibleFindingOccurrence, ...],
    feedback_records: tuple[UserFindingFeedback, ...],
    *,
    tenant_id: str,
    user_id: str,
) -> tuple[MemoryEligibleFindingOccurrence, ...]:
    _require_non_empty("tenant_id", tenant_id)
    _require_non_empty("user_id", user_id)
    scoped_feedback_by_finding_id = {
        feedback.finding_id: feedback
        for feedback in feedback_records
        if feedback.tenant_id == tenant_id and feedback.user_id == user_id
    }

    adjusted_occurrences: list[MemoryEligibleFindingOccurrence] = []
    for occurrence in occurrences:
        feedback = scoped_feedback_by_finding_id.get(occurrence.finding_id)
        if feedback is None:
            adjusted_occurrences.append(occurrence)
            continue
        adjusted_occurrences.append(
            replace(
                occurrence,
                feedback_value=feedback.feedback_value,
                feedback_resolved_at=feedback.dispute_resolved_at,
                has_observable_success_metric=(
                    occurrence.has_observable_success_metric
                    and feedback.feedback_value != "not_actionable"
                ),
            )
        )
    return tuple(adjusted_occurrences)


def qualifies_for_promotion(candidate: PromotionCandidate, state: PromotionState) -> bool:
    threshold = _promotion_threshold(state)
    if state == "one_game_focus_habit":
        return (
            candidate.single_critical_vod_confirmed
            and candidate.has_observable_success_metric
            and candidate.weighted_score >= threshold.weighted_score
            and candidate.unique_matches == threshold.unique_matches
            and candidate.eligible_occurrences == threshold.eligible_occurrences
            and candidate.timeline_or_better_occurrences >= threshold.timeline_or_better_occurrences
        )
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
    if threshold.requires_highest_priority_cluster and not candidate.is_highest_priority_cluster:
        return False
    if threshold.max_last_seen_ranked_game_index is not None and (
        candidate.last_seen_ranked_game_index is None
        or candidate.last_seen_ranked_game_index > threshold.max_last_seen_ranked_game_index
    ):
        return False
    if (
        threshold.requires_evidence_backed_repeatable_cue
        and not candidate.has_evidence_backed_repeatable_cue
    ):
        return False
    if not _has_required_timeline_clarity(candidate, state):
        return False
    return not (threshold.blocks_unresolved_wrong_dispute and candidate.unresolved_wrong_dispute)


def _has_required_timeline_clarity(candidate: PromotionCandidate, state: PromotionState) -> bool:
    if state not in TIMELINE_CLARITY_REQUIRED_PROMOTION_STATES:
        return True
    if candidate.has_vod_or_local_log_support:
        return True
    return (
        candidate.timeline_or_better_occurrences >= 2
        and candidate.lane_state_clear
        and candidate.objective_timing_clear
        and candidate.resource_allocation_clear
    )


def promotion_candidate_from_memory_eligible_findings(
    occurrences: tuple[MemoryEligibleFindingOccurrence, ...],
) -> PromotionCandidate:
    eligible_occurrences = tuple(
        occurrence
        for occurrence in occurrences
        if occurrence.memory_eligible
        and occurrence.source_deleted_at is None
        and occurrence.same_role_or_champion_family
        and occurrence.ranked_game_index <= RECENT_MATCH_PROMOTION_WINDOW
    )
    weighted_occurrences = tuple(
        (
            occurrence,
            occurrence_weight(
                occurrence.support_label,
                limited_data=occurrence.limited_data,
                feedback_value=occurrence.feedback_value,
            ),
        )
        for occurrence in eligible_occurrences
    )
    counted_occurrences = tuple(
        (occurrence, weight) for occurrence, weight in weighted_occurrences if weight > Decimal("0")
    )
    stat_inferred_contribution = sum(
        (
            weight
            for occurrence, weight in counted_occurrences
            if occurrence.support_label == "stat_inferred"
        ),
        Decimal("0"),
    )
    limited_data_contribution = sum(
        (
            weight
            for occurrence, weight in counted_occurrences
            if occurrence.support_label == "limited_data" or occurrence.limited_data
        ),
        Decimal("0"),
    )

    return PromotionCandidate(
        weighted_score=sum((weight for _, weight in counted_occurrences), Decimal("0")),
        unique_matches=len({occurrence.riot_match_id for occurrence, _ in counted_occurrences}),
        eligible_occurrences=len(counted_occurrences),
        timeline_or_better_occurrences=sum(
            1
            for occurrence, _ in counted_occurrences
            if occurrence.support_label in TIMELINE_OR_BETTER_SUPPORT_LABELS
        ),
        stat_inferred_contribution=stat_inferred_contribution,
        limited_data_contribution=limited_data_contribution,
        has_observable_success_metric=all(
            occurrence.has_observable_success_metric for occurrence, _ in counted_occurrences
        ),
        unresolved_wrong_dispute=any(
            occurrence.feedback_value == "wrong" and occurrence.feedback_resolved_at is None
            for occurrence in eligible_occurrences
        ),
        single_critical_vod_confirmed=any(
            occurrence.support_label == "vod_confirmed" and occurrence.has_observable_success_metric
            for occurrence, weight in counted_occurrences
            if weight >= OCCURRENCE_BASE_WEIGHTS["vod_confirmed"]
        ),
        last_seen_ranked_game_index=min(
            (occurrence.ranked_game_index for occurrence, _ in counted_occurrences),
            default=None,
        ),
        has_evidence_backed_repeatable_cue=all(
            occurrence.evidence_backed_repeatable_cue for occurrence, _ in counted_occurrences
        ),
        has_vod_or_local_log_support=any(
            occurrence.support_label in STRONG_MEMORY_SUPPORT_LABELS
            for occurrence, _ in counted_occurrences
        ),
        lane_state_clear=all(
            occurrence.lane_state_clear
            for occurrence, _ in counted_occurrences
            if occurrence.support_label == "timeline_supported"
        ),
        objective_timing_clear=all(
            occurrence.objective_timing_clear
            for occurrence, _ in counted_occurrences
            if occurrence.support_label == "timeline_supported"
        ),
        resource_allocation_clear=all(
            occurrence.resource_allocation_clear
            for occurrence, _ in counted_occurrences
            if occurrence.support_label == "timeline_supported"
        ),
    )


def build_cited_pattern_memory_context(
    occurrences: tuple[MemoryEligibleFindingOccurrence, ...],
    *,
    tenant_id: str,
    user_id: str,
    pattern_id: str,
    pattern_key: AdcBetaPatternKey,
    lifecycle_state: PatternLifecycleState,
    summary: str,
    surfaces: tuple[MemoryContextSurface, ...] = (
        "future_report",
        "controlled_reviewed_moment_chat",
    ),
    source_report_id: str | None = None,
) -> tuple[CitedPatternMemoryContext, ...]:
    _require_non_empty("tenant_id", tenant_id)
    _require_non_empty("user_id", user_id)
    _require_non_empty("pattern_id", pattern_id)
    _require_non_empty("summary", summary)
    _require_allowed("pattern_key", pattern_key, ADC_BETA_PATTERN_KEYS)
    _require_allowed("lifecycle_state", lifecycle_state, PATTERN_LIFECYCLE_STATES)

    cited_context: list[CitedPatternMemoryContext] = []
    for occurrence in occurrences:
        if (
            not occurrence.memory_eligible
            or occurrence.source_deleted_at is not None
            or not occurrence.same_role_or_champion_family
        ):
            continue
        if not occurrence.claim_id or not occurrence.evidence_item_id:
            raise ValueError(
                "memory context requires finding, claim, and evidence refs "
                "for every cited occurrence"
            )
        if occurrence_weight(
            occurrence.support_label,
            limited_data=occurrence.limited_data,
            feedback_value=occurrence.feedback_value,
        ) <= Decimal("0"):
            continue
        cited_context.append(
            CitedPatternMemoryContext(
                tenant_id=tenant_id,
                user_id=user_id,
                pattern_id=pattern_id,
                pattern_key=pattern_key,
                lifecycle_state=lifecycle_state,
                finding_id=occurrence.finding_id,
                claim_id=occurrence.claim_id,
                evidence_item_id=occurrence.evidence_item_id,
                support_label=occurrence.support_label,
                summary=summary,
                surfaces=surfaces,
                source_report_id=source_report_id,
            )
        )
    if not cited_context:
        raise ValueError("memory context requires at least one eligible cited occurrence")
    return tuple(cited_context)


def inspect_mistake_memory_evidence(
    records: tuple[MistakeMemoryEvidenceRecord, ...],
    *,
    tenant_id: str,
    user_id: str,
    include_disabled: bool = True,
) -> tuple[MistakeMemoryEvidenceRecord, ...]:
    _require_non_empty("tenant_id", tenant_id)
    _require_non_empty("user_id", user_id)
    inspected_records = tuple(
        record
        for record in records
        if record.tenant_id == tenant_id
        and record.user_id == user_id
        and (
            include_disabled
            or (
                record.retrieval_enabled
                and record.memory_eligible
                and record.model_context_enabled
                and record.source_deleted_at is None
                and record.lifecycle_state not in {"archived", "source_removed"}
            )
        )
    )
    return tuple(
        sorted(
            inspected_records,
            key=lambda record: (
                record.pattern_id,
                record.riot_match_id,
                record.finding_id,
                record.evidence_item_id,
            ),
        )
    )


def apply_mistake_memory_control(
    records: tuple[MistakeMemoryEvidenceRecord, ...],
    *,
    tenant_id: str,
    user_id: str,
    action: MistakeMemoryControlAction,
    controlled_at: datetime,
    pattern_id: str | None = None,
) -> tuple[MistakeMemoryEvidenceRecord, ...]:
    _require_non_empty("tenant_id", tenant_id)
    _require_non_empty("user_id", user_id)
    _require_allowed("action", action, ("archive", "reset"))
    if pattern_id is not None:
        _require_non_empty("pattern_id", pattern_id)

    affected: list[MistakeMemoryEvidenceRecord] = []
    for record in records:
        if record.tenant_id != tenant_id or record.user_id != user_id:
            continue
        if pattern_id is not None and record.pattern_id != pattern_id:
            continue
        affected.append(
            replace(
                record,
                lifecycle_state="archived",
                retrieval_enabled=False,
                memory_eligible=False,
                model_context_enabled=False,
                archived_at=controlled_at if action == "archive" else record.archived_at,
                reset_at=controlled_at if action == "reset" else record.reset_at,
            )
        )
    return tuple(affected)


def export_mistake_memory_evidence(
    *,
    tenant_id: str,
    user_id: str,
    evidence_records: tuple[MistakeMemoryEvidenceRecord, ...],
    practice_habits: tuple[PracticeHabitAssignment, ...] = (),
    habit_attempts: tuple[HabitAttempt, ...] = (),
    finding_feedback: tuple[UserFindingFeedback, ...] = (),
    generated_at: datetime,
) -> MistakeMemoryExportPackage:
    scoped_evidence_records = inspect_mistake_memory_evidence(
        evidence_records,
        tenant_id=tenant_id,
        user_id=user_id,
        include_disabled=True,
    )
    scoped_practice_habits = tuple(
        habit
        for habit in practice_habits
        if habit.tenant_id == tenant_id and habit.user_id == user_id
    )
    scoped_habit_attempts = tuple(
        attempt
        for attempt in habit_attempts
        if attempt.tenant_id == tenant_id and attempt.user_id == user_id
    )
    scoped_finding_feedback = tuple(
        feedback
        for feedback in finding_feedback
        if feedback.tenant_id == tenant_id and feedback.user_id == user_id
    )
    return MistakeMemoryExportPackage(
        tenant_id=tenant_id,
        user_id=user_id,
        evidence_records=scoped_evidence_records,
        practice_habits=scoped_practice_habits,
        habit_attempts=scoped_habit_attempts,
        finding_feedback=scoped_finding_feedback,
        generated_at=generated_at,
    )


def l4_habit_attempt_qa_gate() -> dict[str, object]:
    return {
        "layer": "L4",
        "status": "ready_for_habit_attempt_qa",
        "post_game_only": True,
        "vertical_goal": (
            "track one active habit across the next three ranked games with canonical "
            "attempt statuses before full pattern promotion expands"
        ),
        "required_gate_ids": L4_VERTICAL_QA_GATE_IDS,
        "compliance_gate_ids": L4_COMPLIANCE_GATE_IDS,
        "habit_attempt_statuses": HABIT_ATTEMPT_STATUSES,
        "habit_contract": {
            "active_habit_count": 1,
            "attempt_window": "next_three_ranked_games",
            "attempt_window_count": 3,
            "full_pattern_promotion": "can_mature_after_attempt_loop",
            "positive_behavior_required": True,
        },
        "hard_blocks": {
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
        },
        "quality_check_contract": {
            "auditable_quality_check_rows_required": True,
            "invalid_publication_status": "blocked",
            "retry_or_retract_required": True,
        },
        "future_surfaces_enabled": (),
    }


def propagate_source_deletion_to_mistake_memory(
    records: tuple[MistakeMemoryEvidenceRecord, ...],
    *,
    tenant_id: str,
    user_id: str,
    deleted_at: datetime,
    finding_ids: tuple[str, ...] = (),
    evidence_item_ids: tuple[str, ...] = (),
    source_report_ids: tuple[str, ...] = (),
) -> tuple[MistakeMemoryEvidenceRecord, ...]:
    _require_non_empty("tenant_id", tenant_id)
    _require_non_empty("user_id", user_id)
    if not finding_ids and not evidence_item_ids and not source_report_ids:
        raise ValueError("source deletion propagation requires finding, evidence, or report refs")

    finding_id_set = set(finding_ids)
    evidence_item_id_set = set(evidence_item_ids)
    source_report_id_set = set(source_report_ids)
    affected: list[MistakeMemoryEvidenceRecord] = []
    for record in records:
        if record.tenant_id != tenant_id or record.user_id != user_id:
            continue
        if not (
            record.finding_id in finding_id_set
            or record.evidence_item_id in evidence_item_id_set
            or (
                record.source_report_id is not None
                and record.source_report_id in source_report_id_set
            )
        ):
            continue
        affected.append(
            replace(
                record,
                lifecycle_state="source_removed",
                retrieval_enabled=False,
                memory_eligible=False,
                model_context_enabled=False,
                source_deleted_at=deleted_at,
            )
        )
    return tuple(affected)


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
    _require_allowed("support_label", support_label, tuple(OCCURRENCE_BASE_WEIGHTS))
    if feedback_value == "wrong":
        return WRONG_DISPUTE_WEIGHT
    if feedback_value == "needs_video":
        return min(OCCURRENCE_BASE_WEIGHTS[support_label], NEEDS_VIDEO_WEIGHT_CAP)
    if limited_data:
        return min(OCCURRENCE_BASE_WEIGHTS[support_label], OCCURRENCE_BASE_WEIGHTS["limited_data"])
    return OCCURRENCE_BASE_WEIGHTS[support_label]


def initial_adc_beta_patterns() -> tuple[AdcBetaPatternDefinition, ...]:
    return ADC_BETA_PATTERN_DEFINITIONS


def normalize_adc_beta_pattern_key(raw_pattern_key: str, *, role: str) -> AdcBetaPatternKey:
    normalized_pattern_key = _normalize_pattern_key(raw_pattern_key)
    normalized_role = role.strip().casefold()

    if normalized_pattern_key in ADC_BETA_PATTERN_KEYS:
        return normalized_pattern_key
    try:
        adc_pattern_key = ADC_PATTERN_ALIASES[normalized_pattern_key]
    except KeyError as exc:
        raise ValueError(f"unknown ADC beta pattern key {raw_pattern_key!r}") from exc
    if normalized_role not in ADC_ROLE_NAMES:
        raise ValueError("generic pattern keys normalize to ADC beta keys only for ADC roles")
    return adc_pattern_key


def adc_beta_pattern_definition(pattern_key: AdcBetaPatternKey) -> AdcBetaPatternDefinition:
    for pattern_definition in ADC_BETA_PATTERN_DEFINITIONS:
        if pattern_definition.pattern_key == pattern_key:
            return pattern_definition
    raise ValueError(f"unknown ADC beta pattern key {pattern_key!r}")


def _promotion_threshold(state: PromotionState) -> PromotionThreshold:
    for threshold in PROMOTION_THRESHOLDS:
        if threshold.state == state:
            return threshold
    raise ValueError(f"unknown promotion state {state!r}")


def _l4_report_quality_issue(
    gate_class: str,
    error_code: L4ReportQualityGateErrorCode,
    reason: str,
) -> L4ReportQualityGateIssue:
    return L4ReportQualityGateIssue(
        check_id="T-L4-UT-136",
        gate_class=gate_class,
        error_code=error_code,
        reason=reason,
    )


def _practice_habit_for_attempts(
    habits: tuple[PracticeHabitAssignment, ...],
    attempts: tuple[HabitAttempt, ...],
) -> PracticeHabitAssignment:
    if not attempts:
        raise ValueError("habit attempt windows must contain exactly three attempts")
    practice_habit_ids = {attempt.practice_habit_id for attempt in attempts}
    if len(practice_habit_ids) != 1:
        raise ValueError("habit attempt windows cannot mix practice habits")
    practice_habit_id = next(iter(practice_habit_ids))
    for habit in habits:
        if habit.id == practice_habit_id:
            return habit
    raise ValueError("habit attempt window must reference a primary report habit")


def _assert_memory_scope(
    record: MistakeMemoryEvidenceRecord,
    *,
    tenant_id: str,
    user_id: str,
) -> None:
    if record.tenant_id != tenant_id or record.user_id != user_id:
        raise ValueError("mistake memory export cannot cross tenant or user boundaries")


def _assert_habit_scope(
    habit: PracticeHabitAssignment,
    *,
    tenant_id: str,
    user_id: str,
) -> None:
    if habit.tenant_id != tenant_id or habit.user_id != user_id:
        raise ValueError("practice habit export cannot cross tenant or user boundaries")


def _assert_attempt_scope(
    attempt: HabitAttempt,
    *,
    tenant_id: str,
    user_id: str,
) -> None:
    if attempt.tenant_id != tenant_id or attempt.user_id != user_id:
        raise ValueError("habit attempt export cannot cross tenant or user boundaries")


def _assert_feedback_scope(
    feedback: UserFindingFeedback,
    *,
    tenant_id: str,
    user_id: str,
) -> None:
    if feedback.tenant_id != tenant_id or feedback.user_id != user_id:
        raise ValueError("finding feedback export cannot cross tenant or user boundaries")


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


def _normalize_pattern_key(pattern_key: str) -> str:
    return pattern_key.strip().casefold().replace("-", "_").replace(" ", "_")


ADC_BETA_PATTERN_DEFINITIONS: tuple[AdcBetaPatternDefinition, ...] = (
    AdcBetaPatternDefinition(
        pattern_key="adc_death_before_objective",
        title="ADC death before objective",
        polarity="mistake",
        category="objective_setup",
        habit_cue="Major neutral objective spawns within the next minute.",
        habit_action="Hold safe vision-side positioning until the team can set up.",
        success_metric="Reach the objective setup alive and able to deal damage.",
    ),
    AdcBetaPatternDefinition(
        pattern_key="adc_unsafe_fight_entry",
        title="Unsafe ADC fight entry",
        polarity="mistake",
        category="teamfight_entry",
        habit_cue="A fight starts before frontline or peel is in position.",
        habit_action="Enter from max threat range after the first enemy engage cooldown is used.",
        success_metric="Deal damage without becoming the first carry caught.",
    ),
    AdcBetaPatternDefinition(
        pattern_key="adc_farm_drop_after_lane",
        title="Farm drop after lane",
        polarity="mistake",
        category="midgame_income",
        habit_cue="Lane phase ends and waves start meeting past river.",
        habit_action="Catch the safest assigned wave before grouping mid.",
        success_metric="Keep midgame CS/min from sharply dropping after lane.",
    ),
    AdcBetaPatternDefinition(
        pattern_key="adc_bad_reset_before_fight",
        title="Bad reset before fight",
        polarity="mistake",
        category="reset_timing",
        habit_cue="Dragon, grubs, herald, or baron setup is approaching.",
        habit_action="Reset with support before walking back to the objective.",
        success_metric="Enter the fight on the same reset timer as support.",
    ),
    AdcBetaPatternDefinition(
        pattern_key="adc_disciplined_fight_entry_positive",
        title="Disciplined ADC fight entry",
        polarity="positive_strength",
        category="teamfight_entry",
        habit_cue="The fight starts and enemy engage tools are still available.",
        habit_action="Wait for the threatening cooldown before stepping into damage range.",
        success_metric="Preserve carry uptime while repeating the safe entry pattern.",
    ),
)
ADC_PATTERN_ALIASES: MappingProxyType[str, AdcBetaPatternKey] = MappingProxyType(
    {
        "death_before_objective": "adc_death_before_objective",
        "died_before_objective": "adc_death_before_objective",
        "adc_frontline_positioning": "adc_unsafe_fight_entry",
        "unsafe_fight_entry": "adc_unsafe_fight_entry",
        "cs_drop_after_lane": "adc_farm_drop_after_lane",
        "farm_drop_after_lane": "adc_farm_drop_after_lane",
        "late_recall_before_objective": "adc_bad_reset_before_fight",
        "bad_reset_before_fight": "adc_bad_reset_before_fight",
        "good_reset_discipline": "adc_disciplined_fight_entry_positive",
        "disciplined_fight_entry_positive": "adc_disciplined_fight_entry_positive",
    }
)
ADC_ROLE_NAMES = frozenset({"adc", "bottom", "bot", "marksman"})
