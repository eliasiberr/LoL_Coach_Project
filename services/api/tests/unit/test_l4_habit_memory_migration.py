import runpy
import unittest
from pathlib import Path
from types import FunctionType
from typing import cast

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect

from app.memory_policy import (
    LIMITED_DATA_ACTIVE_CAP,
    NEEDS_VIDEO_WEIGHT_CAP,
    OCCURRENCE_BASE_WEIGHTS,
    PATTERN_LIFECYCLE_STATES,
    PROMOTION_THRESHOLDS,
    STAT_INFERRED_ACTIVE_CAP,
    occurrence_weight,
)

MIGRATION_DIR = Path(__file__).parents[2] / "alembic" / "versions"
MIGRATION_PATHS = (
    MIGRATION_DIR / "0001_l0_foundation.py",
    MIGRATION_DIR / "0002_l1_riot_read_path.py",
    MIGRATION_DIR / "0003_l2_report_core.py",
    MIGRATION_DIR / "0004_l2_5_entitlement_scaffold.py",
    MIGRATION_DIR / "0006_l3a_replay_contract.py",
    MIGRATION_DIR / "0005_l4_habit_memory.py",
)
L4_MIGRATION_PATH = MIGRATION_PATHS[-1]

MigrationNamespace = dict[str, object]
pytestmark = [pytest.mark.layer_4, pytest.mark.migration_boundary]


def load_migration(path: Path) -> MigrationNamespace:
    return runpy.run_path(str(path))


def run_upgrade(migration: MigrationNamespace, operations: Operations) -> None:
    upgrade = cast(FunctionType, migration["upgrade"])
    upgrade.__globals__["op"] = operations
    upgrade()


def tuple_constant(migration: MigrationNamespace, name: str) -> tuple[str, ...]:
    return cast(tuple[str, ...], migration[name])


class TestLayer4HabitMemoryMigration(unittest.TestCase):
    def test_l4_migration_adds_only_habit_memory_tables__T_L4_IT_011_and_010(
        self,
    ) -> None:
        l4_migration = load_migration(L4_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            inspector = inspect(connection)
            tables = set(inspector.get_table_names())

            self.assertLessEqual(set(tuple_constant(l4_migration, "L4_PRODUCTION_TABLES")), tables)
            self.assertTrue(
                set(tuple_constant(l4_migration, "L4_FORBIDDEN_FUTURE_TABLES")).isdisjoint(tables)
            )
            self.assertTrue(
                set(tuple_constant(l4_migration, "L4_SHARED_SCHEMA_STUBS_ONLY")).isdisjoint(tables)
            )
            self.assertNotIn("finding_feedback", tables)
            self.assertIn("user_feedback_on_findings", tables)

    def test_l4_practice_habits_presence_audit__T_L4_IT_014(self) -> None:
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            columns = {
                column["name"] for column in inspect(connection).get_columns("practice_habits")
            }

        self.assertTrue(
            {
                "cue",
                "target_window",
                "success_metric",
                "evidence_requirement",
                "status",
                "created_at",
                "completed_at",
            }.issubset(columns)
        )

    def test_l4_memory_policy_weights_thresholds_and_caps__T_L4_SEC_012(self) -> None:
        thresholds = {threshold.state: threshold for threshold in PROMOTION_THRESHOLDS}

        self.assertEqual(
            OCCURRENCE_BASE_WEIGHTS["vod_confirmed"], occurrence_weight("vod_confirmed")
        )
        self.assertEqual(
            OCCURRENCE_BASE_WEIGHTS["local_log_supported"], occurrence_weight("local_log_supported")
        )
        self.assertEqual(
            OCCURRENCE_BASE_WEIGHTS["timeline_supported"], occurrence_weight("timeline_supported")
        )
        self.assertEqual(
            OCCURRENCE_BASE_WEIGHTS["stat_inferred"], occurrence_weight("stat_inferred")
        )
        self.assertEqual(OCCURRENCE_BASE_WEIGHTS["limited_data"], occurrence_weight("limited_data"))
        self.assertEqual(
            OCCURRENCE_BASE_WEIGHTS["knowledge_based"], occurrence_weight("knowledge_based")
        )
        self.assertEqual(
            OCCURRENCE_BASE_WEIGHTS["limited_data"],
            occurrence_weight("vod_confirmed", limited_data=True),
        )
        self.assertEqual(
            NEEDS_VIDEO_WEIGHT_CAP, occurrence_weight("vod_confirmed", feedback_value="needs_video")
        )
        self.assertEqual(0, occurrence_weight("vod_confirmed", feedback_value="wrong"))

        self.assertEqual("1.40", str(thresholds["watchlist_pattern"].weighted_score))
        self.assertEqual(2, thresholds["watchlist_pattern"].unique_matches)
        self.assertEqual("2.20", str(thresholds["active_pattern"].weighted_score))
        self.assertEqual(3, thresholds["active_pattern"].eligible_occurrences)
        self.assertEqual(STAT_INFERRED_ACTIVE_CAP, thresholds["active_pattern"].stat_inferred_cap)
        self.assertEqual(LIMITED_DATA_ACTIVE_CAP, thresholds["active_pattern"].limited_data_cap)
        self.assertTrue(thresholds["current_focus_habit"].requires_observable_success_metric)
        self.assertTrue(thresholds["current_focus_habit"].blocks_unresolved_wrong_dispute)
        self.assertEqual("2.40", str(thresholds["positive_strength_pattern"].weighted_score))

        migration_states = cast(
            tuple[str, ...], load_migration(L4_MIGRATION_PATH)["PATTERN_STATES"]
        )
        self.assertEqual(PATTERN_LIFECYCLE_STATES, migration_states)
        self.assertIn("archived", migration_states)
        self.assertIn("source_removed", migration_states)
