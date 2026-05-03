from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Final, Literal

WorkerPostGameEligibleState = Literal["post_game_eligible", "processing", "published"]

WORKER_POST_GAME_RETRIEVABLE_STATES: Final[tuple[WorkerPostGameEligibleState, ...]] = (
    "post_game_eligible",
    "processing",
    "published",
)

WORKER_COACHING_JOB_KINDS: Final[tuple[str, ...]] = (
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


@dataclass(frozen=True, slots=True)
class WorkerActiveMatchViolation:
    error_code: str
    reason: str
    blocked_job_kind: str
    source_session_state: str | None

    def as_quality_check_row(self, check_id: str = "T-L0-CC-035") -> dict[str, str | None]:
        return {
            "check_id": check_id,
            "status": "blocked",
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_job_kind": self.blocked_job_kind,
            "source_session_state": self.source_session_state,
        }


class WorkerActiveMatchLockoutError(ValueError):
    def __init__(self, violation: WorkerActiveMatchViolation) -> None:
        super().__init__(violation.reason)
        self.violation = violation


def _payload_string(payload: Mapping[str, Any], field_name: str) -> str | None:
    value = payload.get(field_name)
    if not isinstance(value, str):
        return None
    stripped = value.strip()
    if not stripped:
        return None
    return stripped


def assert_worker_post_game_job(payload: Mapping[str, Any]) -> WorkerPostGameEligibleState:
    state = _payload_string(payload, "source_session_state")
    job_kind = _payload_string(payload, "job_kind") or "worker_job"
    if state not in WORKER_POST_GAME_RETRIEVABLE_STATES:
        raise WorkerActiveMatchLockoutError(
            WorkerActiveMatchViolation(
                error_code="not_yet_post_game",
                reason=f"{job_kind} requires a finalized post-game source session",
                blocked_job_kind=job_kind,
                source_session_state=state,
            )
        )
    return state


def worker_can_claim_job(payload: Mapping[str, Any]) -> bool:
    try:
        assert_worker_post_game_job(payload)
    except WorkerActiveMatchLockoutError:
        return False
    return True


def build_worker_post_game_retrieval_filters() -> dict[
    str, tuple[WorkerPostGameEligibleState, ...] | bool
]:
    return {
        "source_session_states": WORKER_POST_GAME_RETRIEVABLE_STATES,
        "exclude_active_or_unfinalized": True,
    }
