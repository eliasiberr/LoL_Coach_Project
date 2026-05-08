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
    Layer5CreditRestorationRule,
    Layer5PlanLimit,
    Layer5PrivacyControlSurface,
    Layer5ReportCap,
    Layer5ReviewCreditLedgerEntry,
    Layer5RiotDisclaimerSurface,
    Layer5StripeBillingContract,
    Layer5UpgradePrompt,
    Layer5VodChatConsentSurface,
    create_layer_5_credit_ledger_entry,
    create_layer_5_credit_ledger_transition,
    create_layer_5_usage_meter_event,
    layer_5_billing_disclosure,
    layer_5_coherence_gate,
    layer_5_credit_restoration_rules,
    layer_5_plan_limits,
    layer_5_privacy_control_surfaces,
    layer_5_report_caps,
    layer_5_riot_disclaimer_surfaces,
    layer_5_selected_moment_credit_scope,
    layer_5_stripe_contract,
    layer_5_upgrade_prompts,
    layer_5_vod_chat_consent_surfaces,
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

    def test_free_coach_memo_report_cap_keeps_one_card_one_positive_and_one_habit(
        self,
    ) -> None:
        caps = {cap.cap_key: cap for cap in layer_5_report_caps()}
        free_cap = caps["free_coach_memo"]

        self.assertEqual(1, free_cap.min_major_findings)
        self.assertEqual(1, free_cap.max_major_findings)
        self.assertEqual(1, free_cap.primary_finding_count)
        self.assertEqual(1, free_cap.positive_behavior_count)
        self.assertEqual(1, free_cap.habit_count)
        self.assertFalse(free_cap.secondary_material_competes_with_primary_habit)
        self.assertFalse(free_cap.primary_clip_link_required)

        with self.assertRaises(ValueError):
            Layer5ReportCap(
                cap_key="free_coach_memo",
                report_depth="free_coach_memo",
                min_major_findings=1,
                max_major_findings=2,
                primary_finding_count=1,
                positive_behavior_count=1,
                habit_count=1,
            )

        with self.assertRaises(ValueError):
            Layer5ReportCap(
                cap_key="free_coach_memo",
                report_depth="free_coach_memo",
                min_major_findings=1,
                max_major_findings=1,
                primary_finding_count=1,
                positive_behavior_count=1,
                habit_count=1,
                secondary_material_competes_with_primary_habit=True,
            )

    def test_core_habit_coach_report_cap_limits_findings_and_keeps_habit_dominant(
        self,
    ) -> None:
        caps = {cap.cap_key: cap for cap in layer_5_report_caps()}
        core_cap = caps["core_habit_coach"]

        self.assertEqual(3, core_cap.min_major_findings)
        self.assertEqual(6, core_cap.max_major_findings)
        self.assertEqual(1, core_cap.habit_count)
        self.assertTrue(core_cap.primary_habit_dominant)
        self.assertTrue(core_cap.low_impact_extras_moved_to_notes)
        self.assertFalse(core_cap.primary_clip_link_required)

        with self.assertRaises(ValueError):
            Layer5ReportCap(
                cap_key="core_habit_coach",
                report_depth="core_habit_coach",
                min_major_findings=3,
                max_major_findings=7,
                primary_finding_count=1,
                positive_behavior_count=1,
                habit_count=1,
            )

        with self.assertRaises(ValueError):
            Layer5ReportCap(
                cap_key="core_habit_coach",
                report_depth="core_habit_coach",
                min_major_findings=3,
                max_major_findings=6,
                primary_finding_count=1,
                positive_behavior_count=1,
                habit_count=1,
                primary_habit_dominant=False,
            )

    def test_selected_moment_vod_report_cap_stays_clip_linked_without_full_game_scope(
        self,
    ) -> None:
        caps = {cap.cap_key: cap for cap in layer_5_report_caps()}
        vod_cap = caps["selected_moment_vod_review"]

        self.assertEqual(1, vod_cap.primary_finding_count)
        self.assertEqual(1, vod_cap.max_major_findings)
        self.assertTrue(vod_cap.primary_clip_link_required)
        self.assertTrue(vod_cap.supporting_notes_tied_to_same_habit)
        self.assertFalse(vod_cap.full_game_expansion_allowed)
        self.assertFalse(vod_cap.role_phase_expansion_allowed)

        with self.assertRaises(ValueError):
            Layer5ReportCap(
                cap_key="selected_moment_vod_review",
                report_depth="selected_moment_vod_review",
                min_major_findings=1,
                max_major_findings=1,
                primary_finding_count=1,
                positive_behavior_count=1,
                habit_count=1,
                primary_clip_link_required=False,
            )

        with self.assertRaises(ValueError):
            Layer5ReportCap(
                cap_key="selected_moment_vod_review",
                report_depth="selected_moment_vod_review",
                min_major_findings=1,
                max_major_findings=1,
                primary_finding_count=1,
                positive_behavior_count=1,
                habit_count=1,
                primary_clip_link_required=True,
                supporting_notes_tied_to_same_habit=False,
            )

        with self.assertRaises(ValueError):
            Layer5ReportCap(
                cap_key="selected_moment_vod_review",
                report_depth="selected_moment_vod_review",
                min_major_findings=1,
                max_major_findings=1,
                primary_finding_count=1,
                positive_behavior_count=1,
                habit_count=1,
                primary_clip_link_required=True,
                full_game_expansion_allowed=True,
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
            evidence_source="replay_world_vod",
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
                related_report_id="report-1",
                related_vod_analysis_job_id="vod-job-1",
                evidence_source="replay_world_vod",
            )

        with self.assertRaises(ValueError):
            create_layer_5_credit_ledger_entry(
                id="ledger-5",
                tenant_id="tenant-1",
                user_id="user-1",
                event_type="credit_consumed",
                reason_code="usable_review_published",
                quantity_delta=-1,
                related_report_id="report-1",
            )

        with self.assertRaises(ValueError):
            create_layer_5_credit_ledger_entry(
                id="ledger-6",
                tenant_id="tenant-1",
                user_id="user-1",
                event_type="credit_consumed",
                reason_code="usable_review_published",
                quantity_delta=-1,
                related_report_id="report-1",
                related_replay_render_job_id="render-job-1",
                evidence_source="replay_world_vod",
                player_pov_claimed_from_replay=True,
            )

    def test_credit_ledger_transitions_are_idempotent_tenant_scoped_and_post_game(
        self,
    ) -> None:
        first_entry = create_layer_5_credit_ledger_transition(
            existing_entries=(),
            id="hold-1",
            tenant_id="tenant-1",
            user_id="user-1",
            idempotency_key="source-1:vod-job-1:hold",
            event_type="credit_held",
            reason_code="selected_moment_review_started",
            quantity_delta=-1,
            related_vod_analysis_job_id="vod-job-1",
        )
        retry = create_layer_5_credit_ledger_transition(
            existing_entries=(first_entry,),
            id="hold-retry",
            tenant_id="tenant-1",
            user_id="user-1",
            idempotency_key="source-1:vod-job-1:hold",
            event_type="credit_held",
            reason_code="selected_moment_review_started",
            quantity_delta=-1,
            related_vod_analysis_job_id="vod-job-1",
        )
        other_tenant = create_layer_5_credit_ledger_transition(
            existing_entries=(first_entry,),
            id="hold-tenant-2",
            tenant_id="tenant-2",
            user_id="user-1",
            idempotency_key="source-1:vod-job-1:hold",
            event_type="credit_held",
            reason_code="selected_moment_review_started",
            quantity_delta=-1,
            related_vod_analysis_job_id="vod-job-1",
        )

        self.assertIs(first_entry, retry)
        self.assertEqual("tenant-2", other_tenant.tenant_id)
        self.assertNotEqual(
            first_entry.tenant_scoped_idempotency_key,
            other_tenant.tenant_scoped_idempotency_key,
        )

        with self.assertRaises(ValueError):
            create_layer_5_credit_ledger_transition(
                existing_entries=(first_entry,),
                id="hold-mismatch",
                tenant_id="tenant-1",
                user_id="user-1",
                idempotency_key="source-1:vod-job-1:hold",
                event_type="credit_held",
                reason_code="selected_moment_review_started",
                quantity_delta=-2,
                related_vod_analysis_job_id="vod-job-1",
            )

        with self.assertRaises(ValueError):
            create_layer_5_credit_ledger_transition(
                existing_entries=(),
                id="active-hold",
                tenant_id="tenant-1",
                user_id="user-1",
                idempotency_key="active",
                event_type="credit_held",
                reason_code="selected_moment_review_started",
                quantity_delta=-1,
                source_session_state="active",
            )

        with self.assertRaises(ValueError):
            create_layer_5_credit_ledger_transition(
                existing_entries=(),
                id="deleted-consume",
                tenant_id="tenant-1",
                user_id="user-1",
                idempotency_key="deleted",
                event_type="credit_consumed",
                reason_code="usable_review_published",
                quantity_delta=-1,
                related_report_id="report-1",
                related_vod_analysis_job_id="vod-job-1",
                source_deleted=True,
                evidence_source="uploaded_player_pov_vod",
            )

        restored_deleted_source = create_layer_5_credit_ledger_transition(
            existing_entries=(),
            id="deleted-restore",
            tenant_id="tenant-1",
            user_id="user-1",
            idempotency_key="deleted-restore",
            event_type="credit_restored",
            reason_code="quality_gate_failed",
            quantity_delta=1,
            source_deleted=True,
        )
        self.assertEqual("credit_restored", restored_deleted_source.event_type)

    def test_credit_restoration_rules_cover_failed_and_declined_review_outcomes(self) -> None:
        rules = {rule.outcome: rule for rule in layer_5_credit_restoration_rules()}

        self.assertEqual(
            {
                "technical_failure",
                "quality_gate_failed",
                "no_usable_review",
                "partial_result_declined",
            },
            set(rules),
        )
        self.assertEqual("credit_released", rules["technical_failure"].event_type)
        self.assertEqual("credit_restored", rules["quality_gate_failed"].event_type)
        self.assertEqual("credit_restored", rules["no_usable_review"].event_type)
        self.assertEqual("credit_refunded", rules["partial_result_declined"].event_type)

        for index, rule in enumerate(rules.values(), start=1):
            self.assertEqual("selected_moment_vod", rule.review_scope)
            self.assertEqual(1, rule.quantity_delta)
            self.assertFalse(rule.consumes_credit)
            self.assertFalse(rule.publishes_usable_review)

            ledger_entry = create_layer_5_credit_ledger_entry(
                id=f"restore-{index}",
                tenant_id="tenant-1",
                user_id="user-1",
                event_type=rule.event_type,
                reason_code=rule.outcome,
                quantity_delta=rule.quantity_delta,
                partial_result_accepted=False
                if rule.outcome == "partial_result_declined"
                else None,
            )
            self.assertEqual(rule.outcome, ledger_entry.reason_code)
            self.assertGreater(ledger_entry.quantity_delta, 0)

        with self.assertRaises(ValueError):
            Layer5CreditRestorationRule(
                outcome="quality_gate_failed",
                event_type="credit_consumed",
                player_copy="Charge for the failed review.",
                consumes_credit=True,
            )

        with self.assertRaises(ValueError):
            Layer5CreditRestorationRule(
                outcome="no_usable_review",
                event_type="credit_restored",
                player_copy="Restore a future full-game VOD credit.",
            )

    def test_usage_metering_is_tenant_scoped_post_game_and_current_scope_only(self) -> None:
        timeline_usage = create_layer_5_usage_meter_event(
            id="usage-1",
            tenant_id="tenant-1",
            user_id="user-1",
            plan_key="free_coach_memo",
            event_type="timeline_report_metered",
            review_scope="timeline_coach_card",
            quantity=1,
            idempotency_key="tenant-1:user-1:report-1",
            related_report_id="report-1",
            metadata={"source_session_id": "source-1"},
        )

        self.assertEqual("tenant-1", timeline_usage.tenant_id)
        self.assertEqual("user-1", timeline_usage.user_id)
        self.assertEqual("timeline_coach_card", timeline_usage.review_scope)
        self.assertTrue(timeline_usage.post_game_only)
        self.assertFalse(timeline_usage.active_match_session)
        self.assertTrue(timeline_usage.server_side_only)
        self.assertTrue(timeline_usage.raw_provider_payload_redacted)
        self.assertFalse(timeline_usage.service_role_key_exposed)
        self.assertEqual("source-1", timeline_usage.metadata_json["source_session_id"])

        selected_moment_usage = create_layer_5_usage_meter_event(
            id="usage-2",
            tenant_id="tenant-1",
            user_id="user-1",
            plan_key="pro_review_credits",
            event_type="selected_moment_vod_metered",
            review_scope="selected_moment_vod",
            quantity=1,
            idempotency_key="tenant-1:user-1:vod-job-1",
            related_report_id="report-2",
            related_vod_analysis_job_id="vod-job-1",
            evidence_source="uploaded_player_pov_vod",
        )

        self.assertEqual("selected_moment_vod", selected_moment_usage.review_scope)

        with self.assertRaises(ValueError):
            type(timeline_usage)(
                id="usage-3",
                tenant_id="tenant-1",
                user_id="user-1",
                plan_key="free_coach_memo",
                event_type="timeline_report_metered",
                review_scope="timeline_coach_card",
                quantity=1,
                idempotency_key="active",
                active_match_session=True,
            )

        with self.assertRaises(ValueError):
            create_layer_5_usage_meter_event(
                id="usage-4",
                tenant_id="tenant-1",
                user_id="user-1",
                plan_key="core_habit_coach",
                event_type="selected_moment_vod_metered",
                review_scope="selected_moment_vod",
                quantity=1,
                idempotency_key="wrong-plan",
                related_report_id="report-3",
                related_vod_analysis_job_id="vod-job-2",
                evidence_source="replay_world_vod",
            )

        with self.assertRaises(ValueError):
            create_layer_5_usage_meter_event(
                id="usage-5",
                tenant_id="tenant-1",
                user_id="user-1",
                plan_key="pro_review_credits",
                event_type="selected_moment_vod_metered",
                review_scope="selected_moment_vod",
                quantity=1,
                idempotency_key="missing-links",
            )

        with self.assertRaises(ValueError):
            create_layer_5_usage_meter_event(
                id="usage-6",
                tenant_id="tenant-1",
                user_id="user-1",
                plan_key="pro_review_credits",
                event_type="selected_moment_vod_metered",
                review_scope="selected_moment_vod",
                quantity=1,
                idempotency_key="active-source",
                related_report_id="report-4",
                related_vod_analysis_job_id="vod-job-3",
                source_session_state="active",
                evidence_source="uploaded_player_pov_vod",
            )

        with self.assertRaises(ValueError):
            create_layer_5_usage_meter_event(
                id="usage-7",
                tenant_id="tenant-1",
                user_id="user-1",
                plan_key="pro_review_credits",
                event_type="selected_moment_vod_metered",
                review_scope="selected_moment_vod",
                quantity=1,
                idempotency_key="deleted-source",
                related_report_id="report-5",
                related_vod_analysis_job_id="vod-job-4",
                source_deleted=True,
                evidence_source="uploaded_player_pov_vod",
            )

        with self.assertRaises(ValueError):
            create_layer_5_usage_meter_event(
                id="usage-8",
                tenant_id="tenant-1",
                user_id="user-1",
                plan_key="pro_review_credits",
                event_type="selected_moment_vod_metered",
                review_scope="selected_moment_vod",
                quantity=1,
                idempotency_key="future-scope",
                related_report_id="report-6",
                related_vod_analysis_job_id="vod-job-5",
                evidence_source="uploaded_player_pov_vod",
                metadata={"review_scope": "full_game_vod"},
            )

        with self.assertRaises(ValueError):
            create_layer_5_usage_meter_event(
                id="usage-9",
                tenant_id="tenant-1",
                user_id="user-1",
                plan_key="pro_review_credits",
                event_type="selected_moment_vod_metered",
                review_scope="selected_moment_vod",
                quantity=1,
                idempotency_key="replay-pov",
                related_report_id="report-7",
                related_replay_render_job_id="render-job-1",
                evidence_source="replay_world_vod",
                player_pov_claimed_from_replay=True,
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
        self.assertTrue(contract.webhook_signature_verified)
        self.assertTrue(contract.server_side_only)
        self.assertFalse(contract.service_role_key_exposed)
        self.assertFalse(contract.client_secret_exposed)
        self.assertFalse(contract.raw_provider_payload_persisted)
        self.assertTrue(contract.usage_metering_enabled)
        self.assertFalse(contract.publishes_future_surfaces)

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

        with self.assertRaises(ValueError):
            Layer5StripeBillingContract(
                plan_key="pro_review_credits",
                stripe_customer_reference="cus_test",
                stripe_subscription_reference="sub_test",
                idempotency_key="idem",
                price_lookup_key="pro_monthly",
                event_type="subscription_started",
                webhook_signature_verified=False,
            )

        with self.assertRaises(ValueError):
            Layer5StripeBillingContract(
                plan_key="pro_review_credits",
                stripe_customer_reference="cus_test",
                stripe_subscription_reference="sub_test",
                idempotency_key="idem",
                price_lookup_key="pro_monthly",
                event_type="subscription_started",
                client_secret_exposed=True,
            )

        with self.assertRaises(ValueError):
            Layer5StripeBillingContract(
                plan_key="pro_review_credits",
                stripe_customer_reference="cus_test",
                stripe_subscription_reference="sub_test",
                idempotency_key="idem",
                price_lookup_key="pro_monthly",
                event_type="subscription_started",
                usage_metering_enabled=False,
            )

        with self.assertRaises(ValueError):
            Layer5StripeBillingContract(
                plan_key="pro_review_credits",
                stripe_customer_reference="cus_test",
                stripe_subscription_reference="sub_test",
                idempotency_key="idem",
                price_lookup_key="pro_monthly",
                event_type="subscription_started",
                publishes_future_surfaces=True,
            )

    def test_billing_disclosures_include_riot_privacy_consent_and_refund_terms(self) -> None:
        disclosure = layer_5_billing_disclosure("pro_review_credits")

        self.assertTrue(disclosure.price_disclosed)
        self.assertTrue(disclosure.renewal_disclosed)
        self.assertTrue(disclosure.tier_limits_disclosed)
        self.assertTrue(disclosure.vod_credit_policy_disclosed)
        self.assertTrue(disclosure.cancellation_disclosed)
        self.assertTrue(disclosure.refund_policy_disclosed)
        self.assertTrue(disclosure.free_tier_available)
        self.assertTrue(disclosure.riot_disclaimer_visible)
        self.assertTrue(disclosure.vod_consent_required)
        self.assertTrue(disclosure.chat_consent_required)
        self.assertIn("price", disclosure.copy_text.casefold())
        self.assertIn("monthly renewal", disclosure.copy_text.casefold())
        self.assertIn("tier limits", disclosure.copy_text.casefold())
        self.assertIn("selected-moment VOD credits", disclosure.copy_text)
        self.assertIn("cancellation", disclosure.copy_text.casefold())
        self.assertIn("refund", disclosure.copy_text.casefold())
        self.assertIn("Free Coach Memo", disclosure.copy_text)
        self.assertIn("Privacy controls", disclosure.copy_text)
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

    def test_riot_disclaimers_are_visible_without_endorsement_claims(self) -> None:
        surfaces = {surface.surface_key: surface for surface in layer_5_riot_disclaimer_surfaces()}

        self.assertEqual({"billing_checkout", "vod_consent", "report_footer"}, set(surfaces))
        for surface in surfaces.values():
            self.assertTrue(surface.visible_before_checkout)
            self.assertTrue(surface.visible_on_billing_page)
            self.assertTrue(surface.visible_on_vod_or_report_surface)
            self.assertFalse(surface.riot_endorsement_claimed)
            self.assertIn("Riot Games", surface.copy_text)
            self.assertIn("does not endorse", surface.copy_text)

        with self.assertRaises(ValueError):
            Layer5RiotDisclaimerSurface(
                surface_key="billing_checkout",
                copy_text="Riot Games supports this service.",
                riot_endorsement_claimed=True,
            )

        with self.assertRaises(ValueError):
            Layer5RiotDisclaimerSurface(
                surface_key="vod_consent",
                copy_text="AI LoL Coach is independent.",
                visible_before_checkout=False,
            )

    def test_privacy_controls_are_available_to_all_tiers_with_sync_disable_paths(
        self,
    ) -> None:
        surfaces = {surface.right_key: surface for surface in layer_5_privacy_control_surfaces()}

        self.assertEqual(
            {
                "privacy_controls",
                "account_unlinking",
                "report_deletion",
                "vod_deletion",
                "chat_deletion",
                "export",
                "share_link_revocation",
                "billing_cancellation",
            },
            set(surfaces),
        )
        for surface in surfaces.values():
            self.assertTrue(surface.available_to_free_tier)
            self.assertTrue(surface.available_to_paid_tiers)
            self.assertFalse(surface.requires_subscription)
        for right_key in {
            "report_deletion",
            "vod_deletion",
            "chat_deletion",
            "share_link_revocation",
        }:
            self.assertTrue(surfaces[right_key].synchronous_deletion_effect)

        with self.assertRaises(ValueError):
            Layer5PrivacyControlSurface(
                right_key="report_deletion",
                copy_text="Pay to delete reports.",
                requires_subscription=True,
            )

        with self.assertRaises(ValueError):
            Layer5PrivacyControlSurface(
                right_key="vod_deletion",
                copy_text="Delayed VOD deletion.",
                synchronous_deletion_effect=False,
            )

    def test_vod_and_chat_consent_surfaces_require_opt_in_without_live_or_unscoped_use(
        self,
    ) -> None:
        surfaces = {surface.consent_key: surface for surface in layer_5_vod_chat_consent_surfaces()}

        self.assertEqual(
            {"selected_moment_vod_processing", "reviewed_evidence_chat"},
            set(surfaces),
        )
        for surface in surfaces.values():
            self.assertTrue(surface.requires_explicit_opt_in)
            self.assertTrue(surface.withdrawal_available)
            self.assertTrue(surface.stores_user_consent_event)
            self.assertFalse(surface.active_match_use_allowed)
            self.assertFalse(surface.server_secret_exposed)
            self.assertFalse(surface.opens_unscoped_chat)
            self.assertFalse(surface.player_pov_claim_allowed_from_replay)

        with self.assertRaises(ValueError):
            Layer5VodChatConsentSurface(
                consent_key="selected_moment_vod_processing",
                copy_text="Analyze the current live match.",
                active_match_use_allowed=True,
            )

        with self.assertRaises(ValueError):
            Layer5VodChatConsentSurface(
                consent_key="reviewed_evidence_chat",
                copy_text="Ask anything about League.",
                opens_unscoped_chat=True,
            )

        with self.assertRaises(ValueError):
            Layer5VodChatConsentSurface(
                consent_key="selected_moment_vod_processing",
                copy_text="Treat replay-world VOD as player POV.",
                player_pov_claim_allowed_from_replay=True,
            )

    def test_upgrade_prompts_follow_useful_card_habit_and_current_l5_triggers(self) -> None:
        prompts = {prompt.trigger: prompt for prompt in layer_5_upgrade_prompts()}

        self.assertEqual(
            {"missing_evidence", "habit_continuity", "controlled_followup"},
            set(prompts),
        )
        self.assertEqual("vod_review_pass", prompts["missing_evidence"].target_plan)
        self.assertEqual("core_habit_coach", prompts["habit_continuity"].target_plan)
        self.assertEqual("core_habit_coach", prompts["controlled_followup"].target_plan)

        for prompt in prompts.values():
            self.assertEqual(
                "after_useful_coach_card_and_habit",
                prompt.placement_state,
            )
            self.assertTrue(prompt.requires_completed_coach_card)
            self.assertTrue(prompt.requires_primary_habit)
            self.assertTrue(prompt.requires_positive_behavior)
            self.assertTrue(prompt.reviewed_moment_scope_only)
            self.assertFalse(prompt.privacy_rights_paywalled)
            self.assertFalse(prompt.full_game_vod_promised)
            self.assertFalse(prompt.native_capture_promised)
            self.assertFalse(prompt.broad_dashboard_promised)
            self.assertFalse(prompt.open_coach_chat_promised)
            self.assertFalse(prompt.live_coaching_promised)

        with self.assertRaises(ValueError):
            Layer5UpgradePrompt(
                prompt_key="too_early",
                trigger="habit_continuity",
                target_plan="core_habit_coach",
                copy_text="Continue this habit before the reviewed moment is complete.",
                placement_state="before_coach_card",
            )

        with self.assertRaises(ValueError):
            Layer5UpgradePrompt(
                prompt_key="wrong_scope",
                trigger="missing_evidence",
                target_plan="core_habit_coach",
                copy_text="Use Core for selected-moment evidence.",
            )

        with self.assertRaises(ValueError):
            Layer5UpgradePrompt(
                prompt_key="future_surface",
                trigger="missing_evidence",
                target_plan="vod_review_pass",
                copy_text="Unlock a full-game VOD review.",
                full_game_vod_promised=True,
            )

        with self.assertRaises(ValueError):
            Layer5UpgradePrompt(
                prompt_key="paywalled_privacy",
                trigger="habit_continuity",
                target_plan="core_habit_coach",
                copy_text="Pay to access deletion controls.",
                privacy_rights_paywalled=True,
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
