"""Layer 9 full-VOD review and manual-preview history gates."""

from __future__ import annotations

from dataclasses import dataclass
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
