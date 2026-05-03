import runpy
import unittest
from pathlib import Path
from types import FunctionType
from typing import cast

from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect, text

MIGRATION_PATH = Path(__file__).parents[2] / "alembic" / "versions" / "0001_l0_foundation.py"


MigrationNamespace = dict[str, object]


def load_l0_migration() -> MigrationNamespace:
    return runpy.run_path(str(MIGRATION_PATH))


def run_upgrade(migration: MigrationNamespace, operations: Operations) -> None:
    upgrade = cast(FunctionType, migration["upgrade"])
    upgrade.__globals__["op"] = operations
    upgrade()


def tuple_constant(migration: MigrationNamespace, name: str) -> tuple[str, ...]:
    return cast(tuple[str, ...], migration[name])


class TestL0MigrationBoundary(unittest.TestCase):
    def test_l0_migration_creates_only_layer_zero_production_tables(self) -> None:
        migration = load_l0_migration()
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            run_upgrade(migration, Operations(context))

            tables = set(inspect(connection).get_table_names())

            self.assertEqual(set(tuple_constant(migration, "L0_PRODUCTION_TABLES")), tables)
            self.assertTrue(
                set(tuple_constant(migration, "L0_FORBIDDEN_FUTURE_TABLES")).isdisjoint(tables)
            )

    def test_support_label_registry_seeds_only_canonical_labels(self) -> None:
        migration = load_l0_migration()
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            run_upgrade(migration, Operations(context))

            labels = {
                row[0] for row in connection.execute(text("select label from support_labels")).all()
            }

            self.assertEqual(labels, set(tuple_constant(migration, "CANONICAL_SUPPORT_LABELS")))
            self.assertTrue(
                set(tuple_constant(migration, "LEGACY_SUPPORT_LABELS")).isdisjoint(labels)
            )

    def test_shared_schema_surfaces_remain_schema_stubs_not_tables(self) -> None:
        migration = load_l0_migration()
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            run_upgrade(migration, Operations(context))

            tables = set(inspect(connection).get_table_names())

            self.assertTrue(set(tuple_constant(migration, "L0_SHARED_SCHEMA_STUBS")))
            self.assertTrue(
                set(tuple_constant(migration, "L0_SHARED_SCHEMA_STUBS")).isdisjoint(tables)
            )

    def test_source_session_table_carries_post_game_lifecycle_gate(self) -> None:
        migration = load_l0_migration()
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            run_upgrade(migration, Operations(context))

            columns = {
                column["name"] for column in inspect(connection).get_columns("source_sessions")
            }
            check_constraints = {
                constraint["name"]
                for constraint in inspect(connection).get_check_constraints("source_sessions")
            }

            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "source_type",
                    "state",
                    "active_match_detected",
                    "retrieval_allowed",
                    "consent_valid",
                    "analysis_allowed_at",
                    "finalized_at",
                    "source_deleted_at",
                }.issubset(columns)
            )
            self.assertIn("ck_source_sessions_state", check_constraints)
            self.assertIn("post_game_eligible", tuple_constant(migration, "SOURCE_SESSION_STATES"))
            self.assertIn("quarantined", tuple_constant(migration, "SOURCE_SESSION_STATES"))

    def test_source_object_lineage_and_storage_tables_carry_retrieval_disablement_gates(
        self,
    ) -> None:
        migration = load_l0_migration()
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            run_upgrade(migration, Operations(context))

            inspector = inspect(connection)
            source_object_columns = {
                column["name"] for column in inspector.get_columns("source_objects")
            }
            storage_columns = {
                column["name"] for column in inspector.get_columns("storage_objects")
            }
            lineage_columns = {
                column["name"] for column in inspector.get_columns("source_lineage_edges")
            }
            source_object_checks = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("source_objects")
            }
            storage_checks = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("storage_objects")
            }
            lineage_checks = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("source_lineage_edges")
            }

            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "source_session_id",
                    "source_kind",
                    "verification_level",
                    "ownership_scope",
                    "lifecycle_status",
                    "source_hash",
                    "source_deleted_at",
                    "retrieval_allowed",
                    "signed_url_allowed",
                    "share_link_allowed",
                    "model_context_allowed",
                    "memory_allowed",
                    "retrieval_disabled_at",
                    "deletion_request_id",
                }.issubset(source_object_columns)
            )
            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "source_session_id",
                    "bucket",
                    "object_key_token",
                    "content_type",
                    "byte_size",
                    "checksum_sha256",
                    "privacy_class",
                    "retrieval_allowed",
                    "signed_url_allowed",
                    "delete_status",
                    "deletion_requested_at",
                    "deleted_at",
                    "deletion_verified_at",
                }.issubset(storage_columns)
            )
            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "parent_source_object_id",
                    "child_source_object_id",
                    "derivation_type",
                    "input_digest",
                }.issubset(lineage_columns)
            )
            self.assertIn("ck_source_objects_source_kind", source_object_checks)
            self.assertIn("ck_source_objects_lifecycle_status", source_object_checks)
            self.assertIn("ck_storage_objects_delete_status", storage_checks)
            self.assertIn("ck_source_lineage_edges_derivation_type", lineage_checks)
            self.assertIn("ck_source_lineage_edges_no_self_edge", lineage_checks)


if __name__ == "__main__":
    unittest.main()
