"""Create Layer 2 report and evidence-spine tables.

Revision ID: 0003_l2_report_core
Revises: 0002_l1_riot_read_path
Create Date: 2026-05-04 00:00:00+00:00
"""

from collections.abc import Sequence
from datetime import datetime
from typing import Final

import sqlalchemy as sa
from alembic import op

revision: str = "0003_l2_report_core"
down_revision: str | None = "0002_l1_riot_read_path"
branch_labels: str | Sequence[str] | None = ("layer_2",)
depends_on: str | Sequence[str] | None = None

SUPPORT_LABELS: Final[tuple[str, ...]] = (
    "vod_confirmed",
    "timeline_supported",
    "local_log_supported",
    "stat_inferred",
    "knowledge_based",
    "limited_data",
)

REPORT_STATUSES: Final[tuple[str, ...]] = ("draft", "published", "retracted", "deleted")
QUALITY_STATUSES: Final[tuple[str, ...]] = ("pass", "limited_data", "fail", "retracted")
SOURCE_MODES: Final[tuple[str, ...]] = (
    "timeline_only",
    "clip_uploaded",
    "vod_window",
    "local_capture",
)
CLAIM_ROLES: Final[tuple[str, ...]] = (
    "primary_improvement",
    "positive_behavior",
    "fact",
    "interpretation",
    "alternative",
    "habit",
    "limitation",
)
CLAIM_TYPES: Final[tuple[str, ...]] = (
    "match_specific",
    "coaching_interpretation",
    "generic_knowledge",
    "privacy_limit",
)
EVIDENCE_REF_ROLES: Final[tuple[str, ...]] = (
    "primary",
    "supporting",
    "context",
    "limitation",
    "contradiction",
)
QUALITY_CHECK_CODES: Final[tuple[str, ...]] = (
    "missing_evidence",
    "unsupported_claim",
    "live_advice",
    "hidden_information",
    "primary_habit_count",
    "positive_behavior_missing",
    "deleted_source_evidence",
    "cross_user_evidence",
    "invalid_enum",
)

L2_PRODUCTION_TABLES: Final[tuple[str, ...]] = (
    "player_match_reports",
    "reviewed_moments",
    "coaching_findings",
    "coaching_claims",
    "claim_evidence_refs",
    "report_quality_checks",
)

L2_FORBIDDEN_FUTURE_TABLES: Final[tuple[str, ...]] = (
    "subscription_entitlements",
    "usage_events",
    "report_entitlement_snapshots",
    "vod_assets",
    "vod_analysis_jobs",
    "vod_segments",
    "replay_assets",
    "replay_render_jobs",
    "coach_chat_threads",
    "coach_chat_messages",
    "practice_habits",
    "habit_attempts",
    "mistake_patterns",
    "mistake_pattern_occurrences",
    "stripe_customers",
    "stripe_subscriptions",
    "review_credits",
    "vod_credit_ledger",
    "native_capture_sessions",
    "local_log_windows",
)


