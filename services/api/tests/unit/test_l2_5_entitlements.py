import runpy
import unittest
from pathlib import Path
from types import FunctionType
from typing import cast

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect

from app.entitlements import (
    FUTURE_PAID_USAGE_EVENT_TYPES,
    create_report_entitlement_snapshot,
    record_usage_event,
)

L0_MIGRATION_PATH = Path(__file__).parents[2] / "alembic" / "versions" / "0001_l0_foundation.py"
L1_MIGRATION_PATH = Path(__file__).parents[2] / "alembic" / "versions" / "0002_l1_riot_read_path.py"
L2_MIGRATION_PATH = Path(__file__).parents[2] / "alembic" / "versions" / "0003_l2_report_core.py"
L2_5_MIGRATION_PATH = (
    Path(__file__).parents[2] / "alembic" / "versions" / "0004_l2_5_entitlement_scaffold.py"
)

MigrationNamespace = dict[str, object]
pytestmark = [pytest.mark.layer_2_5, pytest.mark.migration_boundary]


def load_migration(path: Path) -> MigrationNamespace:
    return runpy.run_path(str(path))


def run_upgrade(migration: MigrationNamespace, operations: Operations) -> None:
    upgrade = cast(FunctionType, migration["upgrade"])
    upgrade.__globals__["op"] = operations
    upgrade()


def tuple_constant(migration: MigrationNamespace, name: str) -> tuple[str, ...]:
    return cast(tuple[str, ...], migration[name])


class TestLayer25Entitlements(unittest.TestCase):
    def test_report_entitlement_snapshot_model__T_L2_5_UT_015_and_020(self) -> None:
        snapshot = create_report_entitlement_snapshot(
            id="snapshot-1",
            tenant_id="tenant-1",
            report_id="report-1",
            user_id="user-1",
            plan_key="free_coach_memo",
            report_depth="free_coach_memo",
            available_sections=("coach_card", "current_habit"),
            locked_sections=("vod_confirmation",),
        )

        self.assertEqual("tenant-1", snapshot.tenant_id)
        self.assertEqual(("coach_card", "current_habit"), snapshot.available_sections_json)
        self.assertEqual(("vod_confirmation",), snapshot.locked_sections_json)

        with self.assertRaises(ValueError):
            create_report_entitlement_snapshot(
                id="snapshot-2",
                tenant_id="tenant-1",
                report_id="report-1",
                user_id="user-1",
                plan_key="free_coach_memo",
                report_depth="free_coach_memo",
                available_sections=("coach_card",),
                locked_sections=("coach_card",),
            )

    def test_usage_events_track_l2_5_units_without_paid_credit_events__T_L2_5_UT_016(
        self,
    ) -> None:
        event = record_usage_event(
            id="usage-1",
            tenant_id="tenant-1",
            user_id="user-1",
            event_type="provisional_review_unit_reserved",
            quantity=1,
            related_report_id="report-1",
            metadata={"reason": "private_beta"},
        )

        self.assertEqual("tenant-1", event.tenant_id)
        self.assertEqual("report-1", event.related_report_id)
        self.assertIsNone(event.related_vod_job_id)
        self.assertEqual("private_beta", event.metadata_json["reason"])
        self.assertIn("vod_credit_consumed", FUTURE_PAID_USAGE_EVENT_TYPES)

        with self.assertRaises(ValueError):
            record_usage_event(
                id="usage-2",
                tenant_id="tenant-1",
                user_id="user-1",
                event_type="free_coach_card_created",
                quantity=0,
            )

    def test_l2_5_migration_adds_only_entitlement_scaffold_tables__T_L2_5_IT_006(
        self,
    ) -> None:
        l0_migration = load_migration(L0_MIGRATION_PATH)
        l1_migration = load_migration(L1_MIGRATION_PATH)
        l2_migration = load_migration(L2_MIGRATION_PATH)
        l2_5_migration = load_migration(L2_5_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for migration in (l0_migration, l1_migration, l2_migration, l2_5_migration):
                run_upgrade(migration, operations)

            inspector = inspect(connection)
            tables = set(inspector.get_table_names())

            self.assertLessEqual(set(tuple_constant(l2_migration, "L2_PRODUCTION_TABLES")), tables)
            self.assertLessEqual(
                set(tuple_constant(l2_5_migration, "L2_5_PRODUCTION_TABLES")),
                tables,
            )
            self.assertTrue(
                set(tuple_constant(l2_5_migration, "L2_5_FORBIDDEN_FUTURE_TABLES")).isdisjoint(
                    tables
                )
            )

            entitlement_columns = {
                column["name"] for column in inspector.get_columns("subscription_entitlements")
            }
            usage_columns = {column["name"] for column in inspector.get_columns("usage_events")}
            snapshot_columns = {
                column["name"] for column in inspector.get_columns("report_entitlement_snapshots")
            }
            entitlement_checks = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("subscription_entitlements")
            }
            usage_checks = {
                constraint["name"] for constraint in inspector.get_check_constraints("usage_events")
            }

            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "plan_key",
                    "report_limit_monthly",
                    "free_coach_card_limit_weekly",
                    "vod_credits_included_monthly",
                }.issubset(entitlement_columns)
            )
            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "event_type",
                    "related_report_id",
                    "related_vod_job_id",
                    "quantity",
                    "metadata_json",
                }.issubset(usage_columns)
            )
            self.assertTrue(
                {
                    "tenant_id",
                    "report_id",
                    "user_id",
                    "plan_key",
                    "report_depth",
                    "available_sections_json",
                    "locked_sections_json",
                }.issubset(snapshot_columns)
            )
            self.assertIn(
                "ck_subscription_entitlements_l25_no_vod_or_local_log_entitlement",
                entitlement_checks,
            )
            self.assertIn("ck_usage_events_l25_no_real_vod_job_link", usage_checks)
