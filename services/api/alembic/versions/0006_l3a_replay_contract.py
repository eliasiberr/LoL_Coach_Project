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

VOD_ASSET_STATES: Final[tuple[str, ...]] = (
    "created",
    "upload_pending",
    "uploaded",
    "checksum_verified",
    "probing",
    "ready_for_analysis",
    "analysis_linked",
    "archived",
    "upload_expired",
    "invalid_file",
    "probe_failed",
    "deleted",
)

VOD_ANALYSIS_JOB_STATES: Final[tuple[str, ...]] = (
    "created",
    "credit_hold_pending",
    "queued",
    "selecting_segments",
    "analyzing_segments",
    "merging_observations",
    "generating_findings",
    "quality_checking",
    "awaiting_user_acceptance_for_partial",
    "publishing",
    "completed",
    "completed_partial",
    "limited_data",
    "needs_more_context",
    "failed_retryable",
    "failed_final",
    "cancel_requested",
    "cancelled",
    "source_deleted",
)

VOD_SEGMENT_STATES: Final[tuple[str, ...]] = (
    "candidate",
    "selected",
    "queued",
    "running",
    "succeeded",
    "skipped_budget",
    "skipped_duplicate",
    "failed_retryable",
    "failed_final",
)

REVIEW_UNIT_STATES: Final[tuple[str, ...]] = (
    "not_required_private_beta",
    "hold_pending",
    "held",
    "released",
    "consumed",
    "refunded",
    "expired",
    "disputed",
)

ALIGNMENT_STATUSES: Final[tuple[str, ...]] = (
    "high",
    "medium",
    "low",
    "unaligned",
)

CITATION_MODES: Final[tuple[str, ...]] = (
    "game_and_video_time",
    "approximate_game_and_video_time",
    "video_time_only",
    "timeline_only",
)

