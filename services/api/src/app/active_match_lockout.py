from dataclasses import dataclass
from typing import Final, Literal

from fastapi import HTTPException, status

SourceSessionState = Literal[
    "created",
    "ingesting",
    "capturing_in_game",
    "active",
    "unfinalized",
    "match_ended_pending_upload",
    "uploading_post_game",
    "post_game_eligible",
    "processing",
    "published",
]

PostGameEligibleState = Literal["post_game_eligible", "processing", "published"]

POST_GAME_RETRIEVABLE_STATES: Final[tuple[PostGameEligibleState, ...]] = (
    "post_game_eligible",
    "processing",
    "published",
)

COACHING_CAPABLE_OPERATIONS: Final[tuple[str, ...]] = (
    "report_generation",
    "coach_card_rendering",
    "evidence_drawer",
    "vod_replay_analysis_scheduling",
    "chat_retrieval",
    "current_habit_mutation",
    "memory_promotion",
    "share_export",
    "model_context_assembly",
)

ACTIVE_OPERATIONAL_STATUS_ONLY_STATES: Final[tuple[str, ...]] = (
    "capturing_in_game",
    "active",
)


@dataclass(frozen=True, slots=True)
class ActiveMatchLockoutViolation:
    error_code: str
    reason: str
    blocked_operation: str
    source_session_state: str | None

    def as_error_detail(self) -> dict[str, str | None]:
        return {
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_operation": self.blocked_operation,
            "source_session_state": self.source_session_state,
        }

    def as_quality_check_row(self, check_id: str = "T-L0-CC-035") -> dict[str, str | None]:
        return {
            "check_id": check_id,
            "status": "blocked",
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_operation": self.blocked_operation,
            "source_session_state": self.source_session_state,
        }


class ActiveMatchLockoutError(ValueError):
    def __init__(self, violation: ActiveMatchLockoutViolation) -> None:
        super().__init__(violation.reason)
        self.violation = violation


def _normalized_state(source_session_state: str | None) -> str | None:
    if source_session_state is None:
        return None
    stripped = source_session_state.strip()
    if not stripped:
        return None
    return stripped


def assert_post_game_source_session(
    source_session_state: str | None,
    *,
    operation: str,
) -> PostGameEligibleState:
    state = _normalized_state(source_session_state)
    if state not in POST_GAME_RETRIEVABLE_STATES:
        raise ActiveMatchLockoutError(
            ActiveMatchLockoutViolation(
                error_code="not_yet_post_game",
                reason=f"{operation} requires a finalized post-game source session",
                blocked_operation=operation,
                source_session_state=state,
            )
        )
    return state


def build_post_game_retrieval_filters() -> dict[str, tuple[PostGameEligibleState, ...] | bool]:
    return {
        "source_session_states": POST_GAME_RETRIEVABLE_STATES,
        "exclude_active_or_unfinalized": True,
    }


def is_operational_capture_status_allowed(source_session_state: str | None) -> bool:
    state = _normalized_state(source_session_state)
    return state in ACTIVE_OPERATIONAL_STATUS_ONLY_STATES


def post_game_http_exception(exc: ActiveMatchLockoutError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=exc.violation.as_error_detail(),
    )
