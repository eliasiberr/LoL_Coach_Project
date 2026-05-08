import unittest
from typing import cast

import pytest

from tests.unit.test_l2_timeline_coach_card_synthesis import published_result

pytestmark = pytest.mark.layer_2


class TestL2ClaimSupportConfidenceLabels(unittest.TestCase):
    def test_published_claims_expose_canonical_support_and_confidence__T_L2_UT_345(
        self,
    ) -> None:
        result = published_result()
        report = result.player_match_report
        canonical_support_labels = {
            "vod_confirmed",
            "timeline_supported",
            "local_log_supported",
            "stat_inferred",
            "knowledge_based",
            "limited_data",
        }
        legacy_support_labels = {
            "_".join(("confirmed", "from", "vod")),
            "_".join(("supported", "by", "timeline")),
            "_".join(("inferred", "from", "stats")),
        }

        self.assertEqual("coach_card_published", result.status)
        self.assertIsNotNone(report)
        if report is None:
            raise AssertionError("published Coach Card synthesis must include a report row")
        coach_card = report.report_payload["coach_card"]
        if not isinstance(coach_card, dict):
            raise AssertionError("Coach Card payload must be an object")
        coach_card = cast(dict[str, object], coach_card)

        section_by_role = {
            "primary_improvement": "primary_improvement",
            "positive_behavior": "positive_behavior",
        }
        self.assertEqual(
            set(section_by_role), {claim.claim_role for claim in result.coaching_claims}
        )
        for claim in result.coaching_claims:
            self.assertIn(claim.support_label, canonical_support_labels)
            self.assertNotIn(claim.support_label, legacy_support_labels)
            self.assertGreater(claim.confidence, 0)
            self.assertLessEqual(claim.confidence, 1)
            self.assertTrue(claim.confidence_reason)
            self.assertTrue(claim.known)
            self.assertTrue(claim.inferred)
            self.assertTrue(claim.unknown)

            section_name = section_by_role[claim.claim_role]
            section = coach_card[section_name]
            if not isinstance(section, dict):
                raise AssertionError(f"Coach Card {section_name} must be an object")
            section = cast(dict[str, object], section)
            self.assertEqual(claim.id, section["claim_id"])
            self.assertEqual(claim.support_label, section["support_label"])
            self.assertEqual(claim.confidence, section["confidence"])

        finding = result.coaching_findings[0]
        self.assertIn(finding.support_label, canonical_support_labels)
        self.assertNotIn(finding.support_label, legacy_support_labels)
        self.assertEqual(
            min(claim.confidence for claim in result.coaching_claims),
            finding.confidence,
        )
