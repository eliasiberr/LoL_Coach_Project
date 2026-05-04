import unittest
from dataclasses import replace

import pytest

from app.riot import (
    PlayerMatchReportRow,
    ReviewedMomentRow,
    validate_timeline_report_schema,
    validate_timeline_reviewed_moment_schema,
)
from tests.unit.test_l2_timeline_coach_card_synthesis import published_result

pytestmark = pytest.mark.layer_2


def published_reviewed_moment_and_report() -> tuple[ReviewedMomentRow, PlayerMatchReportRow]:
    result = published_result()
    report = result.player_match_report
    if report is None:
        raise AssertionError("published Coach Card synthesis must include a report row")
    if len(result.reviewed_moments) != 1:
        raise AssertionError("published Coach Card synthesis must include one reviewed moment")
    return result.reviewed_moments[0], report


class TestL2ReviewedMomentSchema(unittest.TestCase):
    def test_reviewed_moment_schema_is_durable_and_scoped__T_L2_CT_010(self) -> None:
        reviewed_moment, report = published_reviewed_moment_and_report()

        self.assertEqual(report.reviewed_moment_id, reviewed_moment.id)
        self.assertEqual(report.tenant_id, reviewed_moment.tenant_id)
        self.assertEqual(report.user_id, reviewed_moment.user_id)
        self.assertEqual(report.riot_match_id, reviewed_moment.riot_match_id)
        self.assertEqual(report.riot_match_id, reviewed_moment.match_id)
        self.assertEqual(report.user_match_subject_id, reviewed_moment.user_match_subject_id)
        self.assertEqual(report.primary_finding_id, reviewed_moment.primary_finding_id)
        self.assertEqual("timeline_supported_coach_card", reviewed_moment.source_mode)
        self.assertEqual("passed", reviewed_moment.quality_status)
        self.assertTrue(reviewed_moment.post_game_only)
        self.assertEqual((), reviewed_moment.future_surfaces_enabled)

    def test_reviewed_moment_schema_has_verdict_and_habit_link__T_L2_CT_010(self) -> None:
        reviewed_moment, report = published_reviewed_moment_and_report()

        self.assertTrue(reviewed_moment.title.strip())
        self.assertTrue(reviewed_moment.coach_verdict.strip())
        self.assertIsNotNone(reviewed_moment.primary_habit_id)
        payload = report.report_payload
        habit = payload["primary_next_game_habit"]
        if not isinstance(habit, dict):
            raise AssertionError("report payload must include a primary habit object")
        self.assertEqual(reviewed_moment.primary_habit_id, habit["id"])

    def test_report_payload_embeds_reviewed_moment_schema__T_L2_CT_010(self) -> None:
        reviewed_moment, report = published_reviewed_moment_and_report()
        payload_moment = report.report_payload["reviewed_moment"]

        if not isinstance(payload_moment, dict):
            raise AssertionError("report payload must embed the reviewed moment object")
        self.assertEqual(reviewed_moment.as_dict(), payload_moment)
        validation = validate_timeline_report_schema(report)
        self.assertTrue(validation.ok)
        self.assertTrue(validation.reviewed_moment_schema_valid)

    def test_reviewed_moment_schema_validator_rejects_scope_drift__T_L2_CT_010(self) -> None:
        reviewed_moment, report = published_reviewed_moment_and_report()
        drifted_moment = replace(reviewed_moment, tenant_id="other-tenant")

        validation = validate_timeline_reviewed_moment_schema(drifted_moment, report=report)

        self.assertFalse(validation.ok)
        self.assertFalse(validation.reviewed_moment_schema_valid)
        self.assertIn("reviewed_moment_tenant_id_mismatch", validation.errors)

    def test_report_schema_validator_rejects_missing_verdict__T_L2_CT_010(self) -> None:
        reviewed_moment, report = published_reviewed_moment_and_report()
        broken_moment = {**reviewed_moment.as_dict(), "coach_verdict": " "}
        broken_report = replace(
            report,
            report_payload={**report.report_payload, "reviewed_moment": broken_moment},
        )

        validation = validate_timeline_report_schema(broken_report)

        self.assertFalse(validation.ok)
        self.assertFalse(validation.reviewed_moment_schema_valid)
        self.assertIn("reviewed_moment_missing_coach_verdict", validation.errors)
