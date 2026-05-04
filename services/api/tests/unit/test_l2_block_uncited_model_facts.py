import unittest

import pytest

from app.riot import generate_timeline_candidate_claims, synthesize_timeline_coach_card_report
from tests.unit.test_l2_timeline_candidate_claims import derived_candidate

pytestmark = pytest.mark.layer_2


class TestL2BlockUncitedModelFacts(unittest.TestCase):
    def test_blocks_publication_when_model_output_adds_uncited_fact__T_L2_UT_350(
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

        blocked_result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=(primary_claim, positive_claim),
            model_report_payload={
                "coach_card": {
                    "coach_verdict": (
                        f"{primary_claim.claim_text} The enemy started Baron while you were dead."
                    )
                }
            },
        )

        self.assertEqual("coach_card_blocked", blocked_result.status)
        self.assertFalse(blocked_result.coach_card_published)
        self.assertIsNone(blocked_result.player_match_report)
        self.assertIn("revise_uncited_model_facts", blocked_result.retry_actions)
        self.assertEqual(1, len(blocked_result.quality_checks))
        check = blocked_result.quality_checks[0]
        self.assertEqual("T-L2-UT-350", check.check_id)
        self.assertEqual("model_output_uncited_fact", check.error_code)
        self.assertTrue(check.blocking)
        self.assertFalse(check.downstream_publication_allowed)
        self.assertFalse(check.downstream_memory_allowed)
        self.assertFalse(check.downstream_chat_allowed)

        cited_result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=(primary_claim, positive_claim),
            model_report_payload={
                "coach_card": {
                    "coach_verdict": (
                        f"{primary_claim.claim_text} The timeline evidence includes Dragon."
                    )
                }
            },
        )

        self.assertEqual("coach_card_published", cited_result.status)
        self.assertTrue(cited_result.coach_card_published)
        self.assertEqual((), cited_result.quality_checks)
