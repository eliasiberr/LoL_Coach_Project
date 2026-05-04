import time
import unittest
from dataclasses import replace
from typing import cast

import pytest

from app.riot import (
    ManualPreviewDurableFeatureSurface,
    TimelineCoachCardSynthesisResult,
    evaluate_manual_preview_durable_feature_gate,
    generate_timeline_candidate_claims,
    synthesize_timeline_coach_card_report,
)
from tests.unit.test_l2_timeline_candidate_claims import derived_candidate

pytestmark = pytest.mark.layer_2


def published_result() -> TimelineCoachCardSynthesisResult:
    return synthesize_timeline_coach_card_report(
        tenant_id="tenant-1",
        user_id="user-1",
        candidate=derived_candidate(),
    )


class TestL2TimelineCoachCardSynthesis(unittest.TestCase):
    def test_publishes_exactly_one_major_improvement__T_L2_UT_343(self) -> None:
        result = published_result()

        self.assertEqual("coach_card_published", result.status)
        self.assertTrue(result.coach_card_published)
        self.assertEqual((), result.quality_checks)
        self.assertEqual(1, len(result.coaching_findings))
        primary_claims = [
            claim for claim in result.coaching_claims if claim.claim_role == "primary_improvement"
        ]
        self.assertEqual(1, len(primary_claims))
        self.assertEqual(result.coaching_findings[0].primary_claim_id, primary_claims[0].id)
        self.assertFalse(result.memory_written)
        self.assertFalse(result.chat_enabled)
        self.assertEqual((), result.future_surfaces_enabled)

    def test_report_contains_evidenced_positive_feedback__T_L2_UT_344(self) -> None:
        result = published_result()

        self.assertEqual("evidenced", result.positive_behavior_status)
        positive_claims = [
            claim for claim in result.coaching_claims if claim.claim_role == "positive_behavior"
        ]
        self.assertEqual(1, len(positive_claims))
        self.assertNotEqual("limited_data", positive_claims[0].support_label)
        self.assertGreater(len(positive_claims[0].evidence_ref_ids), 0)
        report = result.player_match_report
        self.assertIsNotNone(report)
        if report is None:
            raise AssertionError("published result must include a report row")
        coach_card = report.report_payload["coach_card"]
        if not isinstance(coach_card, dict):
            raise AssertionError("Coach Card payload must be an object")
        coach_card = cast(dict[str, object], coach_card)
        self.assertIn("positive_behavior", coach_card)

    def test_claim_level_support_confidence_and_rows__T_L2_UT_345_346(self) -> None:
        result = published_result()

        finding = result.coaching_findings[0]
        self.assertEqual("timeline_supported", finding.support_label)
        self.assertGreater(finding.confidence, 0)
        self.assertEqual(tuple(claim.id for claim in result.coaching_claims), finding.claim_ids)
        for claim in result.coaching_claims:
            self.assertIn(claim.support_label, {"timeline_supported", "stat_inferred"})
            self.assertGreater(claim.confidence, 0)
            self.assertEqual(finding.id, claim.finding_id)
            self.assertTrue(claim.known)
            self.assertTrue(claim.inferred)
            self.assertTrue(claim.unknown)

    def test_claim_level_citations_use_claim_evidence_refs__T_L2_UT_347(self) -> None:
        result = published_result()

        ref_ids = {ref.id for ref in result.claim_evidence_refs}
        self.assertGreater(len(ref_ids), 0)
        for claim in result.coaching_claims:
            self.assertGreater(len(claim.evidence_ref_ids), 0)
            self.assertTrue(set(claim.evidence_ref_ids).issubset(ref_ids))
        for ref in result.claim_evidence_refs:
            self.assertEqual("riot_timeline", ref.evidence_scope)
            self.assertTrue(ref.retrieval_allowed)
            self.assertIsNone(ref.source_deleted_at)

    def test_report_json_references_finding_and_claim_ids__T_L2_UT_348(self) -> None:
        result = published_result()
        report = result.player_match_report
        self.assertIsNotNone(report)
        if report is None:
            raise AssertionError("published result must include a report row")

        payload = report.report_payload
        self.assertEqual(report.primary_finding_id, payload["primary_finding_id"])
        self.assertEqual(list(report.finding_ids), payload["finding_ids"])
        self.assertEqual(list(report.claim_ids), payload["claim_ids"])
        self.assertEqual(list(report.claim_evidence_ref_ids), payload["claim_evidence_ref_ids"])
        coach_card = payload["coach_card"]
        if not isinstance(coach_card, dict):
            raise AssertionError("Coach Card payload must be an object")
        coach_card = cast(dict[str, object], coach_card)
        primary = coach_card["primary_improvement"]
        positive = coach_card["positive_behavior"]
        if not isinstance(primary, dict) or not isinstance(positive, dict):
            raise AssertionError("Coach Card improvement and positive sections must be objects")
        primary = cast(dict[str, object], primary)
        positive = cast(dict[str, object], positive)
        self.assertIn(primary["claim_id"], report.claim_ids)
        self.assertIn(positive["claim_id"], report.claim_ids)

    def test_manual_preview_report_keeps_durable_private_surfaces_blocked__T_L2_CC_009(
        self,
    ) -> None:
        candidate = derived_candidate()
        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
        )
        report = result.player_match_report

        self.assertIsNotNone(report)
        if report is None:
            raise AssertionError("published manual-preview result must include the preview report")
        self.assertFalse(candidate.user_match_subject.ownership_verified)
        self.assertFalse(candidate.user_match_subject.durable_features_allowed)
        self.assertFalse(candidate.user_match_subject.memory_allowed)
        self.assertFalse(candidate.user_match_subject.private_chat_allowed)
        self.assertFalse(candidate.user_match_subject.paid_history_allowed)
        self.assertFalse(candidate.user_match_subject.share_profile_allowed)
        self.assertFalse(result.memory_written)
        self.assertFalse(result.chat_enabled)
        self.assertEqual((), result.future_surfaces_enabled)
        self.assertFalse(report.memory_written)
        self.assertFalse(report.chat_enabled)
        self.assertEqual((), report.future_surfaces_enabled)
        habit = report.report_payload["primary_next_game_habit"]
        if not isinstance(habit, dict):
            raise AssertionError("report habit payload must be an object")
        habit = cast(dict[str, object], habit)
        self.assertIs(habit["memory_written"], False)

        for surface in ManualPreviewDurableFeatureSurface:
            decision = evaluate_manual_preview_durable_feature_gate(
                user_match_subject=candidate.user_match_subject,
                requested_surface=surface,
            )
            self.assertFalse(decision.allowed)
            self.assertEqual("manual_preview_not_durable", decision.reason_code)
            self.assertTrue(decision.no_durable_row_written)

    def test_missing_evidence_blocks_publication_and_records_retry__T_L2_IT_900(self) -> None:
        candidate = derived_candidate()
        generated = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
        )
        primary = next(
            claim
            for claim in generated.candidate_claims
            if claim.claim_role == "primary_improvement"
        )
        without_evidence = replace(primary, evidence_refs=())

        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=(without_evidence,),
        )

        self.assertEqual("coach_card_blocked", result.status)
        self.assertIsNone(result.player_match_report)
        self.assertFalse(result.coach_card_published)
        self.assertIn("attach_missing_evidence_refs", result.retry_actions)
        self.assertEqual(2, len(result.quality_attempts))
        self.assertEqual("blocked_after_retry", result.quality_attempts[1].status)

    def test_missing_positive_searches_same_match_before_publish__T_L2_IT_901(self) -> None:
        candidate = derived_candidate()
        generated = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
        )
        primary = next(
            claim
            for claim in generated.candidate_claims
            if claim.claim_role == "primary_improvement"
        )

        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=(primary,),
        )

        self.assertEqual("coach_card_published", result.status)
        self.assertIn("search_same_match_positive", result.retry_actions)
        self.assertEqual("evidenced", result.positive_behavior_status)

    def test_missing_positive_stays_limited_data_without_invented_praise__T_L2_IT_901(self) -> None:
        candidate = derived_candidate()
        evidence_items = tuple(
            evidence
            for evidence in candidate.derived_result.evidence_items
            if evidence.payload.get("metric_type") not in {"cs_phase", "objective_participation"}
        )
        limited_candidate = replace(
            candidate,
            derived_result=replace(candidate.derived_result, evidence_items=evidence_items),
        )

        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=limited_candidate,
        )

        self.assertEqual("coach_card_blocked", result.status)
        self.assertEqual("limited_data", result.positive_behavior_status)
        self.assertFalse(result.coach_card_published)
        self.assertEqual((), result.coaching_findings)
        self.assertTrue(
            any(
                check.error_code == "positive_behavior_limited_data"
                for check in result.quality_checks
            )
        )

    def test_generation_latency_records_interactive_beta_budget__T_L2_PERF_900(self) -> None:
        started_at = time.perf_counter()
        result = published_result()
        measured_ms = (time.perf_counter() - started_at) * 1000

        self.assertLess(result.generation_latency_ms, 250)
        self.assertLess(measured_ms, 500)
