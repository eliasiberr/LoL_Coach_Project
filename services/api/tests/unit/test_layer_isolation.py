import unittest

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

    def test_verify_layer_isolation_simulates_each_boundary_until_l5(self) -> None:
        results = verify_layer_isolation(through="L5")

        self.assertEqual([result.target_layer for result in results], list(layers_through("L5")))
        self.assertTrue(all(result.ok for result in results))
