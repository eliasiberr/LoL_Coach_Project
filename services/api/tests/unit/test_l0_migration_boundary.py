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
            forbidden_labels = {
                "_".join(parts)
                for parts in (
                    ("confirmed", "from", "vod"),
                    ("supported", "by", "timeline"),
                    ("inferred", "from", "stats"),
                )
            }
            self.assertTrue(forbidden_labels.isdisjoint(labels))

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

    def test_export_requests_are_generated_report_shells_without_share_artifacts(self) -> None:
        migration = load_l0_migration()
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            run_upgrade(migration, Operations(context))

            inspector = inspect(connection)
            export_columns = {column["name"] for column in inspector.get_columns("export_requests")}
            export_checks = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("export_requests")
            }

            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "request_type",
                    "status",
                    "requested_report_ids",
                    "artifact_generation",
                    "download_url",
                    "signed_url_allowed",
                    "share_link_allowed",
                    "completed_at",
                }.issubset(export_columns)
            )
            self.assertEqual(
                tuple_constant(migration, "EXPORT_REQUEST_TYPES"),
                ("generated_reports",),
            )
            self.assertIn("ck_export_requests_type", export_checks)
            self.assertIn("ck_export_requests_status", export_checks)
            self.assertIn("ck_export_requests_l0_no_share_or_signed_url", export_checks)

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

    def test_analysis_jobs_and_model_attempt_artifacts_carry_redaction_gates(self) -> None:
        migration = load_l0_migration()
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            run_upgrade(migration, Operations(context))

            inspector = inspect(connection)
            analysis_job_columns = {
                column["name"] for column in inspector.get_columns("analysis_jobs")
            }
            model_artifact_columns = {
                column["name"] for column in inspector.get_columns("model_attempt_artifacts")
            }
            analysis_job_checks = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("analysis_jobs")
            }
            model_artifact_checks = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("model_attempt_artifacts")
            }
            analysis_job_uniques = {
                constraint["name"]
                for constraint in inspector.get_unique_constraints("analysis_jobs")
            }

            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "source_session_id",
                    "source_object_id",
                    "job_type",
                    "status",
                    "idempotency_key",
                    "queue_name",
                    "attempt_count",
                    "max_attempts",
                    "not_before_at",
                    "started_at",
                    "completed_at",
                    "source_deleted_at",
                    "last_error_code",
                }.issubset(analysis_job_columns)
            )
            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "source_session_id",
                    "source_object_id",
                    "analysis_job_id",
                    "storage_object_id",
                    "artifact_kind",
                    "attempt_type",
                    "provider",
                    "model",
                    "prompt_version",
                    "model_version",
                    "generator_version",
                    "input_digest",
                    "output_digest",
                    "status",
                    "contains_source_content",
                    "content_redaction_status",
                    "payload",
                    "redacted_payload_summary",
                    "redacted_at",
                    "source_deleted_at",
                    "deletion_request_id",
                    "retention_expires_at",
                }.issubset(model_artifact_columns)
            )
            self.assertIn("ck_analysis_jobs_job_type", analysis_job_checks)
            self.assertIn("ck_analysis_jobs_status", analysis_job_checks)
            self.assertIn("ck_analysis_jobs_attempt_count", analysis_job_checks)
            self.assertIn("ck_analysis_jobs_max_attempts", analysis_job_checks)
            self.assertIn("uq_analysis_jobs_tenant_idempotency", analysis_job_uniques)
            self.assertIn("ck_model_attempt_artifacts_kind", model_artifact_checks)
            self.assertIn("ck_model_attempt_artifacts_status", model_artifact_checks)
            self.assertIn("ck_model_attempt_artifacts_redaction_status", model_artifact_checks)
            self.assertIn("ck_model_attempt_artifacts_non_content_redaction", model_artifact_checks)
            self.assertIn("source_deletion", tuple_constant(migration, "ANALYSIS_JOB_TYPES"))
            self.assertIn("redacted", tuple_constant(migration, "MODEL_ATTEMPT_STATUSES"))
            self.assertIn(
                "not_required", tuple_constant(migration, "MODEL_ATTEMPT_REDACTION_STATUSES")
            )


if __name__ == "__main__":
    unittest.main()
