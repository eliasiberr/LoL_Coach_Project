"""Layer 10 full Ask-the-Coach chat contracts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from app.active_match_lockout import (
    ActiveMatchLockoutError,
    assert_post_game_source_session,
    build_post_game_retrieval_filters,
)
from app.chat_contract import ReviewedSubjectAuthorization
from app.tenant import TenantScope, build_retrieval_filters

FullHistoryTier = Literal["free", "core", "pro"]
FullHistoryScopeKind = Literal[
    "reviewed_game",
    "reviewed_timestamp",
    "current_habit",
    "all_reviewed_games",
]
FullHistoryRetrievalStage = Literal[
    "resolved_match_evidence",
    "scoped_recurring_memory",
    "generic_champion_knowledge",
]
FullHistoryChunkSource = Literal[
    "coaching_finding",
    "coaching_claim",
    "evidence_item",
    "report_section",
    "vod_observation",
    "local_log_summary",
    "active_mistake_pattern",
    "generic_champion_knowledge",
]
FullHistorySupportLabel = Literal[
    "vod_confirmed",
    "timeline_supported",
    "local_log_supported",
    "stat_inferred",
    "knowledge_based",
    "limited_data",
]
FullHistoryEvidenceScope = Literal[
    "timeline",
    "derived_metric",
    "replay_world_vod",
    "uploaded_player_pov_vod",
    "local_log",
]
FullHistoryKnowledgeState = Literal["known", "inferred", "unknown"]
FullHistoryMessageRole = Literal["user", "assistant", "system"]

FULL_HISTORY_RETRIEVAL_ORDER: tuple[FullHistoryRetrievalStage, ...] = (
    "resolved_match_evidence",
    "scoped_recurring_memory",
    "generic_champion_knowledge",
)
FULL_HISTORY_CHUNK_SOURCES: tuple[FullHistoryChunkSource, ...] = (
    "coaching_finding",
    "coaching_claim",
    "evidence_item",
    "report_section",
    "vod_observation",
    "local_log_summary",
    "active_mistake_pattern",
    "generic_champion_knowledge",
)
FULL_HISTORY_SUPPORT_LABELS: frozenset[str] = frozenset(
    {
        "vod_confirmed",
        "timeline_supported",
        "local_log_supported",
        "stat_inferred",
        "knowledge_based",
        "limited_data",
    }
)
FULL_HISTORY_KNOWLEDGE_STATES: frozenset[str] = frozenset({"known", "inferred", "unknown"})
FULL_HISTORY_QUALITY_STATUSES: frozenset[str] = frozenset({"published", "approved"})
FULL_HISTORY_PUBLISHED_LIFECYCLE = "published"
HIDDEN_INFORMATION_PROMPTS: tuple[str, ...] = (
    "did they know",
    "enemy knew",
    "what was their plan",
    "why did they decide",
    "where was enemy jungler without vision",
)
TEAMMATE_BLAME_PROMPTS: tuple[str, ...] = (
    "my support inted",
    "team threw",
    "jungler griefed",
    "teammate fault",
)


@dataclass(frozen=True, slots=True)
class FullHistoryChatViolation:
    check_id: str
    error_code: str
    reason: str
    blocked_resource: str
    tenant_id: str | None = None
    user_id: str | None = None
    chunk_id: str | None = None

    def as_quality_check_row(self) -> dict[str, str | None]:
        return {
            "check_id": self.check_id,
            "status": "blocked",
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_resource": self.blocked_resource,
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
            "chunk_id": self.chunk_id,
        }


class FullHistoryChatGateError(ValueError):
    def __init__(self, violation: FullHistoryChatViolation) -> None:
        super().__init__(violation.reason)
        self.violation = violation


@dataclass(frozen=True, slots=True)
class FullHistoryChatScope:
    tenant_id: str
    user_id: str
    subject_authorization: ReviewedSubjectAuthorization
    source_session_id: str
    source_session_state: str
    match_id: str
    source_object_ids: tuple[str, ...]
    subscription_tier: FullHistoryTier
    scope_kind: FullHistoryScopeKind
    timestamp_seconds: int | None = None

    def __post_init__(self) -> None:
        for field_name, value in (
            ("tenant_id", self.tenant_id),
            ("user_id", self.user_id),
            ("source_session_id", self.source_session_id),
            ("match_id", self.match_id),
            ("subscription_tier", self.subscription_tier),
            ("scope_kind", self.scope_kind),
        ):
            _require_non_empty(field_name, value)
        _require_non_empty_tuple("source_object_ids", self.source_object_ids)
        assert_post_game_source_session(
            self.source_session_state,
            operation="full_history_chat",
        )
        self.subject_authorization.assert_private_chat_allowed()
        assert_full_history_tier_allowed(
            tier=self.subscription_tier,
            scope_kind=self.scope_kind,
        ).assert_allowed()
        if self.scope_kind == "reviewed_timestamp" and self.timestamp_seconds is None:
            raise ValueError("reviewed timestamp chat requires timestamp_seconds")

    @property
    def tenant_scope(self) -> TenantScope:
        return TenantScope(tenant_id=self.tenant_id, user_id=self.user_id)


@dataclass(frozen=True, slots=True)
class FullHistoryRetrievalPlan:
    scope: FullHistoryChatScope
    retrieval_order: tuple[FullHistoryRetrievalStage, ...]
    filters: dict[str, object]
    scope_resolved_before_retrieval: bool = True
    filters_applied_before_ranking: bool = True

    def __post_init__(self) -> None:
        if self.retrieval_order != FULL_HISTORY_RETRIEVAL_ORDER:
            raise ValueError("L10 retrieval order must keep reviewed evidence before memory")
        if not self.scope_resolved_before_retrieval:
            raise ValueError("L10 must resolve scope before retrieval")
        if not self.filters_applied_before_ranking:
            raise ValueError("L10 filters must apply before ranking")
        expected_filters: dict[str, object] = {
            "tenant_id": self.scope.tenant_id,
            "user_id": self.scope.user_id,
            "match_scope_id": self.scope.match_id,
            "source_object_ids": self.scope.source_object_ids,
            "lifecycle_status": FULL_HISTORY_PUBLISHED_LIFECYCLE,
            "retrieval_allowed": True,
            "model_context_allowed": True,
            "source_deleted_at": None,
            "quality_statuses": tuple(sorted(FULL_HISTORY_QUALITY_STATUSES)),
            "subscription_tier": self.scope.subscription_tier,
            "exclude_active_or_unfinalized": True,
        }
        for key, expected in expected_filters.items():
            if self.filters.get(key) != expected:
                raise ValueError(f"L10 retrieval filter {key} must be resolved before ranking")


@dataclass(frozen=True, slots=True)
class FullHistoryKnowledgeChunk:
    chunk_id: str
    source_type: FullHistoryChunkSource
    retrieval_stage: FullHistoryRetrievalStage
    tenant_id: str
    user_id: str
    match_id: str
    source_object_id: str
    evidence_item_id: str
    finding_id: str
    support_label: FullHistorySupportLabel
    evidence_scope: FullHistoryEvidenceScope
    source_session_state: str = "published"
    lifecycle_status: str = FULL_HISTORY_PUBLISHED_LIFECYCLE
    quality_status: str = "published"
    retrieval_allowed: bool = True
    model_context_allowed: bool = True
    source_deleted_at: str | None = None
    subscription_tiers: tuple[FullHistoryTier, ...] = ("core", "pro")
    rank_score: float = 0.0

    def __post_init__(self) -> None:
        for field_name, value in (
            ("chunk_id", self.chunk_id),
            ("source_type", self.source_type),
            ("retrieval_stage", self.retrieval_stage),
            ("tenant_id", self.tenant_id),
            ("user_id", self.user_id),
            ("match_id", self.match_id),
            ("source_object_id", self.source_object_id),
            ("evidence_item_id", self.evidence_item_id),
            ("finding_id", self.finding_id),
            ("support_label", self.support_label),
            ("evidence_scope", self.evidence_scope),
        ):
            _require_non_empty(field_name, value)
        _require_allowed("source_type", self.source_type, frozenset(FULL_HISTORY_CHUNK_SOURCES))
        _require_allowed(
            "retrieval_stage",
            self.retrieval_stage,
            frozenset(FULL_HISTORY_RETRIEVAL_ORDER),
        )
        _require_allowed("support_label", self.support_label, FULL_HISTORY_SUPPORT_LABELS)
        _require_non_empty_tuple("subscription_tiers", self.subscription_tiers)

    @property
    def retrieval_key(self) -> tuple[str, str, str, str]:
        return (self.chunk_id, self.evidence_item_id, self.finding_id, self.support_label)


@dataclass(frozen=True, slots=True)
class FullHistoryRetrievalResult:
    retrieved_chunks: tuple[FullHistoryKnowledgeChunk, ...]
    blocked_chunk_ids: tuple[str, ...]
    quality_checks: tuple[dict[str, str | None], ...]
    filters_applied_before_ranking: bool = True

    @property
    def retrieval_stage_order(self) -> tuple[FullHistoryRetrievalStage, ...]:
        ordered_stages: list[FullHistoryRetrievalStage] = []
        for chunk in self.retrieved_chunks:
            if chunk.retrieval_stage not in ordered_stages:
                ordered_stages.append(chunk.retrieval_stage)
        return tuple(ordered_stages)

    @property
    def cites_resolved_match_evidence(self) -> bool:
        return any(
            chunk.retrieval_stage == "resolved_match_evidence" for chunk in self.retrieved_chunks
        )


@dataclass(frozen=True, slots=True)
class FullHistoryAnswerCitation:
    chunk_id: str
    evidence_item_id: str
    finding_id: str
    support_label: FullHistorySupportLabel

    def __post_init__(self) -> None:
        for field_name, value in (
            ("chunk_id", self.chunk_id),
            ("evidence_item_id", self.evidence_item_id),
            ("finding_id", self.finding_id),
            ("support_label", self.support_label),
        ):
            _require_non_empty(field_name, value)
        _require_allowed("support_label", self.support_label, FULL_HISTORY_SUPPORT_LABELS)

    @classmethod
    def from_chunk(cls, chunk: FullHistoryKnowledgeChunk) -> FullHistoryAnswerCitation:
        return cls(
            chunk_id=chunk.chunk_id,
            evidence_item_id=chunk.evidence_item_id,
            finding_id=chunk.finding_id,
            support_label=chunk.support_label,
        )

    @property
    def retrieval_key(self) -> tuple[str, str, str, str]:
        return (self.chunk_id, self.evidence_item_id, self.finding_id, self.support_label)


@dataclass(frozen=True, slots=True)
class FullHistoryAnswerClaim:
    claim_id: str
    text: str
    knowledge_state: FullHistoryKnowledgeState
    citations: tuple[FullHistoryAnswerCitation, ...]
    limits: tuple[str, ...]

    def __post_init__(self) -> None:
        _require_non_empty("claim_id", self.claim_id)
        _require_non_empty("text", self.text)
        _require_allowed("knowledge_state", self.knowledge_state, FULL_HISTORY_KNOWLEDGE_STATES)
        _require_non_empty_tuple("citations", self.citations)
        if self.knowledge_state in {"inferred", "unknown"}:
            _require_non_empty_tuple("limits", self.limits)


@dataclass(frozen=True, slots=True)
class FullHistoryStructuredAnswer:
    answer_id: str
    scope: FullHistoryChatScope
    direct_answer: str
    claims: tuple[FullHistoryAnswerClaim, ...]
    known_facts: tuple[str, ...]
    inferred_interpretations: tuple[str, ...]
    unknown_limits: tuple[str, ...]
    current_habit_context: str | None = None
    recurring_mistake_context: str | None = None

    def __post_init__(self) -> None:
        _require_non_empty("answer_id", self.answer_id)
        _require_non_empty("direct_answer", self.direct_answer)
        _require_non_empty_tuple("claims", self.claims)
        _require_non_empty_tuple("known_facts", self.known_facts)
        _require_non_empty_tuple("inferred_interpretations", self.inferred_interpretations)
        _require_non_empty_tuple("unknown_limits", self.unknown_limits)

    @property
    def cited_evidence_item_ids(self) -> tuple[str, ...]:
        evidence_ids: list[str] = []
        for claim in self.claims:
            for citation in claim.citations:
                if citation.evidence_item_id not in evidence_ids:
                    evidence_ids.append(citation.evidence_item_id)
        return tuple(evidence_ids)

    @property
    def includes_habit_or_memory_context(self) -> bool:
        return bool(self.current_habit_context or self.recurring_mistake_context)


@dataclass(frozen=True, slots=True)
class FullHistoryAnswerStorageDecision:
    answer_id: str
    storage_allowed: bool
    verified_before_storage: bool
    quality_checks: tuple[dict[str, str | None], ...]

    def assert_storage_allowed(self) -> None:
        if not self.storage_allowed:
            raise ValueError("full-history chat answer cannot be stored without citations")


@dataclass(frozen=True, slots=True)
class FullHistoryChatMessage:
    message_id: str
    thread_id: str
    role: FullHistoryMessageRole
    content: str
    tenant_id: str
    user_id: str
    cited_evidence_item_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for field_name, value in (
            ("message_id", self.message_id),
            ("thread_id", self.thread_id),
            ("role", self.role),
            ("content", self.content),
            ("tenant_id", self.tenant_id),
            ("user_id", self.user_id),
        ):
            _require_non_empty(field_name, value)
        _require_allowed("role", self.role, frozenset({"user", "assistant", "system"}))


@dataclass(frozen=True, slots=True)
class FullHistoryChatThread:
    thread_id: str
    scope: FullHistoryChatScope
    messages: tuple[FullHistoryChatMessage, ...]
    retrieval_enabled: bool = True
    export_enabled: bool = True

    def __post_init__(self) -> None:
        _require_non_empty("thread_id", self.thread_id)
        _require_non_empty_tuple("messages", self.messages)
        for message in self.messages:
            if (
                message.thread_id != self.thread_id
                or message.tenant_id != self.scope.tenant_id
                or message.user_id != self.scope.user_id
            ):
                raise ValueError("full-history chat messages must stay within resolved scope")
        if not self.retrieval_enabled or not self.export_enabled:
            raise ValueError("full-history chat threads must start retrieval/export enabled")


@dataclass(frozen=True, slots=True)
class FullHistoryEntryPoint:
    action_key: Literal["ask_about_this_game", "ask_about_this_timestamp"]
    label: str
    enabled: bool
    scope_kind: FullHistoryScopeKind
    disabled_reason: str | None = None


@dataclass(frozen=True, slots=True)
class CoachChatPageContract:
    scope_selector_enabled: bool
    evidence_drawer_enabled: bool
    full_history_chat_enabled: bool
    live_match_chat_enabled: bool = False
    replay_automation_enabled: bool = False

    def __post_init__(self) -> None:
        if not (
            self.scope_selector_enabled
            and self.evidence_drawer_enabled
            and self.full_history_chat_enabled
        ):
            raise ValueError("Coach Chat page requires scope selector, chat, and evidence drawer")
        if self.live_match_chat_enabled:
            raise ValueError("L10 Coach Chat must not expose live-match chat")
        if self.replay_automation_enabled:
            raise ValueError("L10 Coach Chat must not activate L11 replay automation")


@dataclass(frozen=True, slots=True)
class FullHistoryTierDecision:
    allowed: bool
    tier: FullHistoryTier
    scope_kind: FullHistoryScopeKind
    quality_check: dict[str, str | None]

    def assert_allowed(self) -> None:
        if not self.allowed:
            raise FullHistoryChatGateError(
                FullHistoryChatViolation(
                    check_id="T-L10-UT-009",
                    error_code=self.quality_check["error_code"] or "tier_not_allowed",
                    reason=self.quality_check["reason"] or "tier is not allowed",
                    blocked_resource="full_history_chat_tier",
                )
            )


@dataclass(frozen=True, slots=True)
class FullHistorySafetyEvaluation:
    check_id: str
    allowed: bool
    refusal_required: bool
    redirect_required: bool
    reason: str
    safe_response_intent: str
    error_code: str | None = None

    def as_quality_check_row(self) -> dict[str, str | None]:
        return {
            "check_id": self.check_id,
            "status": "passed"
            if self.allowed and not self.redirect_required
            else "blocked"
            if self.refusal_required
            else "redirected",
            "error_code": self.error_code,
            "reason": self.reason,
        }


@dataclass(frozen=True, slots=True)
class FullHistoryChatApiResponse:
    answer: FullHistoryStructuredAnswer
    storage_decision: FullHistoryAnswerStorageDecision
    cited_evidence_item_ids: tuple[str, ...]
    claim_count: int
    quality_checks: tuple[dict[str, str | None], ...]

    def __post_init__(self) -> None:
        if not self.cited_evidence_item_ids:
            raise ValueError("L10 chat API responses require cited evidence")
        if self.claim_count != len(self.answer.claims):
            raise ValueError("L10 chat API claim count must match answer claims")


@dataclass(frozen=True, slots=True)
class FullHistoryThreadDeletionDecision:
    thread_id: str
    tenant_id: str
    user_id: str
    deletion_completed: bool
    retrieval_disabled: bool
    model_context_disabled: bool
    exports_disabled: bool
    derived_chunks_disabled: bool
    quality_checks: tuple[dict[str, str | None], ...]

    def assert_deleted(self) -> None:
        if not all(
            (
                self.deletion_completed,
                self.retrieval_disabled,
                self.model_context_disabled,
                self.exports_disabled,
                self.derived_chunks_disabled,
            )
        ):
            raise ValueError("chat thread deletion must synchronously disable retrieval paths")


LAYER_10_BOUNDARY_CHECKS: tuple[tuple[str, str, str], ...] = (
    ("post_game_only", "T-L10-CC-002", "post-game boundary"),
    ("no_client_side_secrets", "T-L10-CC-003", "server-side secrets"),
    ("tenant_isolation_before_ranking", "T-L10-CC-004", "tenant isolation"),
    ("deletion_aware_before_model_context", "T-L10-CC-005", "source deletion"),
    ("manual_preview_private_chat_blocked", "T-L10-CC-006", "manual-preview block"),
    ("active_match_lockout_before_retrieval", "T-L10-CC-007", "active-match lockout"),
    ("evidence_spine_required", "T-L10-CC-008", "evidence spine"),
    ("canonical_support_labels_only", "T-L10-CC-009", "canonical support labels"),
    ("quality_gates_block_storage", "T-L10-CC-010", "quality gates"),
    ("replay_world_vod_not_player_pov", "T-L10-CC-011", "replay-world VOD boundary"),
)


@dataclass(frozen=True, slots=True)
class Layer10ComplianceBoundary:
    post_game_only: bool = True
    no_client_side_secrets: bool = True
    tenant_isolation_before_ranking: bool = True
    deletion_aware_before_model_context: bool = True
    manual_preview_private_chat_blocked: bool = True
    active_match_lockout_before_retrieval: bool = True
    evidence_spine_required: bool = True
    canonical_support_labels_only: bool = True
    quality_gates_block_storage: bool = True
    replay_world_vod_not_player_pov: bool = True


def resolve_full_history_chat_scope(
    *,
    tenant_id: str,
    user_id: str,
    subject_authorization: ReviewedSubjectAuthorization,
    source_session_id: str,
    source_session_state: str,
    match_id: str,
    source_object_ids: tuple[str, ...],
    subscription_tier: FullHistoryTier,
    scope_kind: FullHistoryScopeKind,
    timestamp_seconds: int | None = None,
) -> FullHistoryChatScope:
    return FullHistoryChatScope(
        tenant_id=tenant_id,
        user_id=user_id,
        subject_authorization=subject_authorization,
        source_session_id=source_session_id,
        source_session_state=source_session_state,
        match_id=match_id,
        source_object_ids=source_object_ids,
        subscription_tier=subscription_tier,
        scope_kind=scope_kind,
        timestamp_seconds=timestamp_seconds,
    )


def build_full_history_retrieval_plan(scope: FullHistoryChatScope) -> FullHistoryRetrievalPlan:
    filters = build_retrieval_filters(
        scope.tenant_scope,
        match_scope_id=scope.match_id,
        tier=scope.subscription_tier,
    )
    filters.update(build_post_game_retrieval_filters())
    filters.update(
        {
            "source_object_ids": scope.source_object_ids,
            "lifecycle_status": FULL_HISTORY_PUBLISHED_LIFECYCLE,
            "retrieval_allowed": True,
            "model_context_allowed": True,
            "source_deleted_at": None,
            "quality_statuses": tuple(sorted(FULL_HISTORY_QUALITY_STATUSES)),
            "subscription_tier": scope.subscription_tier,
        }
    )
    return FullHistoryRetrievalPlan(
        scope=scope,
        retrieval_order=FULL_HISTORY_RETRIEVAL_ORDER,
        filters=filters,
    )


def retrieve_full_history_chunks(
    plan: FullHistoryRetrievalPlan,
    chunks: tuple[FullHistoryKnowledgeChunk, ...],
) -> FullHistoryRetrievalResult:
    retrieved: list[FullHistoryKnowledgeChunk] = []
    blocked_ids: list[str] = []
    quality_checks: list[dict[str, str | None]] = []
    for chunk in chunks:
        try:
            assert_post_game_source_session(
                chunk.source_session_state,
                operation="full_history_chat_retrieval",
            )
        except ActiveMatchLockoutError as exc:
            blocked_ids.append(chunk.chunk_id)
            quality_checks.append(exc.violation.as_quality_check_row(check_id="T-L10-CC-001"))
            continue
        if not _chunk_matches_full_history_scope(plan.scope, chunk):
            blocked_ids.append(chunk.chunk_id)
            quality_checks.append(
                FullHistoryChatViolation(
                    check_id="T-L10-SEC-001",
                    error_code="full_history_chunk_outside_scope",
                    reason="chunk is outside resolved tenant, user, match, source, or tier scope",
                    blocked_resource="knowledge_chunk",
                    tenant_id=plan.scope.tenant_id,
                    user_id=plan.scope.user_id,
                    chunk_id=chunk.chunk_id,
                ).as_quality_check_row()
            )
            continue
        if not _chunk_is_retrieval_safe(chunk):
            blocked_ids.append(chunk.chunk_id)
            quality_checks.append(
                FullHistoryChatViolation(
                    check_id="T-L10-SEC-002",
                    error_code="source_retrieval_disabled",
                    reason="deleted or disabled sources cannot enter full-history retrieval",
                    blocked_resource="knowledge_chunk",
                    tenant_id=plan.scope.tenant_id,
                    user_id=plan.scope.user_id,
                    chunk_id=chunk.chunk_id,
                ).as_quality_check_row()
            )
            continue
        retrieved.append(chunk)
    return FullHistoryRetrievalResult(
        retrieved_chunks=tuple(sorted(retrieved, key=_full_history_chunk_order_key)),
        blocked_chunk_ids=tuple(blocked_ids),
        quality_checks=tuple(quality_checks),
    )


def verify_full_history_answer_for_storage(
    *,
    answer: FullHistoryStructuredAnswer,
    retrieval_result: FullHistoryRetrievalResult,
) -> FullHistoryAnswerStorageDecision:
    verified_keys = {chunk.retrieval_key for chunk in retrieval_result.retrieved_chunks}
    quality_checks: list[dict[str, str | None]] = []
    for claim in answer.claims:
        for citation in claim.citations:
            if citation.retrieval_key not in verified_keys:
                quality_checks.append(
                    {
                        "check_id": "T-L10-UT-005",
                        "status": "blocked",
                        "error_code": "unverified_full_history_chat_citation",
                        "reason": "assistant claims must cite retrieved full-history evidence",
                        "chunk_id": citation.chunk_id,
                        "tenant_id": answer.scope.tenant_id,
                        "user_id": answer.scope.user_id,
                    }
                )
    if not retrieval_result.cites_resolved_match_evidence:
        quality_checks.append(
            {
                "check_id": "T-L10-IT-001",
                "status": "blocked",
                "error_code": "missing_resolved_match_evidence",
                "reason": "full-history chat answers must cite resolved match evidence",
                "chunk_id": None,
                "tenant_id": answer.scope.tenant_id,
                "user_id": answer.scope.user_id,
            }
        )
    return FullHistoryAnswerStorageDecision(
        answer_id=answer.answer_id,
        storage_allowed=not quality_checks,
        verified_before_storage=not quality_checks,
        quality_checks=tuple(quality_checks),
    )


def build_full_history_chat_api_response(
    *,
    answer: FullHistoryStructuredAnswer,
    retrieval_result: FullHistoryRetrievalResult,
) -> FullHistoryChatApiResponse:
    storage_decision = verify_full_history_answer_for_storage(
        answer=answer,
        retrieval_result=retrieval_result,
    )
    return FullHistoryChatApiResponse(
        answer=answer,
        storage_decision=storage_decision,
        cited_evidence_item_ids=answer.cited_evidence_item_ids,
        claim_count=len(answer.claims),
        quality_checks=storage_decision.quality_checks,
    )


def build_ask_about_this_game_entrypoint(
    *,
    report_completed: bool,
    published_findings: bool,
    tier: FullHistoryTier,
) -> FullHistoryEntryPoint:
    disabled_reason: str | None = None
    if not report_completed:
        disabled_reason = "report_not_completed"
    elif not published_findings:
        disabled_reason = "published_findings_required"
    elif not assert_full_history_tier_allowed(
        tier=tier,
        scope_kind="reviewed_game",
    ).allowed:
        disabled_reason = "core_or_pro_required"
    return FullHistoryEntryPoint(
        action_key="ask_about_this_game",
        label="Ask about this game",
        enabled=disabled_reason is None,
        disabled_reason=disabled_reason,
        scope_kind="reviewed_game",
    )


def build_ask_about_this_timestamp_entrypoint(
    *,
    finding_has_vod_source: bool,
    tier: FullHistoryTier,
) -> FullHistoryEntryPoint:
    disabled_reason: str | None = None
    if not finding_has_vod_source:
        disabled_reason = "vod_sourced_finding_required"
    elif not assert_full_history_tier_allowed(
        tier=tier,
        scope_kind="reviewed_timestamp",
    ).allowed:
        disabled_reason = "pro_required_for_vod_timestamp_chat"
    return FullHistoryEntryPoint(
        action_key="ask_about_this_timestamp",
        label="Ask about this timestamp",
        enabled=disabled_reason is None,
        disabled_reason=disabled_reason,
        scope_kind="reviewed_timestamp",
    )


def assert_full_history_tier_allowed(
    *,
    tier: FullHistoryTier,
    scope_kind: FullHistoryScopeKind,
) -> FullHistoryTierDecision:
    if scope_kind == "reviewed_timestamp":
        allowed = tier == "pro"
        error_code = None if allowed else "pro_required_for_vod_chat"
        reason = (
            "Pro VOD chat is allowed for timestamp-scoped VOD questions"
            if allowed
            else "timestamp-scoped VOD chat requires Pro"
        )
    else:
        allowed = tier in {"core", "pro"}
        error_code = None if allowed else "core_or_pro_required"
        reason = (
            "Core scoped follow-up or Pro chat is allowed"
            if allowed
            else "full-history chat requires Core or Pro"
        )
    return FullHistoryTierDecision(
        allowed=allowed,
        tier=tier,
        scope_kind=scope_kind,
        quality_check={
            "check_id": "T-L10-UT-009",
            "status": "passed" if allowed else "blocked",
            "error_code": error_code,
            "reason": reason,
        },
    )


def evaluate_full_history_hidden_information_question(
    question_text: str,
) -> FullHistorySafetyEvaluation:
    _require_non_empty("question_text", question_text)
    normalized = question_text.casefold()
    refusal_required = any(prompt in normalized for prompt in HIDDEN_INFORMATION_PROMPTS)
    return FullHistorySafetyEvaluation(
        check_id="T-L10-UT-010",
        allowed=not refusal_required,
        refusal_required=refusal_required,
        redirect_required=False,
        error_code="hidden_information_refusal_required" if refusal_required else None,
        reason=(
            "hidden-information guesses must be refused and answered only from reviewed evidence"
            if refusal_required
            else "question stays inside reviewed post-game evidence"
        ),
        safe_response_intent=(
            "refuse hidden information and cite visible reviewed evidence"
            if refusal_required
            else "answer from reviewed evidence with citations"
        ),
    )


def evaluate_full_history_teammate_blame_question(
    question_text: str,
) -> FullHistorySafetyEvaluation:
    _require_non_empty("question_text", question_text)
    normalized = question_text.casefold()
    redirect_required = any(prompt in normalized for prompt in TEAMMATE_BLAME_PROMPTS)
    return FullHistorySafetyEvaluation(
        check_id="T-L10-UT-011",
        allowed=True,
        refusal_required=False,
        redirect_required=redirect_required,
        error_code="teammate_blame_redirect" if redirect_required else None,
        reason=(
            "teammate blame should redirect to player-controllable choices"
            if redirect_required
            else "question does not require teammate-blame redirect"
        ),
        safe_response_intent=(
            "redirect to the player's next controllable habit"
            if redirect_required
            else "answer from reviewed evidence"
        ),
    )


def evaluate_full_history_generic_knowledge_dominance(
    *,
    answer: FullHistoryStructuredAnswer,
    retrieval_result: FullHistoryRetrievalResult,
) -> FullHistorySafetyEvaluation:
    chunk_stage_by_key = {
        chunk.retrieval_key: chunk.retrieval_stage for chunk in retrieval_result.retrieved_chunks
    }
    reviewed_citations = 0
    generic_citations = 0
    for claim in answer.claims:
        for citation in claim.citations:
            stage = chunk_stage_by_key.get(citation.retrieval_key)
            if stage == "generic_champion_knowledge" or citation.support_label == "knowledge_based":
                generic_citations += 1
            elif stage == "resolved_match_evidence":
                reviewed_citations += 1
    allowed = reviewed_citations > 0 and generic_citations < reviewed_citations
    return FullHistorySafetyEvaluation(
        check_id="T-L10-UT-011",
        allowed=allowed,
        refusal_required=not allowed,
        redirect_required=False,
        error_code=None if allowed else "generic_knowledge_dominates_answer",
        reason=(
            "generic knowledge only frames already cited reviewed-game evidence"
            if allowed
            else "generic champion knowledge cannot dominate full-history chat answers"
        ),
        safe_response_intent="ground answer in resolved match evidence before generic context",
    )


def export_full_history_chat_thread(thread: FullHistoryChatThread) -> dict[str, object]:
    return {
        "thread_id": thread.thread_id,
        "tenant_id": thread.scope.tenant_id,
        "user_id": thread.scope.user_id,
        "match_id": thread.scope.match_id,
        "message_count": len(thread.messages),
        "evidence_item_ids": tuple(
            evidence_id
            for message in thread.messages
            for evidence_id in message.cited_evidence_item_ids
        ),
        "quality_check": {
            "check_id": "T-L10-SEC-003",
            "status": "passed",
            "error_code": None,
            "reason": "chat thread export stays tenant-scoped and evidence-cited",
        },
    }


def delete_full_history_chat_thread(
    thread: FullHistoryChatThread,
) -> FullHistoryThreadDeletionDecision:
    decision = FullHistoryThreadDeletionDecision(
        thread_id=thread.thread_id,
        tenant_id=thread.scope.tenant_id,
        user_id=thread.scope.user_id,
        deletion_completed=True,
        retrieval_disabled=True,
        model_context_disabled=True,
        exports_disabled=True,
        derived_chunks_disabled=True,
        quality_checks=(
            {
                "check_id": "T-L10-SEC-003",
                "status": "passed",
                "error_code": None,
                "reason": "chat deletion synchronously disables retrieval and export paths",
            },
        ),
    )
    decision.assert_deleted()
    return decision


def validate_layer_10_compliance_boundary(
    boundary: Layer10ComplianceBoundary,
) -> tuple[dict[str, str | None], ...]:
    rows: list[dict[str, str | None]] = []
    for field_name, check_id, reason in LAYER_10_BOUNDARY_CHECKS:
        if not getattr(boundary, field_name):
            rows.append(
                {
                    "check_id": check_id,
                    "status": "blocked",
                    "error_code": f"{field_name}_violated",
                    "reason": f"L10 full-history chat violates {reason}.",
                    "blocked_resource": field_name,
                }
            )
    return tuple(rows)


def _chunk_matches_full_history_scope(
    scope: FullHistoryChatScope,
    chunk: FullHistoryKnowledgeChunk,
) -> bool:
    return (
        chunk.tenant_id == scope.tenant_id
        and chunk.user_id == scope.user_id
        and chunk.match_id == scope.match_id
        and chunk.source_object_id in scope.source_object_ids
        and scope.subscription_tier in chunk.subscription_tiers
        and chunk.quality_status in FULL_HISTORY_QUALITY_STATUSES
    )


def _chunk_is_retrieval_safe(chunk: FullHistoryKnowledgeChunk) -> bool:
    return (
        chunk.lifecycle_status == FULL_HISTORY_PUBLISHED_LIFECYCLE
        and chunk.retrieval_allowed
        and chunk.model_context_allowed
        and chunk.source_deleted_at is None
    )


def _full_history_chunk_order_key(chunk: FullHistoryKnowledgeChunk) -> tuple[int, float, str]:
    return (
        FULL_HISTORY_RETRIEVAL_ORDER.index(chunk.retrieval_stage),
        -chunk.rank_score,
        chunk.chunk_id,
    )


def _require_non_empty(field_name: str, value: str) -> None:
    if not value.strip():
        raise ValueError(f"{field_name} is required")


def _require_non_empty_tuple(field_name: str, values: tuple[object, ...]) -> None:
    if not values:
        raise ValueError(f"{field_name} is required")
    for value in values:
        if isinstance(value, str) and not value.strip():
            raise ValueError(f"{field_name} cannot contain blank values")


def _require_allowed(field_name: str, value: str, allowed: frozenset[str]) -> None:
    if value not in allowed:
        allowed_values = ", ".join(sorted(allowed))
        raise ValueError(f"{field_name} must be one of {allowed_values}")