ALIGNMENT_SOURCES: Final[tuple[str, ...]] = (
    "render_worker",
    "manual_upload",
    "timeline_anchor",
    "unknown",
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

STATE_MACHINE_FAMILIES: Final[tuple[str, ...]] = (
    "replay_assets",
    "replay_render_jobs",
    "vod_assets",
    "vod_analysis_jobs",
    "vod_segments",
)

L3A_REPLAY_CONTRACT_TABLES: Final[tuple[str, ...]] = (
    "replay_assets",
    "replay_render_jobs",
    "vod_assets",
    "vod_analysis_jobs",
    "vod_segments",
    "vod_replay_state_transition_events",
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
        sa.Column(
            "alignment_source",
            sa.String(length=48),
            nullable=False,
            server_default="unknown",
        ),
        sa.Column(
            "alignment_status",
            sa.String(length=48),
            nullable=False,
            server_default="unaligned",
        ),
        sa.Column("alignment_confidence", sa.Numeric(precision=5, scale=4), nullable=True),
        sa.Column("alignment_error_ms", sa.Integer(), nullable=True),
        sa.Column(
            "citation_mode",
            sa.String(length=48),
            nullable=False,
            server_default="video_time_only",
        ),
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
        _in_constraint(
            "alignment_source",
            ALIGNMENT_SOURCES,
            "ck_replay_render_jobs_alignment_source",
        ),
        _in_constraint(
            "alignment_status",
            ALIGNMENT_STATUSES,
            "ck_replay_render_jobs_alignment_status",
        ),
        _in_constraint(
            "citation_mode",
            CITATION_MODES,
            "ck_replay_render_jobs_citation_mode",
        ),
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
            "alignment_error_ms is null or alignment_error_ms >= 0",
            name="ck_replay_render_jobs_alignment_error",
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
    op.create_table(
        "vod_assets",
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
            "replay_asset_id",
            sa.String(length=64),
            sa.ForeignKey("replay_assets.id"),
            nullable=True,
        ),
        sa.Column(
            "replay_render_job_id",
            sa.String(length=64),
            sa.ForeignKey("replay_render_jobs.id"),
            nullable=True,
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
        sa.Column("asset_origin", sa.String(length=40), nullable=False),
        sa.Column("original_filename", sa.String(length=260), nullable=False),
        sa.Column("content_type", sa.String(length=160), nullable=False),
        sa.Column("byte_size", sa.Integer(), nullable=False),
        sa.Column("checksum_sha256", sa.String(length=64), nullable=False),
        sa.Column("duration_ms", sa.Integer(), nullable=True),
        sa.Column("width_px", sa.Integer(), nullable=True),
        sa.Column("height_px", sa.Integer(), nullable=True),
        sa.Column("frame_rate", sa.Numeric(precision=8, scale=3), nullable=True),
        sa.Column("codec_name", sa.String(length=80), nullable=True),
        sa.Column("contains_audio", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column(
            "audio_processing_allowed", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column(
            "alignment_source",
            sa.String(length=48),
            nullable=False,
            server_default="unknown",
        ),
        sa.Column(
            "alignment_status",
            sa.String(length=48),
            nullable=False,
            server_default="unaligned",
        ),
        sa.Column(
            "alignment_confidence",
            sa.Numeric(precision=5, scale=4),
            nullable=False,
            server_default="0",
        ),
        sa.Column("alignment_error_ms", sa.Integer(), nullable=True),
        sa.Column(
            "citation_mode",
            sa.String(length=48),
            nullable=False,
            server_default="video_time_only",
        ),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("retrieval_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("signed_url_allowed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("analysis_allowed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("uploaded_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("metadata_ready_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("analysis_linked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("terminal_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("source_deleted_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("state", VOD_ASSET_STATES, "ck_vod_assets_state"),
        _in_constraint("alignment_source", ALIGNMENT_SOURCES, "ck_vod_assets_alignment_source"),
        _in_constraint("alignment_status", ALIGNMENT_STATUSES, "ck_vod_assets_alignment_status"),
        _in_constraint("citation_mode", CITATION_MODES, "ck_vod_assets_citation_mode"),
        sa.CheckConstraint(
            "asset_origin in ('uploaded_player_pov_vod', 'replay_world_vod')",
            name="ck_vod_assets_origin",
        ),
        sa.CheckConstraint(
            "alignment_confidence >= 0 and alignment_confidence <= 1",
            name="ck_vod_assets_alignment_confidence",
        ),
        sa.CheckConstraint(
            "alignment_error_ms is null or alignment_error_ms >= 0",
            name="ck_vod_assets_alignment_error",
        ),
        sa.CheckConstraint("byte_size >= 0", name="ck_vod_assets_byte_size_nonnegative"),
        sa.CheckConstraint(
            "duration_ms is null or duration_ms >= 0",
            name="ck_vod_assets_duration_nonnegative",
        ),
        sa.CheckConstraint(
            "state not in ('upload_expired', 'invalid_file', 'probe_failed', 'deleted') "
            "or (signed_url_allowed = false and analysis_allowed = false)",
            name="ck_vod_assets_terminal_disables_access",
        ),
        sa.CheckConstraint(
            "state <> 'deleted' or (source_deleted_at is not null and retrieval_allowed = false)",
            name="ck_vod_assets_deleted_retrieval_disabled",
        ),
        sa.UniqueConstraint("tenant_id", "idempotency_key", name="uq_vod_assets_idempotency"),
        sa.UniqueConstraint(
            "tenant_id",
            "user_id",
            "checksum_sha256",
            name="uq_vod_assets_user_checksum",
        ),
    )
    op.create_table(
        "vod_analysis_jobs",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "vod_asset_id",
            sa.String(length=64),
            sa.ForeignKey("vod_assets.id"),
            nullable=False,
        ),
        sa.Column(
            "review_window_id",
            sa.String(length=64),
            sa.ForeignKey("review_windows.id"),
            nullable=True,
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
        sa.Column("review_unit_state", sa.String(length=48), nullable=False),
        sa.Column("publication_allowed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column(
            "credit_consumption_allowed", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column("coverage_json", sa.JSON(), nullable=False),
        sa.Column("budget_policy_json", sa.JSON(), nullable=False),
        sa.Column("segment_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("succeeded_segment_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("failed_segment_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "alignment_source",
            sa.String(length=48),
            nullable=False,
            server_default="unknown",
        ),
        sa.Column(
            "alignment_status",
            sa.String(length=48),
            nullable=False,
            server_default="unaligned",
        ),
        sa.Column(
            "alignment_confidence",
            sa.Numeric(precision=5, scale=4),
            nullable=False,
            server_default="0",
        ),
        sa.Column("alignment_error_ms", sa.Integer(), nullable=True),
        sa.Column(
            "citation_mode",
            sa.String(length=48),
            nullable=False,
            server_default="video_time_only",
        ),
        sa.Column("cost_estimate_cents", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("cost_actual_cents", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("idempotency_key", sa.String(length=220), nullable=False),
        sa.Column("last_error_code", sa.String(length=120), nullable=True),
        sa.Column("user_visible_message_key", sa.String(length=120), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("source_deleted_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("status", VOD_ANALYSIS_JOB_STATES, "ck_vod_analysis_jobs_status"),
        _in_constraint(
            "review_unit_state",
            REVIEW_UNIT_STATES,
            "ck_vod_analysis_jobs_review_unit_state",
        ),
        _in_constraint(
            "alignment_source",
            ALIGNMENT_SOURCES,
            "ck_vod_analysis_jobs_alignment_source",
        ),
        _in_constraint(
            "alignment_status",
            ALIGNMENT_STATUSES,
            "ck_vod_analysis_jobs_alignment_status",
        ),
        _in_constraint(
            "citation_mode",
            CITATION_MODES,
            "ck_vod_analysis_jobs_citation_mode",
        ),
        sa.CheckConstraint(
            "alignment_confidence >= 0 and alignment_confidence <= 1",
            name="ck_vod_analysis_jobs_alignment_confidence",
        ),
        sa.CheckConstraint(
            "alignment_error_ms is null or alignment_error_ms >= 0",
            name="ck_vod_analysis_jobs_alignment_error",
        ),
        sa.CheckConstraint(
            "segment_count >= 0 and succeeded_segment_count >= 0 and failed_segment_count >= 0",
            name="ck_vod_analysis_jobs_segment_counts",
        ),
        sa.CheckConstraint(
            "cost_estimate_cents >= 0 and cost_actual_cents >= 0",
            name="ck_vod_analysis_jobs_costs",
        ),
        sa.CheckConstraint(
            "status not in ('failed_retryable', 'failed_final', 'cancel_requested', 'cancelled', "
            "'source_deleted') or (publication_allowed = false and "
            "credit_consumption_allowed = false)",
            name="ck_vod_analysis_jobs_failed_no_publication_or_credit",
        ),
        sa.CheckConstraint(
            "status not in ('completed_partial', 'limited_data', 'needs_more_context') "
            "or (publication_allowed = false and review_unit_state <> 'consumed')",
            name="ck_vod_analysis_jobs_limited_requires_acceptance",
        ),
        sa.UniqueConstraint(
            "tenant_id", "idempotency_key", name="uq_vod_analysis_jobs_idempotency"
        ),
    )
    op.create_table(
        "vod_segments",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "vod_analysis_job_id",
            sa.String(length=64),
            sa.ForeignKey("vod_analysis_jobs.id"),
            nullable=False,
        ),
        sa.Column(
            "vod_asset_id",
            sa.String(length=64),
            sa.ForeignKey("vod_assets.id"),
            nullable=False,
        ),
        sa.Column("state", sa.String(length=48), nullable=False),
        sa.Column("segment_key", sa.String(length=180), nullable=False),
        sa.Column("selection_reason", sa.String(length=120), nullable=False),
        sa.Column("priority", sa.Integer(), nullable=False),
        sa.Column("game_start_ms", sa.Integer(), nullable=True),
        sa.Column("game_end_ms", sa.Integer(), nullable=True),
        sa.Column("video_start_ms", sa.Integer(), nullable=False),
        sa.Column("video_end_ms", sa.Integer(), nullable=False),
        sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_attempts", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("model_version", sa.String(length=120), nullable=True),
        sa.Column(
            "alignment_source",
            sa.String(length=48),
            nullable=False,
            server_default="unknown",
        ),
        sa.Column("alignment_status", sa.String(length=48), nullable=False),
        sa.Column("alignment_error_ms", sa.Integer(), nullable=True),
        sa.Column(
            "alignment_confidence",
            sa.Numeric(precision=5, scale=4),
            nullable=False,
            server_default="0",
        ),
        sa.Column("citation_mode", sa.String(length=48), nullable=False),
        sa.Column("cost_estimate_cents", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("cost_actual_cents", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("observation_payload_json", sa.JSON(), nullable=True),
        sa.Column(
            "evidence_item_id",
            sa.String(length=64),
            sa.ForeignKey("evidence_items.id"),
            nullable=True,
        ),
        sa.Column("finding_id", sa.String(length=64), nullable=True),
        sa.Column("claim_id", sa.String(length=64), nullable=True),
        sa.Column("last_error_code", sa.String(length=120), nullable=True),
        sa.Column("source_deleted_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        _in_constraint("state", VOD_SEGMENT_STATES, "ck_vod_segments_state"),
        _in_constraint(
            "alignment_source",
            ALIGNMENT_SOURCES,
            "ck_vod_segments_alignment_source",
        ),
        _in_constraint("alignment_status", ALIGNMENT_STATUSES, "ck_vod_segments_alignment"),
        _in_constraint("citation_mode", CITATION_MODES, "ck_vod_segments_citation_mode"),
        sa.CheckConstraint(
            "alignment_confidence >= 0 and alignment_confidence <= 1",
            name="ck_vod_segments_alignment_confidence",
        ),
        sa.CheckConstraint(
            "alignment_error_ms is null or alignment_error_ms >= 0",
            name="ck_vod_segments_alignment_error",
        ),
        sa.CheckConstraint(
            "(alignment_status <> 'high' or "
            "(alignment_error_ms is not null and alignment_error_ms <= 2000 "
            "and citation_mode = 'game_and_video_time')) and "
            "(alignment_status <> 'medium' or "
            "(alignment_error_ms is not null and alignment_error_ms <= 7000 "
            "and citation_mode = 'approximate_game_and_video_time')) and "
            "(alignment_status <> 'low' or citation_mode = 'video_time_only') and "
            "(alignment_status <> 'unaligned' or "
            "(citation_mode in ('video_time_only', 'timeline_only') "
            "and game_start_ms is null and game_end_ms is null))",
            name="ck_vod_segments_alignment_publication_policy",
        ),
        sa.CheckConstraint(
            "video_start_ms >= 0 and video_end_ms > video_start_ms",
            name="ck_vod_segments_video_range",
        ),
        sa.CheckConstraint(
            "game_start_ms is null or game_end_ms is null or game_end_ms > game_start_ms",
            name="ck_vod_segments_game_range",
        ),
        sa.CheckConstraint(
            "attempt_count >= 0 and max_attempts >= 1",
            name="ck_vod_segments_attempt_counts",
        ),
        sa.CheckConstraint("priority >= 0", name="ck_vod_segments_priority"),
        sa.CheckConstraint(
            "cost_estimate_cents >= 0 and cost_actual_cents >= 0",
            name="ck_vod_segments_costs",
        ),
        sa.CheckConstraint(
            "state not in ('skipped_budget', 'skipped_duplicate', 'failed_retryable', "
            "'failed_final') or (evidence_item_id is null and finding_id is null and "
            "claim_id is null)",
            name="ck_vod_segments_failed_no_evidence_or_claims",
        ),
        sa.UniqueConstraint(
            "vod_analysis_job_id",
            "segment_key",
            name="uq_vod_segments_job_segment_key",
        ),
    )
    op.create_table(
        "vod_replay_state_transition_events",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("tenant_id", sa.String(length=64), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("state_machine_family", sa.String(length=48), nullable=False),
        sa.Column("entity_id", sa.String(length=64), nullable=False),
        sa.Column("from_state", sa.String(length=64), nullable=False),
        sa.Column("to_state", sa.String(length=64), nullable=False),
        sa.Column("transition_anchor", sa.String(length=80), nullable=False),
        sa.Column("source_of_truth", sa.String(length=40), nullable=False),
        sa.Column("worker_state_ignored", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        *_timestamps(),
        _in_constraint(
            "state_machine_family",
            STATE_MACHINE_FAMILIES,
            "ck_vod_replay_state_events_family",
        ),
        sa.CheckConstraint(
            "transition_anchor like 'ST-§10.0-%'",
            name="ck_vod_replay_state_events_anchor",
        ),
        sa.CheckConstraint(
            "source_of_truth = 'postgres'",
            name="ck_vod_replay_state_events_source_of_truth",
        ),
        sa.CheckConstraint(
            "worker_state_ignored = true",
            name="ck_vod_replay_state_events_worker_state_ignored",
        ),
        sa.UniqueConstraint(
            "state_machine_family",
            "entity_id",
            "transition_anchor",
            name="uq_vod_replay_state_events_transition",
        ),
    )


def downgrade() -> None:
    op.drop_table("vod_replay_state_transition_events")
    op.drop_table("vod_segments")
    op.drop_table("vod_analysis_jobs")
    op.drop_table("vod_assets")
    op.drop_table("replay_render_jobs")
    op.drop_table("replay_assets")
