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
        sa.Column("status", sa.String(length=32), nullable=False),
        *_timestamps(),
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
        sa.Column("bucket", sa.String(length=120), nullable=False),
        sa.Column("object_key", sa.String(length=512), nullable=False),
        sa.Column("checksum_sha256", sa.String(length=64), nullable=True),
        sa.Column("retrieval_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("signed_url_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
    )
    op.create_table(
        "source_objects",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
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
        sa.Column("object_type", sa.String(length=80), nullable=False),
        sa.Column("retrieval_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("signed_url_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        *_timestamps(),
    )
    op.create_table(
        "source_lineage_edges",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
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
        sa.Column("edge_type", sa.String(length=80), nullable=False),
        *_timestamps(),
    )
    op.create_table(
        "analysis_jobs",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column(
            "source_session_id",
            sa.String(length=64),
            sa.ForeignKey("source_sessions.id"),
            nullable=True,
        ),
        sa.Column("job_type", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("idempotency_key", sa.String(length=160), nullable=True, unique=True),
        *_timestamps(),
    )
    op.create_table(
        "model_attempt_artifacts",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column(
            "source_session_id",
            sa.String(length=64),
            sa.ForeignKey("source_sessions.id"),
            nullable=True,
        ),
        sa.Column(
            "storage_object_id",
            sa.String(length=64),
            sa.ForeignKey("storage_objects.id"),
            nullable=True,
        ),
        sa.Column("attempt_type", sa.String(length=80), nullable=False),
        sa.Column("provider", sa.String(length=80), nullable=False),
        sa.Column("model", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        *_timestamps(),
    )


def downgrade() -> None:
    for table_name in reversed(L0_PRODUCTION_TABLES):
        op.drop_table(table_name)
