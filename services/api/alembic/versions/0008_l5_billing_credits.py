"""Create Layer 5 billing and review-credit tables.

Revision ID: 0008_l5_billing_credits
Revises: 0007_l4_habit_memory
Create Date: 2026-05-06 00:00:00+00:00
"""

from collections.abc import Sequence
from datetime import datetime
from typing import Final

import sqlalchemy as sa
from alembic import op

revision: str = "0008_l5_billing_credits"
down_revision: str | None = "0007_l4_habit_memory"
branch_labels: str | Sequence[str] | None = ("layer_5",)
depends_on: str | Sequence[str] | None = None

L5_PRODUCTION_TABLES: Final[tuple[str, ...]] = (
    "review_credits",
    "vod_credit_ledger",
    "stripe_customers",
    "stripe_subscriptions",
    "billing_events",
)

L5_FORBIDDEN_FUTURE_TABLES: Final[tuple[str, ...]] = (
    "native_capture_sessions",
    "local_capture_logs",
    "local_log_windows",
    "full_game_vod_reviews",
    "full_replay_automation_jobs",
    "full_history_chat_threads",
    "full_history_chat_messages",
    "role_expansion_profiles",
    "broad_dashboard_widgets",
)

LAYER_5_PLAN_KEYS: Final[tuple[str, ...]] = (
    "free_coach_memo",
    "core_habit_coach",
    "vod_review_pass",
    "pro_review_credits",
)

REVIEW_CREDIT_SCOPES: Final[tuple[str, ...]] = ("selected_moment_vod",)

REVIEW_CREDIT_STATUSES: Final[tuple[str, ...]] = (
    "available",
    "held",
    "consumed",
    "refunded",
    "expired",
)

REVIEW_CREDIT_SOURCES: Final[tuple[str, ...]] = (
    "monthly_pro_grant",
    "one_off_vod_review_pass",
    "manual_support_adjustment",
)

LEDGER_EVENT_TYPES: Final[tuple[str, ...]] = (
    "credit_granted",
    "credit_held",
    "credit_released",
    "credit_consumed",
    "credit_refunded",
    "credit_restored",
)

LEDGER_REASON_CODES: Final[tuple[str, ...]] = (
    "monthly_pro_grant",
    "one_off_vod_review_pass",
    "selected_moment_review_started",
    "usable_review_published",
    "technical_failure",
    "quality_gate_failed",
    "no_usable_review",
    "partial_result_declined",
)

STRIPE_SUBSCRIPTION_STATUSES: Final[tuple[str, ...]] = (
    "incomplete",
    "trialing",
    "active",
    "past_due",
    "cancel_requested",
    "cancelled",
    "unpaid",
)

