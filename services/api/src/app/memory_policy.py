"""Layer 4 mistake-memory promotion policy constants."""

from __future__ import annotations

from dataclasses import dataclass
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