def _timestamps() -> tuple[sa.Column[datetime], sa.Column[datetime]]:
    return (
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def _in_constraint(column_name: str, values: tuple[str, ...], name: str) -> sa.CheckConstraint:
    return sa.CheckConstraint(
        f"{column_name} in (" + ", ".join(f"'{value}'" for value in values) + ")",
        name=name,
    )


def upgrade() -> None:
    op.create_table(
        "player_match_reports",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "user_match_subject_id",
            sa.String(length=64),
            sa.ForeignKey("user_match_subjects.id"),
            nullable=False,
        ),
        sa.Column(
            "riot_account_link_id",
            sa.String(length=64),
            sa.ForeignKey("user_riot_account_links.id"),
            nullable=True,
        ),
        sa.Column(
            "riot_match_id",
            sa.String(length=64),
            sa.ForeignKey("matches.riot_match_id"),
            nullable=False,
        ),
        sa.Column("puuid", sa.String(length=128), nullable=False),
        sa.Column("tier", sa.String(length=80), nullable=False),
        sa.Column("report_schema_version", sa.String(length=40), nullable=False),
        sa.Column("generator_version", sa.String(length=80), nullable=False),
        sa.Column("prompt_version", sa.String(length=80), nullable=True),
        sa.Column("model_version", sa.String(length=120), nullable=True),
        sa.Column("input_digest", sa.String(length=128), nullable=False),
        sa.Column("supersedes_report_id", sa.String(length=64), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("analysis_level", sa.String(length=64), nullable=False),
        sa.Column("data_limitations_json", sa.JSON(), nullable=False),
        sa.Column("report_payload_json", sa.JSON(), nullable=False),
        sa.Column("quality_score", sa.Numeric(precision=5, scale=4), nullable=False),
        sa.Column("quality_status", sa.String(length=32), nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("status", REPORT_STATUSES, "ck_player_match_reports_status"),
        _in_constraint(
            "quality_status",
            QUALITY_STATUSES,
            "ck_player_match_reports_quality_status",
        ),
        sa.CheckConstraint(
            "quality_score >= 0 and quality_score <= 1",
            name="ck_player_match_reports_quality_score",
        ),
        sa.UniqueConstraint("tenant_id", "input_digest", name="uq_player_match_reports_input"),
    )
    op.create_table(
        "reviewed_moments",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "riot_match_id",
            sa.String(length=64),
            sa.ForeignKey("matches.riot_match_id"),
            nullable=False,
        ),
        sa.Column(
            "user_match_subject_id",
            sa.String(length=64),
            sa.ForeignKey("user_match_subjects.id"),
            nullable=True,
        ),
        sa.Column(
            "review_window_id",
            sa.String(length=64),
            sa.ForeignKey("review_windows.id"),
            nullable=True,
        ),
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column("champion_id", sa.Integer(), nullable=True),
        sa.Column("source_mode", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("coach_verdict", sa.String(length=600), nullable=False),
        sa.Column("primary_finding_id", sa.String(length=64), nullable=True),
        sa.Column("positive_finding_id", sa.String(length=64), nullable=True),
        sa.Column("primary_habit_id", sa.String(length=64), nullable=True),
        sa.Column("quality_status", sa.String(length=32), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("source_mode", SOURCE_MODES, "ck_reviewed_moments_source_mode"),
        _in_constraint("quality_status", QUALITY_STATUSES, "ck_reviewed_moments_quality_status"),
    )
    op.create_table(
        "coaching_findings",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "riot_match_id",
            sa.String(length=64),
            sa.ForeignKey("matches.riot_match_id"),
            nullable=False,
        ),
        sa.Column(
            "user_match_subject_id",
            sa.String(length=64),
            sa.ForeignKey("user_match_subjects.id"),
            nullable=True,
        ),
        sa.Column(
            "report_id",
            sa.String(length=64),
            sa.ForeignKey("player_match_reports.id"),
            nullable=True,
        ),
        sa.Column(
            "reviewed_moment_id",
            sa.String(length=64),
            sa.ForeignKey("reviewed_moments.id"),
            nullable=True,
        ),
        sa.Column("finding_schema_version", sa.String(length=40), nullable=False),
        sa.Column("finding_key", sa.String(length=120), nullable=True),
        sa.Column("pattern_key", sa.String(length=120), nullable=True),
        sa.Column("category", sa.String(length=80), nullable=False),
        sa.Column("severity", sa.String(length=40), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("what_happened", sa.String(length=1200), nullable=False),
        sa.Column("why_it_matters", sa.String(length=1200), nullable=False),
        sa.Column("better_play", sa.String(length=1200), nullable=True),
        sa.Column("positive_feedback", sa.String(length=1200), nullable=True),
        sa.Column("repeatable_cue", sa.String(length=400), nullable=True),
        sa.Column("practice_habit", sa.String(length=400), nullable=True),
        sa.Column("primary_claim_id", sa.String(length=64), nullable=True),
        sa.Column(
            "overall_support_label",
            sa.String(length=32),
            sa.ForeignKey("support_labels.label"),
            nullable=False,
        ),
        sa.Column("confidence", sa.Numeric(precision=5, scale=4), nullable=False),
        sa.Column("confidence_reason", sa.String(length=600), nullable=True),
        sa.Column("impact_score", sa.Numeric(precision=5, scale=4), nullable=True),
        sa.Column("data_limitations_json", sa.JSON(), nullable=False),
        sa.Column("quality_status", sa.String(length=32), nullable=False),
        sa.Column("publication_status", sa.String(length=32), nullable=False),
        sa.Column("memory_eligible", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("game_time_start_ms", sa.Integer(), nullable=True),
        sa.Column("game_time_end_ms", sa.Integer(), nullable=True),
        sa.Column("video_time_start_ms", sa.Integer(), nullable=True),
        sa.Column("video_time_end_ms", sa.Integer(), nullable=True),
        sa.Column("source_deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("payload_json", sa.JSON(), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("overall_support_label", SUPPORT_LABELS, "ck_findings_support_label"),
        _in_constraint("quality_status", QUALITY_STATUSES, "ck_findings_quality_status"),
        _in_constraint("publication_status", REPORT_STATUSES, "ck_findings_publication_status"),
        sa.CheckConstraint(
            "confidence > 0 and confidence <= 1",
            name="ck_findings_confidence",
        ),
    )
    op.create_table(
        "coaching_claims",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column(
            "finding_id",
            sa.String(length=64),
            sa.ForeignKey("coaching_findings.id"),
            nullable=False,
        ),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "riot_match_id",
            sa.String(length=64),
            sa.ForeignKey("matches.riot_match_id"),
            nullable=True,
        ),
        sa.Column(
            "user_match_subject_id",
            sa.String(length=64),
            sa.ForeignKey("user_match_subjects.id"),
            nullable=True,
        ),
        sa.Column("claim_order", sa.Integer(), nullable=False),
        sa.Column("claim_role", sa.String(length=64), nullable=False),
        sa.Column("claim_type", sa.String(length=64), nullable=False),
        sa.Column("claim_text", sa.String(length=1600), nullable=False),
        sa.Column(
            "support_label",
            sa.String(length=32),
            sa.ForeignKey("support_labels.label"),
            nullable=False,
        ),
        sa.Column("confidence", sa.Numeric(precision=5, scale=4), nullable=False),
        sa.Column("confidence_reason", sa.String(length=600), nullable=True),
        sa.Column("known_json", sa.JSON(), nullable=False),
        sa.Column("inferred_json", sa.JSON(), nullable=False),
        sa.Column("unknown_json", sa.JSON(), nullable=False),
        sa.Column("requires_vod", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("requires_local_log", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column(
            "hidden_information_risk",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
        sa.Column("game_time_start_ms", sa.Integer(), nullable=True),
        sa.Column("game_time_end_ms", sa.Integer(), nullable=True),
        sa.Column("video_time_start_ms", sa.Integer(), nullable=True),
        sa.Column("video_time_end_ms", sa.Integer(), nullable=True),
        sa.Column("quality_status", sa.String(length=32), nullable=False),
        sa.Column("source_deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("retrieval_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        *_timestamps(),
        _in_constraint("claim_role", CLAIM_ROLES, "ck_claims_role"),
        _in_constraint("claim_type", CLAIM_TYPES, "ck_claims_type"),
        _in_constraint("support_label", SUPPORT_LABELS, "ck_claims_support_label"),
        _in_constraint("quality_status", QUALITY_STATUSES, "ck_claims_quality_status"),
        sa.CheckConstraint("claim_order >= 0", name="ck_claims_order"),
        sa.CheckConstraint("confidence > 0 and confidence <= 1", name="ck_claims_confidence"),
    )
    op.create_table(
        "claim_evidence_refs",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column(
            "claim_id",
            sa.String(length=64),
            sa.ForeignKey("coaching_claims.id"),
            nullable=False,
        ),
        sa.Column(
            "evidence_item_id",
            sa.String(length=64),
            sa.ForeignKey("evidence_items.id"),
            nullable=False,
        ),
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column("citation_summary", sa.String(length=600), nullable=True),
        sa.Column("confidence", sa.Numeric(precision=5, scale=4), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        _in_constraint("role", EVIDENCE_REF_ROLES, "ck_claim_evidence_refs_role"),
        sa.CheckConstraint(
            "confidence is null or (confidence > 0 and confidence <= 1)",
            name="ck_claim_evidence_refs_confidence",
        ),
        sa.UniqueConstraint(
            "claim_id",
            "evidence_item_id",
            "role",
            name="uq_claim_evidence_refs_claim_evidence_role",
        ),
    )
    op.create_table(
        "report_quality_checks",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "report_id",
            sa.String(length=64),
            sa.ForeignKey("player_match_reports.id"),
            nullable=False,
        ),
        sa.Column("check_code", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("severity", sa.String(length=32), nullable=False),
        sa.Column("details_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        _in_constraint("check_code", QUALITY_CHECK_CODES, "ck_report_quality_checks_code"),
        _in_constraint("status", QUALITY_STATUSES, "ck_report_quality_checks_status"),
    )


def downgrade() -> None:
    for table_name in reversed(L2_PRODUCTION_TABLES):
        op.drop_table(table_name)
