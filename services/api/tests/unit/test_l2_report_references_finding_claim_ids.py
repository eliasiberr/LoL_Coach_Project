import unittest
from typing import cast

import pytest

from tests.unit.test_l2_timeline_coach_card_synthesis import published_result

pytestmark = pytest.mark.layer_2


class TestL2ReportReferencesFindingClaimIds(unittest.TestCase):
    def test_report_json_references_durable_finding_and_claim_ids__T_L2_UT_348(
        self,
    ) -> None:
        result = published_result()
        report = result.player_match_report

        self.assertEqual("coach_card_published", result.status)
        self.assertIsNotNone(report)
        if report is None:
            raise AssertionError("published Coach Card synthesis must include a report row")
        payload = report.report_payload
        finding_by_id = {finding.id: finding for finding in result.coaching_findings}
        claim_by_id = {claim.id: claim for claim in result.coaching_claims}

        self.assertEqual(report.primary_finding_id, payload["primary_finding_id"])
        self.assertEqual(list(report.finding_ids), payload["finding_ids"])
        self.assertEqual(list(report.claim_ids), payload["claim_ids"])
        self.assertEqual(set(report.finding_ids), set(finding_by_id))
        self.assertEqual(set(report.claim_ids), set(claim_by_id))
        self.assertIn(report.primary_finding_id, finding_by_id)

        primary_finding = finding_by_id[report.primary_finding_id]
        self.assertEqual(set(primary_finding.claim_ids), set(report.claim_ids))

        coach_card = payload["coach_card"]
        if not isinstance(coach_card, dict):
            raise AssertionError("Coach Card payload must be an object")
        coach_card = cast(dict[str, object], coach_card)
        primary_improvement = coach_card["primary_improvement"]
        positive_behavior = coach_card["positive_behavior"]
        if not isinstance(primary_improvement, dict) or not isinstance(positive_behavior, dict):
            raise AssertionError("Coach Card improvement and positive sections must be objects")
        primary_improvement = cast(dict[str, object], primary_improvement)
        positive_behavior = cast(dict[str, object], positive_behavior)
        self.assertEqual(primary_finding.primary_claim_id, primary_improvement["claim_id"])
        self.assertEqual(primary_finding.positive_claim_id, positive_behavior["claim_id"])

        for section_name in ("primary_improvement", "positive_behavior"):
            section = coach_card[section_name]
            if not isinstance(section, dict):
                raise AssertionError(f"Coach Card {section_name} must be an object")
            section = cast(dict[str, object], section)
            claim_id = section["claim_id"]
            finding_id = section["finding_id"]
            if not isinstance(claim_id, str) or not isinstance(finding_id, str):
                raise AssertionError("Coach Card section IDs must be strings")
            self.assertIn(claim_id, claim_by_id)
            self.assertIn(finding_id, finding_by_id)
            self.assertIn(claim_id, report.claim_ids)
            self.assertIn(finding_id, report.finding_ids)
            self.assertEqual(finding_id, claim_by_id[claim_id].finding_id)
