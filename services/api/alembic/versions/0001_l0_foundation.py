"""Create Layer 0 foundation tables.

Revision ID: 0001_l0_foundation
Revises: None
Create Date: 2026-05-03 00:00:00+00:00
"""

from collections.abc import Sequence
from typing import Final

import sqlalchemy as sa
from alembic import op

revision: str = "0001_l0_foundation"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = ("layer_0",)
depends_on: str | Sequence[str] | None = None

CANONICAL_SUPPORT_LABELS: Final[tuple[str, ...]] = (
    "vod_confirmed",
    "timeline_supported",
    "local_log_supported",
    "stat_inferred",
    "knowledge_based",
    "limited_data",
)

LEGACY_SUPPORT_LABELS: Final[tuple[str, ...]] = (
    "confirmed_from_vod",
    "supported_by_timeline",
    "inferred_from_stats",
)

SOURCE_SESSION_STATES: Final[tuple[str, ...]] = (
    "created",
    "ingesting",
    "unfinalized",
    "post_game_eligible",
    "processing",
    "published",
    "quarantined",
    "deleted",
)

SOURCE_OBJECT_KINDS: Final[tuple[str, ...]] = (
    "source_session",
    "raw_snapshot",
    "derived_metric",
    "evidence_item",
    "coaching_claim",
    "coaching_finding",
    "player_match_report",
    "chat_chunk",
    "memory_occurrence",
    "storage_object",
    "share_link",
    "model_attempt_artifact",
)

SOURCE_OBJECT_LIFECYCLE_STATUSES: Final[tuple[str, ...]] = (
    "active",
    "quarantined",
    "processing",
    "published",
    "deletion_pending",
    "retrieval_disabled",
    "deleted",
    "deidentified",
)

SOURCE_OBJECT_VERIFICATION_LEVELS: Final[tuple[str, ...]] = (
    "none",
    "manual_preview",
    "rso_verified",
    "approved_verified",
)

SOURCE_OBJECT_OWNERSHIP_SCOPES: Final[tuple[str, ...]] = (
    "user_owned",
    "user_uploaded",
    "public_lookup",
    "system_generated",
    "shared_match_raw",
)

SOURCE_LINEAGE_DERIVATION_TYPES: Final[tuple[str, ...]] = (
    "normalized_from",
    "computed_from",
    "cited_by",
    "embedded_from",
    "clipped_from",
    "summarized_from",
    "generated_from",
)

STORAGE_PRIVACY_CLASSES: Final[tuple[str, ...]] = (
    "private_user_source",
    "private_generated",
    "redacted_diagnostic",
)

STORAGE_DELETE_STATUSES: Final[tuple[str, ...]] = (
    "active",
    "revoke_urls",
    "deletion_pending",
    "deleted",
    "delete_failed",
)

EXPORT_REQUEST_TYPES: Final[tuple[str, ...]] = ("generated_reports",)

EXPORT_REQUEST_STATUSES: Final[tuple[str, ...]] = (
    "queued",
    "processing",
    "ready",
    "failed",
    "cancelled",
    "source_deleted",
)

ANALYSIS_JOB_TYPES: Final[tuple[str, ...]] = (
    "riot_import",
    "deterministic_metrics",
    "candidate_review_windows",
    "timeline_candidate_claims",
    "coach_card_generation",
    "quality_gate",
    "source_deletion",
)

ANALYSIS_JOB_STATUSES: Final[tuple[str, ...]] = (
    "queued",
    "running",
    "succeeded",
    "failed_retryable",
    "failed_final",
    "cancelled",
    "source_deleted",
)

MODEL_ATTEMPT_ARTIFACT_KINDS: Final[tuple[str, ...]] = (
    "request",
    "response",
    "tool_trace",
    "quality_evaluation",
    "redacted_operational_audit",
)

MODEL_ATTEMPT_STATUSES: Final[tuple[str, ...]] = (
    "created",
    "succeeded",
    "failed_retryable",
    "failed_final",
    "redacted",
    "deleted",
)

MODEL_ATTEMPT_REDACTION_STATUSES: Final[tuple[str, ...]] = (
    "not_required",
    "pending",
    "redacted",
    "deleted",
    "failed",
)

