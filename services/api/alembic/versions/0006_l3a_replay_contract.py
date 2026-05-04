"""Create Layer 3A replay asset and render job contract tables.

Revision ID: 0006_l3a_replay_contract
Revises: 0004_l2_5_entitlement_scaffold
Create Date: 2026-05-05 00:00:00+00:00
"""

from collections.abc import Sequence
from datetime import datetime
from typing import Final

import sqlalchemy as sa
from alembic import op

revision: str = "0006_l3a_replay_contract"
down_revision: str | None = "0004_l2_5_entitlement_scaffold"
branch_labels: str | Sequence[str] | None = ("layer_3a",)
depends_on: str | Sequence[str] | None = None

REPLAY_ASSET_STATES: Final[tuple[str, ...]] = (
    "created",
    "upload_pending",
    "uploaded",
    "checksum_verified",
    "metadata_extracting",
    "metadata_ready",
    "linked_to_match",
    "renderable_candidate",
    "upload_expired",
    "invalid_replay",
    "match_link_failed",
    "deleted",
)

REPLAY_RENDER_JOB_STATES: Final[tuple[str, ...]] = (
    "created",
    "render_planning",
    "waiting_for_supported_environment",
    "queued",
    "leased",
    "worker_preflight",
    "rendering",
    "artifact_uploading",
    "artifact_verifying",
    "completed",
    "needs_supported_environment",
    "needs_user_fallback_video",
    "completed_partial",
    "failed_retryable",
    "failed_final",
    "cancel_requested",
    "cancelled",
    "source_deleted",
)

RENDER_FAILURE_CODES: Final[tuple[str, ...]] = (
    "invalid_replay",
    "replay_hash_mismatch",
    "replay_upload_incomplete",
    "replay_metadata_unreadable",
    "match_link_failed",
    "target_participant_not_found",
    "unsupported_patch",
    "patch_environment_missing",
    "client_install_unavailable",
    "client_launch_failed",
    "client_auth_required",
    "client_terms_or_update_blocked",
    "client_update_in_progress",
    "anti_cheat_or_policy_blocked",
    "replay_api_disabled",
    "replay_api_unavailable",
    "replay_api_schema_changed",
    "replay_load_failed",
    "replay_seek_failed",
    "recording_start_failed",
    "recording_poll_timeout",
    "recording_output_missing",
    "recording_codec_unsupported",
    "render_output_corrupt",
    "render_output_too_large",
    "upload_failed",
    "checksum_mismatch",
    "alignment_low",
    "capacity_unavailable",
    "worker_preempted",
    "worker_unhealthy",
    "budget_exceeded",
    "user_cancelled",
    "source_deleted",
)

L3A_REPLAY_CONTRACT_TABLES: Final[tuple[str, ...]] = (
    "replay_assets",
    "replay_render_jobs",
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
        "replay_assets",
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
            nullable=False,
        ),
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
        sa.Column("state", sa.String(length=48), nullable=False),
        sa.Column("original_filename", sa.String(length=260), nullable=False),
        sa.Column("content_type", sa.String(length=160), nullable=False),
        sa.Column("byte_size", sa.Integer(), nullable=False),
        sa.Column("checksum_sha256", sa.String(length=64), nullable=False),
        sa.Column("riot_platform_route", sa.String(length=16), nullable=True),
        sa.Column("riot_regional_route", sa.String(length=16), nullable=True),
        sa.Column("detected_patch", sa.String(length=40), nullable=True),
        sa.Column("detected_client_version", sa.String(length=80), nullable=True),
        sa.Column("target_puuid_ref", sa.String(length=160), nullable=True),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("retrieval_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("signed_url_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("uploaded_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("metadata_ready_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("linked_to_match_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("renderable_candidate_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("terminal_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("source_deleted_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("state", REPLAY_ASSET_STATES, "ck_replay_assets_state"),
        sa.CheckConstraint("byte_size >= 0", name="ck_replay_assets_byte_size_nonnegative"),
        sa.CheckConstraint(
            "(state <> 'deleted' and source_deleted_at is null) "
            "or (state = 'deleted' and source_deleted_at is not null "
            "and retrieval_allowed = false and signed_url_allowed = false)",
            name="ck_replay_assets_deleted_disables_retrieval",
        ),
        sa.UniqueConstraint("tenant_id", "idempotency_key", name="uq_replay_assets_idempotency"),
        sa.UniqueConstraint(
            "tenant_id",
            "user_id",
            "checksum_sha256",
            name="uq_replay_assets_user_checksum",
        ),
    )
    op.create_table(
        "replay_render_jobs",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "replay_asset_id",
            sa.String(length=64),
            sa.ForeignKey("replay_assets.id"),
            nullable=False,
        ),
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
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("requested_window_set_digest", sa.String(length=128), nullable=False),
        sa.Column("requested_windows_json", sa.JSON(), nullable=False),
        sa.Column("render_profile_id", sa.String(length=80), nullable=False),
        sa.Column("environment_family", sa.String(length=80), nullable=False),
        sa.Column("required_client_version", sa.String(length=80), nullable=False),
        sa.Column("render_worker_id", sa.String(length=120), nullable=True),
        sa.Column("render_environment_version", sa.String(length=120), nullable=True),
        sa.Column("output_vod_asset_id", sa.String(length=64), nullable=True),
        sa.Column("alignment_confidence", sa.Numeric(precision=5, scale=4), nullable=True),
        sa.Column("alignment_error_ms", sa.Integer(), nullable=True),
        sa.Column("failure_stage", sa.String(length=80), nullable=True),
        sa.Column("failure_code", sa.String(length=80), nullable=True),
        sa.Column("retryable", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_attempts", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("user_visible_message_key", sa.String(length=120), nullable=True),
        sa.Column("budget_json", sa.JSON(), nullable=False),
        sa.Column("cost_estimate_cents", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("idempotency_key", sa.String(length=220), nullable=False),
        sa.Column("leased_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("source_deleted_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("status", REPLAY_RENDER_JOB_STATES, "ck_replay_render_jobs_status"),
        sa.CheckConstraint(
            "failure_code is null or failure_code in ("
            + ", ".join(f"'{failure_code}'" for failure_code in RENDER_FAILURE_CODES)
            + ")",
            name="ck_replay_render_jobs_failure_code",
        ),
        sa.CheckConstraint(
            "retry_count >= 0 and max_attempts >= 1",
            name="ck_replay_render_jobs_retry_counts",
        ),
        sa.CheckConstraint(
            "alignment_confidence is null "
            "or (alignment_confidence >= 0 and alignment_confidence <= 1)",
            name="ck_replay_render_jobs_alignment_confidence",
        ),
        sa.CheckConstraint(
            "cost_estimate_cents >= 0",
            name="ck_replay_render_jobs_cost_estimate",
        ),
        sa.UniqueConstraint(
            "replay_asset_id",
            "requested_window_set_digest",
            "render_profile_id",
            "environment_family",
            "required_client_version",
            name="uq_replay_render_jobs_contract_key",
        ),
        sa.UniqueConstraint(
            "tenant_id",
            "idempotency_key",
            name="uq_replay_render_jobs_idempotency",
        ),
    )


def downgrade() -> None:
    op.drop_table("replay_render_jobs")
    op.drop_table("replay_assets")
