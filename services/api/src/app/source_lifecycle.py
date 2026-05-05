from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, Literal

from app.tenant import TenantScope, assert_tenant_match


class SourceLifecycleStatus(StrEnum):
    ACTIVE = "active"
    QUARANTINED = "quarantined"
    PROCESSING = "processing"
    PUBLISHED = "published"
    DELETION_PENDING = "deletion_pending"
    RETRIEVAL_DISABLED = "retrieval_disabled"
    DELETED = "deleted"
    DEIDENTIFIED = "deidentified"


class SourceObjectKind(StrEnum):
    SOURCE_SESSION = "source_session"
    RAW_SNAPSHOT = "raw_snapshot"
    DERIVED_METRIC = "derived_metric"
    EVIDENCE_ITEM = "evidence_item"
    COACHING_CLAIM = "coaching_claim"
    COACHING_FINDING = "coaching_finding"
    PLAYER_MATCH_REPORT = "player_match_report"
    REPLAY_ASSET = "replay_asset"
    REPLAY_RENDER_JOB = "replay_render_job"
    VOD_ASSET = "vod_asset"
    VOD_ANALYSIS_JOB = "vod_analysis_job"
    VOD_SEGMENT = "vod_segment"
    CLIP_ASSET = "clip_asset"
    LOCAL_LOG = "local_log"
    CHAT_CHUNK = "chat_chunk"
    KNOWLEDGE_CHUNK = "knowledge_chunk"
    EMBEDDING = "embedding"
    MEMORY_OCCURRENCE = "memory_occurrence"
    STORAGE_OBJECT = "storage_object"
    SHARE_LINK = "share_link"
    MODEL_ATTEMPT_ARTIFACT = "model_attempt_artifact"


BLOCKED_LIFECYCLE_STATUSES = (
    SourceLifecycleStatus.QUARANTINED,
    SourceLifecycleStatus.DELETION_PENDING,
    SourceLifecycleStatus.RETRIEVAL_DISABLED,
    SourceLifecycleStatus.DELETED,
    SourceLifecycleStatus.DEIDENTIFIED,
)

DELETION_PROPAGATION_OBJECT_KINDS = (
    SourceObjectKind.RAW_SNAPSHOT,
    SourceObjectKind.DERIVED_METRIC,
    SourceObjectKind.EVIDENCE_ITEM,
    SourceObjectKind.COACHING_CLAIM,
    SourceObjectKind.COACHING_FINDING,
    SourceObjectKind.PLAYER_MATCH_REPORT,
    SourceObjectKind.REPLAY_ASSET,
    SourceObjectKind.REPLAY_RENDER_JOB,
    SourceObjectKind.VOD_ASSET,
    SourceObjectKind.VOD_ANALYSIS_JOB,
    SourceObjectKind.VOD_SEGMENT,
    SourceObjectKind.CLIP_ASSET,
    SourceObjectKind.LOCAL_LOG,
    SourceObjectKind.CHAT_CHUNK,
    SourceObjectKind.KNOWLEDGE_CHUNK,
    SourceObjectKind.EMBEDDING,
    SourceObjectKind.SHARE_LINK,
    SourceObjectKind.MEMORY_OCCURRENCE,
    SourceObjectKind.STORAGE_OBJECT,
    SourceObjectKind.MODEL_ATTEMPT_ARTIFACT,
)

VOD_REPLAY_DELETION_OBJECT_KINDS = (
    SourceObjectKind.REPLAY_ASSET,
    SourceObjectKind.REPLAY_RENDER_JOB,
    SourceObjectKind.VOD_ASSET,
    SourceObjectKind.VOD_ANALYSIS_JOB,
    SourceObjectKind.VOD_SEGMENT,
    SourceObjectKind.CLIP_ASSET,
    SourceObjectKind.STORAGE_OBJECT,
    SourceObjectKind.EVIDENCE_ITEM,
    SourceObjectKind.COACHING_CLAIM,
    SourceObjectKind.COACHING_FINDING,
    SourceObjectKind.KNOWLEDGE_CHUNK,
    SourceObjectKind.EMBEDDING,
    SourceObjectKind.SHARE_LINK,
    SourceObjectKind.MEMORY_OCCURRENCE,
    SourceObjectKind.MODEL_ATTEMPT_ARTIFACT,
)

