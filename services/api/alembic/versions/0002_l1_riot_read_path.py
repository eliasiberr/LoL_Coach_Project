"""Create Layer 1 Riot read-path tables.

Revision ID: 0002_l1_riot_read_path
Revises: 0001_l0_foundation
Create Date: 2026-05-04 00:00:00+00:00
"""

from collections.abc import Sequence
from datetime import datetime
from typing import Final

import sqlalchemy as sa
from alembic import op

revision: str = "0002_l1_riot_read_path"
down_revision: str | None = "0001_l0_foundation"
branch_labels: str | Sequence[str] | None = ("layer_1",)
depends_on: str | Sequence[str] | None = None

RIOT_PLATFORM_ROUTES: Final[tuple[str, ...]] = (
    "br1",
    "eun1",
    "euw1",
    "jp1",
    "kr",
    "la1",
    "la2",
    "na1",
    "oc1",
    "ph2",
    "ru",
    "sg2",
    "th2",
    "tr1",
    "tw2",
    "vn2",
)

RIOT_REGIONAL_ROUTES: Final[tuple[str, ...]] = ("americas", "asia", "europe", "sea")

RIOT_VERIFICATION_LEVELS: Final[tuple[str, ...]] = (
    "manual_preview",
    "rso_verified",
    "approved_verified",
)

RIOT_LINK_METHODS: Final[tuple[str, ...]] = (
    "manual_preview",
    "rso",
    "approved_verification",
)

MANUAL_LOOKUP_STATUSES: Final[tuple[str, ...]] = (
    "created",
    "resolved",
    "expired",
    "revoked",
)

RAW_SNAPSHOT_TYPES: Final[tuple[str, ...]] = (
    "account_by_riot_id",
    "match_ids",
    "match_detail",
    "match_timeline",
)

MATCH_QUEUE_SCOPES: Final[tuple[str, ...]] = ("ranked_solo_duo", "ranked_flex")

MATCH_POSITIONS: Final[tuple[str, ...]] = ("TOP", "JUNGLE", "MIDDLE", "BOTTOM", "UTILITY")

SUBJECT_SCOPES: Final[tuple[str, ...]] = (
    "manual_preview_target",
    "verified_user",
    "sample",
)

DERIVED_METRIC_TYPES: Final[tuple[str, ...]] = (
    "cs_phase",
    "death_before_objective",
    "unspent_gold_before_fight",
    "objective_participation",
    "item_timing",
)

EVIDENCE_ITEM_TYPES: Final[tuple[str, ...]] = (
    "riot_timeline_event",
    "riot_match_fact",
    "derived_metric_window",
    "vod_segment_observation",
)

REVIEW_WINDOW_TYPES: Final[tuple[str, ...]] = (
    "death_before_objective",
    "bad_reset",
    "farm_drop",
    "major_swing",
)

REVIEW_WINDOW_STATUSES: Final[tuple[str, ...]] = (
    "candidate",
    "selected",
    "rejected",
)

L1_PRODUCTION_TABLES: Final[tuple[str, ...]] = (
    "riot_account_profiles",
    "user_riot_account_links",
    "manual_lookup_sessions",
    "matches",
    "riot_raw_snapshots",
    "match_participants",
    "user_match_subjects",
    "derived_metrics",
    "evidence_items",
    "review_windows",
)

