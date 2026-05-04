import unittest
from typing import cast

import pytest

from tests.unit.test_l2_timeline_coach_card_synthesis import published_result

pytestmark = pytest.mark.layer_2


class TestL2OneMajorImprovement(unittest.TestCase):
    def test_coach_card_publishes_exactly_one_major_improvement__T_L2_UT_343(self) -> None:
        result = published_result()
        report = result.player_match_report

        self.assertEqual("coach_card_published", result.status)
        self.assertEqual(1, len(result.coaching_findings))
        primary_claims = [
            claim for claim in result.coaching_claims if claim.claim_role == "primary_improvement"
        ]
        secondary_improvements = [
            claim
            for claim in result.coaching_claims
            if claim.claim_role in {"secondary_improvement", "optional_improvement"}
        ]
        self.assertEqual(1, len(primary_claims))
        self.assertEqual([], secondary_improvements)

        finding = result.coaching_findings[0]
        primary_claim = primary_claims[0]
        self.assertEqual(primary_claim.id, finding.primary_claim_id)
        self.assertEqual("timeline_coach_card", finding.finding_type)
        self.assertIn(primary_claim.id, finding.claim_ids)

        self.assertIsNotNone(report)
        if report is None:
            raise AssertionError("published Coach Card synthesis must include a report row")
        coach_card = report.report_payload["coach_card"]
        if not isinstance(coach_card, dict):
            raise AssertionError("Coach Card payload must be an object")
        coach_card = cast(dict[str, object], coach_card)
        primary_improvement = coach_card["primary_improvement"]
        if not isinstance(primary_improvement, dict):
            raise AssertionError("Coach Card primary improvement must be an object")
        primary_improvement = cast(dict[str, object], primary_improvement)

        self.assertEqual(primary_claim.id, primary_improvement["claim_id"])
        self.assertEqual(finding.id, primary_improvement["finding_id"])
        self.assertEqual(primary_claim.support_label, primary_improvement["support_label"])
        self.assertEqual(primary_claim.confidence, primary_improvement["confidence"])
        self.assertNotIn("secondary_improvements", coach_card)
        self.assertNotIn("optional_improvements", coach_card)
        self.assertFalse(result.memory_written)
        self.assertFalse(result.chat_enabled)
        self.assertEqual((), result.future_surfaces_enabled)