VOD_REPLAY_SIGNED_URL_OBJECT_KINDS = (
    SourceObjectKind.REPLAY_ASSET,
    SourceObjectKind.VOD_ASSET,
    SourceObjectKind.VOD_SEGMENT,
    SourceObjectKind.CLIP_ASSET,
    SourceObjectKind.STORAGE_OBJECT,
)

VOD_REPLAY_EVIDENCE_OBJECT_KINDS = (
    SourceObjectKind.EVIDENCE_ITEM,
    SourceObjectKind.COACHING_CLAIM,
    SourceObjectKind.COACHING_FINDING,
)

VOD_REPLAY_CHUNK_OBJECT_KINDS = (
    SourceObjectKind.KNOWLEDGE_CHUNK,
    SourceObjectKind.EMBEDDING,
    SourceObjectKind.MODEL_ATTEMPT_ARTIFACT,
)


@dataclass(frozen=True, slots=True)
class SourceLifecycleViolation:
    error_code: str
    reason: str
    blocked_resource: str
    source_object_id: str | None = None
    tenant_id: str | None = None
    user_id: str | None = None

    def as_error_detail(self) -> dict[str, str | None]:
        return {
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_resource": self.blocked_resource,
            "source_object_id": self.source_object_id,
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
        }

    def as_quality_check_row(self, check_id: str = "T-L0-CC-033") -> dict[str, str | None]:
        return {
            "check_id": check_id,
            "status": "blocked",
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_resource": self.blocked_resource,
            "source_object_id": self.source_object_id,
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
        }


class SourceLifecycleError(ValueError):
    def __init__(self, violation: SourceLifecycleViolation) -> None:
        super().__init__(violation.reason)
        self.violation = violation


@dataclass(frozen=True, slots=True)
class SourceObjectRecord:
    source_object_id: str
    object_kind: SourceObjectKind
    tenant_id: str
    user_id: str
    lifecycle_status: SourceLifecycleStatus = SourceLifecycleStatus.PUBLISHED
    retrieval_allowed: bool = True
    signed_url_allowed: bool = True
    share_link_allowed: bool = True
    model_context_allowed: bool = True
    memory_allowed: bool = True
    source_deleted_at: datetime | None = None
    retrieval_disabled_at: datetime | None = None
    deletion_request_id: str | None = None

    def is_retrieval_eligible(self) -> bool:
        return (
            self.retrieval_allowed
            and self.model_context_allowed
            and self.lifecycle_status not in BLOCKED_LIFECYCLE_STATUSES
        )

    def disable_for_source_deletion(
        self,
        *,
        deletion_request_id: str,
        disabled_at: datetime,
    ) -> "SourceObjectRecord":
        return replace(
            self,
            lifecycle_status=SourceLifecycleStatus.RETRIEVAL_DISABLED,
            retrieval_allowed=False,
            signed_url_allowed=False,
            share_link_allowed=False,
            model_context_allowed=False,
            memory_allowed=False,
            source_deleted_at=disabled_at,
            retrieval_disabled_at=disabled_at,
            deletion_request_id=deletion_request_id,
        )


@dataclass(frozen=True, slots=True)
class SourceLineageEdge:
    parent_source_object_id: str
    child_source_object_id: str


ReportFindingRenderState = Literal["renderable", "retracted"]


@dataclass(frozen=True, slots=True)
class ReportFindingRenderCandidate:
    finding_id: str
    finding_source_object_id: str
    claim_source_object_ids: tuple[str, ...]
    evidence_source_object_ids: tuple[str, ...]

    def source_object_ids(self) -> tuple[str, ...]:
        return (
            self.finding_source_object_id,
            *self.claim_source_object_ids,
            *self.evidence_source_object_ids,
        )


@dataclass(frozen=True, slots=True)
class ReportFindingRenderDecision:
    finding_id: str
    render_state: ReportFindingRenderState
    blocking_source_object_id: str | None = None
    quality_check: dict[str, str | None] | None = None

    def is_renderable(self) -> bool:
        return self.render_state == "renderable"


