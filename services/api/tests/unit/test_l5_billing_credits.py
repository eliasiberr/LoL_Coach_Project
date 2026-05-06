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
    Layer5CoherenceGate,
    Layer5PlanLimit,
    Layer5ReviewCreditLedgerEntry,
    Layer5StripeBillingContract,
    create_layer_5_credit_ledger_entry,
    layer_5_billing_disclosure,
    layer_5_coherence_gate,
    layer_5_plan_limits,
    layer_5_selected_moment_credit_scope,
    layer_5_stripe_contract,
)

MIGRATION_DIR = Path(__file__).parents[2] / "alembic" / "versions"
MIGRATION_PATHS = (
    MIGRATION_DIR / "0001_l0_foundation.py",
    MIGRATION_DIR / "0002_l1_riot_read_path.py",
    MIGRATION_DIR / "0003_l2_report_core.py",
    MIGRATION_DIR / "0004_l2_5_entitlement_scaffold.py",
    MIGRATION_DIR / "0006_l3a_replay_contract.py",
    MIGRATION_DIR / "0005_l4_habit_memory.py",
    MIGRATION_DIR / "0008_l5_billing_credits.py",
)

MigrationNamespace = dict[str, object]
pytestmark = [pytest.mark.layer_5, pytest.mark.migration_boundary]


def load_migration(path: Path) -> MigrationNamespace:
    return runpy.run_path(str(path))


def run_upgrade(migration: MigrationNamespace, operations: Operations) -> None:
    upgrade = cast(FunctionType, migration["upgrade"])
    upgrade.__globals__["op"] = operations
    upgrade()


def tuple_constant(migration: MigrationNamespace, name: str) -> tuple[str, ...]:
    return cast(tuple[str, ...], migration[name])


