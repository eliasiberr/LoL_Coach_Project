"""Create Layer 2.5 entitlement and usage scaffolding tables.

Revision ID: 0004_l2_5_entitlement_scaffold
Revises: 0003_l2_report_core
Create Date: 2026-05-04 00:00:00+00:00
"""

from collections.abc import Sequence
from datetime import datetime
from typing import Final

import sqlalchemy as sa
from alembic import op

revision: str = "0004_l2_5_entitlement_scaffold"
down_revision: str | None = "0003_l2_report_core"
branch_labels: str | Sequence[str] | None = ("layer_2_5",)
depends_on: str | Sequence[str] | None = None

L2_5_PRODUCTION_TABLES: Final[tuple[str, ...]] = (
    "subscription_entitlements",
    "usage_events",
    "report_entitlement_snapshots",
)

L2_5_FORBIDDEN_FUTURE_TABLES: Final[tuple[str, ...]] = (
    "review_credits",
    "vod_credit_ledger",
    "billing_events",
    "stripe_customers",
    "stripe_subscriptions",
    "coach_chat_threads",
    "coach_chat_messages",
    "coach_knowledge_chunks",
    "share_links",
    "vod_assets",
    "vod_analysis_jobs",
    "vod_segments",
    "replay_assets",
    "replay_render_jobs",
    "practice_habits",
    "habit_attempts",
    "mistake_patterns",
    "mistake_pattern_occurrences",
    "native_capture_sessions",
    "local_log_windows",
)

PLAN_KEYS: Final[tuple[str, ...]] = (
    "free_coach_memo",
    "core_habit_coach",
    "private_beta_review_units",
)

REPORT_DEPTHS: Final[tuple[str, ...]] = (
    "free_coach_memo",
    "core_habit_coach",
    "provisional_review_unit",
)

USAGE_EVENT_TYPES: Final[tuple[str, ...]] = (
    "free_coach_card_created",
    "core_habit_coach_report_created",
    "provisional_review_unit_reserved",
    "provisional_review_unit_released",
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
        "subscription_entitlements",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("plan_key", sa.String(length=80), nullable=False),
        sa.Column("report_limit_monthly", sa.Integer(), nullable=False),
        sa.Column("free_coach_card_limit_weekly", sa.Integer(), nullable=False),
        sa.Column("chat_answer_limit_monthly", sa.Integer(), nullable=True),
        sa.Column("local_logs_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("vod_review_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("vod_credits_included_monthly", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("current_period_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("current_period_end", sa.DateTime(timezone=True), nullable=False),
        *_timestamps(),
        _in_constraint("plan_key", PLAN_KEYS, "ck_subscription_entitlements_plan_key"),
        sa.CheckConstraint(
            "report_limit_monthly >= 0 and free_coach_card_limit_weekly >= 0",
            name="ck_subscription_entitlements_report_limits",
        ),
        sa.CheckConstraint(
            "chat_answer_limit_monthly is null or chat_answer_limit_monthly >= 0",
            name="ck_subscription_entitlements_chat_limit",
        ),
        sa.CheckConstraint(
            "vod_credits_included_monthly = 0 and vod_review_enabled = false "
            "and local_logs_enabled = false",
            name="ck_subscription_entitlements_l25_no_vod_or_local_log_entitlement",
        ),
        sa.CheckConstraint(
            "current_period_end > current_period_start",
            name="ck_subscription_entitlements_period",
        ),
        sa.UniqueConstraint("tenant_id", "user_id", "plan_key", name="uq_entitlements_user_plan"),
    )
    op.create_table(
        "usage_events",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("event_type", sa.String(length=80), nullable=False),
        sa.Column(
            "related_report_id",
            sa.String(length=64),
            sa.ForeignKey("player_match_reports.id"),
            nullable=True,
        ),
        sa.Column("related_vod_job_id", sa.String(length=64), nullable=True),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        _in_constraint("event_type", USAGE_EVENT_TYPES, "ck_usage_events_type"),
        sa.CheckConstraint("quantity > 0", name="ck_usage_events_quantity_positive"),
        sa.CheckConstraint(
            "related_vod_job_id is null",
            name="ck_usage_events_l25_no_real_vod_job_link",
        ),
    )
    op.create_table(
        "report_entitlement_snapshots",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column(
            "report_id",
            sa.String(length=64),
            sa.ForeignKey("player_match_reports.id"),
            nullable=False,
        ),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("plan_key", sa.String(length=80), nullable=False),
        sa.Column("report_depth", sa.String(length=80), nullable=False),
        sa.Column("available_sections_json", sa.JSON(), nullable=False),
        sa.Column("locked_sections_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        _in_constraint("plan_key", PLAN_KEYS, "ck_report_entitlement_snapshots_plan_key"),
        _in_constraint("report_depth", REPORT_DEPTHS, "ck_report_entitlement_snapshots_depth"),
        sa.UniqueConstraint("tenant_id", "report_id", name="uq_report_entitlement_snapshot_report"),
    )


def downgrade() -> None:
    op.drop_table("report_entitlement_snapshots")
    op.drop_table("usage_events")
    op.drop_table("subscription_entitlements")