L0_PRODUCTION_TABLES: Final[tuple[str, ...]] = (
    "tenants",
    "users",
    "tenant_memberships",
    "consent_requests",
    "export_requests",
    "deletion_requests",
    "support_labels",
    "source_sessions",
    "storage_objects",
    "source_objects",
    "source_lineage_edges",
    "analysis_jobs",
    "model_attempt_artifacts",
)

L0_SHARED_SCHEMA_STUBS: Final[tuple[str, ...]] = (
    "evidence_items_json_schema",
    "coaching_claims_json_schema",
    "coaching_findings_json_schema",
    "report_envelope_json_schema",
    "vod_citation_shape",
    "chat_citation_shape",
    "habit_citation_shape",
)

L0_FORBIDDEN_FUTURE_TABLES: Final[tuple[str, ...]] = (
    "vod_assets",
    "vod_analysis_jobs",
    "vod_segments",
    "replay_assets",
    "replay_render_jobs",
    "coach_chat_threads",
    "coach_chat_messages",
    "coach_knowledge_chunks",
    "practice_habits",
    "habit_attempts",
    "mistake_patterns",
    "mistake_pattern_occurrences",
    "billing_customers",
    "subscriptions",
    "review_credit_ledger",
    "native_capture_sessions",
    "local_log_windows",
)


