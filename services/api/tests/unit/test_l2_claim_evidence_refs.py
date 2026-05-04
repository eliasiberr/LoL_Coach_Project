import unittest
from typing import cast

import pytest

from tests.unit.test_l2_timeline_candidate_claims import derived_candidate
from tests.unit.test_l2_timeline_coach_card_synthesis import published_result

pytestmark = pytest.mark.layer_2


class TestL2ClaimEvidenceRefs(unittest.TestCase):
    def test_claim_citations_persist_through_evidence_items__T_L2_UT_347(
        self,
    ) -> None:
        candidate = derived_candidate()
        result = published_result()
        report = result.player_match_report
        finding = result.coaching_findings[0]
        evidence_by_id = {
            evidence.id: evidence for evidence in candidate.derived_result.evidence_items
        }
        refs_by_id = {ref.id: ref for ref in result.claim_evidence_refs}

        self.assertEqual("coach_card_published", result.status)
        self.assertGreater(len(refs_by_id), 0)
        self.assertEqual(set(finding.claim_evidence_ref_ids), set(refs_by_id))

        for claim in result.coaching_claims:
            self.assertGreater(len(claim.evidence_ref_ids), 0)
            self.assertTrue(set(claim.evidence_ref_ids).issubset(refs_by_id))
            for ref_id in claim.evidence_ref_ids:
                ref = refs_by_id[ref_id]
                evidence = evidence_by_id[ref.evidence_item_id]
                self.assertEqual(claim.id, ref.claim_id)
                self.assertEqual(finding.id, ref.finding_id)
                self.assertEqual(claim.tenant_id, ref.tenant_id)
                self.assertEqual(claim.user_id, ref.user_id)
                self.assertEqual(claim.support_label, ref.support_label)
                self.assertEqual(evidence.support_label, ref.support_label)
                self.assertEqual(evidence.source_object_id, ref.evidence_item_source_object_id)
                self.assertEqual("primary", ref.ref_role)
                self.assertTrue(ref.retrieval_allowed)
                self.assertIsNone(ref.source_deleted_at)

        self.assertIsNotNone(report)
        if report is None:
            raise AssertionError("published Coach Card synthesis must include a report row")
        self.assertEqual(set(refs_by_id), set(report.claim_evidence_ref_ids))
        data_receipt = report.report_payload["data_receipt"]
        if not isinstance(data_receipt, dict):
            raise AssertionError("report data receipt must be an object")
        data_receipt = cast(dict[str, object], data_receipt)
        evidence_used = data_receipt["evidence_used"]
        if not isinstance(evidence_used, list):
            raise AssertionError("report data receipt evidence_used must be a string list")
        evidence_used_values = cast(list[object], evidence_used)
        evidence_used_ids: set[str] = set()
        for evidence_id in evidence_used_values:
            if not isinstance(evidence_id, str):
                raise AssertionError("report data receipt evidence_used must be a string list")
            evidence_used_ids.add(evidence_id)
        self.assertEqual(
            {ref.evidence_item_id for ref in result.claim_evidence_refs},
            evidence_used_ids,
        )
