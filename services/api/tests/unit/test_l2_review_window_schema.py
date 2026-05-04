import unittest
from dataclasses import replace

import pytest

from app.riot import (
    L2_TIMELINE_REVIEW_WINDOW_SCHEMA_VERSION,
    PlayerMatchReportRow,
    ReviewWindowRow,
    validate_timeline_report_schema,
    validate_timeline_review_window_schema,
)
from tests.unit.test_l2_timeline_coach_card_synthesis import published_result

pytestmark = pytest.mark.layer_2


def published_review_window_and_report() -> tuple[ReviewWindowRow, PlayerMatchReportRow]:
    result = published_result()
    report = result.player_match_report
    if report is None:
        raise AssertionError("published Coach Card synthesis must include a report row")
    if len(result.review_windows) != 1:
        raise AssertionError("published Coach Card synthesis must expose one review window")
    return result.review_windows[0], report


class TestL2ReviewWindowSchema(unittest.TestCase):
    def test_review_window_schema_is_versioned_scoped_and_post_game__T_L2_CT_011(self) -> None:
        review_window, report = published_review_window_and_report()

        self.assertEqual(L2_TIMELINE_REVIEW_WINDOW_SCHEMA_VERSION, review_window.schema_version)
        self.assertEqual(report.review_window_id, review_window.id)
        self.assertEqual(report.tenant_id, review_window.tenant_id)
        self.assertEqual(report.user_id, review_window.user_id)
        self.assertEqual(report.riot_match_id, review_window.riot_match_id)
        self.assertEqual(report.riot_match_id, review_window.match_id)
        self.assertEqual(report.user_match_subject_id, review_window.user_match_subject_id)
        self.assertEqual("candidate", review_window.status)
        self.assertEqual("riot_timeline", review_window.evidence_scope)
        self.assertEqual("riot_timeline", review_window.source_mode)
        self.assertTrue(review_window.post_game_only)
        self.assertEqual((), review_window.future_surfaces_enabled)

    def test_review_window_schema_has_bounds_and_primary_evidence__T_L2_CT_011(self) -> None:
        review_window, _report = published_review_window_and_report()

        self.assertGreater(review_window.end_ms, review_window.start_ms)
        self.assertGreaterEqual(review_window.start_ms, 0)
        self.assertIsNotNone(review_window.primary_evidence_item_id)
        self.assertTrue(review_window.selection_reason)
        self.assertIn(review_window.window_type, {"death_before_objective", "objective_setup"})
        self.assertIn(review_window.support_label, {"timeline_supported", "stat_inferred"})

    def test_report_payload_embeds_review_window_schema__T_L2_CT_011(self) -> None:
        review_window, report = published_review_window_and_report()
        payload_window = report.report_payload["review_window"]

        if not isinstance(payload_window, dict):
            raise AssertionError("report payload must embed the review window object")
        self.assertEqual(review_window.as_dict(), payload_window)
        validation = validate_timeline_report_schema(report)
        self.assertTrue(validation.ok)
        self.assertTrue(validation.review_window_schema_valid)

    def test_review_window_schema_validator_rejects_invalid_duration__T_L2_CT_011(self) -> None:
        review_window, report = published_review_window_and_report()
        drifted_window = replace(review_window, end_ms=review_window.start_ms)

        validation = validate_timeline_review_window_schema(drifted_window, report=report)

        self.assertFalse(validation.ok)
        self.assertIn("review_window_invalid_duration", validation.errors)

    def test_report_schema_validator_rejects_legacy_support_label__T_L2_CT_011(self) -> None:
        review_window, report = published_review_window_and_report()
        broken_window = {**review_window.as_dict(), "support_label": "supported_by_timeline"}
        broken_report = replace(
            report,
            report_payload={**report.report_payload, "review_window": broken_window},
        )

        validation = validate_timeline_report_schema(broken_report)

        self.assertFalse(validation.ok)
        self.assertFalse(validation.review_window_schema_valid)
        self.assertIn("review_window_invalid_support_label", validation.errors)
        self.assertIn("review_window_legacy_support_label", validation.errors)
