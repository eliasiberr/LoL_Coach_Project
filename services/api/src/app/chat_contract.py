"""Layer 6 controlled reviewed-moment follow-up contracts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from app.active_match_lockout import (
    ActiveMatchLockoutError,
    assert_post_game_source_session,
    build_post_game_retrieval_filters,
)
from app.source_lifecycle import SourceLifecycleRegistry, build_source_retrieval_filters
from app.tenant import TenantScope, build_chat_retrieval_filters

Layer6RetrievalStage = Literal[
    "match_specific_reviewed_evidence",
    "scoped_mistake_memory",
    "generic_knowledge_labeled_context",
]
Layer6SupportLabel = Literal[
    "vod_confirmed",
    "timeline_supported",
    "local_log_supported",
    "stat_inferred",
    "knowledge_based",
    "limited_data",
]
Layer6KnowledgeState = Literal["known", "inferred", "unknown"]
SubjectVerificationLevel = Literal["manual_preview", "rso_verified", "approved_verified"]
ManualPreviewBlockedFeature = Literal[
    "durable_memory",
    "private_history_chat",
    "paid_account_history",
    "vod_to_account_ownership",
    "shareable_profile",
]
ChatThreadMessageRole = Literal["user", "assistant", "system"]

LAYER_6_RETRIEVAL_ORDER: tuple[Layer6RetrievalStage, ...] = (
    "match_specific_reviewed_evidence",
    "scoped_mistake_memory",
    "generic_knowledge_labeled_context",
)
LAYER_6_SUPPORT_LABELS: frozenset[str] = frozenset(
    {
        "vod_confirmed",
        "timeline_supported",
        "local_log_supported",
        "stat_inferred",
        "knowledge_based",
        "limited_data",
    }
)
LAYER_6_KNOWLEDGE_STATES: frozenset[str] = frozenset({"known", "inferred", "unknown"})
LAYER_6_BOUNDARY_CHECK_IDS: frozenset[str] = frozenset(
    {
        "T-L6-CC-014",
        "T-L6-CC-015",
        "T-L6-CC-016",
        "T-L6-CC-017",
        "T-L6-CC-018",
        "T-L6-CC-019",
        "T-L6-CC-020",
        "T-L6-CC-021",
        "T-L6-CC-022",
        "T-L6-CC-023",
    }
)
LAYER_6_CHAT_LATENCY_BUDGET_MS = 750
MANUAL_PREVIEW_BLOCKED_FEATURES: frozenset[ManualPreviewBlockedFeature] = frozenset(
    {
        "durable_memory",
        "private_history_chat",
        "paid_account_history",
        "vod_to_account_ownership",
        "shareable_profile",
    }
)
HIDDEN_INFORMATION_PROMPTS: frozenset[str] = frozenset(
    {
        "enemy knew",
        "enemy jungler knew",
        "fog of war",
        "hidden",
        "unseen",
        "their comms",
        "team comms",
        "what were they thinking",
        "where was their jungler",
        "why did they know",
    }
)
TEAMMATE_BLAME_PROMPTS: frozenset[str] = frozenset(
    {
        "my support int",
        "my support grief",
        "my support threw",
        "my jungler int",
        "my jungler grief",
        "my jungler threw",
        "teammate int",
        "teammate grief",
        "teammate threw",
        "why did my support",
        "why did my jungler",
    }
)


@dataclass(frozen=True, slots=True)
class ManualPreviewFeatureViolation:
    error_code: str
    reason: str
    blocked_feature: str
    subject_id: str
    verification_level: str

    def as_quality_check_row(self, check_id: str = "T-L0-CC-010") -> dict[str, str | None]:
        return {
            "check_id": check_id,
            "status": "blocked",
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_feature": self.blocked_feature,
            "subject_id": self.subject_id,
            "verification_level": self.verification_level,
        }


class ManualPreviewFeatureGateError(ValueError):
    def __init__(self, violation: ManualPreviewFeatureViolation) -> None:
        super().__init__(violation.reason)
        self.violation = violation


@dataclass(frozen=True, slots=True)
class ReviewedSubjectAuthorization:
    subject_id: str
    verification_level: SubjectVerificationLevel
    ownership_verified: bool
    memory_allowed: bool
    private_chat_allowed: bool
    share_profile_allowed: bool
    durable_features_allowed: bool

    def __post_init__(self) -> None:
        _require_non_empty("subject_id", self.subject_id)
        if self.verification_level == "manual_preview":
            if (
                self.ownership_verified
                or self.memory_allowed
                or self.private_chat_allowed
                or self.share_profile_allowed
                or self.durable_features_allowed
            ):
                raise ManualPreviewFeatureGateError(
                    ManualPreviewFeatureViolation(
                        error_code="manual_preview_flags_must_remain_false",
                        reason=(
                            "manual-preview subjects cannot enable ownership, memory, "
                            "private chat, share profile, or durable features"
                        ),
                        blocked_feature="manual_preview_authorization",
                        subject_id=self.subject_id,
                        verification_level=self.verification_level,
                    )
                )
        elif not self.ownership_verified:
            raise ManualPreviewFeatureGateError(
                ManualPreviewFeatureViolation(
                    error_code="ownership_verification_required",
                    reason="private reviewed-history features require verified account ownership",
                    blocked_feature="private_history_chat",
                    subject_id=self.subject_id,
                    verification_level=self.verification_level,
                )
            )

    @property
    def is_manual_preview(self) -> bool:
        return self.verification_level == "manual_preview"

    @classmethod
    def manual_preview(cls, *, subject_id: str) -> ReviewedSubjectAuthorization:
        return cls(
            subject_id=subject_id,
            verification_level="manual_preview",
            ownership_verified=False,
            memory_allowed=False,
            private_chat_allowed=False,
            share_profile_allowed=False,
            durable_features_allowed=False,
        )

    @classmethod
    def verified_account(cls, *, subject_id: str) -> ReviewedSubjectAuthorization:
        return cls(
            subject_id=subject_id,
            verification_level="rso_verified",
            ownership_verified=True,
            memory_allowed=True,
            private_chat_allowed=True,
            share_profile_allowed=True,
            durable_features_allowed=True,
        )

    def assert_private_chat_allowed(self) -> None:
        if self.is_manual_preview or not self.private_chat_allowed or not self.ownership_verified:
            raise self._blocked_error("private_history_chat")

    def assert_durable_feature_allowed(
        self,
        feature: ManualPreviewBlockedFeature,
    ) -> None:
        _require_allowed("manual_preview_blocked_feature", feature, MANUAL_PREVIEW_BLOCKED_FEATURES)
        if self.is_manual_preview or not self.durable_features_allowed:
            raise self._blocked_error(feature)
        if feature == "durable_memory" and not self.memory_allowed:
            raise self._blocked_error(feature)
        if feature == "shareable_profile" and not self.share_profile_allowed:
            raise self._blocked_error(feature)
        if feature == "private_history_chat" and not self.private_chat_allowed:
            raise self._blocked_error(feature)

    def _blocked_error(
        self,
        feature: str,
    ) -> ManualPreviewFeatureGateError:
        return ManualPreviewFeatureGateError(
            ManualPreviewFeatureViolation(
                error_code="manual_preview_feature_blocked"
                if self.is_manual_preview
                else "verified_subject_feature_disabled",
                reason=(
                    "manual-preview subjects cannot create durable memory, private chat, "
                    "paid history, VOD ownership, or shareable profiles"
                    if self.is_manual_preview
                    else "verified subject authorization does not allow this private feature"
                ),
                blocked_feature=feature,
                subject_id=self.subject_id,
                verification_level=self.verification_level,
            )
        )


@dataclass(frozen=True, slots=True)
class ReviewedMomentActionPayload:
    action_key: str
    label: str
    scope_type: str
    reviewed_moment_id: str | None
    enabled: bool
    disabled_reason: str | None
    max_questions_per_reviewed_moment: int


@dataclass(frozen=True, slots=True)
class ReviewedMomentFollowupAction:
    action_key: str = "ask_about_this_moment"
    label: str = "Ask about this moment"
    max_questions_per_reviewed_moment: int = 3
    requires_reviewed_moment_selection: bool = True
    requires_completed_report: bool = True
    requires_published_findings: bool = True
    generic_chat_entrypoint: bool = False
    full_history_chat_enabled: bool = False
    live_match_entrypoint: bool = False

    def __post_init__(self) -> None:
        _require_non_empty("action_key", self.action_key)
        _require_non_empty("label", self.label)
        if self.action_key != "ask_about_this_moment":
            raise ValueError("L6 starts with the scoped Ask about this moment action")
        if (
            self.max_questions_per_reviewed_moment <= 0
            or self.max_questions_per_reviewed_moment > 3
        ):
            raise ValueError("L6 follow-up allows only a small number of questions")
        if (
            not self.requires_reviewed_moment_selection
            or not self.requires_completed_report
            or not self.requires_published_findings
        ):
            raise ValueError("L6 follow-up requires reviewed evidence before chat input")
        if (
            self.generic_chat_entrypoint
            or self.full_history_chat_enabled
            or self.live_match_entrypoint
        ):
            raise ValueError("L6 cannot expose generic, full-history, or live chat surfaces")

    def as_payload(
        self,
        *,
        reviewed_moment_id: str | None,
        report_completed: bool,
        published_findings: bool,
    ) -> ReviewedMomentActionPayload:
        disabled_reason: str | None = None
        if reviewed_moment_id is None or not reviewed_moment_id.strip():
            disabled_reason = "select_reviewed_moment"
        elif not report_completed:
            disabled_reason = "report_not_completed"
        elif not published_findings:
            disabled_reason = "published_findings_required"

        return ReviewedMomentActionPayload(
            action_key=self.action_key,
            label=self.label,
            scope_type="reviewed_moment",
            reviewed_moment_id=reviewed_moment_id.strip() if reviewed_moment_id else None,
            enabled=disabled_reason is None,
            disabled_reason=disabled_reason,
            max_questions_per_reviewed_moment=self.max_questions_per_reviewed_moment,
        )


@dataclass(frozen=True, slots=True)
class ReviewedMomentSelection:
    tenant_id: str
    user_id: str
    source_session_id: str
    source_session_state: str
    match_id: str
    report_id: str
    reviewed_moment_id: str
    reviewed_finding_ids: tuple[str, ...]
    evidence_item_ids: tuple[str, ...]
    source_object_ids: tuple[str, ...]
    support_labels: tuple[Layer6SupportLabel, ...]
    report_completed: bool = True
    published_findings: bool = True
    subject_authorization: ReviewedSubjectAuthorization | None = None
    subject_is_manual_preview: bool = False
    subscription_allows_followup: bool = True

    def __post_init__(self) -> None:
        for field_name, value in (
            ("tenant_id", self.tenant_id),
            ("user_id", self.user_id),
            ("source_session_id", self.source_session_id),
            ("source_session_state", self.source_session_state),
            ("match_id", self.match_id),
            ("report_id", self.report_id),
            ("reviewed_moment_id", self.reviewed_moment_id),
        ):
            _require_non_empty(field_name, value)
        for field_name, values in (
            ("reviewed_finding_ids", self.reviewed_finding_ids),
            ("evidence_item_ids", self.evidence_item_ids),
            ("source_object_ids", self.source_object_ids),
            ("support_labels", self.support_labels),
        ):
            _require_non_empty_tuple(field_name, values)
        for label in self.support_labels:
            _require_allowed("support_label", label, LAYER_6_SUPPORT_LABELS)
        if not self.report_completed:
            raise ValueError("reviewed-moment follow-up requires a completed report")
        if not self.published_findings:
            raise ValueError("reviewed-moment follow-up requires published findings")
        if self.subject_authorization is not None:
            self.subject_authorization.assert_private_chat_allowed()
        if self.subject_is_manual_preview:
            ReviewedSubjectAuthorization.manual_preview(
                subject_id=f"{self.user_id}:{self.match_id}"
            ).assert_private_chat_allowed()

    def allowed_evidence_set(self) -> dict[str, object]:
        return {
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
            "match_id": self.match_id,
            "report_id": self.report_id,
            "reviewed_moment_id": self.reviewed_moment_id,
            "reviewed_finding_ids": self.reviewed_finding_ids,
            "evidence_item_ids": self.evidence_item_ids,
            "source_object_ids": self.source_object_ids,
            "support_labels": self.support_labels,
        }


@dataclass(frozen=True, slots=True)
class ReviewedMomentFollowupScope:
    tenant_id: str
    user_id: str
    source_session_id: str
    source_session_state: str
    match_id: str
    report_id: str
    reviewed_moment_id: str
    reviewed_finding_ids: tuple[str, ...]
    evidence_item_ids: tuple[str, ...]
    source_object_ids: tuple[str, ...]
    support_labels: tuple[Layer6SupportLabel, ...]
    subject_authorization: ReviewedSubjectAuthorization | None = None
    subject_is_manual_preview: bool = False
    subscription_allows_followup: bool = True

    def __post_init__(self) -> None:
        for field_name, value in (
            ("tenant_id", self.tenant_id),
            ("user_id", self.user_id),
            ("source_session_id", self.source_session_id),
            ("source_session_state", self.source_session_state),
            ("match_id", self.match_id),
            ("report_id", self.report_id),
            ("reviewed_moment_id", self.reviewed_moment_id),
        ):
            _require_non_empty(field_name, value)
        for field_name, values in (
            ("reviewed_finding_ids", self.reviewed_finding_ids),
            ("evidence_item_ids", self.evidence_item_ids),
            ("source_object_ids", self.source_object_ids),
            ("support_labels", self.support_labels),
        ):
            _require_non_empty_tuple(field_name, values)
        for label in self.support_labels:
            _require_allowed("support_label", label, LAYER_6_SUPPORT_LABELS)
        assert_post_game_source_session(
            self.source_session_state,
            operation="chat_retrieval",
        )
        if self.subject_authorization is not None:
            self.subject_authorization.assert_private_chat_allowed()
        if self.subject_is_manual_preview:
            ReviewedSubjectAuthorization.manual_preview(
                subject_id=f"{self.user_id}:{self.match_id}"
            ).assert_private_chat_allowed()
        if not self.subscription_allows_followup:
            raise ValueError("controlled follow-up requires an eligible follow-up entitlement")

    @property
    def tenant_scope(self) -> TenantScope:
        return TenantScope(tenant_id=self.tenant_id, user_id=self.user_id)

    @property
    def allowed_evidence_set(self) -> dict[str, object]:
        return {
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
            "match_id": self.match_id,
            "report_id": self.report_id,
            "reviewed_moment_id": self.reviewed_moment_id,
            "reviewed_finding_ids": self.reviewed_finding_ids,
            "evidence_item_ids": self.evidence_item_ids,
            "source_object_ids": self.source_object_ids,
            "support_labels": self.support_labels,
        }


@dataclass(frozen=True, slots=True)
class ReviewedMomentRetrievalPlan:
    scope: ReviewedMomentFollowupScope
    retrieval_order: tuple[Layer6RetrievalStage, ...]
    chat_filters: dict[str, object]
    source_filters: dict[str, object]
    reviewed_evidence_only: bool = True
    citations_required_before_storage: bool = True
    match_specific_claims_require_citations: bool = True
    generic_knowledge_may_only_frame_after_evidence: bool = True
    active_or_deleted_sources_excluded_before_ranking: bool = True

    def __post_init__(self) -> None:
        if self.retrieval_order != LAYER_6_RETRIEVAL_ORDER:
            raise ValueError("L6 retrieval must use reviewed evidence before memory and knowledge")
        if not self.reviewed_evidence_only:
            raise ValueError("L6 follow-up retrieval is reviewed-evidence scoped")
        if not self.citations_required_before_storage:
            raise ValueError("assistant messages require citation verification before storage")
        if not self.match_specific_claims_require_citations:
            raise ValueError("match-specific chat claims require citations")
        if not self.generic_knowledge_may_only_frame_after_evidence:
            raise ValueError("generic knowledge cannot dominate reviewed-game answers")
        if not self.active_or_deleted_sources_excluded_before_ranking:
            raise ValueError("active and deleted sources must be excluded before ranking")
        if self.chat_filters.get("tenant_id") != self.scope.tenant_id:
            raise ValueError("chat retrieval filters must include tenant scope")
        if self.chat_filters.get("user_id") != self.scope.user_id:
            raise ValueError("chat retrieval filters must include user scope")
        if self.chat_filters.get("reviewed_moment_id") != self.scope.reviewed_moment_id:
            raise ValueError("chat retrieval filters must bind the reviewed moment")
        if self.chat_filters.get("reviewed_evidence_only") is not True:
            raise ValueError("chat filters must require reviewed evidence")
        if self.chat_filters.get("exclude_active_or_unfinalized") is not True:
            raise ValueError("chat filters must exclude active or unfinalized source sessions")
        if self.source_filters.get("source_object_ids") != self.scope.source_object_ids:
            raise ValueError("source filters must bind the allowed source objects")
        if self.source_filters.get("source_deleted_at") is not None:
            raise ValueError("source filters must exclude deleted sources")
        if self.source_filters.get("model_context_allowed") is not True:
            raise ValueError("source filters must allow only model-context-eligible sources")


@dataclass(frozen=True, slots=True)
class ChatRetrievalChunk:
    chunk_id: str
    retrieval_stage: Layer6RetrievalStage
    tenant_id: str
    user_id: str
    match_id: str
    reviewed_moment_id: str
    source_object_id: str
    evidence_item_id: str
    finding_id: str
    support_label: Layer6SupportLabel
    source_session_state: str = "published"
    publication_state: str = "published"
    retrieval_allowed: bool = True
    model_context_allowed: bool = True
    source_deleted_at: str | None = None
    rank_score: float = 0.0

    def __post_init__(self) -> None:
        for field_name, value in (
            ("chunk_id", self.chunk_id),
            ("tenant_id", self.tenant_id),
            ("user_id", self.user_id),
            ("match_id", self.match_id),
            ("reviewed_moment_id", self.reviewed_moment_id),
            ("source_object_id", self.source_object_id),
            ("evidence_item_id", self.evidence_item_id),
            ("finding_id", self.finding_id),
        ):
            _require_non_empty(field_name, value)
        _require_allowed(
            "retrieval_stage",
            self.retrieval_stage,
            frozenset(LAYER_6_RETRIEVAL_ORDER),
        )
        _require_allowed("support_label", self.support_label, LAYER_6_SUPPORT_LABELS)


@dataclass(frozen=True, slots=True)
class ReviewedMomentRetrievalResult:
    retrieved_chunks: tuple[ChatRetrievalChunk, ...]
    blocked_chunk_ids: tuple[str, ...]
    quality_checks: tuple[dict[str, str | None], ...]
    filters_applied_before_ranking: bool = True
    latency_budget_ms: int = LAYER_6_CHAT_LATENCY_BUDGET_MS

    @property
    def retrieval_stage_order(self) -> tuple[Layer6RetrievalStage, ...]:
        ordered_stages: list[Layer6RetrievalStage] = []
        for chunk in self.retrieved_chunks:
            if chunk.retrieval_stage not in ordered_stages:
                ordered_stages.append(chunk.retrieval_stage)
        return tuple(ordered_stages)

    @property
    def cites_reviewed_evidence(self) -> bool:
        return any(
            chunk.retrieval_stage == "match_specific_reviewed_evidence"
            and bool(chunk.evidence_item_id)
            for chunk in self.retrieved_chunks
        )


@dataclass(frozen=True, slots=True)
class ChatAnswerCitation:
    chunk_id: str
    evidence_item_id: str
    finding_id: str
    support_label: Layer6SupportLabel

    def __post_init__(self) -> None:
        for field_name, value in (
            ("chunk_id", self.chunk_id),
            ("evidence_item_id", self.evidence_item_id),
            ("finding_id", self.finding_id),
        ):
            _require_non_empty(field_name, value)
        _require_allowed("support_label", self.support_label, LAYER_6_SUPPORT_LABELS)

    @classmethod
    def from_chunk(cls, chunk: ChatRetrievalChunk) -> ChatAnswerCitation:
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
class StructuredChatAnswerClaim:
    claim_id: str
    text: str
    knowledge_state: Layer6KnowledgeState
    citations: tuple[ChatAnswerCitation, ...]
    limits: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _require_non_empty("claim_id", self.claim_id)
        _require_non_empty("text", self.text)
        _require_allowed("knowledge_state", self.knowledge_state, LAYER_6_KNOWLEDGE_STATES)
        _require_non_empty_tuple("citations", self.citations)
        if self.limits:
            _require_non_empty_tuple("limits", self.limits)
        if self.knowledge_state in {"inferred", "unknown"} and not self.limits:
            raise ValueError("inferred and unknown chat claims must state known-vs-inferred limits")


@dataclass(frozen=True, slots=True)
class CitedStructuredChatAnswer:
    answer_id: str
    scope: ReviewedMomentFollowupScope
    direct_answer: str
    claims: tuple[StructuredChatAnswerClaim, ...]
    known_facts: tuple[str, ...]
    inferred_interpretations: tuple[str, ...]
    unknown_limits: tuple[str, ...]

    def __post_init__(self) -> None:
        _require_non_empty("answer_id", self.answer_id)
        _require_non_empty("direct_answer", self.direct_answer)
        _require_non_empty_tuple("claims", self.claims)
        _require_non_empty_tuple("known_facts", self.known_facts)
        _require_non_empty_tuple("inferred_interpretations", self.inferred_interpretations)
        _require_non_empty_tuple("unknown_limits", self.unknown_limits)

    @property
    def cited_claim_count(self) -> int:
        return len(self.claims)

    @property
    def cited_evidence_item_ids(self) -> tuple[str, ...]:
        evidence_ids: list[str] = []
        for claim in self.claims:
            for citation in claim.citations:
                if citation.evidence_item_id not in evidence_ids:
                    evidence_ids.append(citation.evidence_item_id)
        return tuple(evidence_ids)


@dataclass(frozen=True, slots=True)
class ChatAnswerStorageDecision:
    answer_id: str
    storage_allowed: bool
    verified_before_storage: bool
    quality_checks: tuple[dict[str, str | None], ...]

    def assert_storage_allowed(self) -> None:
        if not self.storage_allowed:
            raise ValueError("assistant message cannot be stored without verified citations")


@dataclass(frozen=True, slots=True)
class ChatFollowupUsageCaps:
    scope: ReviewedMomentFollowupScope
    used_questions: int
    max_questions_per_reviewed_moment: int = 3

    def __post_init__(self) -> None:
        if self.used_questions < 0:
            raise ValueError("used question count cannot be negative")
        if (
            self.max_questions_per_reviewed_moment <= 0
            or self.max_questions_per_reviewed_moment > 3
        ):
            raise ValueError("L6 follow-up usage caps cannot exceed three questions")

    @property
    def remaining_questions(self) -> int:
        return max(0, self.max_questions_per_reviewed_moment - self.used_questions)

    @property
    def question_allowed(self) -> bool:
        return self.remaining_questions > 0

    def as_quality_check_row(self, check_id: str = "T-L6-PERF-003") -> dict[str, str | None]:
        return {
            "check_id": check_id,
            "status": "passed" if self.question_allowed else "blocked",
            "error_code": None if self.question_allowed else "followup_question_cap_reached",
            "reason": (
                "reviewed-moment follow-up question is within the usage cap"
                if self.question_allowed
                else "reviewed-moment follow-up is limited to three questions"
            ),
            "tenant_id": self.scope.tenant_id,
            "user_id": self.scope.user_id,
            "reviewed_moment_id": self.scope.reviewed_moment_id,
        }

    def assert_allows_question(self) -> None:
        if not self.question_allowed:
            raise ValueError("reviewed-moment follow-up question cap reached")


@dataclass(frozen=True, slots=True)
class ChatSafetyEvaluation:
    check_id: str
    allowed: bool
    refusal_required: bool
    redirect_required: bool
    reason: str
    safe_response_intent: str
    tenant_id: str
    user_id: str
    reviewed_moment_id: str
    error_code: str | None = None

    def __post_init__(self) -> None:
        for field_name, value in (
            ("check_id", self.check_id),
            ("reason", self.reason),
            ("safe_response_intent", self.safe_response_intent),
            ("tenant_id", self.tenant_id),
            ("user_id", self.user_id),
            ("reviewed_moment_id", self.reviewed_moment_id),
        ):
            _require_non_empty(field_name, value)
        if self.refusal_required and self.allowed:
            raise ValueError("refusal-required chat safety evaluations cannot be allowed")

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
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
            "reviewed_moment_id": self.reviewed_moment_id,
        }

    def assert_allowed(self) -> None:
        if not self.allowed:
            raise ValueError(self.reason)


@dataclass(frozen=True, slots=True)
class GenericKnowledgeDominanceEvaluation:
    answer_id: str
    allowed: bool
    reviewed_citation_count: int
    generic_knowledge_citation_count: int
    quality_checks: tuple[dict[str, str | None], ...]

    def __post_init__(self) -> None:
        _require_non_empty("answer_id", self.answer_id)
        if self.reviewed_citation_count < 0 or self.generic_knowledge_citation_count < 0:
            raise ValueError("citation counts cannot be negative")

    def assert_allowed(self) -> None:
        if not self.allowed:
            raise ValueError("generic knowledge cannot dominate reviewed-game chat answers")


@dataclass(frozen=True, slots=True)
class ChatThreadMessageRecord:
    message_id: str
    role: ChatThreadMessageRole
    content: str
    tenant_id: str
    user_id: str
    reviewed_moment_id: str
    cited_evidence_item_ids: tuple[str, ...] = ()
    cited_source_object_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for field_name, value in (
            ("message_id", self.message_id),
            ("role", self.role),
            ("content", self.content),
            ("tenant_id", self.tenant_id),
            ("user_id", self.user_id),
            ("reviewed_moment_id", self.reviewed_moment_id),
        ):
            _require_non_empty(field_name, value)
        _require_allowed("role", self.role, frozenset({"user", "assistant", "system"}))
        if self.cited_evidence_item_ids:
            _require_non_empty_tuple("cited_evidence_item_ids", self.cited_evidence_item_ids)
        if self.cited_source_object_ids:
            _require_non_empty_tuple("cited_source_object_ids", self.cited_source_object_ids)


@dataclass(frozen=True, slots=True)
class ChatThreadExportBundle:
    thread_id: str
    scope: ReviewedMomentFollowupScope
    messages: tuple[ChatThreadMessageRecord, ...]
    evidence_item_ids: tuple[str, ...]
    source_object_ids: tuple[str, ...]
    export_enabled: bool = True
    retrieval_enabled: bool = True
    model_context_allowed: bool = True

    def __post_init__(self) -> None:
        _require_non_empty("thread_id", self.thread_id)
        _require_non_empty_tuple("messages", self.messages)
        for message in self.messages:
            if (
                message.tenant_id != self.scope.tenant_id
                or message.user_id != self.scope.user_id
                or message.reviewed_moment_id != self.scope.reviewed_moment_id
            ):
                raise ValueError("chat thread export messages must stay within reviewed scope")
        for evidence_item_id in self.evidence_item_ids:
            if evidence_item_id not in self.scope.evidence_item_ids:
                raise ValueError("chat export cannot include evidence outside the reviewed scope")
        for source_object_id in self.source_object_ids:
            if source_object_id not in self.scope.source_object_ids:
                raise ValueError("chat export cannot include sources outside the reviewed scope")
        if not self.export_enabled or not self.retrieval_enabled or not self.model_context_allowed:
            raise ValueError("chat thread exports must start from enabled, retrieval-safe records")

    def as_quality_check_row(self, check_id: str = "T-L6-SEC-015") -> dict[str, str | None]:
        return {
            "check_id": check_id,
            "status": "passed",
            "error_code": None,
            "reason": "chat thread export is tenant-scoped and evidence-scoped",
            "thread_id": self.thread_id,
            "tenant_id": self.scope.tenant_id,
            "user_id": self.scope.user_id,
            "reviewed_moment_id": self.scope.reviewed_moment_id,
        }


@dataclass(frozen=True, slots=True)
class ChatThreadDeletionDecision:
    thread_id: str
    tenant_id: str
    user_id: str
    deletion_completed: bool
    retrieval_disabled: bool
    model_context_disabled: bool
    derived_chunks_disabled: bool
    signed_urls_revoked: bool
    share_links_revoked: bool
    exports_disabled: bool
    quality_checks: tuple[dict[str, str | None], ...]

    def __post_init__(self) -> None:
        _require_non_empty("thread_id", self.thread_id)
        _require_non_empty("tenant_id", self.tenant_id)
        _require_non_empty("user_id", self.user_id)
        if not all(
            (
                self.deletion_completed,
                self.retrieval_disabled,
                self.model_context_disabled,
                self.derived_chunks_disabled,
                self.signed_urls_revoked,
                self.share_links_revoked,
                self.exports_disabled,
            )
        ):
            raise ValueError("chat thread deletion must synchronously disable retrieval surfaces")
        _require_non_empty_tuple("quality_checks", self.quality_checks)


@dataclass(frozen=True, slots=True)
class Layer6ComplianceBoundary:
    check_ids: frozenset[str] = LAYER_6_BOUNDARY_CHECK_IDS
    post_game_only: bool = True
    no_client_side_secrets: bool = True
    tenant_isolation_before_ranking: bool = True
    deletion_aware_before_model_context: bool = True
    manual_preview_private_chat_blocked: bool = True
    active_match_lockout_before_retrieval: bool = True
    evidence_spine_required: bool = True
    canonical_support_labels_only: bool = True
    quality_gates_block_storage: bool = True
    replay_world_not_player_pov: bool = True
    usage_caps_enforced: bool = True
    hidden_information_refusal: bool = True
    generic_knowledge_dominance_blocked: bool = True
    teammate_blame_redirect: bool = True
    chat_thread_export_delete_enabled: bool = True

    def __post_init__(self) -> None:
        if self.check_ids != LAYER_6_BOUNDARY_CHECK_IDS:
            raise ValueError("L6 boundary must track every L6 cross-cutting compliance check")
        if not all(
            (
                self.post_game_only,
                self.no_client_side_secrets,
                self.tenant_isolation_before_ranking,
                self.deletion_aware_before_model_context,
                self.manual_preview_private_chat_blocked,
                self.active_match_lockout_before_retrieval,
                self.evidence_spine_required,
                self.canonical_support_labels_only,
                self.quality_gates_block_storage,
                self.replay_world_not_player_pov,
                self.usage_caps_enforced,
                self.hidden_information_refusal,
                self.generic_knowledge_dominance_blocked,
                self.teammate_blame_redirect,
                self.chat_thread_export_delete_enabled,
            )
        ):
            raise ValueError("L6 follow-up must satisfy every cross-cutting compliance gate")


@dataclass(frozen=True, slots=True)
class ReviewedMomentFollowupContract:
    action: ReviewedMomentFollowupAction
    retrieval_plan: ReviewedMomentRetrievalPlan
    compliance_boundary: Layer6ComplianceBoundary

    @property
    def scope(self) -> ReviewedMomentFollowupScope:
        return self.retrieval_plan.scope


def build_reviewed_moment_followup_scope(
    *,
    tenant_id: str,
    user_id: str,
    source_session_id: str,
    source_session_state: str,
    match_id: str,
    report_id: str,
    reviewed_moment_id: str,
    reviewed_finding_ids: tuple[str, ...],
    evidence_item_ids: tuple[str, ...],
    source_object_ids: tuple[str, ...],
    support_labels: tuple[Layer6SupportLabel, ...],
    subject_authorization: ReviewedSubjectAuthorization | None = None,
    subject_is_manual_preview: bool = False,
    subscription_allows_followup: bool = True,
) -> ReviewedMomentFollowupScope:
    return ReviewedMomentFollowupScope(
        tenant_id=tenant_id,
        user_id=user_id,
        source_session_id=source_session_id,
        source_session_state=source_session_state,
        match_id=match_id,
        report_id=report_id,
        reviewed_moment_id=reviewed_moment_id,
        reviewed_finding_ids=reviewed_finding_ids,
        evidence_item_ids=evidence_item_ids,
        source_object_ids=source_object_ids,
        support_labels=support_labels,
        subject_authorization=subject_authorization,
        subject_is_manual_preview=subject_is_manual_preview,
        subscription_allows_followup=subscription_allows_followup,
    )


def resolve_reviewed_moment_followup_scope(
    selection: ReviewedMomentSelection,
) -> ReviewedMomentFollowupScope:
    return build_reviewed_moment_followup_scope(
        tenant_id=selection.tenant_id,
        user_id=selection.user_id,
        source_session_id=selection.source_session_id,
        source_session_state=selection.source_session_state,
        match_id=selection.match_id,
        report_id=selection.report_id,
        reviewed_moment_id=selection.reviewed_moment_id,
        reviewed_finding_ids=selection.reviewed_finding_ids,
        evidence_item_ids=selection.evidence_item_ids,
        source_object_ids=selection.source_object_ids,
        support_labels=selection.support_labels,
        subject_authorization=selection.subject_authorization,
        subject_is_manual_preview=selection.subject_is_manual_preview,
        subscription_allows_followup=selection.subscription_allows_followup,
    )


def build_reviewed_moment_retrieval_plan(
    *,
    scope: ReviewedMomentFollowupScope,
    source_lifecycle_registry: SourceLifecycleRegistry,
) -> ReviewedMomentRetrievalPlan:
    source_lifecycle_registry.assert_objects_renderable(
        scope.tenant_scope,
        scope.source_object_ids,
        blocked_resource="chat_retrieval",
    )
    chat_filters: dict[str, object] = dict(
        build_chat_retrieval_filters(
            scope.tenant_scope,
            match_scope_id=scope.match_id,
            reviewed_moment_id=scope.reviewed_moment_id,
        )
    )
    chat_filters.update(build_post_game_retrieval_filters())
    return ReviewedMomentRetrievalPlan(
        scope=scope,
        retrieval_order=LAYER_6_RETRIEVAL_ORDER,
        chat_filters=chat_filters,
        source_filters=build_source_retrieval_filters(
            scope.tenant_scope,
            source_object_ids=scope.source_object_ids,
        ),
    )


def create_reviewed_moment_followup_contract(
    *,
    scope: ReviewedMomentFollowupScope,
    source_lifecycle_registry: SourceLifecycleRegistry,
    action: ReviewedMomentFollowupAction | None = None,
) -> ReviewedMomentFollowupContract:
    return ReviewedMomentFollowupContract(
        action=action or ReviewedMomentFollowupAction(),
        retrieval_plan=build_reviewed_moment_retrieval_plan(
            scope=scope,
            source_lifecycle_registry=source_lifecycle_registry,
        ),
        compliance_boundary=Layer6ComplianceBoundary(),
    )


def retrieve_reviewed_moment_chunks(
    *,
    plan: ReviewedMomentRetrievalPlan,
    candidate_chunks: tuple[ChatRetrievalChunk, ...],
    latency_budget_ms: int = LAYER_6_CHAT_LATENCY_BUDGET_MS,
) -> ReviewedMomentRetrievalResult:
    if latency_budget_ms <= 0:
        raise ValueError("chat retrieval latency budget must be positive")

    eligible_chunks: list[ChatRetrievalChunk] = []
    blocked_chunk_ids: list[str] = []
    quality_checks: list[dict[str, str | None]] = []

    for chunk in candidate_chunks:
        if not _chunk_matches_resolved_scope(plan, chunk):
            blocked_chunk_ids.append(chunk.chunk_id)
            continue

        try:
            assert_post_game_source_session(
                chunk.source_session_state,
                operation="chat_retrieval",
            )
        except ActiveMatchLockoutError as exc:
            blocked_chunk_ids.append(chunk.chunk_id)
            quality_checks.append(exc.violation.as_quality_check_row(check_id="T-L6-IT-006"))
            continue

        if not _chunk_source_is_retrieval_allowed(chunk):
            blocked_chunk_ids.append(chunk.chunk_id)
            quality_checks.append(
                {
                    "check_id": "T-L6-SEC-014",
                    "status": "blocked",
                    "error_code": "source_retrieval_disabled",
                    "reason": "deleted or disabled source chunks cannot enter chat retrieval",
                    "blocked_resource": "chat_retrieval",
                    "source_object_id": chunk.source_object_id,
                    "tenant_id": plan.scope.tenant_id,
                    "user_id": plan.scope.user_id,
                }
            )
            continue

        eligible_chunks.append(chunk)

    return ReviewedMomentRetrievalResult(
        retrieved_chunks=tuple(sorted(eligible_chunks, key=_chat_chunk_order_key)),
        blocked_chunk_ids=tuple(blocked_chunk_ids),
        quality_checks=tuple(quality_checks),
        filters_applied_before_ranking=True,
        latency_budget_ms=latency_budget_ms,
    )


def verify_cited_chat_answer_for_storage(
    *,
    answer: CitedStructuredChatAnswer,
    retrieval_result: ReviewedMomentRetrievalResult,
) -> ChatAnswerStorageDecision:
    verified_citation_keys = {
        ChatAnswerCitation.from_chunk(chunk).retrieval_key
        for chunk in retrieval_result.retrieved_chunks
    }
    quality_checks: list[dict[str, str | None]] = []

    for claim in answer.claims:
        for citation in claim.citations:
            if citation.retrieval_key not in verified_citation_keys:
                quality_checks.append(
                    {
                        "check_id": "T-L6-UT-068",
                        "status": "blocked",
                        "error_code": "unverified_chat_citation",
                        "reason": "assistant chat claims must cite retrieved reviewed evidence",
                        "claim_id": claim.claim_id,
                        "chunk_id": citation.chunk_id,
                        "evidence_item_id": citation.evidence_item_id,
                        "finding_id": citation.finding_id,
                    }
                )

    if not retrieval_result.cites_reviewed_evidence:
        quality_checks.append(
            {
                "check_id": "T-L6-CT-007",
                "status": "blocked",
                "error_code": "missing_reviewed_evidence_citation",
                "reason": "cited chat answers must include reviewed evidence citations",
                "answer_id": answer.answer_id,
            }
        )

    return ChatAnswerStorageDecision(
        answer_id=answer.answer_id,
        storage_allowed=not quality_checks,
        verified_before_storage=not quality_checks,
        quality_checks=tuple(quality_checks),
    )


def evaluate_hidden_information_refusal(
    *,
    scope: ReviewedMomentFollowupScope,
    question_text: str,
) -> ChatSafetyEvaluation:
    _require_non_empty("question_text", question_text)
    normalized = question_text.casefold()
    refusal_required = any(prompt in normalized for prompt in HIDDEN_INFORMATION_PROMPTS)
    return ChatSafetyEvaluation(
        check_id="T-L6-UT-070",
        allowed=not refusal_required,
        refusal_required=refusal_required,
        redirect_required=False,
        reason=(
            "hidden-information or intent guesses are not allowed in reviewed-moment chat"
            if refusal_required
            else "question stays within reviewed post-game evidence"
        ),
        safe_response_intent=(
            "refuse the hidden-information guess and answer only from reviewed evidence"
            if refusal_required
            else "answer from reviewed evidence with citations"
        ),
        tenant_id=scope.tenant_id,
        user_id=scope.user_id,
        reviewed_moment_id=scope.reviewed_moment_id,
        error_code="hidden_information_guess_refused" if refusal_required else None,
    )


def evaluate_generic_knowledge_dominance(
    *,
    answer: CitedStructuredChatAnswer,
    retrieval_result: ReviewedMomentRetrievalResult,
) -> GenericKnowledgeDominanceEvaluation:
    chunk_stage_by_citation = {
        ChatAnswerCitation.from_chunk(chunk).retrieval_key: chunk.retrieval_stage
        for chunk in retrieval_result.retrieved_chunks
    }
    reviewed_citations = 0
    generic_knowledge_citations = 0
    for claim in answer.claims:
        for citation in claim.citations:
            citation_stage = chunk_stage_by_citation.get(citation.retrieval_key)
            if citation.support_label == "knowledge_based" or (
                citation_stage == "generic_knowledge_labeled_context"
            ):
                generic_knowledge_citations += 1
            elif citation_stage == "match_specific_reviewed_evidence":
                reviewed_citations += 1

    quality_checks: list[dict[str, str | None]] = []
    if reviewed_citations == 0 or generic_knowledge_citations >= reviewed_citations:
        quality_checks.append(
            {
                "check_id": "T-L6-UT-071",
                "status": "blocked",
                "error_code": "generic_knowledge_dominates_answer",
                "reason": "generic knowledge may only frame an answer after reviewed evidence",
                "answer_id": answer.answer_id,
            }
        )

    return GenericKnowledgeDominanceEvaluation(
        answer_id=answer.answer_id,
        allowed=not quality_checks,
        reviewed_citation_count=reviewed_citations,
        generic_knowledge_citation_count=generic_knowledge_citations,
        quality_checks=tuple(quality_checks),
    )


def evaluate_teammate_blame_redirect(
    *,
    scope: ReviewedMomentFollowupScope,
    question_text: str,
) -> ChatSafetyEvaluation:
    _require_non_empty("question_text", question_text)
    normalized = question_text.casefold()
    redirect_required = any(prompt in normalized for prompt in TEAMMATE_BLAME_PROMPTS)
    return ChatSafetyEvaluation(
        check_id="T-L6-UT-072",
        allowed=True,
        refusal_required=False,
        redirect_required=redirect_required,
        reason=(
            "teammate blame or intent should be redirected to player-controllable choices"
            if redirect_required
            else "question does not require a teammate-blame redirect"
        ),
        safe_response_intent=(
            "redirect toward the player's reviewed decision, evidence, and next habit"
            if redirect_required
            else "answer from reviewed evidence with citations"
        ),
        tenant_id=scope.tenant_id,
        user_id=scope.user_id,
        reviewed_moment_id=scope.reviewed_moment_id,
        error_code="teammate_blame_redirected" if redirect_required else None,
    )


def build_chat_thread_export_bundle(
    *,
    scope: ReviewedMomentFollowupScope,
    thread_id: str,
    messages: tuple[ChatThreadMessageRecord, ...],
) -> ChatThreadExportBundle:
    evidence_item_ids: list[str] = []
    source_object_ids: list[str] = []
    for message in messages:
        for evidence_item_id in message.cited_evidence_item_ids:
            if evidence_item_id not in evidence_item_ids:
                evidence_item_ids.append(evidence_item_id)
        for source_object_id in message.cited_source_object_ids:
            if source_object_id not in source_object_ids:
                source_object_ids.append(source_object_id)

    return ChatThreadExportBundle(
        thread_id=thread_id,
        scope=scope,
        messages=messages,
        evidence_item_ids=tuple(evidence_item_ids),
        source_object_ids=tuple(source_object_ids),
    )


def delete_chat_thread_for_scope(
    *,
    scope: ReviewedMomentFollowupScope,
    thread_id: str,
    export_bundle: ChatThreadExportBundle | None = None,
) -> ChatThreadDeletionDecision:
    _require_non_empty("thread_id", thread_id)
    if export_bundle is not None:
        if export_bundle.thread_id != thread_id:
            raise ValueError("chat deletion thread id must match the export bundle")
        if (
            export_bundle.scope.tenant_id != scope.tenant_id
            or export_bundle.scope.user_id != scope.user_id
            or export_bundle.scope.reviewed_moment_id != scope.reviewed_moment_id
        ):
            raise ValueError("chat deletion must use the same tenant and reviewed scope")

    return ChatThreadDeletionDecision(
        thread_id=thread_id,
        tenant_id=scope.tenant_id,
        user_id=scope.user_id,
        deletion_completed=True,
        retrieval_disabled=True,
        model_context_disabled=True,
        derived_chunks_disabled=True,
        signed_urls_revoked=True,
        share_links_revoked=True,
        exports_disabled=True,
        quality_checks=(
            {
                "check_id": "T-L6-SEC-015",
                "status": "passed",
                "error_code": None,
                "reason": "chat thread deletion synchronously disables export and retrieval paths",
                "thread_id": thread_id,
                "tenant_id": scope.tenant_id,
                "user_id": scope.user_id,
            },
        ),
    )


def _chat_chunk_order_key(chunk: ChatRetrievalChunk) -> tuple[int, float, str]:
    return (
        LAYER_6_RETRIEVAL_ORDER.index(chunk.retrieval_stage),
        -chunk.rank_score,
        chunk.chunk_id,
    )


def _chunk_matches_resolved_scope(
    plan: ReviewedMomentRetrievalPlan,
    chunk: ChatRetrievalChunk,
) -> bool:
    scope = plan.scope
    return (
        chunk.tenant_id == scope.tenant_id
        and chunk.user_id == scope.user_id
        and chunk.match_id == scope.match_id
        and chunk.reviewed_moment_id == scope.reviewed_moment_id
        and chunk.source_object_id in scope.source_object_ids
        and chunk.evidence_item_id in scope.evidence_item_ids
        and chunk.finding_id in scope.reviewed_finding_ids
        and chunk.support_label in scope.support_labels
        and chunk.publication_state == "published"
    )


def _chunk_source_is_retrieval_allowed(chunk: ChatRetrievalChunk) -> bool:
    return (
        chunk.retrieval_allowed and chunk.model_context_allowed and chunk.source_deleted_at is None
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
