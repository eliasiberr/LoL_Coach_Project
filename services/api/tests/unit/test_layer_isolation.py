import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import pytest

from app.migrations import (
    FUTURE_LAYER_SCHEMA_OBJECTS,
    LayerIsolationError,
    assert_layer_isolation,
    expected_schema_objects_through,
    forbidden_schema_objects_for_layer,
    layers_through,
    verify_layer_isolation,
)
from app.migrations.verify_layer_isolation import (
    main as verify_layer_isolation_cli_main,
)
from app.migrations.verify_layer_isolation import (
    observed_public_schema_tables_from_connection,
)


@pytest.mark.layer_isolation
@pytest.mark.migration_boundary
class TestLayerIsolation(unittest.TestCase):
    def test_layers_through_rejects_unknown_layer(self) -> None:
        with self.assertRaises(ValueError):
            layers_through("L6")

    def test_l0_boundary_excludes_riot_reports_vod_memory_chat_and_billing(self) -> None:
        expected = expected_schema_objects_through("L0")
        forbidden = forbidden_schema_objects_for_layer("L0")

        self.assertIn("source_sessions", expected)
        self.assertIn("support_labels", expected)
        self.assertIn("riot_raw_snapshots", forbidden)
        self.assertIn("coaching_findings", forbidden)
        self.assertIn("vod_assets", forbidden)
        self.assertIn("practice_habits", forbidden)
        self.assertIn("stripe_subscriptions", forbidden)
        self.assertIn("full_history_chat_threads", forbidden)

    def test_l1_boundary_includes_riot_import_and_excludes_reports_memory_chat_billing(
        self,
    ) -> None:
        expected = expected_schema_objects_through("L1")
        forbidden = forbidden_schema_objects_for_layer("L1")

        self.assertIn("riot_account_profiles", expected)
        self.assertIn("user_riot_account_links", expected)
        self.assertNotIn("riot_account_links", expected)
        self.assertIn("manual_lookup_sessions", expected)
        self.assertIn("riot_raw_snapshots", expected)
        self.assertIn("match_participants", expected)
        self.assertIn("user_match_subjects", expected)
        self.assertIn("review_windows", expected)
        self.assertIn("coaching_findings", forbidden)
        self.assertIn("player_match_reports", forbidden)
        self.assertIn("practice_habits", forbidden)
        self.assertIn("stripe_subscriptions", forbidden)
        self.assertIn("full_history_chat_threads", forbidden)

    def test_l2_boundary_includes_evidence_spine_and_excludes_vod_memory_chat(self) -> None:
        expected = expected_schema_objects_through("L2")
        forbidden = forbidden_schema_objects_for_layer("L2")

        self.assertIn("evidence_items", expected)
        self.assertIn("coaching_findings", expected)
        self.assertIn("coaching_claims", expected)
        self.assertIn("claim_evidence_refs", expected)
        self.assertIn("report_quality_checks", expected)
        self.assertIn("vod_assets", forbidden)
        self.assertIn("replay_render_jobs", forbidden)
        self.assertIn("practice_habits", forbidden)
        self.assertIn("full_history_chat_messages", forbidden)

    def test_l2_5_boundary_includes_entitlements_and_excludes_future_paid_surfaces(
        self,
    ) -> None:
        expected = expected_schema_objects_through("L2.5")
        forbidden = forbidden_schema_objects_for_layer("L2.5")

        self.assertIn("subscription_entitlements", expected)
        self.assertIn("usage_events", expected)
        self.assertIn("report_entitlement_snapshots", expected)
        self.assertIn("vod_assets", forbidden)
        self.assertIn("replay_render_jobs", forbidden)
        self.assertIn("practice_habits", forbidden)
        self.assertIn("stripe_subscriptions", forbidden)
        self.assertIn("vod_credit_ledger", forbidden)
        self.assertIn("full_history_chat_messages", forbidden)

    def test_l3a_boundary_includes_replay_contract_and_excludes_render_host_memory_billing(
        self,
    ) -> None:
        expected = expected_schema_objects_through("L3A")
        forbidden = forbidden_schema_objects_for_layer("L3A")

        self.assertIn("replay_assets", expected)
        self.assertIn("replay_render_jobs", expected)
        self.assertIn("vod_assets", expected)
        self.assertIn("vod_analysis_jobs", expected)
        self.assertIn("vod_segments", expected)
        self.assertIn("render_worker_capabilities", forbidden)
        self.assertIn("practice_habits", forbidden)
        self.assertIn("stripe_subscriptions", forbidden)
        self.assertIn("native_capture_sessions", forbidden)

    def test_l5_boundary_allows_billing_but_never_future_live_or_native_surfaces(self) -> None:
        expected = expected_schema_objects_through("L5")
        forbidden = forbidden_schema_objects_for_layer("L5")

        self.assertIn("stripe_subscriptions", expected)
        self.assertIn("vod_credit_ledger", expected)
        self.assertLessEqual(FUTURE_LAYER_SCHEMA_OBJECTS, forbidden)
        self.assertIn("live_advice_events", forbidden)
        self.assertIn("native_capture_sessions", forbidden)
        self.assertIn("full_game_vod_reviews", forbidden)

    def test_l4_boundary_includes_habit_memory_and_excludes_paid_native_chat(self) -> None:
        expected = expected_schema_objects_through("L4")
        forbidden = forbidden_schema_objects_for_layer("L4")

        self.assertIn("mistake_patterns", expected)
        self.assertIn("mistake_pattern_occurrences", expected)
        self.assertIn("practice_habits", expected)
        self.assertIn("habit_attempts", expected)
        self.assertIn("user_feedback_on_findings", expected)
        self.assertNotIn("finding_feedback", expected)
        self.assertIn("stripe_subscriptions", forbidden)
        self.assertIn("vod_credit_ledger", forbidden)
        self.assertIn("native_capture_sessions", forbidden)
        self.assertIn("full_history_chat_messages", forbidden)

    def test_assert_layer_isolation_blocks_future_layer_leak(self) -> None:
        observed = expected_schema_objects_through("L1") | {"practice_habits"}

        with self.assertRaises(LayerIsolationError) as raised:
            assert_layer_isolation(observed, "L1")

        result = raised.exception.result
        self.assertEqual(result.target_layer, "L1")
        self.assertEqual(result.forbidden_schema_objects, ("practice_habits",))

    def test_assert_layer_isolation_blocks_unowned_schema_object(self) -> None:
        observed = expected_schema_objects_through("L2") | {"experimental_live_overlay"}

        with self.assertRaises(LayerIsolationError) as raised:
            assert_layer_isolation(observed, "L2")

        self.assertEqual(
            raised.exception.result.unexpected_schema_objects, ("experimental_live_overlay",)
        )

    def test_assert_layer_isolation_blocks_missing_owned_schema_object(self) -> None:
        observed = expected_schema_objects_through("L0") - {"source_sessions"}

        with self.assertRaises(LayerIsolationError) as raised:
            assert_layer_isolation(observed, "L0")

        self.assertEqual(raised.exception.result.missing_schema_objects, ("source_sessions",))

    def test_verify_layer_isolation_requires_explicit_observed_schema_by_boundary(self) -> None:
        observed_by_layer = {
            layer: expected_schema_objects_through(layer) for layer in layers_through("L5")
        }

        results = verify_layer_isolation(
            through="L5",
            observed_schema_objects_by_layer=observed_by_layer,
        )

        self.assertEqual([result.target_layer for result in results], list(layers_through("L5")))
        self.assertTrue(all(result.ok for result in results))

    def test_verify_layer_isolation_rejects_missing_observed_boundary_input(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot compare the migration plan to itself"):
            verify_layer_isolation(
                through="L4",
                observed_schema_objects_by_layer={"L0": expected_schema_objects_through("L0")},
            )

    def test_l4_real_observed_schema_blocks_missing_practice_habits__T_L4_IT_014(
        self,
    ) -> None:
        observed = expected_schema_objects_through("L4") - {"practice_habits"}

        with self.assertRaises(LayerIsolationError) as raised:
            assert_layer_isolation(observed, "L4")

        self.assertEqual(raised.exception.result.missing_schema_objects, ("practice_habits",))

    def test_l4_real_schema_blocks_l5_native_chat_tables__T_L4_IT_011_012_013(
        self,
    ) -> None:
        observed = expected_schema_objects_through("L4") | {
            "full_history_chat_messages",
            "native_capture_sessions",
            "stripe_subscriptions",
            "vod_credit_ledger",
        }

        with self.assertRaises(LayerIsolationError) as raised:
            assert_layer_isolation(observed, "L4")

        self.assertEqual(
            raised.exception.result.forbidden_schema_objects,
            (
                "full_history_chat_messages",
                "native_capture_sessions",
                "stripe_subscriptions",
                "vod_credit_ledger",
            ),
        )

    def test_l4_real_schema_passes_habits_without_paid_native_chat__T_L4_IT_011_012_013_014(
        self,
    ) -> None:
        result = assert_layer_isolation(expected_schema_objects_through("L4"), "L4")

        self.assertTrue(result.ok)
        self.assertIn("mistake_patterns", result.observed_schema_objects)
        self.assertIn("mistake_pattern_occurrences", result.observed_schema_objects)
        self.assertIn("practice_habits", result.observed_schema_objects)
        self.assertIn("habit_attempts", result.observed_schema_objects)
        self.assertIn("user_feedback_on_findings", result.observed_schema_objects)
        self.assertNotIn("stripe_subscriptions", result.observed_schema_objects)
        self.assertNotIn("native_capture_sessions", result.observed_schema_objects)
        self.assertNotIn("full_history_chat_messages", result.observed_schema_objects)

    def test_database_introspection_uses_information_schema_query__T_L0_PERF_002(
        self,
    ) -> None:
        connection = _FakeConnection(("practice_habits", "habit_attempts"))

        observed = observed_public_schema_tables_from_connection(connection)  # type: ignore[arg-type]

        self.assertEqual(observed, ("practice_habits", "habit_attempts"))
        query = connection.query or ""
        self.assertIn("information_schema.tables", query)
        self.assertIn("table_schema = 'public'", query)

    def test_cli_applies_l4_migration_then_verifies_observed_database_schema(self) -> None:
        stdout = io.StringIO()
        observed = expected_schema_objects_through("L4")

        with (
            patch("app.migrations.verify_layer_isolation.upgrade_to_layer") as upgrade,
            patch(
                "app.migrations.verify_layer_isolation.observed_public_schema_tables",
                return_value=observed,
            ) as introspect,
            redirect_stdout(stdout),
        ):
            exit_code = verify_layer_isolation_cli_main(
                ["--through", "L4", "--database-url", "postgresql://example/db", "--json"]
            )

        self.assertEqual(exit_code, 0)
        upgrade.assert_called_once_with("L4")
        introspect.assert_called_once_with("postgresql://example/db")
        payload = json.JSONDecoder().decode(stdout.getvalue())
        self.assertEqual(payload["checked_layers"], ["L4"])
        self.assertTrue(payload["ok"])

    def test_cli_fails_when_real_l4_schema_is_missing_required_tables(self) -> None:
        stdout = io.StringIO()
        observed = expected_schema_objects_through("L4") - {"practice_habits"}

        with (
            patch("app.migrations.verify_layer_isolation.upgrade_to_layer"),
            patch(
                "app.migrations.verify_layer_isolation.observed_public_schema_tables",
                return_value=observed,
            ),
            redirect_stdout(stdout),
        ):
            exit_code = verify_layer_isolation_cli_main(
                ["--through", "L4", "--database-url", "postgresql://example/db", "--json"]
            )

        self.assertEqual(exit_code, 1)
        payload = json.JSONDecoder().decode(stdout.getvalue())
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["missing_schema_objects"], ["practice_habits"])


class _FakeScalarResult:
    def __init__(self, table_names: tuple[str, ...]) -> None:
        self._table_names = table_names

    def all(self) -> tuple[str, ...]:
        return self._table_names


class _FakeExecutionResult:
    def __init__(self, table_names: tuple[str, ...]) -> None:
        self._table_names = table_names

    def scalars(self) -> _FakeScalarResult:
        return _FakeScalarResult(self._table_names)


class _FakeConnection:
    def __init__(self, table_names: tuple[str, ...]) -> None:
        self._table_names = table_names
        self.query: str | None = None

    def execute(self, statement: object) -> _FakeExecutionResult:
        self.query = str(statement)
        return _FakeExecutionResult(self._table_names)
