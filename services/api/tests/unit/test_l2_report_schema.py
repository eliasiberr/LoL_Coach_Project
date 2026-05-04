import unittest
from dataclasses import replace

import pytest

from app.riot import (
    L2_TIMELINE_EVIDENCE_SCHEMA_VERSION,
    L2_TIMELINE_FINDING_SCHEMA_VERSION,
    L2_TIMELINE_QUALITY_CHECK_SCHEMA_VERSION,
    L2_TIMELINE_REPORT_SCHEMA_VERSION,
    PlayerMatchReportRow,
    validate_timeline_report_schema,
)
from tests.unit.test_l2_timeline_coach_card_synthesis import published_result

pytestmark = pytest.mark.layer_2


def published_report() -> PlayerMatchReportRow:
    report = published_result().player_match_report
    if report is None:
        raise AssertionError("published Coach Card synthesis must include a report row")
    return report


class TestL2ReportSchema(unittest.TestCase):
    def test_timeline_report_schema_versions_are_explicit__T_L2_CT_009(self) -> None:
        report = published_report()
        payload = report.report_payload

        self.assertEqual(L2_TIMELINE_REPORT_SCHEMA_VERSION, report.report_schema_version)
        self.assertEqual(L2_TIMELINE_FINDING_SCHEMA_VERSION, report.finding_schema_version)
        self.assertEqual(L2_TIMELINE_EVIDENCE_SCHEMA_VERSION, report.evidence_schema_version)
        self.assertEqual(
            L2_TIMELINE_QUALITY_CHECK_SCHEMA_VERSION,
            report.quality_check_schema_version,
        )
        self.assertEqual(report.report_schema_version, payload["report_schema_version"])
        self.assertEqual(report.finding_schema_version, payload["finding_schema_version"])
        self.assertEqual(report.evidence_schema_version, payload["evidence_schema_version"])
        self.assertEqual(
            report.quality_check_schema_version,
            payload["quality_check_schema_version"],
        )
        self.assertEqual(report.generator_version, payload["generator_version"])

    def test_timeline_report_schema_payload_matches_row_ids__T_L2_CT_009(self) -> None:
        report = published_report()
        payload = report.report_payload

        self.assertEqual(report.primary_finding_id, payload["primary_finding_id"])
        self.assertEqual(list(report.finding_ids), payload["finding_ids"])
        self.assertEqual(list(report.claim_ids), payload["claim_ids"])
        self.assertEqual(list(report.claim_evidence_ref_ids), payload["claim_evidence_ref_ids"])
        self.assertEqual(report.input_digest, payload["input_digest"])
        self.assertEqual(report.supersedes_report_id, payload["supersedes_report_id"])
        self.assertEqual(report.publication_status, payload["publication_status"])
        self.assertEqual(report.quality_status, payload["quality_status"])
        self.assertEqual([], payload["future_surfaces_enabled"])

    def test_timeline_report_schema_validator_accepts_published_report__T_L2_CT_009(self) -> None:
        report = published_report()
        validation = validate_timeline_report_schema(report)

        self.assertTrue(validation.ok)
        self.assertEqual((), validation.errors)
        self.assertEqual(L2_TIMELINE_REPORT_SCHEMA_VERSION, validation.report_schema_version)

    def test_timeline_report_schema_validator_rejects_drift__T_L2_CT_009(self) -> None:
        report = published_report()
        drifted_payload = {
            **report.report_payload,
            "report_schema_version": "l2.timeline-coach-card.drift",
            "claim_ids": list[str](),
        }
        drifted_report = replace(report, report_payload=drifted_payload)

        validation = validate_timeline_report_schema(drifted_report)

        self.assertFalse(validation.ok)
        self.assertIn("report_schema_version_mismatch", validation.errors)
        self.assertIn("claim_ids_mismatch", validation.errors)

    def test_timeline_report_schema_keeps_future_surfaces_off__T_L2_CT_009(self) -> None:
        report = published_report()
        invalid_report = replace(report, future_surfaces_enabled=("chat",))

        validation = validate_timeline_report_schema(invalid_report)

        self.assertFalse(validation.ok)
        self.assertIn("future_surface_enabled", validation.errors)
