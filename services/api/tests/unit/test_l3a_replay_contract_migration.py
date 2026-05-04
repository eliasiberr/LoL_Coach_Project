import runpy
import unittest
from pathlib import Path
from types import FunctionType
from typing import cast

import pytest
import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect

from app.replay_contract import (
    REPLAY_ASSET_TERMINAL_STATES,
    ReplayAssetStateTransitionError,
    assert_replay_asset_transition,
    describe_replay_asset_transition,
)

MIGRATION_DIR = Path(__file__).parents[2] / "alembic" / "versions"
MIGRATION_PATHS = (
    MIGRATION_DIR / "0001_l0_foundation.py",
    MIGRATION_DIR / "0002_l1_riot_read_path.py",
    MIGRATION_DIR / "0003_l2_report_core.py",
    MIGRATION_DIR / "0004_l2_5_entitlement_scaffold.py",
    MIGRATION_DIR / "0006_l3a_replay_contract.py",
)
L3A_MIGRATION_PATH = MIGRATION_PATHS[-1]

MigrationNamespace = dict[str, object]
pytestmark = [pytest.mark.layer_3a, pytest.mark.migration_boundary]


def load_migration(path: Path) -> MigrationNamespace:
    return runpy.run_path(str(path))


def run_upgrade(migration: MigrationNamespace, operations: Operations) -> None:
    upgrade = cast(FunctionType, migration["upgrade"])
    upgrade.__globals__["op"] = operations
    upgrade()


def tuple_constant(migration: MigrationNamespace, name: str) -> tuple[str, ...]:
    return cast(tuple[str, ...], migration[name])


class TestLayer3AReplayContractMigration(unittest.TestCase):
    def test_l3a_replay_asset_model__T_L3A_UT_098(self) -> None:
        l3a_migration = load_migration(L3A_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            inspector = inspect(connection)
            columns = {column["name"] for column in inspector.get_columns("replay_assets")}
            constraints = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("replay_assets")
            }

        self.assertTrue(
            {
                "tenant_id",
                "user_id",
                "source_session_id",
                "storage_object_id",
                "riot_match_id",
                "user_match_subject_id",
                "state",
                "checksum_sha256",
                "detected_patch",
                "detected_client_version",
                "target_puuid_ref",
                "metadata_json",
                "idempotency_key",
                "retrieval_allowed",
                "signed_url_allowed",
                "source_deleted_at",
            }.issubset(columns)
        )
        self.assertIn("ck_replay_assets_state", constraints)
        self.assertIn("ck_replay_assets_deleted_disables_retrieval", constraints)
        self.assertIn("renderable_candidate", tuple_constant(l3a_migration, "REPLAY_ASSET_STATES"))
        self.assertIn("deleted", tuple_constant(l3a_migration, "REPLAY_ASSET_STATES"))

    def test_l3a_replay_render_job_model__T_L3A_IT_037(self) -> None:
        l3a_migration = load_migration(L3A_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            inspector = inspect(connection)
            columns = {column["name"] for column in inspector.get_columns("replay_render_jobs")}
            constraints = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("replay_render_jobs")
            }

        self.assertTrue(
            {
                "replay_asset_id",
                "requested_window_set_digest",
                "requested_windows_json",
                "render_profile_id",
                "environment_family",
                "required_client_version",
                "render_worker_id",
                "render_environment_version",
                "output_vod_asset_id",
                "alignment_confidence",
                "alignment_error_ms",
                "failure_stage",
                "failure_code",
                "retryable",
                "retry_count",
                "user_visible_message_key",
                "budget_json",
                "cost_estimate_cents",
                "status",
            }.issubset(columns)
        )
        self.assertIn("ck_replay_render_jobs_status", constraints)
        self.assertIn("ck_replay_render_jobs_failure_code", constraints)
        self.assertIn(
            "waiting_for_supported_environment",
            tuple_constant(l3a_migration, "REPLAY_RENDER_JOB_STATES"),
        )
        self.assertIn("unsupported_patch", tuple_constant(l3a_migration, "RENDER_FAILURE_CODES"))
        self.assertIn("source_deleted", tuple_constant(l3a_migration, "RENDER_FAILURE_CODES"))

    def test_replay_assets_terminal_states_are_durable__T_L3A_IT_073(self) -> None:
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            for state in sorted(REPLAY_ASSET_TERMINAL_STATES - {"deleted"}):
                connection.execute(
                    sa.text(
                        "insert into replay_assets ("
                        "id, tenant_id, user_id, source_session_id, storage_object_id, state, "
                        "original_filename, content_type, byte_size, checksum_sha256, "
                        "metadata_json, idempotency_key, terminal_at"
                        ") values ("
                        ":id, 'tenant', 'user', 'session', 'storage', :state, "
                        "'match.rofl', 'application/octet-stream', 10, :checksum, "
                        "'{}', :idempotency_key, current_timestamp"
                        ")"
                    ),
                    {
                        "id": f"asset-{state}",
                        "state": state,
                        "checksum": f"{state:0<64}"[:64],
                        "idempotency_key": f"idem-{state}",
                    },
                )

            connection.execute(
                sa.text(
                    "insert into replay_assets ("
                    "id, tenant_id, user_id, source_session_id, storage_object_id, state, "
                    "original_filename, content_type, byte_size, checksum_sha256, metadata_json, "
                    "idempotency_key, retrieval_allowed, signed_url_allowed, terminal_at, "
                    "source_deleted_at"
                    ") values ("
                    "'asset-deleted', 'tenant', 'user', 'session', 'storage', 'deleted', "
                    "'match.rofl', 'application/octet-stream', 10, :checksum, '{}', "
                    "'idem-deleted', 0, 0, current_timestamp, current_timestamp"
                    ")"
                ),
                {"checksum": "deleted".ljust(64, "0")},
            )

            states = tuple(
                row[0]
                for row in connection.execute(
                    sa.text("select state from replay_assets order by state")
                )
            )

        self.assertEqual(
            states,
            ("deleted", "invalid_replay", "match_link_failed", "upload_expired"),
        )
        assert_replay_asset_transition("metadata_ready", "linked_to_match")

        for terminal_state in REPLAY_ASSET_TERMINAL_STATES:
            transition = describe_replay_asset_transition(terminal_state, "uploaded")
            self.assertFalse(transition.allowed)
            self.assertTrue(transition.terminal_from_state)
            with self.assertRaises(ReplayAssetStateTransitionError):
                assert_replay_asset_transition(terminal_state, "uploaded")
