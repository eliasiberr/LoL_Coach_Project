import runpy
import unittest
from pathlib import Path
from types import FunctionType
from typing import cast

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect

L0_MIGRATION_PATH = Path(__file__).parents[2] / "alembic" / "versions" / "0001_l0_foundation.py"
L1_MIGRATION_PATH = Path(__file__).parents[2] / "alembic" / "versions" / "0002_l1_riot_read_path.py"


MigrationNamespace = dict[str, object]
pytestmark = pytest.mark.layer_1


def load_migration(path: Path) -> MigrationNamespace:
    return runpy.run_path(str(path))


def run_upgrade(migration: MigrationNamespace, operations: Operations) -> None:
    upgrade = cast(FunctionType, migration["upgrade"])
    upgrade.__globals__["op"] = operations
    upgrade()


def tuple_constant(migration: MigrationNamespace, name: str) -> tuple[str, ...]:
    return cast(tuple[str, ...], migration[name])


class TestL1MigrationBoundary(unittest.TestCase):
    def test_l1_migration_adds_riot_tables_without_future_surfaces(self) -> None:
        l0_migration = load_migration(L0_MIGRATION_PATH)
        l1_migration = load_migration(L1_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            run_upgrade(l0_migration, operations)
            run_upgrade(l1_migration, operations)

            tables = set(inspect(connection).get_table_names())

            self.assertLessEqual(set(tuple_constant(l1_migration, "L1_PRODUCTION_TABLES")), tables)
            self.assertIn("user_riot_account_links", tables)
            self.assertNotIn("riot_account_links", tables)
            self.assertTrue(
                set(tuple_constant(l1_migration, "L1_FORBIDDEN_FUTURE_TABLES")).isdisjoint(tables)
            )

    def test_manual_lookup_sessions_are_manual_preview_only__T_L1_SEC_010(self) -> None:
        l0_migration = load_migration(L0_MIGRATION_PATH)
        l1_migration = load_migration(L1_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            run_upgrade(l0_migration, operations)
            run_upgrade(l1_migration, operations)

            inspector = inspect(connection)
            columns = {column["name"] for column in inspector.get_columns("manual_lookup_sessions")}
            check_constraints = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("manual_lookup_sessions")
            }

            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "requested_game_name",
                    "requested_tag_line",
                    "platform_route",
                    "regional_route",
                    "resolved_puuid",
                    "verification_level",
                    "status",
                    "durable_features_allowed",
                    "ownership_verified",
                    "memory_promotion_allowed",
                    "private_chat_allowed",
                    "paid_history_allowed",
                    "shareable_profile_allowed",
                    "vod_account_link_allowed",
                    "expires_at",
                }.issubset(columns)
            )
            self.assertIn("ck_manual_lookup_sessions_manual_preview_only", check_constraints)
            self.assertIn("ck_manual_lookup_sessions_no_durable_features", check_constraints)

    def test_riot_account_profile_is_separated_from_verified_links__T_L1_CC_009(self) -> None:
        l0_migration = load_migration(L0_MIGRATION_PATH)
        l1_migration = load_migration(L1_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            run_upgrade(l0_migration, operations)
            run_upgrade(l1_migration, operations)

            inspector = inspect(connection)
            profile_columns = {
                column["name"] for column in inspector.get_columns("riot_account_profiles")
            }
            link_columns = {
                column["name"] for column in inspector.get_columns("user_riot_account_links")
            }
            profile_unique_constraints = {
                constraint["name"]
                for constraint in inspector.get_unique_constraints("riot_account_profiles")
            }
            link_check_constraints = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("user_riot_account_links")
            }

            self.assertTrue(
                {
                    "id",
                    "puuid",
                    "game_name",
                    "tag_line",
                    "display_riot_id",
                    "platform_route",
                    "regional_route",
                }.issubset(profile_columns)
            )
            self.assertIn("uq_riot_profiles_puuid", profile_unique_constraints)
            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "riot_account_profile_id",
                    "link_method",
                    "verification_level",
                    "verified_at",
                    "rso_subject",
                    "preview_session_id",
                    "durable_features_allowed",
                    "expires_at",
                    "revoked_at",
                }.issubset(link_columns)
            )
            self.assertFalse(
                {
                    "game_name",
                    "tag_line",
                    "display_riot_id",
                    "platform_route",
                    "regional_route",
                }
                & link_columns
            )
            self.assertIn(
                "ck_user_riot_account_links_manual_preview_not_durable",
                link_check_constraints,
            )

    def test_raw_snapshots_are_hash_and_idempotency_addressed__T_L1_UT_073(self) -> None:
        l0_migration = load_migration(L0_MIGRATION_PATH)
        l1_migration = load_migration(L1_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            run_upgrade(l0_migration, operations)
            run_upgrade(l1_migration, operations)

            inspector = inspect(connection)
            columns = {column["name"] for column in inspector.get_columns("riot_raw_snapshots")}
            unique_constraints = {
                constraint["name"]
                for constraint in inspector.get_unique_constraints("riot_raw_snapshots")
            }

            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "source_session_id",
                    "snapshot_type",
                    "payload",
                    "payload_sha256",
                    "idempotency_key",
                    "fetched_at",
                }.issubset(columns)
            )
            self.assertIn("uq_riot_raw_snapshots_payload_hash", unique_constraints)
            self.assertIn("uq_riot_raw_snapshots_idempotency", unique_constraints)

    def test_user_match_subject_blocks_manual_preview_durability__T_L1_SEC_011(self) -> None:
        l0_migration = load_migration(L0_MIGRATION_PATH)
        l1_migration = load_migration(L1_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            run_upgrade(l0_migration, operations)
            run_upgrade(l1_migration, operations)

            inspector = inspect(connection)
            columns = {column["name"] for column in inspector.get_columns("user_match_subjects")}
            check_constraints = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("user_match_subjects")
            }

            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "riot_account_profile_id",
                    "riot_account_link_id",
                    "manual_lookup_session_id",
                    "riot_match_id",
                    "participant_id",
                    "puuid",
                    "subject_scope",
                    "verification_level",
                    "ownership_verified",
                    "ownership_claim_allowed",
                    "durable_features_allowed",
                    "memory_allowed",
                    "private_chat_allowed",
                    "paid_history_allowed",
                    "share_profile_allowed",
                    "retention_expires_at",
                }.issubset(columns)
            )
            self.assertIn(
                "ck_user_match_subjects_manual_preview_no_durable_features",
                check_constraints,
            )

    def test_match_and_participant_rows_are_normalized__T_L1_UT_074(self) -> None:
        l0_migration = load_migration(L0_MIGRATION_PATH)
        l1_migration = load_migration(L1_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            run_upgrade(l0_migration, operations)
            run_upgrade(l1_migration, operations)

            inspector = inspect(connection)
            match_columns = {column["name"] for column in inspector.get_columns("matches")}
            participant_columns = {
                column["name"] for column in inspector.get_columns("match_participants")
            }
            participant_unique_constraints = {
                constraint["name"]
                for constraint in inspector.get_unique_constraints("match_participants")
            }

            self.assertTrue(
                {
                    "riot_match_id",
                    "platform_route",
                    "regional_route",
                    "queue_scope",
                    "game_version",
                    "game_creation_ms",
                    "game_duration_seconds",
                    "ended_at",
                }.issubset(match_columns)
            )
            self.assertTrue(
                {
                    "riot_match_id",
                    "participant_id",
                    "puuid",
                    "riot_id_game_name",
                    "riot_id_tag_line",
                    "team_id",
                    "champion_id",
                    "champion_name",
                    "team_position",
                    "individual_position",
                    "win",
                    "kills",
                    "deaths",
                    "assists",
                }.issubset(participant_columns)
            )
            self.assertIn("uq_match_participants_slot", participant_unique_constraints)
            self.assertIn("uq_match_participants_puuid", participant_unique_constraints)

    def test_l1_keeps_future_habit_chat_and_vod_as_schema_stubs__T_L1_IT_009(self) -> None:
        l0_migration = load_migration(L0_MIGRATION_PATH)
        l1_migration = load_migration(L1_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            run_upgrade(l0_migration, operations)
            run_upgrade(l1_migration, operations)

            tables = set(inspect(connection).get_table_names())
            l1_forbidden = set(tuple_constant(l1_migration, "L1_FORBIDDEN_FUTURE_TABLES"))

            self.assertTrue(
                {
                    "practice_habits",
                    "habit_attempts",
                    "coach_chat_threads",
                    "coach_chat_messages",
                    "vod_assets",
                    "vod_analysis_jobs",
                }.issubset(l1_forbidden)
            )
            self.assertTrue(l1_forbidden.isdisjoint(tables))

    def test_l1_derived_metric_evidence_and_window_tables_exist__T_L1_UT_075(self) -> None:
        l0_migration = load_migration(L0_MIGRATION_PATH)
        l1_migration = load_migration(L1_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            run_upgrade(l0_migration, operations)
            run_upgrade(l1_migration, operations)

            inspector = inspect(connection)
            derived_columns = {
                column["name"] for column in inspector.get_columns("derived_metrics")
            }
            evidence_columns = {
                column["name"] for column in inspector.get_columns("evidence_items")
            }
            window_columns = {column["name"] for column in inspector.get_columns("review_windows")}

            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "riot_match_id",
                    "user_match_subject_id",
                    "metric_type",
                    "window_start_ms",
                    "window_end_ms",
                    "value_json",
                    "input_digest",
                }.issubset(derived_columns)
            )
            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "riot_match_id",
                    "user_match_subject_id",
                    "source_object_id",
                    "evidence_type",
                    "support_label",
                    "summary",
                    "payload",
                    "retrieval_allowed",
                    "source_deleted_at",
                }.issubset(evidence_columns)
            )
            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "riot_match_id",
                    "user_match_subject_id",
                    "window_type",
                    "status",
                    "start_ms",
                    "end_ms",
                    "primary_evidence_item_id",
                    "selection_reason",
                }.issubset(window_columns)
            )

    def test_l1_must_not_migrate_memory_chat_paid_history__T_L1_IT_010(self) -> None:
        l0_migration = load_migration(L0_MIGRATION_PATH)
        l1_migration = load_migration(L1_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            run_upgrade(l0_migration, operations)
            run_upgrade(l1_migration, operations)

            tables = set(inspect(connection).get_table_names())

            self.assertTrue(
                {
                    "mistake_patterns",
                    "mistake_pattern_occurrences",
                    "coach_chat_threads",
                    "coach_chat_messages",
                    "billing_customers",
                    "subscriptions",
                }.isdisjoint(tables)
            )

    def test_l1_practice_habits_absence_audit__T_L1_IT_011(self) -> None:
        l0_migration = load_migration(L0_MIGRATION_PATH)
        l1_migration = load_migration(L1_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            run_upgrade(l0_migration, operations)
            run_upgrade(l1_migration, operations)

            tables = set(inspect(connection).get_table_names())

            self.assertTrue(
                {
                    "practice_habits",
                    "habit_attempts",
                    "mistake_patterns",
                    "coach_chat_messages",
                }.isdisjoint(tables)
            )