class TestLayer5BillingCredits(unittest.TestCase):
    def test_free_core_vod_and_pro_limits_expose_only_current_scopes(self) -> None:
        plans = {plan.plan_key: plan for plan in layer_5_plan_limits()}

        self.assertEqual(1, plans["free_coach_memo"].monthly_timeline_report_limit)
        self.assertEqual(1, plans["free_coach_memo"].free_coach_card_limit_weekly)
        self.assertTrue(plans["free_coach_memo"].current_habit_enabled)
        self.assertFalse(plans["free_coach_memo"].mistake_memory_enabled)
        self.assertEqual(0, plans["free_coach_memo"].selected_moment_vod_credits_monthly)

        self.assertTrue(plans["core_habit_coach"].mistake_memory_enabled)
        self.assertEqual(0, plans["core_habit_coach"].selected_moment_vod_credits_monthly)
        self.assertTrue(plans["core_habit_coach"].selected_moment_vod_addon_allowed)

        self.assertEqual(1, plans["vod_review_pass"].selected_moment_vod_credits_monthly)
        self.assertEqual(
            "selected_moment_vod_review",
            plans["vod_review_pass"].report_depth,
        )
        self.assertEqual(4, plans["pro_review_credits"].selected_moment_vod_credits_monthly)
        self.assertEqual({"selected_moment_vod"}, layer_5_selected_moment_credit_scope())

        with self.assertRaises(ValueError):
            Layer5PlanLimit(
                plan_key="pro_review_credits",
                report_depth="selected_moment_vod_review",
                monthly_timeline_report_limit=None,
                free_coach_card_limit_weekly=0,
                current_habit_enabled=True,
                mistake_memory_enabled=True,
                selected_moment_vod_credits_monthly=4,
                selected_moment_vod_addon_allowed=True,
                full_game_vod_enabled=True,
            )

    def test_credit_ledger_consumes_only_usable_selected_moment_reviews(self) -> None:
        consumed = create_layer_5_credit_ledger_entry(
            id="ledger-1",
            tenant_id="tenant-1",
            user_id="user-1",
            event_type="credit_consumed",
            reason_code="usable_review_published",
            quantity_delta=-1,
            related_report_id="report-1",
            related_vod_analysis_job_id="vod-job-1",
        )

        self.assertEqual("selected_moment_vod", consumed.review_scope)
        self.assertEqual(-1, consumed.quantity_delta)

        restored = create_layer_5_credit_ledger_entry(
            id="ledger-2",
            tenant_id="tenant-1",
            user_id="user-1",
            event_type="credit_restored",
            reason_code="quality_gate_failed",
            quantity_delta=1,
        )

        self.assertEqual(1, restored.quantity_delta)

        with self.assertRaises(ValueError):
            Layer5ReviewCreditLedgerEntry(
                id="ledger-3",
                tenant_id="tenant-1",
                user_id="user-1",
                event_type="credit_consumed",
                reason_code="technical_failure",
                review_scope="selected_moment_vod",
                quantity_delta=-1,
            )

        with self.assertRaises(ValueError):
            create_layer_5_credit_ledger_entry(
                id="ledger-4",
                tenant_id="tenant-1",
                user_id="user-1",
                event_type="credit_consumed",
                reason_code="usable_review_published",
                quantity_delta=-1,
                partial_result_accepted=False,
            )

    def test_stripe_contracts_are_server_side_redacted_and_not_for_free_plan(self) -> None:
        contract = layer_5_stripe_contract(
            plan_key="pro_review_credits",
            stripe_customer_reference="cus_test",
            stripe_subscription_reference="sub_test",
            idempotency_key="tenant-1:user-1:sub_test",
            price_lookup_key="pro_review_credits_monthly",
            event_type="subscription_started",
        )

        self.assertTrue(contract.webhook_payload_redacted)
        self.assertTrue(contract.server_side_only)
        self.assertFalse(contract.service_role_key_exposed)

        with self.assertRaises(ValueError):
            layer_5_stripe_contract(
                plan_key="free_coach_memo",
                stripe_customer_reference="cus_test",
                idempotency_key="free",
                price_lookup_key="free",
                event_type="checkout_session_created",
            )

        with self.assertRaises(ValueError):
            Layer5StripeBillingContract(
                plan_key="core_habit_coach",
                stripe_customer_reference="cus_test",
                stripe_subscription_reference="sub_test",
                idempotency_key="idem",
                price_lookup_key="core_monthly",
                event_type="subscription_started",
                webhook_payload_redacted=False,
            )

    def test_billing_disclosures_include_riot_privacy_consent_and_refund_terms(self) -> None:
        disclosure = layer_5_billing_disclosure("pro_review_credits")

        self.assertTrue(disclosure.price_disclosed)
        self.assertTrue(disclosure.renewal_disclosed)
        self.assertTrue(disclosure.refund_policy_disclosed)
        self.assertTrue(disclosure.riot_disclaimer_visible)
        self.assertTrue(disclosure.vod_consent_required)
        self.assertTrue(disclosure.chat_consent_required)
        self.assertIn("billing_cancellation", disclosure.privacy_rights_available_to_all_tiers)
        self.assertIn("restore the credit", disclosure.copy_text)

        with self.assertRaises(ValueError):
            type(disclosure)(
                plan_key="pro_review_credits",
                visible_after_useful_habit=True,
                price_disclosed=True,
                renewal_disclosed=True,
                tier_limits_disclosed=True,
                vod_credit_policy_disclosed=True,
                cancellation_disclosed=True,
                refund_policy_disclosed=True,
                free_tier_available=True,
                privacy_rights_available_to_all_tiers=frozenset({"billing_cancellation"}),
                riot_disclaimer_visible=True,
                vod_consent_required=True,
                chat_consent_required=True,
                copy_text="selected-moment credit terms",
            )

    def test_l5_coherence_gate_blocks_future_surfaces(self) -> None:
        gate = layer_5_coherence_gate()

        self.assertFalse(gate.native_capture_enabled)
        self.assertFalse(gate.full_game_vod_enabled)
        self.assertFalse(gate.full_history_chat_enabled)
        self.assertFalse(gate.role_expansion_enabled)
        self.assertFalse(gate.broad_dashboard_enabled)

        with self.assertRaises(ValueError):
            Layer5CoherenceGate(native_capture_enabled=True)

        with self.assertRaises(ValueError):
            Layer5CoherenceGate(paid_privacy_controls_only=True)

    def test_l5_migration_adds_billing_and_credit_tables_without_future_surfaces(self) -> None:
        migrations = [load_migration(path) for path in MIGRATION_PATHS]
        l5_migration = migrations[-1]
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for migration in migrations:
                run_upgrade(migration, operations)

            inspector = inspect(connection)
            tables = set(inspector.get_table_names())

            self.assertLessEqual(set(tuple_constant(l5_migration, "L5_PRODUCTION_TABLES")), tables)
            self.assertTrue(
                set(tuple_constant(l5_migration, "L5_FORBIDDEN_FUTURE_TABLES")).isdisjoint(tables)
            )

            credit_columns = {column["name"] for column in inspector.get_columns("review_credits")}
            ledger_columns = {
                column["name"] for column in inspector.get_columns("vod_credit_ledger")
            }
            stripe_subscription_columns = {
                column["name"] for column in inspector.get_columns("stripe_subscriptions")
            }
            billing_event_columns = {
                column["name"] for column in inspector.get_columns("billing_events")
            }
            ledger_checks = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("vod_credit_ledger")
            }
            billing_checks = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("billing_events")
            }

            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "credit_scope",
                    "source",
                    "status",
                    "remaining_units",
                    "rollover_expires_at",
                }.issubset(credit_columns)
            )
            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "review_credit_id",
                    "event_type",
                    "reason_code",
                    "quantity_delta",
                    "partial_result_accepted",
                }.issubset(ledger_columns)
            )
            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "stripe_customer_id",
                    "stripe_subscription_ref",
                    "plan_key",
                    "vod_credits_included_monthly",
                    "rollover_credit_cap",
                    "cancel_at_period_end",
                }.issubset(stripe_subscription_columns)
            )
            self.assertTrue(
                {
                    "tenant_id",
                    "user_id",
                    "event_type",
                    "idempotency_key",
                    "webhook_payload_redacted",
                    "metadata_json",
                }.issubset(billing_event_columns)
            )
            self.assertIn("ck_vod_credit_ledger_consume_only_usable_review", ledger_checks)
            self.assertIn("ck_vod_credit_ledger_failure_restores_credit", ledger_checks)
            self.assertIn("ck_billing_events_webhook_payload_redacted", billing_checks)
