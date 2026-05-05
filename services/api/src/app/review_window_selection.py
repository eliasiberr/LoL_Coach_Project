"""Selected review-window contract for L3A VOD processing."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import StrEnum
from hashlib import sha256
from typing import Final

from app.active_match_lockout import (
    ActiveMatchLockoutError,
    assert_post_game_source_session,
)
from app.tenant import TenantScope

SELECTED_WINDOW_REVIEW_SCOPE: Final[str] = "selected_window"
MAX_REVIEW_WINDOW_CANDIDATES: Final[int] = 3

CANONICAL_SUPPORT_LABELS: Final[frozenset[str]] = frozenset(
    {
        "vod_confirmed",
        "timeline_supported",
        "local_log_supported",
        "stat_inferred",
        "knowledge_based",
        "limited_data",
    }
)


class ReviewWindowSelectionSource(StrEnum):
    SYSTEM_RECOMMENDED = "system_recommended"
    USER_SELECTED_FROM_CANDIDATE_SET = "user_selected_from_candidate_set"


class ReviewWindowSelectionContractError(ValueError):
    def __init__(
        self,
        *,
        error_code: str,
        reason: str,
        blocked_resource: str,
    ) -> None:
        super().__init__(reason)
        self.error_code = error_code
        self.reason = reason
        self.blocked_resource = blocked_resource

    def as_error_detail(self) -> dict[str, str]:
        return {
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_resource": self.blocked_resource,
        }


@dataclass(frozen=True, slots=True)
class ReviewWindowCandidate:
    review_window_id: str
    tenant_id: str
    user_id: str
    source_session_id: str
    match_id: str
    start_ms: int
    end_ms: int
    selection_reason: str
    support_label: str
    evidence_scope: str
    primary_evidence_item_id: str
    priority: int
    status: str = "candidate"

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ReviewWindowSelectionContract:
    tenant_id: str
    user_id: str
    source_session_id: str
    review_scope: str
    selected_review_window_id: str
    match_id: str
    start_ms: int
    end_ms: int
    selection_reason: str
    selection_source: ReviewWindowSelectionSource
    candidate_count: int
    max_candidate_count: int
    review_window_set_digest: str
    selected_candidate: ReviewWindowCandidate
    render_window_count: int = 1
    full_game_rendering_allowed: bool = False
    native_capture_allowed: bool = False
    post_game_only: bool = True
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
            "source_session_id": self.source_session_id,
            "review_scope": self.review_scope,
            "selected_review_window_id": self.selected_review_window_id,
            "match_id": self.match_id,
            "start_ms": self.start_ms,
            "end_ms": self.end_ms,
            "selection_reason": self.selection_reason,
            "selection_source": self.selection_source.value,
            "candidate_count": self.candidate_count,
            "max_candidate_count": self.max_candidate_count,
            "review_window_set_digest": self.review_window_set_digest,
            "selected_candidate": self.selected_candidate.as_dict(),
            "render_window_count": self.render_window_count,
            "full_game_rendering_allowed": self.full_game_rendering_allowed,
            "native_capture_allowed": self.native_capture_allowed,
            "post_game_only": self.post_game_only,
            "secrets_exposed": self.secrets_exposed,
        }


def select_review_window_for_vod_processing(
    *,
    scope: TenantScope,
    source_session_id: str,
    source_session_state: str,
    candidates: list[ReviewWindowCandidate] | tuple[ReviewWindowCandidate, ...],
    requested_review_window_id: str | None = None,
    requested_review_scope: str = SELECTED_WINDOW_REVIEW_SCOPE,
    full_game_rendering_requested: bool = False,
    native_capture_requested: bool = False,
    max_candidate_count: int = MAX_REVIEW_WINDOW_CANDIDATES,
) -> ReviewWindowSelectionContract:
    try:
        assert_post_game_source_session(
            source_session_state,
            operation="vod_replay_analysis_scheduling",
        )
    except ActiveMatchLockoutError as exc:
        raise ReviewWindowSelectionContractError(
            error_code=exc.violation.error_code,
            reason=exc.violation.reason,
            blocked_resource=exc.violation.blocked_operation,
        ) from exc

    normalized_source_session_id = source_session_id.strip()
    if not normalized_source_session_id:
        raise ReviewWindowSelectionContractError(
            error_code="source_session_required",
            reason="review-window selection requires a source session",
            blocked_resource="source_session_id",
        )
    if requested_review_scope != SELECTED_WINDOW_REVIEW_SCOPE:
        raise ReviewWindowSelectionContractError(
            error_code="selected_window_scope_required",
            reason="VOD processing can only be planned for one selected review window",
            blocked_resource="review_scope",
        )
    if full_game_rendering_requested:
        raise ReviewWindowSelectionContractError(
            error_code="full_game_rendering_forbidden",
            reason="L3A review-window selection must not request full-game rendering",
            blocked_resource="full_game_rendering",
        )
    if native_capture_requested:
        raise ReviewWindowSelectionContractError(
            error_code="native_capture_forbidden",
            reason="L3A review-window selection must not request native capture",
            blocked_resource="native_capture",
        )
    if not candidates:
        raise ReviewWindowSelectionContractError(
            error_code="review_window_candidate_required",
            reason="at least one reviewed-moment candidate is required",
            blocked_resource="review_window_candidates",
        )
    if len(candidates) > max_candidate_count:
        raise ReviewWindowSelectionContractError(
            error_code="tiny_candidate_set_required",
            reason="VOD selection must choose from the tiny reviewed-moment candidate set",
            blocked_resource="review_window_candidates",
        )

    validated_candidates = _validated_candidates(
        scope=scope,
        source_session_id=normalized_source_session_id,
        candidates=candidates,
    )
    sorted_candidates = tuple(
        sorted(
            validated_candidates,
            key=lambda candidate: (
                -candidate.priority,
                candidate.start_ms,
                candidate.review_window_id,
            ),
        )
    )

    requested_id = _optional_non_empty(requested_review_window_id)
    if requested_id is None:
        selected_candidate = sorted_candidates[0]
        selection_source = ReviewWindowSelectionSource.SYSTEM_RECOMMENDED
    else:
        selected_candidate = next(
            (
                candidate
                for candidate in sorted_candidates
                if candidate.review_window_id == requested_id
            ),
            None,
        )
        if selected_candidate is None:
            raise ReviewWindowSelectionContractError(
                error_code="requested_review_window_not_candidate",
                reason="requested review window must be one of the ranked candidates",
                blocked_resource="requested_review_window_id",
            )
        selection_source = ReviewWindowSelectionSource.USER_SELECTED_FROM_CANDIDATE_SET

    return ReviewWindowSelectionContract(
        tenant_id=scope.tenant_id,
        user_id=scope.user_id,
        source_session_id=normalized_source_session_id,
        review_scope=SELECTED_WINDOW_REVIEW_SCOPE,
        selected_review_window_id=selected_candidate.review_window_id,
        match_id=selected_candidate.match_id,
        start_ms=selected_candidate.start_ms,
        end_ms=selected_candidate.end_ms,
        selection_reason=selected_candidate.selection_reason,
        selection_source=selection_source,
        candidate_count=len(sorted_candidates),
        max_candidate_count=max_candidate_count,
        review_window_set_digest=_review_window_set_digest(
            scope=scope,
            source_session_id=normalized_source_session_id,
            candidates=sorted_candidates,
        ),
        selected_candidate=selected_candidate,
    )


def _validated_candidates(
    *,
    scope: TenantScope,
    source_session_id: str,
    candidates: list[ReviewWindowCandidate] | tuple[ReviewWindowCandidate, ...],
) -> tuple[ReviewWindowCandidate, ...]:
    validated: list[ReviewWindowCandidate] = []
    for candidate in candidates:
        if (
            candidate.tenant_id != scope.tenant_id
            or candidate.user_id != scope.user_id
            or candidate.source_session_id != source_session_id
        ):
            raise ReviewWindowSelectionContractError(
                error_code="candidate_scope_violation",
                reason=(
                    "review-window candidates must be filtered by tenant, user, and source "
                    "before ranking"
                ),
                blocked_resource="review_window_candidates",
            )
        if candidate.status != "candidate":
            raise ReviewWindowSelectionContractError(
                error_code="candidate_status_required",
                reason="only candidate review windows may be selected for VOD processing",
                blocked_resource="review_window_status",
            )
        if not candidate.review_window_id.strip() or not candidate.primary_evidence_item_id.strip():
            raise ReviewWindowSelectionContractError(
                error_code="candidate_primary_evidence_required",
                reason="review-window candidates require a durable primary evidence ref",
                blocked_resource="primary_evidence_item_id",
            )
        if candidate.start_ms < 0 or candidate.end_ms <= candidate.start_ms:
            raise ReviewWindowSelectionContractError(
                error_code="candidate_window_duration_invalid",
                reason="review-window candidates require valid selected-window bounds",
                blocked_resource="review_window_bounds",
            )
        if candidate.support_label not in CANONICAL_SUPPORT_LABELS:
            raise ReviewWindowSelectionContractError(
                error_code="candidate_support_label_invalid",
                reason="review-window candidates must use canonical support labels",
                blocked_resource="support_label",
            )
        if not candidate.selection_reason.strip():
            raise ReviewWindowSelectionContractError(
                error_code="candidate_selection_reason_required",
                reason="review-window candidates require an evidence-backed selection reason",
                blocked_resource="selection_reason",
            )
        validated.append(candidate)
    return tuple(validated)


def _review_window_set_digest(
    *,
    scope: TenantScope,
    source_session_id: str,
    candidates: tuple[ReviewWindowCandidate, ...],
) -> str:
    candidate_tokens = (
        f"{candidate.review_window_id}:{candidate.start_ms}:{candidate.end_ms}:{candidate.priority}"
        for candidate in candidates
    )
    digest = sha256(
        "|".join(
            (
                scope.tenant_id,
                scope.user_id,
                source_session_id,
                *candidate_tokens,
            )
        ).encode("utf-8")
    ).hexdigest()[:24]
    return f"review-window-set-{digest}"


def _optional_non_empty(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None