class SourceLifecycleRegistry:
    def __init__(self) -> None:
        self._objects: dict[str, SourceObjectRecord] = {}
        self._children_by_parent: dict[str, set[str]] = {}

    def add_object(self, record: SourceObjectRecord) -> None:
        if record.source_object_id in self._objects:
            raise SourceLifecycleError(
                SourceLifecycleViolation(
                    error_code="duplicate_source_object",
                    reason="source object is already registered",
                    blocked_resource=record.object_kind.value,
                    source_object_id=record.source_object_id,
                    tenant_id=record.tenant_id,
                    user_id=record.user_id,
                )
            )
        self._objects[record.source_object_id] = record

    def add_edge(self, edge: SourceLineageEdge) -> None:
        self._require_object(edge.parent_source_object_id, blocked_resource="source_lineage_edge")
        self._require_object(edge.child_source_object_id, blocked_resource="source_lineage_edge")
        self._children_by_parent.setdefault(edge.parent_source_object_id, set()).add(
            edge.child_source_object_id
        )

    def get_object(self, source_object_id: str) -> SourceObjectRecord:
        return self._require_object(source_object_id, blocked_resource="source_object")

    def descendants_of(self, source_object_id: str) -> list[SourceObjectRecord]:
        self._require_object(source_object_id, blocked_resource="source_lineage")
        visited: set[str] = set()
        ordered: list[SourceObjectRecord] = []
        queue: deque[str] = deque(self._children_by_parent.get(source_object_id, set()))

        while queue:
            child_id = queue.popleft()
            if child_id in visited:
                continue
            visited.add(child_id)
            ordered.append(self._require_object(child_id, blocked_resource="source_lineage"))
            queue.extend(self._children_by_parent.get(child_id, set()))

        return ordered

    def disable_source_for_deletion(
        self,
        source_object_id: str,
        *,
        deletion_request_id: str,
        disabled_at: datetime | None = None,
    ) -> list[SourceObjectRecord]:
        timestamp = disabled_at if disabled_at is not None else datetime.now(UTC)
        affected_ids = [
            source_object_id,
            *(record.source_object_id for record in self.descendants_of(source_object_id)),
        ]
        disabled_records: list[SourceObjectRecord] = []

        for affected_id in affected_ids:
            record = self._require_object(affected_id, blocked_resource="source_deletion")
            disabled_record = record.disable_for_source_deletion(
                deletion_request_id=deletion_request_id,
                disabled_at=timestamp,
            )
            self._objects[affected_id] = disabled_record
            disabled_records.append(disabled_record)

        return disabled_records

    def assert_objects_renderable(
        self,
        scope: TenantScope,
        source_object_ids: Iterable[str],
        *,
        blocked_resource: str = "report_render",
    ) -> None:
        for source_object_id in source_object_ids:
            record = self._require_object(source_object_id, blocked_resource=blocked_resource)
            assert_tenant_match(
                scope,
                resource_tenant_id=record.tenant_id,
                resource_user_id=record.user_id,
                resource_name=blocked_resource,
            )
            if not record.is_retrieval_eligible():
                raise SourceLifecycleError(
                    SourceLifecycleViolation(
                        error_code="source_retrieval_disabled",
                        reason="deleted or disabled source evidence cannot be rendered or cited",
                        blocked_resource=blocked_resource,
                        source_object_id=record.source_object_id,
                        tenant_id=scope.tenant_id,
                        user_id=scope.user_id,
                    )
                )

    def evaluate_report_findings_for_render(
        self,
        scope: TenantScope,
        candidates: Iterable[ReportFindingRenderCandidate],
    ) -> list[ReportFindingRenderDecision]:
        decisions: list[ReportFindingRenderDecision] = []

        for candidate in candidates:
            try:
                self.assert_objects_renderable(
                    scope,
                    candidate.source_object_ids(),
                    blocked_resource="report_evidence_spine",
                )
            except SourceLifecycleError as exc:
                decisions.append(
                    ReportFindingRenderDecision(
                        finding_id=candidate.finding_id,
                        render_state="retracted",
                        blocking_source_object_id=exc.violation.source_object_id,
                        quality_check=exc.violation.as_quality_check_row(check_id="T-L2-IT-016"),
                    )
                )
            else:
                decisions.append(
                    ReportFindingRenderDecision(
                        finding_id=candidate.finding_id,
                        render_state="renderable",
                    )
                )

        return decisions

    def _require_object(
        self,
        source_object_id: str,
        *,
        blocked_resource: str,
    ) -> SourceObjectRecord:
        record = self._objects.get(source_object_id)
        if record is None:
            raise SourceLifecycleError(
                SourceLifecycleViolation(
                    error_code="source_object_missing",
                    reason="source object must be registered before lineage or retrieval checks",
                    blocked_resource=blocked_resource,
                    source_object_id=source_object_id,
                )
            )
        return record


