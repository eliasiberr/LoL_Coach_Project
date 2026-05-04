"""Create Layer 4 habit and mistake-memory tables.

Revision ID: 0005_l4_habit_memory
Revises: 0004_l2_5_entitlement_scaffold
Create Date: 2026-05-05 00:00:00+00:00
"""

from collections.abc import Sequence
from datetime import datetime
from typing import Final

import sqlalchemy as sa
from alembic import op

revision: str = "0005_l4_habit_memory"
down_revision: str | None = "0004_l2_5_entitlement_scaffold"
branch_labels: str | Sequence[str] | None = ("layer_4",)
depends_on: str | Sequence[str] | None = None

L4_PRODUCTION_TABLES: Final[tuple[str, ...]] = (
    "mistake_patterns",
    "mistake_pattern_occurrences",
    "practice_habits",
    "habit_attempts",
    "user_feedback_on_findings",
)

L4_SHARED_SCHEMA_STUBS_ONLY: Final[tuple[str, ...]] = ("chat_memory_citations",)

L4_FORBIDDEN_FUTURE_TABLES: Final[tuple[str, ...]] = (
    "review_credits",
    "vod_credit_ledger",
    "billing_events",
    "stripe_customers",
    "stripe_subscriptions",
    "coach_chat_threads",
    "coach_chat_messages",
    "coach_knowledge_chunks",
    "native_capture_sessions",
    "local_capture_logs",
    "local_log_windows",
)

SUPPORT_LABELS: Final[tuple[str, ...]] = (
    "vod_confirmed",
    "timeline_supported",
    "local_log_supported",
    "stat_inferred",
    "knowledge_based",
    "limited_data",
)

PATTERN_STATES: Final[tuple[str, ...]] = (
    "candidate",
    "watchlist_pattern",
    "active_pattern",
    "current_focus_habit",
    "one_game_focus_habit",
    "positive_strength_pattern",
    "disputed",
    "source_deleted_recalculation_required",
)

