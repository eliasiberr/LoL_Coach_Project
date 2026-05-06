"""Layer 6 controlled reviewed-moment follow-up contracts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from app.active_match_lockout import assert_post_game_source_session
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
        if self.subject_is_manual_preview:
            raise ValueError("manual-preview subjects cannot open private reviewed-history chat")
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
        if self.source_filters.get("source_object_ids") != self.scope.source_object_ids:
            raise ValueError("source filters must bind the allowed source objects")
        if self.source_filters.get("source_deleted_at") is not None:
            raise ValueError("source filters must exclude deleted sources")
        if self.source_filters.get("model_context_allowed") is not True:
            raise ValueError("source filters must allow only model-context-eligible sources")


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
    return ReviewedMomentRetrievalPlan(
        scope=scope,
        retrieval_order=LAYER_6_RETRIEVAL_ORDER,
        chat_filters=build_chat_retrieval_filters(
            scope.tenant_scope,
            match_scope_id=scope.match_id,
            reviewed_moment_id=scope.reviewed_moment_id,
        ),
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
