"""Layer 9 full-VOD review and manual-preview history gates."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Literal

from app.chat_contract import (
    ManualPreviewFeatureGateError,
    ReviewedSubjectAuthorization,
)

FullVodHistoryFeature = Literal[
    "durable_memory",
    "private_history_chat",
    "paid_account_history",
    "vod_to_account_ownership",
    "shareable_profile",
]
FullVodReviewSurface = Literal["selected_moment_bundle", "full_game_vod_notebook"]
FullVodEvidenceScope = Literal["replay_world_vod", "uploaded_player_pov_vod", "timeline"]
FullVodSupportLabel = Literal[
    "vod_confirmed",
    "timeline_supported",
    "local_log_supported",
    "stat_inferred",
    "knowledge_based",
    "limited_data",
]


class FullVodNotebookTopic(StrEnum):
    PLAYER_JOB = "player_job"
    ENEMY_WIN_CONDITION = "enemy_win_condition"
    MAP_SIDE_PLAN = "map_side_plan"
    BUILD_RUNES = "build_runes"
    PHASE_EXECUTION = "phase_execution"
    TURNING_POINTS = "turning_points"
    MISTAKE_TAXONOMY = "mistake_taxonomy"
    POSITIVE_REPEATS = "positive_repeats"
    NEXT_THREE_GAME_HABITS = "next_three_game_habits"
    EARLY_PLAN = "early_plan"
    WAVE_CONTROL = "wave_control"
    TRADE_PATTERN = "trade_pattern"
    COOLDOWN_THREAT_RANGE = "cooldown_threat_range"
    RECALL_TIMING = "recall_timing"
    ROAM_OR_STAY = "roam_or_stay"
    VISION_LANE_TIMING = "vision_lane_timing"
    MID_GAME_LANE_ASSIGNMENTS = "mid_game_lane_assignments"
    TEAMFIGHT_POSITIONING = "teamfight_positioning"
    FIRST_CLEAR_QUALITY = "first_clear_quality"
    ROUTE_SELECTION = "route_selection"
    LANE_PRIORITY_PATHING = "lane_priority_pathing"
    ENEMY_JUNGLE_TRACKING = "enemy_jungle_tracking"
    GANK_COUNTERGANK = "gank_countergank"
    OBJECTIVE_SEQUENCING = "objective_sequencing"
    RESET_TIMING = "reset_timing"
    INVADE_WINDOWS = "invade_windows"
    COVER_OR_STABILIZE = "cover_or_stabilize"
    LANE_MATCHUP_EXECUTION = "lane_matchup_execution"
    ROAM_WINDOWS = "roam_windows"
    RECALL_SYNC = "recall_sync"
    VISION_LINE_SETUP = "vision_line_setup"
    OBJECTIVE_CONTROL = "objective_control"
    ENGAGE_DISENGAGE = "engage_disengage"
    CARRY_PROTECTION = "carry_protection"


FULL_VOD_REQUIRED_TOPICS: tuple[FullVodNotebookTopic, ...] = tuple(FullVodNotebookTopic)


@dataclass(frozen=True, slots=True)
class FullVodGateViolation:
    check_id: str
    error_code: str
    reason: str
    blocked_feature: str
    subject_id: str | None = None

    def as_quality_check_row(self) -> dict[str, str | None]:
        return {
            "check_id": self.check_id,
            "status": "blocked",
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_feature": self.blocked_feature,
            "subject_id": self.subject_id,
        }


class FullVodGateError(ValueError):
    def __init__(self, violation: FullVodGateViolation) -> None:
        super().__init__(violation.reason)
        self.violation = violation


@dataclass(frozen=True, slots=True)
class FullVodExpansionPolicy:
    selected_window_cost_reliable: bool
    storage_reliable: bool
    alignment_reliable: bool
    privacy_deletion_reliable: bool
    quality_gates_reliable: bool


@dataclass(frozen=True, slots=True)
class FullVodReviewedMoment:
    timestamp_seconds: int
    what_happened: str
    why_it_mattered: str
    better_play: str
    evidence_refs: tuple[str, ...]
    confidence: float
    positive_alternative: str
    practice_habit: str
    known_facts: tuple[str, ...]
    inferred_interpretations: tuple[str, ...]
    unknowns: tuple[str, ...]
    support_label: FullVodSupportLabel | str
    evidence_scope: FullVodEvidenceScope | str
    claim_requires_player_pov: bool = False
    uses_spectator_hidden_context: bool = False
    visible_cues_checked: bool = False


@dataclass(frozen=True, slots=True)
class FullVodNotebook:
    topics: tuple[FullVodNotebookTopic, ...]
    reviewed_moments: tuple[FullVodReviewedMoment, ...]
    later_layer_capabilities_enabled: bool = False


def validate_full_vod_expansion_policy(
    policy: FullVodExpansionPolicy,
) -> tuple[FullVodGateViolation, ...]:
    missing: list[str] = []
    if not policy.selected_window_cost_reliable:
        missing.append("selected_window_cost")
    if not policy.storage_reliable:
        missing.append("storage")
    if not policy.alignment_reliable:
        missing.append("alignment")
    if not policy.privacy_deletion_reliable:
        missing.append("privacy_deletion")
    if not policy.quality_gates_reliable:
        missing.append("quality_gates")
    if not missing:
        return ()
    return (
        FullVodGateViolation(
            check_id="T-L9-SEC-001",
            error_code="full_vod_expansion_prerequisites_missing",
            reason=(
                "Full-game VOD notebooks require reliable selected-window "
                f"cost, storage, alignment, privacy/deletion, and quality gates: {missing}."
            ),
            blocked_feature="full_game_vod_notebook",
        ),
    )


def assert_full_vod_history_feature_allowed(
    authorization: ReviewedSubjectAuthorization,
    feature: FullVodHistoryFeature,
) -> None:
    try:
        authorization.assert_durable_feature_allowed(feature)
    except ManualPreviewFeatureGateError as exc:
        raise FullVodGateError(
            FullVodGateViolation(
                check_id="T-L9-SEC-001",
                error_code="manual_preview_full_vod_history_blocked",
                reason=(
                    "Manual-preview subjects cannot unlock full-VOD account "
                    "history, ownership, memory, private chat, or shareable profiles."
                ),
                blocked_feature=exc.violation.blocked_feature,
                subject_id=authorization.subject_id,
            )
        ) from exc


def validate_full_vod_notebook(
    notebook: FullVodNotebook,
) -> tuple[FullVodGateViolation, ...]:
    errors: list[FullVodGateViolation] = []
    missing_topics = tuple(
        topic for topic in FULL_VOD_REQUIRED_TOPICS if topic not in notebook.topics
    )
    if missing_topics:
        errors.append(
            FullVodGateViolation(
                check_id="T-L9-IT-001",
                error_code="full_vod_notebook_missing_required_topics",
                reason=f"Full-VOD notebook is missing required topics: {missing_topics}.",
                blocked_feature="full_game_vod_notebook",
            )
        )
    if not notebook.reviewed_moments:
        errors.append(
            FullVodGateViolation(
                check_id="T-L9-UT-004",
                error_code="full_vod_notebook_requires_reviewed_moments",
                reason="Full-VOD notebook requires at least one timestamped reviewed moment.",
                blocked_feature="full_game_vod_notebook",
            )
        )
    for moment in notebook.reviewed_moments:
        errors.extend(_validate_full_vod_reviewed_moment(moment))
    if notebook.later_layer_capabilities_enabled:
        errors.append(
            FullVodGateViolation(
                check_id="T-L9-E2E-002",
                error_code="later_layer_capability_enabled_at_l9",
                reason="Layer 9 must not activate full-history chat or replay automation.",
                blocked_feature="later_layer_capability",
            )
        )
    return tuple(errors)


def _validate_full_vod_reviewed_moment(
    moment: FullVodReviewedMoment,
) -> tuple[FullVodGateViolation, ...]:
    errors: list[FullVodGateViolation] = []
    if (
        moment.timestamp_seconds < 0
        or not moment.what_happened.strip()
        or not moment.why_it_mattered.strip()
        or not moment.better_play.strip()
        or not moment.evidence_refs
        or not 0 <= moment.confidence <= 1
        or not moment.positive_alternative.strip()
        or not moment.practice_habit.strip()
    ):
        errors.append(
            FullVodGateViolation(
                check_id="T-L9-UT-032",
                error_code="reviewed_moment_required_fields_missing",
                reason=(
                    "Reviewed moments need timestamp, what happened, why it mattered, "
                    "better play, evidence, confidence, positive alternative, and habit."
                ),
                blocked_feature="reviewed_moment",
            )
        )
    if not moment.known_facts or not moment.unknowns:
        errors.append(
            FullVodGateViolation(
                check_id="T-L9-UX-002",
                error_code="known_inferred_unknown_separation_missing",
                reason="Full-VOD claims must separate known, inferred, and unknown evidence.",
                blocked_feature="reviewed_moment",
            )
        )
    if moment.support_label == "vod_confirmed" and moment.evidence_scope == "timeline":
        errors.append(
            FullVodGateViolation(
                check_id="T-L9-UT-040",
                error_code="support_label_stronger_than_evidence_scope",
                reason="Support label must reflect the strongest actual evidence scope.",
                blocked_feature="support_label",
            )
        )
    if moment.claim_requires_player_pov and moment.evidence_scope == "replay_world_vod":
        errors.append(
            FullVodGateViolation(
                check_id="T-L9-UX-004",
                error_code="replay_world_vod_not_player_pov",
                reason="Player-POV claims require uploaded_player_pov_vod evidence.",
                blocked_feature="replay_world_vod",
            )
        )
    if (
        moment.evidence_scope == "replay_world_vod"
        and moment.uses_spectator_hidden_context
        and not moment.visible_cues_checked
    ):
        errors.append(
            FullVodGateViolation(
                check_id="T-L9-UX-006",
                error_code="hidden_context_without_visible_cue_check",
                reason=(
                    "Spectator hidden context can be discussed only after visible "
                    "player-actionable cues are checked."
                ),
                blocked_feature="replay_world_vod",
            )
        )
    return tuple(errors)