L1_FORBIDDEN_FUTURE_TABLES: Final[tuple[str, ...]] = (
    "coaching_claims",
    "coaching_findings",
    "player_match_reports",
    "report_quality_checks",
    "vod_assets",
    "vod_analysis_jobs",
    "replay_assets",
    "replay_render_jobs",
    "coach_chat_threads",
    "coach_chat_messages",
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
        "riot_account_profiles",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("puuid", sa.String(length=128), nullable=False),
        sa.Column("game_name", sa.String(length=80), nullable=False),
        sa.Column("tag_line", sa.String(length=32), nullable=False),
        sa.Column("display_riot_id", sa.String(length=128), nullable=False),
        sa.Column("platform_route", sa.String(length=16), nullable=False),
        sa.Column("regional_route", sa.String(length=16), nullable=False),
        sa.Column("profile_payload_hash", sa.String(length=64), nullable=True),
        sa.Column("last_resolved_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("platform_route", RIOT_PLATFORM_ROUTES, "ck_riot_profiles_platform_route"),
        _in_constraint("regional_route", RIOT_REGIONAL_ROUTES, "ck_riot_profiles_regional_route"),
        sa.UniqueConstraint("puuid", name="uq_riot_profiles_puuid"),
        sa.UniqueConstraint(
            "game_name",
            "tag_line",
            "platform_route",
            name="uq_riot_profiles_riot_id_platform",
        ),
    )
    op.create_table(
        "manual_lookup_sessions",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("requested_game_name", sa.String(length=80), nullable=False),
        sa.Column("requested_tag_line", sa.String(length=32), nullable=False),
        sa.Column("platform_route", sa.String(length=16), nullable=False),
        sa.Column("regional_route", sa.String(length=16), nullable=False),
        sa.Column("resolved_puuid", sa.String(length=128), nullable=True),
        sa.Column("verification_level", sa.String(length=48), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column(
            "durable_features_allowed", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column("ownership_verified", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column(
            "memory_promotion_allowed", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column("private_chat_allowed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("paid_history_allowed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column(
            "shareable_profile_allowed", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column(
            "vod_account_link_allowed", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        *_timestamps(),
        _in_constraint(
            "platform_route",
            RIOT_PLATFORM_ROUTES,
            "ck_manual_lookup_sessions_platform_route",
        ),
        _in_constraint(
            "regional_route",
            RIOT_REGIONAL_ROUTES,
            "ck_manual_lookup_sessions_regional_route",
        ),
        _in_constraint(
            "verification_level",
            ("manual_preview",),
            "ck_manual_lookup_sessions_manual_preview_only",
        ),
        _in_constraint("status", MANUAL_LOOKUP_STATUSES, "ck_manual_lookup_sessions_status"),
        sa.CheckConstraint(
            "durable_features_allowed = false "
            "and ownership_verified = false "
            "and memory_promotion_allowed = false "
            "and private_chat_allowed = false "
            "and paid_history_allowed = false "
            "and shareable_profile_allowed = false "
            "and vod_account_link_allowed = false",
            name="ck_manual_lookup_sessions_no_durable_features",
        ),
    )
    op.create_table(
        "user_riot_account_links",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "riot_account_profile_id",
            sa.String(length=64),
            sa.ForeignKey("riot_account_profiles.id"),
            nullable=False,
        ),
        sa.Column("link_method", sa.String(length=48), nullable=False),
        sa.Column("verification_level", sa.String(length=48), nullable=False),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("rso_subject", sa.String(length=160), nullable=True),
        sa.Column(
            "preview_session_id",
            sa.String(length=64),
            sa.ForeignKey("manual_lookup_sessions.id"),
            nullable=True,
        ),
        sa.Column(
            "durable_features_allowed", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("link_method", RIOT_LINK_METHODS, "ck_user_riot_account_links_method"),
        _in_constraint(
            "verification_level",
            RIOT_VERIFICATION_LEVELS,
            "ck_user_riot_account_links_verification_level",
        ),
        sa.CheckConstraint(
            "(verification_level <> 'manual_preview') or ("
            "link_method = 'manual_preview' "
            "and durable_features_allowed = false "
            "and verified_at is null "
            "and expires_at is not null)",
            name="ck_user_riot_account_links_manual_preview_not_durable",
        ),
        sa.UniqueConstraint(
            "tenant_id",
            "user_id",
            "riot_account_profile_id",
            name="uq_user_riot_account_links_scope",
        ),
    )
    op.create_table(
        "matches",
        sa.Column("riot_match_id", sa.String(length=64), primary_key=True),
        sa.Column("platform_route", sa.String(length=16), nullable=False),
        sa.Column("regional_route", sa.String(length=16), nullable=False),
        sa.Column("queue_scope", sa.String(length=32), nullable=False),
        sa.Column("game_version", sa.String(length=64), nullable=True),
        sa.Column("game_creation_ms", sa.BigInteger(), nullable=False),
        sa.Column("game_duration_seconds", sa.Integer(), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("platform_route", RIOT_PLATFORM_ROUTES, "ck_matches_platform_route"),
        _in_constraint("regional_route", RIOT_REGIONAL_ROUTES, "ck_matches_regional_route"),
        _in_constraint("queue_scope", MATCH_QUEUE_SCOPES, "ck_matches_queue_scope"),
    )
    op.create_table(
        "riot_raw_snapshots",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "source_session_id",
            sa.String(length=64),
            sa.ForeignKey("source_sessions.id"),
            nullable=False,
        ),
        sa.Column("snapshot_type", sa.String(length=48), nullable=False),
        sa.Column(
            "riot_match_id",
            sa.String(length=64),
            sa.ForeignKey("matches.riot_match_id"),
            nullable=True,
        ),
        sa.Column("puuid", sa.String(length=128), nullable=True),
        sa.Column("platform_route", sa.String(length=16), nullable=False),
        sa.Column("regional_route", sa.String(length=16), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("payload_sha256", sa.String(length=64), nullable=False),
        sa.Column("idempotency_key", sa.String(length=160), nullable=False),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=False),
        *_timestamps(),
        _in_constraint("snapshot_type", RAW_SNAPSHOT_TYPES, "ck_riot_raw_snapshots_type"),
        _in_constraint(
            "platform_route", RIOT_PLATFORM_ROUTES, "ck_riot_raw_snapshots_platform_route"
        ),
        _in_constraint(
            "regional_route", RIOT_REGIONAL_ROUTES, "ck_riot_raw_snapshots_regional_route"
        ),
        sa.UniqueConstraint("payload_sha256", name="uq_riot_raw_snapshots_payload_hash"),
        sa.UniqueConstraint("idempotency_key", name="uq_riot_raw_snapshots_idempotency"),
    )
    op.create_table(
        "match_participants",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column(
            "riot_match_id",
            sa.String(length=64),
            sa.ForeignKey("matches.riot_match_id"),
            nullable=False,
        ),
        sa.Column("participant_id", sa.Integer(), nullable=False),
        sa.Column("puuid", sa.String(length=128), nullable=False),
        sa.Column("riot_id_game_name", sa.String(length=80), nullable=True),
        sa.Column("riot_id_tag_line", sa.String(length=32), nullable=True),
        sa.Column("team_id", sa.Integer(), nullable=False),
        sa.Column("champion_id", sa.Integer(), nullable=False),
        sa.Column("champion_name", sa.String(length=80), nullable=False),
        sa.Column("team_position", sa.String(length=16), nullable=False),
        sa.Column("individual_position", sa.String(length=16), nullable=False),
        sa.Column("win", sa.Boolean(), nullable=False),
        sa.Column("kills", sa.Integer(), nullable=False),
        sa.Column("deaths", sa.Integer(), nullable=False),
        sa.Column("assists", sa.Integer(), nullable=False),
        *_timestamps(),
        _in_constraint("team_position", MATCH_POSITIONS, "ck_match_participants_team_position"),
        _in_constraint(
            "individual_position",
            MATCH_POSITIONS,
            "ck_match_participants_individual_position",
        ),
        sa.UniqueConstraint("riot_match_id", "participant_id", name="uq_match_participants_slot"),
        sa.UniqueConstraint("riot_match_id", "puuid", name="uq_match_participants_puuid"),
    )
    op.create_table(
        "user_match_subjects",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "riot_account_profile_id",
            sa.String(length=64),
            sa.ForeignKey("riot_account_profiles.id"),
            nullable=True,
        ),
        sa.Column(
            "riot_account_link_id",
            sa.String(length=64),
            sa.ForeignKey("user_riot_account_links.id"),
            nullable=True,
        ),
        sa.Column(
            "manual_lookup_session_id",
            sa.String(length=64),
            sa.ForeignKey("manual_lookup_sessions.id"),
            nullable=True,
        ),
        sa.Column(
            "riot_match_id",
            sa.String(length=64),
            sa.ForeignKey("matches.riot_match_id"),
            nullable=False,
        ),
        sa.Column("participant_id", sa.Integer(), nullable=False),
        sa.Column("puuid", sa.String(length=128), nullable=False),
        sa.Column("subject_scope", sa.String(length=48), nullable=False),
        sa.Column("verification_level", sa.String(length=48), nullable=False),
        sa.Column("ownership_verified", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column(
            "ownership_claim_allowed", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column(
            "durable_features_allowed", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column("memory_allowed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("private_chat_allowed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("paid_history_allowed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("share_profile_allowed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("retention_expires_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("subject_scope", SUBJECT_SCOPES, "ck_user_match_subjects_scope"),
        _in_constraint(
            "verification_level",
            RIOT_VERIFICATION_LEVELS,
            "ck_user_match_subjects_verification_level",
        ),
        sa.CheckConstraint(
            "(verification_level <> 'manual_preview') or ("
            "subject_scope = 'manual_preview_target' "
            "and riot_account_link_id is null "
            "and ownership_verified = false "
            "and ownership_claim_allowed = false "
            "and durable_features_allowed = false "
            "and memory_allowed = false "
            "and private_chat_allowed = false "
            "and paid_history_allowed = false "
            "and share_profile_allowed = false "
            "and retention_expires_at is not null)",
            name="ck_user_match_subjects_manual_preview_no_durable_features",
        ),
    )
    op.create_table(
        "derived_metrics",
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
            nullable=False,
        ),
        sa.Column("metric_type", sa.String(length=64), nullable=False),
        sa.Column("window_start_ms", sa.Integer(), nullable=True),
        sa.Column("window_end_ms", sa.Integer(), nullable=True),
        sa.Column("value_json", sa.JSON(), nullable=False),
        sa.Column("input_digest", sa.String(length=128), nullable=False),
        *_timestamps(),
        _in_constraint("metric_type", DERIVED_METRIC_TYPES, "ck_derived_metrics_type"),
        sa.UniqueConstraint(
            "user_match_subject_id",
            "metric_type",
            "input_digest",
            name="uq_derived_metrics_subject_type_digest",
        ),
    )
    op.create_table(
        "evidence_items",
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
            nullable=False,
        ),
        sa.Column(
            "source_object_id",
            sa.String(length=64),
            sa.ForeignKey("source_objects.id"),
            nullable=True,
        ),
        sa.Column("evidence_type", sa.String(length=64), nullable=False),
        sa.Column(
            "support_label",
            sa.String(length=32),
            sa.ForeignKey("support_labels.label"),
            nullable=False,
        ),
        sa.Column("summary", sa.String(length=240), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("retrieval_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("source_deleted_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("evidence_type", EVIDENCE_ITEM_TYPES, "ck_evidence_items_type"),
    )
    op.create_table(
        "review_windows",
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
            nullable=False,
        ),
        sa.Column("window_type", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("start_ms", sa.Integer(), nullable=False),
        sa.Column("end_ms", sa.Integer(), nullable=False),
        sa.Column(
            "primary_evidence_item_id",
            sa.String(length=64),
            sa.ForeignKey("evidence_items.id"),
            nullable=True,
        ),
        sa.Column("selection_reason", sa.String(length=240), nullable=True),
        *_timestamps(),
        _in_constraint("window_type", REVIEW_WINDOW_TYPES, "ck_review_windows_type"),
        _in_constraint("status", REVIEW_WINDOW_STATUSES, "ck_review_windows_status"),
        sa.CheckConstraint("end_ms > start_ms", name="ck_review_windows_positive_duration"),
    )


def downgrade() -> None:
    op.drop_table("review_windows")
    op.drop_table("evidence_items")
    op.drop_table("derived_metrics")
    op.drop_table("user_match_subjects")
    op.drop_table("match_participants")
    op.drop_table("riot_raw_snapshots")
    op.drop_table("matches")
    op.drop_table("user_riot_account_links")
    op.drop_table("manual_lookup_sessions")
    op.drop_table("riot_account_profiles")
