import unittest

import pytest

from tests.unit.test_l2_timeline_coach_card_synthesis import published_result

pytestmark = pytest.mark.layer_2


class TestL2PersistFindingsClaims(unittest.TestCase):
    def test_major_assertions_persist_as_finding_and_claim_rows__T_L2_UT_346(
        self,
    ) -> None:
        result = published_result()
        report = result.player_match_report

        self.assertEqual("coach_card_published", result.status)
        self.assertEqual(1, len(result.coaching_findings))
        self.assertGreaterEqual(len(result.coaching_claims), 2)
        finding = result.coaching_findings[0]
        claims_by_id = {claim.id: claim for claim in result.coaching_claims}

        self.assertEqual("timeline_coach_card", finding.finding_type)
        self.assertEqual("tenant-1", finding.tenant_id)
        self.assertEqual("user-1", finding.user_id)
        self.assertIsNone(finding.source_deleted_at)
        self.assertEqual(tuple(claims_by_id), finding.claim_ids)
        self.assertIn(finding.primary_claim_id, claims_by_id)
        self.assertIn(finding.positive_claim_id, claims_by_id)

        roles = {claim.claim_role for claim in result.coaching_claims}
        self.assertEqual({"primary_improvement", "positive_behavior"}, roles)
        for claim in result.coaching_claims:
            self.assertEqual(finding.id, claim.finding_id)
            self.assertEqual(finding.tenant_id, claim.tenant_id)
            self.assertEqual(finding.user_id, claim.user_id)
            self.assertEqual(finding.riot_match_id, claim.riot_match_id)
            self.assertEqual(finding.user_match_subject_id, claim.user_match_subject_id)
            self.assertEqual(finding.review_window_id, claim.review_window_id)
            self.assertNotEqual(claim.source_candidate_claim_id, claim.id)
            self.assertTrue(claim.claim_text)
            self.assertGreater(claim.confidence, 0)
            self.assertTrue(claim.evidence_ref_ids)

        self.assertIsNotNone(report)
        if report is None:
            raise AssertionError("published Coach Card synthesis must include a report row")
        self.assertEqual((finding.id,), report.finding_ids)
        self.assertEqual(finding.id, report.primary_finding_id)
        self.assertEqual(tuple(claims_by_id), report.claim_ids)
