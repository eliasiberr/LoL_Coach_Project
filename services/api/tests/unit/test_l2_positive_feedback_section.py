import unittest
from typing import cast

import pytest

from tests.unit.test_l2_timeline_coach_card_synthesis import published_result

pytestmark = pytest.mark.layer_2


class TestL2PositiveFeedbackSection(unittest.TestCase):
    def test_coach_card_positive_feedback_is_evidenced_and_linked__T_L2_UT_344(
        self,
    ) -> None:
        result = published_result()
        report = result.player_match_report

        self.assertEqual("coach_card_published", result.status)
        self.assertEqual("evidenced", result.positive_behavior_status)
        positive_claims = [
            claim for claim in result.coaching_claims if claim.claim_role == "positive_behavior"
        ]
        self.assertEqual(1, len(positive_claims))
        positive_claim = positive_claims[0]
        self.assertNotEqual("limited_data", positive_claim.support_label)
        self.assertGreater(positive_claim.confidence, 0)
        self.assertTrue(positive_claim.known)
        self.assertTrue(positive_claim.inferred)
        self.assertTrue(positive_claim.unknown)
        self.assertTrue(positive_claim.evidence_ref_ids)

        self.assertIsNotNone(report)
        if report is None:
            raise AssertionError("published Coach Card synthesis must include a report row")
        coach_card = report.report_payload["coach_card"]
        if not isinstance(coach_card, dict):
            raise AssertionError("Coach Card payload must be an object")
        coach_card = cast(dict[str, object], coach_card)
        positive_behavior = coach_card["positive_behavior"]
        if not isinstance(positive_behavior, dict):
            raise AssertionError("Coach Card positive behavior must be an object")
        positive_behavior = cast(dict[str, object], positive_behavior)

        self.assertEqual(result.coaching_findings[0].id, positive_behavior["finding_id"])
        self.assertEqual(positive_claim.id, positive_behavior["claim_id"])
        self.assertEqual(positive_claim.support_label, positive_behavior["support_label"])
        self.assertEqual(positive_claim.confidence, positive_behavior["confidence"])
        self.assertEqual(
            list(positive_claim.evidence_ref_ids), positive_behavior["evidence_ref_ids"]
        )
        self.assertIn(positive_claim.id, report.claim_ids)
        self.assertTrue(
            set(positive_claim.evidence_ref_ids).issubset(report.claim_evidence_ref_ids)
        )