def _timestamps() -> tuple[sa.Column[sa.DateTime], sa.Column[sa.DateTime]]:
    return (
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def upgrade() -> None:
    op.create_table(
        "tenants",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("display_name", sa.String(length=160), nullable=True),
        *_timestamps(),
    )
    op.create_table(
        "users",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=True),
        sa.Column("supabase_user_id", sa.String(length=128), nullable=True, unique=True),
        *_timestamps(),
    )
    op.create_table(
        "tenant_memberships",
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), primary_key=True),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("role", sa.String(length=32), nullable=False),
        *_timestamps(),
    )
    op.create_table(
        "consent_requests",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("consent_type", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        *_timestamps(),
    )
    op.create_table(
        "export_requests",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("request_type", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("requested_report_ids", sa.JSON(), nullable=False),
        sa.Column("artifact_generation", sa.String(length=80), nullable=False),
        sa.Column("download_url", sa.String(length=512), nullable=True),
        sa.Column("signed_url_allowed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("share_link_allowed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        sa.CheckConstraint(
            "request_type in ("
            + ", ".join(f"'{request_type}'" for request_type in EXPORT_REQUEST_TYPES)
            + ")",
            name="ck_export_requests_type",
        ),
        sa.CheckConstraint(
            "status in (" + ", ".join(f"'{status}'" for status in EXPORT_REQUEST_STATUSES) + ")",
            name="ck_export_requests_status",
        ),
        sa.CheckConstraint(
            "signed_url_allowed = false and share_link_allowed = false",
            name="ck_export_requests_l0_no_share_or_signed_url",
        ),
    )
    op.create_table(
        "deletion_requests",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        *_timestamps(),
    )
    op.create_table(
        "support_labels",
        sa.Column("label", sa.String(length=32), primary_key=True),
        sa.Column("description", sa.String(length=240), nullable=False),
    )
    support_labels = sa.table(
        "support_labels",
        sa.column("label", sa.String(length=32)),
        sa.column("description", sa.String(length=240)),
    )
    op.bulk_insert(
        support_labels,
        [
            {"label": label, "description": f"Canonical support label: {label}"}
            for label in CANONICAL_SUPPORT_LABELS
        ],
    )
    op.create_table(
        "source_sessions",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("source_type", sa.String(length=80), nullable=False),
        sa.Column("state", sa.String(length=48), nullable=False),
        sa.Column("active_match_detected", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("retrieval_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("consent_valid", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("analysis_allowed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finalized_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("source_deleted_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        sa.CheckConstraint(
            "state in (" + ", ".join(f"'{state}'" for state in SOURCE_SESSION_STATES) + ")",
            name="ck_source_sessions_state",
        ),
    )
    op.create_table(
        "storage_objects",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "source_session_id",
            sa.String(length=64),
            sa.ForeignKey("source_sessions.id"),
            nullable=True,
        ),
        sa.Column("bucket", sa.String(length=120), nullable=False),
        sa.Column("object_key_token", sa.String(length=512), nullable=False),
        sa.Column("content_type", sa.String(length=160), nullable=False),
        sa.Column("byte_size", sa.Integer(), nullable=False),
        sa.Column("checksum_sha256", sa.String(length=64), nullable=True),
        sa.Column("privacy_class", sa.String(length=80), nullable=False),
        sa.Column("contains_audio", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("contains_chat", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column(
            "contains_third_party_identifiers",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
        sa.Column("retrieval_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("signed_url_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("delete_status", sa.String(length=48), nullable=False, server_default="active"),
        sa.Column("deletion_requested_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("deletion_verified_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        sa.CheckConstraint("byte_size >= 0", name="ck_storage_objects_byte_size_nonnegative"),
        sa.CheckConstraint(
            "privacy_class in ("
            + ", ".join(f"'{privacy_class}'" for privacy_class in STORAGE_PRIVACY_CLASSES)
            + ")",
            name="ck_storage_objects_privacy_class",
        ),
        sa.CheckConstraint(
            "delete_status in ("
            + ", ".join(f"'{status}'" for status in STORAGE_DELETE_STATUSES)
            + ")",
            name="ck_storage_objects_delete_status",
        ),
    )
    op.create_table(
        "source_objects",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "source_session_id",
            sa.String(length=64),
            sa.ForeignKey("source_sessions.id"),
            nullable=False,
        ),
        sa.Column(
            "storage_object_id",
            sa.String(length=64),
            sa.ForeignKey("storage_objects.id"),
            nullable=True,
        ),
        sa.Column("source_kind", sa.String(length=80), nullable=False),
        sa.Column("source_table", sa.String(length=120), nullable=True),
        sa.Column("source_pk", sa.String(length=160), nullable=True),
        sa.Column("match_id", sa.String(length=64), nullable=True),
        sa.Column("user_match_subject_id", sa.String(length=64), nullable=True),
        sa.Column(
            "verification_level", sa.String(length=48), nullable=False, server_default="none"
        ),
        sa.Column(
            "ownership_scope",
            sa.String(length=48),
            nullable=False,
            server_default="user_owned",
        ),
        sa.Column(
            "lifecycle_status", sa.String(length=48), nullable=False, server_default="active"
        ),
        sa.Column("post_game_eligible_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("retention_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "consent_request_id",
            sa.String(length=64),
            sa.ForeignKey("consent_requests.id"),
            nullable=True,
        ),
        sa.Column("source_hash", sa.String(length=64), nullable=True),
        sa.Column("source_deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("retrieval_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("signed_url_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("share_link_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("model_context_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("memory_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("retrieval_disabled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "deletion_request_id",
            sa.String(length=64),
            sa.ForeignKey("deletion_requests.id"),
            nullable=True,
        ),
        *_timestamps(),
        sa.CheckConstraint(
            "source_kind in (" + ", ".join(f"'{kind}'" for kind in SOURCE_OBJECT_KINDS) + ")",
            name="ck_source_objects_source_kind",
        ),
        sa.CheckConstraint(
            "verification_level in ("
            + ", ".join(f"'{level}'" for level in SOURCE_OBJECT_VERIFICATION_LEVELS)
            + ")",
            name="ck_source_objects_verification_level",
        ),
        sa.CheckConstraint(
            "ownership_scope in ("
            + ", ".join(f"'{scope}'" for scope in SOURCE_OBJECT_OWNERSHIP_SCOPES)
            + ")",
            name="ck_source_objects_ownership_scope",
        ),
        sa.CheckConstraint(
            "lifecycle_status in ("
            + ", ".join(f"'{status}'" for status in SOURCE_OBJECT_LIFECYCLE_STATUSES)
            + ")",
            name="ck_source_objects_lifecycle_status",
        ),
    )
    op.create_table(
        "source_lineage_edges",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "parent_source_object_id",
            sa.String(length=64),
            sa.ForeignKey("source_objects.id"),
            nullable=False,
        ),
        sa.Column(
            "child_source_object_id",
            sa.String(length=64),
            sa.ForeignKey("source_objects.id"),
            nullable=False,
        ),
        sa.Column("derivation_type", sa.String(length=80), nullable=False),
        sa.Column("input_digest", sa.String(length=128), nullable=True),
        *_timestamps(),
        sa.CheckConstraint(
            "parent_source_object_id <> child_source_object_id",
            name="ck_source_lineage_edges_no_self_edge",
        ),
        sa.CheckConstraint(
            "derivation_type in ("
            + ", ".join(f"'{kind}'" for kind in SOURCE_LINEAGE_DERIVATION_TYPES)
            + ")",
            name="ck_source_lineage_edges_derivation_type",
        ),
        sa.UniqueConstraint(
            "parent_source_object_id",
            "child_source_object_id",
            "derivation_type",
            name="uq_source_lineage_edges_parent_child_derivation",
        ),
    )
    op.create_table(
        "analysis_jobs",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "source_session_id",
            sa.String(length=64),
            sa.ForeignKey("source_sessions.id"),
            nullable=True,
        ),
        sa.Column(
            "source_object_id",
            sa.String(length=64),
            sa.ForeignKey("source_objects.id"),
            nullable=True,
        ),
        sa.Column("job_type", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("idempotency_key", sa.String(length=160), nullable=False),
        sa.Column("queue_name", sa.String(length=80), nullable=False),
        sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_attempts", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("not_before_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("source_deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error_code", sa.String(length=120), nullable=True),
        *_timestamps(),
        sa.CheckConstraint(
            "job_type in (" + ", ".join(f"'{job_type}'" for job_type in ANALYSIS_JOB_TYPES) + ")",
            name="ck_analysis_jobs_job_type",
        ),
        sa.CheckConstraint(
            "status in (" + ", ".join(f"'{status}'" for status in ANALYSIS_JOB_STATUSES) + ")",
            name="ck_analysis_jobs_status",
        ),
        sa.CheckConstraint("attempt_count >= 0", name="ck_analysis_jobs_attempt_count"),
        sa.CheckConstraint("max_attempts > 0", name="ck_analysis_jobs_max_attempts"),
        sa.UniqueConstraint(
            "tenant_id", "idempotency_key", name="uq_analysis_jobs_tenant_idempotency"
        ),
    )
    op.create_table(
        "model_attempt_artifacts",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "source_session_id",
            sa.String(length=64),
            sa.ForeignKey("source_sessions.id"),
            nullable=True,
        ),
        sa.Column(
            "source_object_id",
            sa.String(length=64),
            sa.ForeignKey("source_objects.id"),
            nullable=True,
        ),
        sa.Column(
            "analysis_job_id",
            sa.String(length=64),
            sa.ForeignKey("analysis_jobs.id"),
            nullable=True,
        ),
        sa.Column(
            "storage_object_id",
            sa.String(length=64),
            sa.ForeignKey("storage_objects.id"),
            nullable=True,
        ),
        sa.Column("artifact_kind", sa.String(length=80), nullable=False),
        sa.Column("attempt_type", sa.String(length=80), nullable=False),
        sa.Column("provider", sa.String(length=80), nullable=False),
        sa.Column("model", sa.String(length=120), nullable=False),
        sa.Column("prompt_version", sa.String(length=80), nullable=False),
        sa.Column("model_version", sa.String(length=80), nullable=False),
        sa.Column("generator_version", sa.String(length=80), nullable=False),
        sa.Column("input_digest", sa.String(length=128), nullable=False),
        sa.Column("output_digest", sa.String(length=128), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("contains_source_content", sa.Boolean(), nullable=False),
        sa.Column("content_redaction_status", sa.String(length=48), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=True),
        sa.Column("redacted_payload_summary", sa.JSON(), nullable=True),
        sa.Column("redacted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("source_deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "deletion_request_id",
            sa.String(length=64),
            sa.ForeignKey("deletion_requests.id"),
            nullable=True,
        ),
        sa.Column("retention_expires_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        sa.CheckConstraint(
            "artifact_kind in ("
            + ", ".join(f"'{kind}'" for kind in MODEL_ATTEMPT_ARTIFACT_KINDS)
            + ")",
            name="ck_model_attempt_artifacts_kind",
        ),
        sa.CheckConstraint(
            "status in (" + ", ".join(f"'{status}'" for status in MODEL_ATTEMPT_STATUSES) + ")",
            name="ck_model_attempt_artifacts_status",
        ),
        sa.CheckConstraint(
            "content_redaction_status in ("
            + ", ".join(f"'{status}'" for status in MODEL_ATTEMPT_REDACTION_STATUSES)
            + ")",
            name="ck_model_attempt_artifacts_redaction_status",
        ),
        sa.CheckConstraint(
            "contains_source_content = true or content_redaction_status = 'not_required'",
            name="ck_model_attempt_artifacts_non_content_redaction",
        ),
    )


def downgrade() -> None:
    for table_name in reversed(L0_PRODUCTION_TABLES):
        op.drop_table(table_name)