def build_source_retrieval_filters(
    scope: TenantScope,
    *,
    source_object_ids: Iterable[str] | None = None,
) -> dict[str, Any]:
    filters: dict[str, Any] = {
        "tenant_id": scope.tenant_id,
        "user_id": scope.user_id,
        "retrieval_allowed": True,
        "signed_url_allowed": True,
        "share_link_allowed": True,
        "model_context_allowed": True,
        "source_deleted_at": None,
        "blocked_lifecycle_statuses": tuple(status.value for status in BLOCKED_LIFECYCLE_STATUSES),
    }
    if source_object_ids is not None:
        filters["source_object_ids"] = tuple(source_object_ids)
    return filters


def deletion_propagation_object_kind_values() -> tuple[str, ...]:
    return tuple(kind.value for kind in DELETION_PROPAGATION_OBJECT_KINDS)


def vod_replay_deletion_object_kind_values() -> tuple[str, ...]:
    return tuple(kind.value for kind in VOD_REPLAY_DELETION_OBJECT_KINDS)


def build_vod_replay_deletion_summary(
    disabled_records: Iterable[SourceObjectRecord],
) -> dict[str, object]:
    records = tuple(disabled_records)
    relevant_records = tuple(
        record for record in records if record.object_kind in VOD_REPLAY_DELETION_OBJECT_KINDS
    )
    relevant_kinds = {record.object_kind for record in relevant_records}
    missing_kinds = tuple(
        kind.value for kind in VOD_REPLAY_DELETION_OBJECT_KINDS if kind not in relevant_kinds
    )

    return {
        "scope": "vod_replay",
        "retrieval_disablement": "synchronous",
        "async_hard_delete_pending": True,
        "synchronous_revoke_completed": all(
            _record_deletion_surfaces_disabled(record) for record in relevant_records
        ),
        "required_object_kinds": vod_replay_deletion_object_kind_values(),
        "affected_object_kinds": tuple(kind.value for kind in sorted(relevant_kinds)),
        "missing_object_kinds": missing_kinds,
        "signed_urls_revoked": _surface_disabled(
            relevant_records,
            kinds=VOD_REPLAY_SIGNED_URL_OBJECT_KINDS,
            flag_name="signed_url_allowed",
        ),
        "share_links_revoked": _surface_disabled(
            relevant_records,
            kinds=(SourceObjectKind.SHARE_LINK,),
            flag_name="share_link_allowed",
        ),
        "vod_derived_evidence_disabled": _surface_disabled(
            relevant_records,
            kinds=VOD_REPLAY_EVIDENCE_OBJECT_KINDS,
            flag_name="retrieval_allowed",
        ),
        "vod_derived_chunks_disabled": _surface_disabled(
            relevant_records,
            kinds=VOD_REPLAY_CHUNK_OBJECT_KINDS,
            flag_name="retrieval_allowed",
        ),
        "vod_derived_memory_eligibility_disabled": _surface_disabled(
            relevant_records,
            kinds=(SourceObjectKind.MEMORY_OCCURRENCE,),
            flag_name="memory_allowed",
        ),
        "model_context_disabled": _surface_disabled(
            relevant_records,
            kinds=VOD_REPLAY_DELETION_OBJECT_KINDS,
            flag_name="model_context_allowed",
        ),
        "hard_delete_completed": False,
    }


def has_vod_replay_deletion_surface(records: Iterable[SourceObjectRecord]) -> bool:
    return any(record.object_kind in VOD_REPLAY_DELETION_OBJECT_KINDS for record in records)


def _record_deletion_surfaces_disabled(record: SourceObjectRecord) -> bool:
    return (
        not record.retrieval_allowed
        and not record.signed_url_allowed
        and not record.share_link_allowed
        and not record.model_context_allowed
        and not record.memory_allowed
        and record.lifecycle_status == SourceLifecycleStatus.RETRIEVAL_DISABLED
    )


def _surface_disabled(
    records: Iterable[SourceObjectRecord],
    *,
    kinds: Iterable[SourceObjectKind],
    flag_name: str,
) -> bool:
    kind_set = set(kinds)
    scoped_records = tuple(record for record in records if record.object_kind in kind_set)
    return all(not bool(getattr(record, flag_name)) for record in scoped_records)