BILLING_EVENT_TYPES: Final[tuple[str, ...]] = (
    "checkout_session_created",
    "subscription_started",
    "subscription_renewed",
    "subscription_cancel_requested",
    "subscription_cancelled",
    "payment_failed",
    "credit_refunded",
    "credit_restored",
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
        "review_credits",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("credit_scope", sa.String(length=80), nullable=False),
        sa.Column("source", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("remaining_units", sa.Integer(), nullable=False),
        sa.Column("included_monthly", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("rollover_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("related_subscription_id", sa.String(length=64), nullable=True),
        sa.Column(
            "related_report_id",
            sa.String(length=64),
            sa.ForeignKey("player_match_reports.id"),
            nullable=True,
        ),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        *_timestamps(),
        _in_constraint("credit_scope", REVIEW_CREDIT_SCOPES, "ck_review_credits_scope"),
        _in_constraint("source", REVIEW_CREDIT_SOURCES, "ck_review_credits_source"),
        _in_constraint("status", REVIEW_CREDIT_STATUSES, "ck_review_credits_status"),
        sa.CheckConstraint(
            "remaining_units >= 0 and remaining_units <= 1",
            name="ck_review_credits_single_selected_moment_unit",
        ),
        sa.CheckConstraint(
            "credit_scope = 'selected_moment_vod'",
            name="ck_review_credits_selected_moment_only",
        ),
        sa.UniqueConstraint("tenant_id", "id", name="uq_review_credits_tenant_id"),
    )
    op.create_table(
        "vod_credit_ledger",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "review_credit_id",
            sa.String(length=64),
            sa.ForeignKey("review_credits.id"),
            nullable=False,
        ),
        sa.Column("event_type", sa.String(length=80), nullable=False),
        sa.Column("reason_code", sa.String(length=80), nullable=False),
        sa.Column("review_scope", sa.String(length=80), nullable=False),
        sa.Column("quantity_delta", sa.Integer(), nullable=False),
        sa.Column(
            "related_vod_analysis_job_id",
            sa.String(length=64),
            sa.ForeignKey("vod_analysis_jobs.id"),
            nullable=True,
        ),
        sa.Column(
            "related_replay_render_job_id",
            sa.String(length=64),
            sa.ForeignKey("replay_render_jobs.id"),
            nullable=True,
        ),
        sa.Column(
            "related_report_id",
            sa.String(length=64),
            sa.ForeignKey("player_match_reports.id"),
            nullable=True,
        ),
        sa.Column("partial_result_accepted", sa.Boolean(), nullable=True),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        _in_constraint("event_type", LEDGER_EVENT_TYPES, "ck_vod_credit_ledger_event_type"),
        _in_constraint("reason_code", LEDGER_REASON_CODES, "ck_vod_credit_ledger_reason_code"),
        _in_constraint("review_scope", REVIEW_CREDIT_SCOPES, "ck_vod_credit_ledger_scope"),
        sa.CheckConstraint("quantity_delta <> 0", name="ck_vod_credit_ledger_nonzero_delta"),
        sa.CheckConstraint(
            "(event_type in ("
            "'credit_granted', 'credit_released', 'credit_refunded', 'credit_restored') "
            "and quantity_delta > 0) or "
            "(event_type in ('credit_held', 'credit_consumed') and quantity_delta < 0)",
            name="ck_vod_credit_ledger_delta_direction",
        ),
        sa.CheckConstraint(
            "event_type <> 'credit_consumed' or reason_code = 'usable_review_published'",
            name="ck_vod_credit_ledger_consume_only_usable_review",
        ),
        sa.CheckConstraint(
            "reason_code not in ('technical_failure', 'quality_gate_failed', 'no_usable_review', "
            "'partial_result_declined') or "
            "event_type in ('credit_released', 'credit_refunded', 'credit_restored')",
            name="ck_vod_credit_ledger_failure_restores_credit",
        ),
        sa.CheckConstraint(
            "partial_result_accepted is not false or event_type <> 'credit_consumed'",
            name="ck_vod_credit_ledger_declined_partial_not_consumed",
        ),
        sa.UniqueConstraint("tenant_id", "id", name="uq_vod_credit_ledger_tenant_id"),
    )
    op.create_table(
        "stripe_customers",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("stripe_customer_ref", sa.String(length=160), nullable=False),
        sa.Column("billing_email_hash", sa.String(length=128), nullable=True),
        sa.Column(
            "service_role_key_exposed",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "service_role_key_exposed = false",
            name="ck_stripe_customers_no_service_role_key_exposure",
        ),
        sa.UniqueConstraint("tenant_id", "user_id", name="uq_stripe_customer_user"),
        sa.UniqueConstraint("stripe_customer_ref", name="uq_stripe_customer_ref"),
    )
    op.create_table(
        "stripe_subscriptions",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "stripe_customer_id",
            sa.String(length=64),
            sa.ForeignKey("stripe_customers.id"),
            nullable=False,
        ),
        sa.Column("stripe_subscription_ref", sa.String(length=180), nullable=False),
        sa.Column("plan_key", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("price_lookup_key", sa.String(length=120), nullable=False),
        sa.Column("vod_credits_included_monthly", sa.Integer(), nullable=False),
        sa.Column("rollover_credit_cap", sa.Integer(), nullable=False),
        sa.Column("cancel_at_period_end", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("current_period_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("current_period_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        *_timestamps(),
        _in_constraint("plan_key", LAYER_5_PLAN_KEYS, "ck_stripe_subscriptions_plan_key"),
        _in_constraint("status", STRIPE_SUBSCRIPTION_STATUSES, "ck_stripe_subscriptions_status"),
        sa.CheckConstraint(
            "plan_key <> 'free_coach_memo'",
            name="ck_stripe_subscriptions_no_free_plan",
        ),
        sa.CheckConstraint(
            "vod_credits_included_monthly >= 0 and rollover_credit_cap >= 0",
            name="ck_stripe_subscriptions_credit_caps_nonnegative",
        ),
        sa.CheckConstraint(
            "plan_key <> 'core_habit_coach' or vod_credits_included_monthly = 0",
            name="ck_stripe_subscriptions_core_no_default_vod_credits",
        ),
        sa.CheckConstraint(
            "plan_key <> 'vod_review_pass' or vod_credits_included_monthly = 1",
            name="ck_stripe_subscriptions_vod_pass_one_credit",
        ),
        sa.CheckConstraint(
            "plan_key <> 'pro_review_credits' or vod_credits_included_monthly >= 1",
            name="ck_stripe_subscriptions_pro_recurring_credits",
        ),
        sa.CheckConstraint(
            "current_period_end > current_period_start",
            name="ck_stripe_subscriptions_period_order",
        ),
        sa.UniqueConstraint(
            "tenant_id",
            "stripe_subscription_ref",
            name="uq_stripe_subscription_ref",
        ),
    )
    op.create_table(
        "billing_events",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("event_type", sa.String(length=80), nullable=False),
        sa.Column("stripe_event_ref", sa.String(length=180), nullable=True),
        sa.Column(
            "stripe_subscription_id",
            sa.String(length=64),
            sa.ForeignKey("stripe_subscriptions.id"),
            nullable=True,
        ),
        sa.Column(
            "review_credit_id",
            sa.String(length=64),
            sa.ForeignKey("review_credits.id"),
            nullable=True,
        ),
        sa.Column("idempotency_key", sa.String(length=220), nullable=False),
        sa.Column(
            "webhook_payload_redacted",
            sa.Boolean(),
            nullable=False,
            server_default=sa.true(),
        ),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        _in_constraint("event_type", BILLING_EVENT_TYPES, "ck_billing_events_type"),
        sa.CheckConstraint(
            "webhook_payload_redacted = true",
            name="ck_billing_events_webhook_payload_redacted",
        ),
        sa.UniqueConstraint("tenant_id", "idempotency_key", name="uq_billing_events_idempotency"),
    )


def downgrade() -> None:
    op.drop_table("billing_events")
    op.drop_table("stripe_subscriptions")
    op.drop_table("stripe_customers")
    op.drop_table("vod_credit_ledger")
    op.drop_table("review_credits")
