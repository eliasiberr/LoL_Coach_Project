"""State-machine contract helpers for post-game replay inputs."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

REPLAY_ASSET_STATES: Final[tuple[str, ...]] = (
    "created",
    "upload_pending",
    "uploaded",
    "checksum_verified",
    "metadata_extracting",
    "metadata_ready",
    "linked_to_match",
    "renderable_candidate",
    "upload_expired",
    "invalid_replay",
    "match_link_failed",
    "deleted",
)

REPLAY_ASSET_TERMINAL_STATES: Final[frozenset[str]] = frozenset(
    {"upload_expired", "invalid_replay", "match_link_failed", "deleted"}
)

STATE_MACHINE_FAMILY_REPLAY_ASSETS: Final[str] = "replay_assets"
STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS: Final[str] = "replay_render_jobs"
STATE_MACHINE_FAMILY_VOD_ASSETS: Final[str] = "vod_assets"
STATE_MACHINE_FAMILY_VOD_ANALYSIS_JOBS: Final[str] = "vod_analysis_jobs"
STATE_MACHINE_FAMILY_VOD_SEGMENTS: Final[str] = "vod_segments"

STATE_MACHINE_FAMILIES: Final[tuple[str, ...]] = (
    STATE_MACHINE_FAMILY_REPLAY_ASSETS,
    STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS,
    STATE_MACHINE_FAMILY_VOD_ASSETS,
    STATE_MACHINE_FAMILY_VOD_ANALYSIS_JOBS,
    STATE_MACHINE_FAMILY_VOD_SEGMENTS,
)

REPLAY_ASSET_TRANSITION_ANCHORS: Final[dict[tuple[str, str], str]] = {
    ("created", "upload_pending"): "ST-§10.0-RA-001",
    ("upload_pending", "uploaded"): "ST-§10.0-RA-002",
    ("uploaded", "checksum_verified"): "ST-§10.0-RA-003",
    ("checksum_verified", "metadata_extracting"): "ST-§10.0-RA-004",
    ("metadata_extracting", "metadata_ready"): "ST-§10.0-RA-005",
    ("metadata_ready", "linked_to_match"): "ST-§10.0-RA-006",
    ("linked_to_match", "renderable_candidate"): "ST-§10.0-RA-007",
    ("created", "upload_expired"): "ST-§10.0-RA-TERMINAL",
    ("upload_pending", "upload_expired"): "ST-§10.0-RA-TERMINAL",
    ("uploaded", "invalid_replay"): "ST-§10.0-RA-TERMINAL",
    ("checksum_verified", "invalid_replay"): "ST-§10.0-RA-TERMINAL",
    ("metadata_extracting", "invalid_replay"): "ST-§10.0-RA-TERMINAL",
    ("metadata_ready", "match_link_failed"): "ST-§10.0-RA-TERMINAL",
    ("created", "deleted"): "ST-§10.0-RA-TERMINAL",
    ("upload_pending", "deleted"): "ST-§10.0-RA-TERMINAL",
    ("uploaded", "deleted"): "ST-§10.0-RA-TERMINAL",
    ("checksum_verified", "deleted"): "ST-§10.0-RA-TERMINAL",
    ("metadata_extracting", "deleted"): "ST-§10.0-RA-TERMINAL",
    ("metadata_ready", "deleted"): "ST-§10.0-RA-TERMINAL",
    ("linked_to_match", "deleted"): "ST-§10.0-RA-TERMINAL",
    ("renderable_candidate", "deleted"): "ST-§10.0-RA-TERMINAL",
}

REPLAY_ASSET_TRANSITIONS: Final[dict[str, frozenset[str]]] = {
    state: frozenset(
        to_state
        for (from_state, to_state), _anchor in REPLAY_ASSET_TRANSITION_ANCHORS.items()
        if from_state == state
    )
    for state in REPLAY_ASSET_STATES
}

REPLAY_RENDER_JOB_STATES: Final[tuple[str, ...]] = (
    "created",
    "render_planning",
    "waiting_for_supported_environment",
    "queued",
    "leased",
    "worker_preflight",
    "rendering",
    "artifact_uploading",
    "artifact_verifying",
    "completed",
    "needs_supported_environment",
    "needs_user_fallback_video",
    "completed_partial",
    "failed_retryable",
    "failed_final",
    "cancel_requested",
    "cancelled",
    "source_deleted",
)

REPLAY_RENDER_JOB_TERMINAL_STATES: Final[frozenset[str]] = frozenset(
    {
        "completed",
        "needs_supported_environment",
        "needs_user_fallback_video",
        "completed_partial",
        "failed_final",
        "cancelled",
        "source_deleted",
    }
)

REPLAY_RENDER_JOB_TRANSITION_ANCHORS: Final[dict[tuple[str, str], str]] = {
    ("created", "render_planning"): "ST-§10.0-RRJ-001",
    ("render_planning", "waiting_for_supported_environment"): "ST-§10.0-RRJ-002",
    ("waiting_for_supported_environment", "queued"): "ST-§10.0-RRJ-003",
    ("queued", "leased"): "ST-§10.0-RRJ-004",
    ("leased", "worker_preflight"): "ST-§10.0-RRJ-005",
    ("worker_preflight", "rendering"): "ST-§10.0-RRJ-006",
    ("rendering", "artifact_uploading"): "ST-§10.0-RRJ-007",
    ("artifact_uploading", "artifact_verifying"): "ST-§10.0-RRJ-008",
    ("artifact_verifying", "completed"): "ST-§10.0-RRJ-009",
    ("waiting_for_supported_environment", "needs_supported_environment"): ("ST-§10.0-RRJ-TERMINAL"),
    ("waiting_for_supported_environment", "needs_user_fallback_video"): ("ST-§10.0-RRJ-TERMINAL"),
    ("artifact_verifying", "completed_partial"): "ST-§10.0-RRJ-TERMINAL",
    ("created", "cancel_requested"): "ST-§10.0-RRJ-TERMINAL",
    ("queued", "cancel_requested"): "ST-§10.0-RRJ-TERMINAL",
    ("cancel_requested", "cancelled"): "ST-§10.0-RRJ-TERMINAL",
    ("created", "source_deleted"): "ST-§10.0-RRJ-TERMINAL",
    ("queued", "source_deleted"): "ST-§10.0-RRJ-TERMINAL",
    ("leased", "failed_retryable"): "ST-§10.0-RRJ-TERMINAL",
    ("worker_preflight", "failed_retryable"): "ST-§10.0-RRJ-TERMINAL",
    ("rendering", "failed_retryable"): "ST-§10.0-RRJ-TERMINAL",
    ("leased", "failed_final"): "ST-§10.0-RRJ-TERMINAL",
    ("worker_preflight", "failed_final"): "ST-§10.0-RRJ-TERMINAL",
    ("rendering", "failed_final"): "ST-§10.0-RRJ-TERMINAL",
}

REPLAY_RENDER_JOB_TRANSITIONS: Final[dict[str, frozenset[str]]] = {
    state: frozenset(
        to_state
        for (from_state, to_state), _anchor in REPLAY_RENDER_JOB_TRANSITION_ANCHORS.items()
        if from_state == state
    )
    for state in REPLAY_RENDER_JOB_STATES
}

VOD_ASSET_STATES: Final[tuple[str, ...]] = (
    "created",
    "upload_pending",
    "uploaded",
    "checksum_verified",
    "probing",
    "ready_for_analysis",
    "analysis_linked",
    "archived",
    "upload_expired",
    "invalid_file",
    "probe_failed",
    "deleted",
)

VOD_ASSET_TERMINAL_STATES: Final[frozenset[str]] = frozenset(
    {"upload_expired", "invalid_file", "probe_failed", "deleted"}
)

VOD_ASSET_TRANSITION_ANCHORS: Final[dict[tuple[str, str], str]] = {
    ("created", "upload_pending"): "ST-§10.0-VA-001",
    ("upload_pending", "uploaded"): "ST-§10.0-VA-002",
    ("uploaded", "checksum_verified"): "ST-§10.0-VA-003",
    ("checksum_verified", "probing"): "ST-§10.0-VA-004",
    ("probing", "ready_for_analysis"): "ST-§10.0-VA-005",
    ("ready_for_analysis", "analysis_linked"): "ST-§10.0-VA-006",
    ("analysis_linked", "archived"): "ST-§10.0-VA-007",
    ("created", "upload_expired"): "ST-§10.0-VA-TERMINAL",
    ("upload_pending", "upload_expired"): "ST-§10.0-VA-TERMINAL",
    ("uploaded", "invalid_file"): "ST-§10.0-VA-TERMINAL",
    ("checksum_verified", "invalid_file"): "ST-§10.0-VA-TERMINAL",
    ("probing", "probe_failed"): "ST-§10.0-VA-TERMINAL",
    ("created", "deleted"): "ST-§10.0-VA-TERMINAL",
    ("upload_pending", "deleted"): "ST-§10.0-VA-TERMINAL",
    ("uploaded", "deleted"): "ST-§10.0-VA-TERMINAL",
    ("checksum_verified", "deleted"): "ST-§10.0-VA-TERMINAL",
    ("probing", "deleted"): "ST-§10.0-VA-TERMINAL",
    ("ready_for_analysis", "deleted"): "ST-§10.0-VA-TERMINAL",
    ("analysis_linked", "deleted"): "ST-§10.0-VA-TERMINAL",
    ("archived", "deleted"): "ST-§10.0-VA-TERMINAL",
}

VOD_ASSET_TRANSITIONS: Final[dict[str, frozenset[str]]] = {
    state: frozenset(
        to_state
        for (from_state, to_state), _anchor in VOD_ASSET_TRANSITION_ANCHORS.items()
        if from_state == state
    )
    for state in VOD_ASSET_STATES
}

VOD_ANALYSIS_JOB_STATES: Final[tuple[str, ...]] = (
    "created",
    "credit_hold_pending",
    "queued",
    "selecting_segments",
    "analyzing_segments",
    "merging_observations",
    "generating_findings",
    "quality_checking",
    "awaiting_user_acceptance_for_partial",
    "publishing",
    "completed",
    "completed_partial",
    "limited_data",
    "needs_more_context",
    "failed_retryable",
    "failed_final",
    "cancel_requested",
    "cancelled",
    "source_deleted",
)

VOD_ANALYSIS_JOB_TERMINAL_STATES: Final[frozenset[str]] = frozenset(
    {
        "completed_partial",
        "limited_data",
        "needs_more_context",
        "failed_retryable",
        "failed_final",
        "cancel_requested",
        "cancelled",
        "source_deleted",
    }
)

REVIEW_UNIT_STATES: Final[tuple[str, ...]] = (
    "not_required_private_beta",
    "hold_pending",
    "held",
    "released",
    "consumed",
    "refunded",
    "expired",
    "disputed",
)

VOD_ANALYSIS_PARTIAL_OR_LIMITED_STATES: Final[frozenset[str]] = frozenset(
    {"awaiting_user_acceptance_for_partial", "completed_partial", "limited_data"}
)

VOD_ANALYSIS_RESTORE_REVIEW_UNIT_STATES: Final[frozenset[str]] = frozenset(
    {
        "needs_more_context",
        "failed_retryable",
        "failed_final",
        "cancel_requested",
        "cancelled",
        "source_deleted",
    }
)

VOD_ANALYSIS_JOB_TRANSITION_ANCHORS: Final[dict[tuple[str, str], str]] = {
    ("created", "credit_hold_pending"): "ST-§10.0-VAJ-001",
    ("credit_hold_pending", "queued"): "ST-§10.0-VAJ-002",
    ("queued", "selecting_segments"): "ST-§10.0-VAJ-003",
    ("selecting_segments", "analyzing_segments"): "ST-§10.0-VAJ-004",
    ("analyzing_segments", "merging_observations"): "ST-§10.0-VAJ-005",
    ("merging_observations", "generating_findings"): "ST-§10.0-VAJ-006",
    ("generating_findings", "quality_checking"): "ST-§10.0-VAJ-007",
    ("quality_checking", "awaiting_user_acceptance_for_partial"): "ST-§10.0-VAJ-008",
    ("awaiting_user_acceptance_for_partial", "publishing"): "ST-§10.0-VAJ-009",
    ("publishing", "completed"): "ST-§10.0-VAJ-010",
    ("quality_checking", "completed_partial"): "ST-§10.0-VAJ-TERMINAL",
    ("quality_checking", "limited_data"): "ST-§10.0-VAJ-TERMINAL",
    ("quality_checking", "needs_more_context"): "ST-§10.0-VAJ-TERMINAL",
    ("created", "cancel_requested"): "ST-§10.0-VAJ-TERMINAL",
    ("queued", "cancel_requested"): "ST-§10.0-VAJ-TERMINAL",
    ("cancel_requested", "cancelled"): "ST-§10.0-VAJ-TERMINAL",
    ("created", "source_deleted"): "ST-§10.0-VAJ-TERMINAL",
    ("queued", "source_deleted"): "ST-§10.0-VAJ-TERMINAL",
    ("selecting_segments", "failed_retryable"): "ST-§10.0-VAJ-TERMINAL",
    ("analyzing_segments", "failed_retryable"): "ST-§10.0-VAJ-TERMINAL",
    ("merging_observations", "failed_retryable"): "ST-§10.0-VAJ-TERMINAL",
    ("selecting_segments", "failed_final"): "ST-§10.0-VAJ-TERMINAL",
    ("analyzing_segments", "failed_final"): "ST-§10.0-VAJ-TERMINAL",
    ("merging_observations", "failed_final"): "ST-§10.0-VAJ-TERMINAL",
}

VOD_ANALYSIS_JOB_TRANSITIONS: Final[dict[str, frozenset[str]]] = {
    state: frozenset(
        to_state
        for (from_state, to_state), _anchor in VOD_ANALYSIS_JOB_TRANSITION_ANCHORS.items()
        if from_state == state
    )
    for state in VOD_ANALYSIS_JOB_STATES
}

VOD_SEGMENT_STATES: Final[tuple[str, ...]] = (
    "candidate",
    "selected",
    "queued",
    "running",
    "succeeded",
    "skipped_budget",
    "skipped_duplicate",
    "failed_retryable",
    "failed_final",
)

VOD_SEGMENT_TERMINAL_STATES: Final[frozenset[str]] = frozenset(
    {"skipped_budget", "skipped_duplicate", "failed_retryable", "failed_final"}
)

VOD_SEGMENT_TRANSITION_ANCHORS: Final[dict[tuple[str, str], str]] = {
    ("candidate", "selected"): "ST-§10.0-SEG-001",
    ("selected", "queued"): "ST-§10.0-SEG-002",
    ("queued", "running"): "ST-§10.0-SEG-003",
    ("running", "succeeded"): "ST-§10.0-SEG-004",
    ("candidate", "skipped_budget"): "ST-§10.0-SEG-TERMINAL",
    ("candidate", "skipped_duplicate"): "ST-§10.0-SEG-TERMINAL",
    ("queued", "failed_retryable"): "ST-§10.0-SEG-TERMINAL",
    ("running", "failed_retryable"): "ST-§10.0-SEG-TERMINAL",
    ("queued", "failed_final"): "ST-§10.0-SEG-TERMINAL",
    ("running", "failed_final"): "ST-§10.0-SEG-TERMINAL",
}

VOD_SEGMENT_TRANSITIONS: Final[dict[str, frozenset[str]]] = {
    state: frozenset(
        to_state
        for (from_state, to_state), _anchor in VOD_SEGMENT_TRANSITION_ANCHORS.items()
        if from_state == state
    )
    for state in VOD_SEGMENT_STATES
}

STATE_MACHINE_STATES: Final[dict[str, tuple[str, ...]]] = {
    STATE_MACHINE_FAMILY_REPLAY_ASSETS: REPLAY_ASSET_STATES,
    STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS: REPLAY_RENDER_JOB_STATES,
    STATE_MACHINE_FAMILY_VOD_ASSETS: VOD_ASSET_STATES,
    STATE_MACHINE_FAMILY_VOD_ANALYSIS_JOBS: VOD_ANALYSIS_JOB_STATES,
    STATE_MACHINE_FAMILY_VOD_SEGMENTS: VOD_SEGMENT_STATES,
}

STATE_MACHINE_TERMINAL_STATES: Final[dict[str, frozenset[str]]] = {
    STATE_MACHINE_FAMILY_REPLAY_ASSETS: REPLAY_ASSET_TERMINAL_STATES,
    STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS: REPLAY_RENDER_JOB_TERMINAL_STATES,
    STATE_MACHINE_FAMILY_VOD_ASSETS: VOD_ASSET_TERMINAL_STATES,
    STATE_MACHINE_FAMILY_VOD_ANALYSIS_JOBS: VOD_ANALYSIS_JOB_TERMINAL_STATES,
    STATE_MACHINE_FAMILY_VOD_SEGMENTS: VOD_SEGMENT_TERMINAL_STATES,
}

STATE_MACHINE_TRANSITIONS: Final[dict[str, dict[str, frozenset[str]]]] = {
    STATE_MACHINE_FAMILY_REPLAY_ASSETS: REPLAY_ASSET_TRANSITIONS,
    STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS: REPLAY_RENDER_JOB_TRANSITIONS,
    STATE_MACHINE_FAMILY_VOD_ASSETS: VOD_ASSET_TRANSITIONS,
    STATE_MACHINE_FAMILY_VOD_ANALYSIS_JOBS: VOD_ANALYSIS_JOB_TRANSITIONS,
    STATE_MACHINE_FAMILY_VOD_SEGMENTS: VOD_SEGMENT_TRANSITIONS,
}

STATE_MACHINE_TRANSITION_ANCHORS: Final[dict[str, dict[tuple[str, str], str]]] = {
    STATE_MACHINE_FAMILY_REPLAY_ASSETS: REPLAY_ASSET_TRANSITION_ANCHORS,
    STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS: REPLAY_RENDER_JOB_TRANSITION_ANCHORS,
    STATE_MACHINE_FAMILY_VOD_ASSETS: VOD_ASSET_TRANSITION_ANCHORS,
    STATE_MACHINE_FAMILY_VOD_ANALYSIS_JOBS: VOD_ANALYSIS_JOB_TRANSITION_ANCHORS,
    STATE_MACHINE_FAMILY_VOD_SEGMENTS: VOD_SEGMENT_TRANSITION_ANCHORS,
}


@dataclass(frozen=True, slots=True)
class StateTransition:
    family: str
    from_state: str
    to_state: str
    allowed: bool
    terminal_from_state: bool
    transition_anchor: str | None


class StateTransitionError(ValueError):
    def __init__(self, transition: StateTransition) -> None:
        super().__init__(
            f"invalid {transition.family} transition "
            f"{transition.from_state!r} -> {transition.to_state!r}"
        )
        self.transition = transition


ReplayAssetTransition = StateTransition
ReplayAssetStateTransitionError = StateTransitionError


@dataclass(frozen=True, slots=True)
class VodAnalysisReviewUnitResolution:
    status: str
    completed_partial: bool
    limited_data: bool
    usable_review: bool
    user_acceptance_required: bool
    publication_allowed: bool
    credit_consumption_allowed: bool
    review_unit_state: str
    review_unit_action: str
    next_status: str
    user_visible_message_key: str
    next_actions: tuple[str, ...]


def describe_state_transition(family: str, from_state: str, to_state: str) -> StateTransition:
    _assert_known_family(family)
    _assert_known_state(family, from_state)
    _assert_known_state(family, to_state)
    transition_anchor = STATE_MACHINE_TRANSITION_ANCHORS[family].get((from_state, to_state))
    return StateTransition(
        family=family,
        from_state=from_state,
        to_state=to_state,
        allowed=transition_anchor is not None,
        terminal_from_state=from_state in STATE_MACHINE_TERMINAL_STATES[family],
        transition_anchor=transition_anchor,
    )


def assert_state_transition(family: str, from_state: str, to_state: str) -> StateTransition:
    transition = describe_state_transition(family, from_state, to_state)
    if not transition.allowed:
        raise StateTransitionError(transition)
    return transition


def describe_replay_asset_transition(from_state: str, to_state: str) -> ReplayAssetTransition:
    return describe_state_transition(STATE_MACHINE_FAMILY_REPLAY_ASSETS, from_state, to_state)


def assert_replay_asset_transition(from_state: str, to_state: str) -> ReplayAssetTransition:
    return assert_state_transition(STATE_MACHINE_FAMILY_REPLAY_ASSETS, from_state, to_state)


def resolve_vod_analysis_review_unit(
    *,
    status: str,
    completed_partial: bool = False,
    limited_data: bool = False,
    usable_review: bool = False,
    user_accepted_partial: bool = False,
    current_review_unit_state: str = "held",
) -> VodAnalysisReviewUnitResolution:
    _assert_known_state(STATE_MACHINE_FAMILY_VOD_ANALYSIS_JOBS, status)
    _assert_review_unit_state(current_review_unit_state)
    partial_or_limited = (
        completed_partial or limited_data or status in VOD_ANALYSIS_PARTIAL_OR_LIMITED_STATES
    )

    if status == "completed":
        return VodAnalysisReviewUnitResolution(
            status=status,
            completed_partial=False,
            limited_data=False,
            usable_review=True,
            user_acceptance_required=False,
            publication_allowed=True,
            credit_consumption_allowed=current_review_unit_state != "not_required_private_beta",
            review_unit_state=_consumed_or_beta_state(current_review_unit_state),
            review_unit_action=_consume_or_beta_action(current_review_unit_state),
            next_status="completed",
            user_visible_message_key="vod_review_completed",
            next_actions=(),
        )

    if status in VOD_ANALYSIS_RESTORE_REVIEW_UNIT_STATES or not usable_review:
        return VodAnalysisReviewUnitResolution(
            status=status,
            completed_partial=completed_partial,
            limited_data=limited_data,
            usable_review=False,
            user_acceptance_required=False,
            publication_allowed=False,
            credit_consumption_allowed=False,
            review_unit_state=_released_or_current_state(current_review_unit_state),
            review_unit_action="restore_review_unit",
            next_status="needs_more_context" if status == "quality_checking" else status,
            user_visible_message_key="vod_review_restored_no_usable_review",
            next_actions=("retry", "upload_fallback_video", "continue_timeline_only"),
        )

    if partial_or_limited and not user_accepted_partial:
        return VodAnalysisReviewUnitResolution(
            status=status,
            completed_partial=completed_partial or status == "completed_partial",
            limited_data=limited_data or status == "limited_data",
            usable_review=True,
            user_acceptance_required=True,
            publication_allowed=False,
            credit_consumption_allowed=False,
            review_unit_state=current_review_unit_state,
            review_unit_action="hold_until_user_accepts_partial",
            next_status="awaiting_user_acceptance_for_partial",
            user_visible_message_key="vod_review_partial_acceptance_required",
            next_actions=(
                "accept_partial_result",
                "retry",
                "upload_fallback_video",
                "continue_timeline_only",
                "release_review_unit",
            ),
        )

    if partial_or_limited and user_accepted_partial:
        return VodAnalysisReviewUnitResolution(
            status=status,
            completed_partial=completed_partial or status == "completed_partial",
            limited_data=limited_data or status == "limited_data",
            usable_review=True,
            user_acceptance_required=False,
            publication_allowed=True,
            credit_consumption_allowed=current_review_unit_state != "not_required_private_beta",
            review_unit_state=_consumed_or_beta_state(current_review_unit_state),
            review_unit_action=_consume_or_beta_action(current_review_unit_state),
            next_status="publishing",
            user_visible_message_key="vod_review_partial_accepted",
            next_actions=(),
        )

    return VodAnalysisReviewUnitResolution(
        status=status,
        completed_partial=False,
        limited_data=False,
        usable_review=True,
        user_acceptance_required=False,
        publication_allowed=True,
        credit_consumption_allowed=current_review_unit_state != "not_required_private_beta",
        review_unit_state=_consumed_or_beta_state(current_review_unit_state),
        review_unit_action=_consume_or_beta_action(current_review_unit_state),
        next_status="publishing",
        user_visible_message_key="vod_review_ready_to_publish",
        next_actions=(),
    )


def _assert_known_family(family: str) -> None:
    if family not in STATE_MACHINE_FAMILIES:
        allowed_families = ", ".join(STATE_MACHINE_FAMILIES)
        raise ValueError(f"unknown state-machine family {family!r}; expected {allowed_families}")


def _assert_known_state(family: str, state: str) -> None:
    if state not in STATE_MACHINE_STATES[family]:
        allowed_states = ", ".join(STATE_MACHINE_STATES[family])
        raise ValueError(f"unknown {family} state {state!r}; expected one of {allowed_states}")


def _assert_review_unit_state(state: str) -> None:
    if state not in REVIEW_UNIT_STATES:
        allowed_states = ", ".join(REVIEW_UNIT_STATES)
        raise ValueError(f"unknown review unit state {state!r}; expected one of {allowed_states}")


def _released_or_current_state(state: str) -> str:
    if state in {"hold_pending", "held"}:
        return "released"
    if state == "consumed":
        return "refunded"
    return state


def _consumed_or_beta_state(state: str) -> str:
    if state == "not_required_private_beta":
        return state
    return "consumed"


def _consume_or_beta_action(state: str) -> str:
    if state == "not_required_private_beta":
        return "record_private_beta_usage_without_consumption"
    return "consume_review_unit"
