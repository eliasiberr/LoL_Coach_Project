import unittest
from dataclasses import replace

import pytest

from app.riot import generate_timeline_candidate_claims, synthesize_timeline_coach_card_report
from tests.unit.test_l2_timeline_candidate_claims import derived_candidate

pytestmark = pytest.mark.layer_2


class TestL2BlockMajorWithoutPrimaryEvidence(unittest.TestCase):
    def test_major_finding_without_primary_evidence_blocks_publication__T_L2_UT_349(
        self,
    ) -> None:
        candidate = derived_candidate()
        generated = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
        )
        primary_claim = next(
            claim
            for claim in generated.candidate_claims
            if claim.claim_role == "primary_improvement"
        )
        positive_claim = next(
            claim for claim in generated.candidate_claims if claim.claim_role == "positive_behavior"
        )
        unsupported_primary = replace(primary_claim, evidence_refs=())

        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=(unsupported_primary, positive_claim),
        )

        self.assertEqual("coach_card_blocked", result.status)
        self.assertFalse(result.coach_card_published)
        self.assertIsNone(result.player_match_report)
        self.assertEqual((), result.reviewed_moments)
        self.assertEqual((), result.coaching_findings)
        self.assertEqual((), result.coaching_claims)
        self.assertEqual((), result.claim_evidence_refs)

        error_codes = {check.error_code for check in result.quality_checks}
        self.assertIn("candidate_claim_without_primary_evidence", error_codes)
        blocking_checks = [
            check
            for check in result.quality_checks
            if check.error_code == "candidate_claim_without_primary_evidence"
        ]
        self.assertEqual(1, len(blocking_checks))
        self.assertEqual("T-L2-CC-028", blocking_checks[0].check_id)
        self.assertTrue(blocking_checks[0].blocking)
        self.assertFalse(blocking_checks[0].downstream_publication_allowed)
        self.assertFalse(blocking_checks[0].downstream_memory_allowed)
        self.assertFalse(blocking_checks[0].downstream_chat_allowed)
        self.assertIn("attach_missing_evidence_refs", result.retry_actions)
