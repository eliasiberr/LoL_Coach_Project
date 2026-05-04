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

REPLAY_ASSET_TRANSITIONS: Final[dict[str, frozenset[str]]] = {
    "created": frozenset({"upload_pending", "upload_expired", "deleted"}),
    "upload_pending": frozenset({"uploaded", "upload_expired", "deleted"}),
    "uploaded": frozenset({"checksum_verified", "invalid_replay", "deleted"}),
    "checksum_verified": frozenset({"metadata_extracting", "invalid_replay", "deleted"}),
    "metadata_extracting": frozenset({"metadata_ready", "invalid_replay", "deleted"}),
    "metadata_ready": frozenset({"linked_to_match", "match_link_failed", "deleted"}),
    "linked_to_match": frozenset({"renderable_candidate", "deleted"}),
    "renderable_candidate": frozenset({"deleted"}),
    "upload_expired": frozenset(),
    "invalid_replay": frozenset(),
    "match_link_failed": frozenset(),
    "deleted": frozenset(),
}

VOD_ASSET_TERMINAL_STATES: Final[frozenset[str]] = frozenset(
    {"upload_expired", "invalid_file", "probe_failed", "deleted"}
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

VOD_SEGMENT_TERMINAL_STATES: Final[frozenset[str]] = frozenset(
    {"skipped_budget", "skipped_duplicate", "failed_retryable", "failed_final"}
)


@dataclass(frozen=True, slots=True)
class ReplayAssetTransition:
    from_state: str
    to_state: str
    allowed: bool
    terminal_from_state: bool


class ReplayAssetStateTransitionError(ValueError):
    def __init__(self, transition: ReplayAssetTransition) -> None:
        super().__init__(
            f"invalid replay asset transition {transition.from_state!r} -> {transition.to_state!r}"
        )
        self.transition = transition


def describe_replay_asset_transition(from_state: str, to_state: str) -> ReplayAssetTransition:
    _assert_known_replay_asset_state(from_state)
    _assert_known_replay_asset_state(to_state)
    allowed = to_state in REPLAY_ASSET_TRANSITIONS[from_state]
    return ReplayAssetTransition(
        from_state=from_state,
        to_state=to_state,
        allowed=allowed,
        terminal_from_state=from_state in REPLAY_ASSET_TERMINAL_STATES,
    )


def assert_replay_asset_transition(from_state: str, to_state: str) -> ReplayAssetTransition:
    transition = describe_replay_asset_transition(from_state, to_state)
    if not transition.allowed:
        raise ReplayAssetStateTransitionError(transition)
    return transition


def _assert_known_replay_asset_state(state: str) -> None:
    if state not in REPLAY_ASSET_STATES:
        allowed_states = ", ".join(REPLAY_ASSET_STATES)
        raise ValueError(f"unknown replay asset state {state!r}; expected one of {allowed_states}")