PATTERN_POLARITIES: Final[tuple[str, ...]] = ("mistake", "positive_strength")
DISPUTE_STATES: Final[tuple[str, ...]] = ("none", "wrong", "needs_video", "resolved")
HABIT_STATUSES: Final[tuple[str, ...]] = ("active", "completed", "expired", "replaced")
HABIT_KINDS: Final[tuple[str, ...]] = ("current_focus_habit", "one_game_focus_habit")
HABIT_ATTEMPT_STATUSES: Final[tuple[str, ...]] = (
    "not_observed",
    "succeeded",
    "repeated",
    "unclear",
    "needs_vod",
)
FINDING_FEEDBACK_VALUES: Final[tuple[str, ...]] = (
    "useful",
    "obvious",
    "wrong",
    "too_generic",
    "needs_video",
    "not_actionable",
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
        "mistake_patterns",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("pattern_key", sa.String(length=120), nullable=False),
        sa.Column("pattern_title", sa.String(length=200), nullable=False),
        sa.Column("pattern_polarity", sa.String(length=40), nullable=False),
        sa.Column("promotion_state", sa.String(length=80), nullable=False),
        sa.Column("weighted_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column(
            "stat_inferred_contribution", sa.Numeric(5, 2), nullable=False, server_default="0"
        ),
        sa.Column(
            "limited_data_contribution", sa.Numeric(5, 2), nullable=False, server_default="0"
        ),
        sa.Column("eligible_occurrence_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("unique_match_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("schema_version", sa.String(length=40), nullable=False),
        *_timestamps(),
        _in_constraint("pattern_polarity", PATTERN_POLARITIES, "ck_mistake_patterns_polarity"),
        _in_constraint("promotion_state", PATTERN_STATES, "ck_mistake_patterns_state"),
        sa.CheckConstraint("weighted_score >= 0", name="ck_mistake_patterns_weighted_score"),
        sa.CheckConstraint(
            "stat_inferred_contribution <= 0.50",
            name="ck_mistake_patterns_stat_inferred_cap",
        ),
        sa.CheckConstraint(
            "limited_data_contribution <= 0.30",
            name="ck_mistake_patterns_limited_data_cap",
        ),
        sa.UniqueConstraint("tenant_id", "user_id", "pattern_key", name="uq_mistake_pattern_user"),
    )
    op.create_table(
        "mistake_pattern_occurrences",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "pattern_id",
            sa.String(length=64),
            sa.ForeignKey("mistake_patterns.id"),
            nullable=False,
        ),
        sa.Column(
            "finding_id",
            sa.String(length=64),
            sa.ForeignKey("coaching_findings.id"),
            nullable=False,
        ),
        sa.Column(
            "claim_id", sa.String(length=64), sa.ForeignKey("coaching_claims.id"), nullable=True
        ),
        sa.Column(
            "evidence_item_id",
            sa.String(length=64),
            sa.ForeignKey("evidence_items.id"),
            nullable=True,
        ),
        sa.Column(
            "riot_match_id",
            sa.String(length=64),
            sa.ForeignKey("matches.riot_match_id"),
            nullable=True,
        ),
        sa.Column("support_label", sa.String(length=40), nullable=False),
        sa.Column("base_weight", sa.Numeric(4, 2), nullable=False),
        sa.Column("applied_weight", sa.Numeric(4, 2), nullable=False),
        sa.Column("dispute_state", sa.String(length=40), nullable=False, server_default="none"),
        sa.Column("retrieval_enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("source_deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("recalculated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("schema_version", sa.String(length=40), nullable=False),
        *_timestamps(),
        _in_constraint("support_label", SUPPORT_LABELS, "ck_mistake_occurrences_support_label"),
        _in_constraint("dispute_state", DISPUTE_STATES, "ck_mistake_occurrences_dispute"),
        sa.CheckConstraint(
            "base_weight >= 0 and base_weight <= 1", name="ck_mistake_occurrences_base_weight"
        ),
        sa.CheckConstraint(
            "applied_weight >= 0 and applied_weight <= 1",
            name="ck_mistake_occurrences_applied_weight",
        ),
        sa.CheckConstraint(
            "(source_deleted_at is null and retrieval_enabled = true) "
            "or (source_deleted_at is not null and retrieval_enabled = false)",
            name="ck_mistake_occurrences_deleted_source_retrieval_disabled",
        ),
        sa.UniqueConstraint(
            "tenant_id", "pattern_id", "finding_id", name="uq_mistake_occurrence_finding"
        ),
    )
    op.create_table(
        "practice_habits",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "pattern_id", sa.String(length=64), sa.ForeignKey("mistake_patterns.id"), nullable=True
        ),
        sa.Column(
            "source_finding_id",
            sa.String(length=64),
            sa.ForeignKey("coaching_findings.id"),
            nullable=False,
        ),
        sa.Column("habit_kind", sa.String(length=40), nullable=False),
        sa.Column("cue", sa.String(length=240), nullable=False),
        sa.Column("action", sa.String(length=240), nullable=False),
        sa.Column("target_window", sa.String(length=160), nullable=False),
        sa.Column("success_metric", sa.String(length=240), nullable=False),
        sa.Column("evidence_requirement", sa.String(length=240), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("attempt_window_count", sa.Integer(), nullable=False, server_default="3"),
        sa.Column(
            "created_from_report_id",
            sa.String(length=64),
            sa.ForeignKey("player_match_reports.id"),
            nullable=True,
        ),
        sa.Column("schema_version", sa.String(length=40), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("habit_kind", HABIT_KINDS, "ck_practice_habits_kind"),
        _in_constraint("status", HABIT_STATUSES, "ck_practice_habits_status"),
        sa.CheckConstraint("attempt_window_count = 3", name="ck_practice_habits_three_attempts"),
    )
    op.create_table(
        "habit_attempts",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "practice_habit_id",
            sa.String(length=64),
            sa.ForeignKey("practice_habits.id"),
            nullable=False,
        ),
        sa.Column("attempt_number", sa.Integer(), nullable=False),
        sa.Column(
            "riot_match_id",
            sa.String(length=64),
            sa.ForeignKey("matches.riot_match_id"),
            nullable=True,
        ),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column(
            "evidence_item_id",
            sa.String(length=64),
            sa.ForeignKey("evidence_items.id"),
            nullable=True,
        ),
        sa.Column(
            "finding_id", sa.String(length=64), sa.ForeignKey("coaching_findings.id"), nullable=True
        ),
        sa.Column("judged_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("schema_version", sa.String(length=40), nullable=False),
        *_timestamps(),
        _in_constraint("status", HABIT_ATTEMPT_STATUSES, "ck_habit_attempts_status"),
        sa.CheckConstraint(
            "attempt_number >= 1 and attempt_number <= 3",
            name="ck_habit_attempts_next_three_games",
        ),
        sa.UniqueConstraint("practice_habit_id", "attempt_number", name="uq_habit_attempt_number"),
    )
    op.create_table(
        "user_feedback_on_findings",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "finding_id",
            sa.String(length=64),
            sa.ForeignKey("coaching_findings.id"),
            nullable=False,
        ),
        sa.Column("feedback_value", sa.String(length=40), nullable=False),
        sa.Column("feedback_note", sa.String(length=500), nullable=True),
        sa.Column("dispute_resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        _in_constraint("feedback_value", FINDING_FEEDBACK_VALUES, "ck_feedback_on_findings_value"),
        sa.UniqueConstraint(
            "tenant_id", "user_id", "finding_id", name="uq_feedback_on_finding_user"
        ),
    )


def downgrade() -> None:
    op.drop_table("user_feedback_on_findings")
    op.drop_table("habit_attempts")
    op.drop_table("practice_habits")
    op.drop_table("mistake_pattern_occurrences")
    op.drop_table("mistake_patterns")
