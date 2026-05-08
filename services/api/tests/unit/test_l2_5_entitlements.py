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
    BETA_READINESS_METRIC_SOURCES,
    BETA_READINESS_METRICS,
    BETA_SUCCESS_CRITERIA,
    BETA_SUCCESS_CRITERION_METRICS,
    FUTURE_PAID_USAGE_EVENT_TYPES,
    BetaReadinessEventSource,
    BetaReadinessMeasurementEvent,
    BetaReadinessMetricKey,
    MissingEvidenceCopyPrimitive,
    build_beta_readiness_report,
    create_report_entitlement_snapshot,
    layer_2_5_feature_flags,
    layer_2_5_missing_evidence_copy,
    layer_2_5_public_packaging_gate,
    provisional_review_unit_message,
    record_beta_readiness_measurement,
    record_usage_event,
    require_complete_beta_readiness_report,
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
    def test_internal_feature_flags_for_free_core_and_vod_depth__T_L2_5_UT_017(
        self,
    ) -> None:
        flags = {flag.key: flag for flag in layer_2_5_feature_flags()}

        self.assertEqual(flags["free_depth"].state, "available")
        self.assertTrue(flags["free_depth"].visible_to_player)
        self.assertEqual(flags["core_depth"].state, "internal_only")
        self.assertFalse(flags["core_depth"].visible_to_player)
        self.assertEqual(flags["vod_depth"].state, "disabled_until_real_render_states")
        self.assertFalse(flags["vod_depth"].visible_to_player)

        with self.assertRaises(ValueError):
            type(flags["vod_depth"])(
                key="vod_depth",
                state="available",
                visible_to_player=False,
                rationale="too early",
            )

    def test_provisional_review_unit_message_maps_to_future_credit_without_enforcement(
        self,
    ) -> None:
        message = provisional_review_unit_message(required_units=1)

        self.assertEqual(1, message.required_units)
        self.assertEqual("private_beta_placeholder", message.state)
        self.assertIn("not charged or consumed", message.user_message)
        self.assertEqual(
            "one_review_unit_can_map_to_one_future_selected_window_vod_credit",
            message.future_credit_mapping,
        )
        self.assertFalse(message.consumes_real_credit)
        self.assertFalse(message.paid_enforcement_active)

        with self.assertRaises(ValueError):
            type(message)(
                required_units=1,
                state="private_beta_placeholder",
                user_message="invalid",
                future_credit_mapping="future_mapping",
                consumes_real_credit=True,
            )

    def test_missing_evidence_copy_primitives_do_not_create_future_surfaces(
        self,
    ) -> None:
        primitives = {
            primitive.gap_key: primitive for primitive in layer_2_5_missing_evidence_copy()
        }

        self.assertEqual(
            {
                "camera_awareness",
                "spacing",
                "wave_state",
            },
            set(primitives),
        )
        self.assertIn(
            "Timeline data alone cannot judge wave state",
            primitives["wave_state"].player_copy,
        )
        self.assertIn("target selection", primitives["spacing"].player_copy)
        self.assertEqual("limited_data", primitives["wave_state"].support_label)
        self.assertTrue(all(primitive.visible_to_player for primitive in primitives.values()))
        self.assertTrue(
            all(not primitive.locked_preview_visible for primitive in primitives.values())
        )
        self.assertTrue(
            all(not primitive.public_upgrade_prompt_visible for primitive in primitives.values())
        )
        self.assertTrue(
            all(not primitive.billing_placeholder_visible for primitive in primitives.values())
        )

        player_pov_gap = primitives["camera_awareness"]
        self.assertEqual("uploaded_player_pov_vod", player_pov_gap.required_source)
        self.assertIn("player-POV evidence", player_pov_gap.player_copy)

        with self.assertRaises(ValueError):
            MissingEvidenceCopyPrimitive(
                gap_key="camera_awareness",
                player_copy="camera awareness from replay",
                required_source="replay_or_uploaded_vod",
            )

        with self.assertRaises(ValueError):
            MissingEvidenceCopyPrimitive(
                gap_key="wave_state",
                player_copy="hidden future preview",
                required_source="replay_or_uploaded_vod",
                locked_preview_visible=True,
            )

    def test_layer_2_5_public_packaging_gate_blocks_locked_billing_and_upgrade_surfaces(
        self,
    ) -> None:
        gate = layer_2_5_public_packaging_gate()

        self.assertEqual("copy_only", gate.missing_evidence_copy_state)
        self.assertEqual("absent_until_layer_3_5", gate.locked_section_preview_state)
        self.assertEqual("deferred_until_real_states", gate.public_upgrade_prompt_state)
        self.assertEqual("not_started", gate.billing_placeholder_state)
        self.assertFalse(gate.layer35_packaging_visible)

        with self.assertRaises(ValueError):
            type(gate)(locked_section_preview_state="copy_only")

        with self.assertRaises(ValueError):
            type(gate)(billing_placeholder_state="copy_only")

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

    def test_external_beta_criteria_map_to_required_metric_sources__T_L0_IT_059_T_L0_CT_022(
        self,
    ) -> None:
        expected_criteria = {
            "coach_card_completion",
            "habit_activation",
            "rofl_render_proof",
            "evidence_trust_feedback",
            "second_session_behavior",
            "habit_attempt_classification",
            "second_review_demand",
            "quality_feedback",
        }
        self.assertEqual(expected_criteria, BETA_SUCCESS_CRITERIA)

        mapped_metrics = {
            metric for metrics in BETA_SUCCESS_CRITERION_METRICS.values() for metric in metrics
        }
        self.assertEqual(BETA_READINESS_METRICS, mapped_metrics)
        self.assertEqual(
            {
                "habit_attempt_succeeded",
                "habit_attempt_repeated",
                "habit_attempt_not_observed",
                "habit_attempt_unclear",
                "habit_attempt_needs_vod",
            },
            set(BETA_SUCCESS_CRITERION_METRICS["habit_attempt_classification"]),
        )
        self.assertEqual(
            {
                "quality_feedback_useful",
                "quality_feedback_wrong",
                "quality_feedback_too_generic",
                "quality_feedback_needs_video",
                "quality_feedback_not_actionable",
            },
            set(BETA_SUCCESS_CRITERION_METRICS["quality_feedback"]),
        )
        self.assertEqual(
            "replay_render_jobs",
            BETA_READINESS_METRIC_SOURCES["selected_window_rofl_render_proof"],
        )

    def test_beta_readiness_report_aggregates_scoped_sources__T_L0_IT_060_T_L0_IT_061(
        self,
    ) -> None:
        tenant_id = "tenant-1"
        user_id = "user-1"
        events: list[BetaReadinessMeasurementEvent] = []

        for index, metric_key in enumerate(sorted(BETA_READINESS_METRICS), start=1):
            source_table = BETA_READINESS_METRIC_SOURCES[metric_key]
            event = record_beta_readiness_measurement(
                id=f"beta-event-{index}",
                tenant_id=tenant_id,
                user_id=user_id,
                metric_key=cast(BetaReadinessMetricKey, metric_key),
                source_table=cast(BetaReadinessEventSource, source_table),
                source_record_id=f"{source_table}-{index}",
                related_report_id="report-1",
                related_source_session_id="source-session-1",
                related_replay_render_job_id=(
                    "render-job-1" if metric_key == "selected_window_rofl_render_proof" else None
                ),
                metadata={"source": source_table},
            )
            events.append(event)

        events.append(
            record_beta_readiness_measurement(
                id="beta-event-cross-user",
                tenant_id=tenant_id,
                user_id="user-2",
                metric_key="coach_card_completion",
                source_table="usage_events",
                source_record_id="usage-events-cross-user",
                related_report_id="report-cross-user",
            )
        )
        report = build_beta_readiness_report(
            tuple(events),
            tenant_id=tenant_id,
            user_id=user_id,
        )

        self.assertTrue(report.complete)
        require_complete_beta_readiness_report(report)
        self.assertEqual((), report.missing_metric_keys)
        self.assertEqual(BETA_READINESS_METRICS, set(report.rows_by_metric))
        self.assertEqual(
            "replay_render_jobs",
            report.rows_by_metric["selected_window_rofl_render_proof"].source_table,
        )
        self.assertTrue(
            report.rows_by_metric["selected_window_rofl_render_proof"]
            .source_record_ids[0]
            .startswith("replay_render_jobs-")
        )
        self.assertEqual(1, report.rows_by_metric["coach_card_completion"].numerator)
        self.assertEqual(1, report.rows_by_metric["coach_card_completion"].denominator)

    def test_beta_readiness_blocks_unscoped_missing_or_live_metrics__T_L0_IT_062_T_L0_UT_145(
        self,
    ) -> None:
        scoped_event = record_beta_readiness_measurement(
            id="beta-event-complete-card",
            tenant_id="tenant-1",
            user_id="user-1",
            metric_key="coach_card_completion",
            source_table="usage_events",
            source_record_id="usage-event-1",
            related_report_id="report-1",
        )
        report = build_beta_readiness_report(
            (scoped_event,),
            tenant_id="tenant-1",
            user_id="user-1",
        )

        self.assertFalse(report.complete)
        self.assertIn("habit_activation", report.missing_metric_keys)
        with self.assertRaisesRegex(ValueError, "beta readiness metrics missing source data"):
            require_complete_beta_readiness_report(report)

        with self.assertRaisesRegex(ValueError, "post-game only"):
            type(scoped_event)(
                id="beta-event-live",
                tenant_id="tenant-1",
                user_id="user-1",
                metric_key="coach_card_completion",
                source_table="usage_events",
                source_record_id="usage-event-live",
                numerator=1,
                denominator=1,
                related_report_id="report-1",
                post_game_only=False,
            )

        with self.assertRaisesRegex(ValueError, "must be measured from replay_render_jobs"):
            record_beta_readiness_measurement(
                id="beta-event-wrong-source",
                tenant_id="tenant-1",
                user_id="user-1",
                metric_key="selected_window_rofl_render_proof",
                source_table="usage_events",
                source_record_id="usage-event-render",
                related_report_id="report-1",
                related_replay_render_job_id="render-job-1",
            )

    def test_beta_metric_rows_cover_habit_and_feedback_denominators__T_L0_UT_146_T_L0_UT_147(
        self,
    ) -> None:
        events = (
            record_beta_readiness_measurement(
                id="attempt-succeeded",
                tenant_id="tenant-1",
                user_id="user-1",
                metric_key="habit_attempt_succeeded",
                source_table="habit_attempts",
                source_record_id="attempt-1",
                related_report_id="report-1",
            ),
            record_beta_readiness_measurement(
                id="attempt-succeeded-2",
                tenant_id="tenant-1",
                user_id="user-1",
                metric_key="habit_attempt_succeeded",
                source_table="habit_attempts",
                source_record_id="attempt-2",
                related_report_id="report-1",
            ),
            record_beta_readiness_measurement(
                id="feedback-wrong",
                tenant_id="tenant-1",
                user_id="user-1",
                metric_key="quality_feedback_wrong",
                source_table="user_feedback_on_findings",
                source_record_id="feedback-1",
                numerator=0,
                denominator=1,
                related_report_id="report-1",
            ),
        )

        report = build_beta_readiness_report(
            events,
            tenant_id="tenant-1",
            user_id="user-1",
        )

        attempt_row = report.rows_by_metric["habit_attempt_succeeded"]
        feedback_row = report.rows_by_metric["quality_feedback_wrong"]
        self.assertEqual(2, attempt_row.numerator)
        self.assertEqual(2, attempt_row.denominator)
        self.assertEqual(("attempt-1", "attempt-2"), attempt_row.source_record_ids)
        self.assertTrue(feedback_row.measurable)
        self.assertEqual(0, feedback_row.numerator)
        self.assertEqual(1, feedback_row.denominator)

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
