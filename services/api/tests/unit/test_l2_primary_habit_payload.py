import unittest
from dataclasses import replace
from typing import cast

import pytest

from app.riot import validate_timeline_report_schema
from tests.unit.test_l2_timeline_coach_card_synthesis import published_result

pytestmark = pytest.mark.layer_2


class TestL2PrimaryHabitPayload(unittest.TestCase):
    def test_report_payload_stores_exactly_one_primary_next_game_habit__T_L2_CT_013(
        self,
    ) -> None:
        result = published_result()
        report = result.player_match_report
        if report is None:
            raise AssertionError("published Coach Card synthesis must include a report row")

        payload = report.report_payload
        coach_card = payload["coach_card"]
        reviewed_moment = payload["reviewed_moment"]
        if not isinstance(coach_card, dict) or not isinstance(reviewed_moment, dict):
            raise AssertionError("published report payload must include object sections")
        coach_card = cast(dict[str, object], coach_card)
        reviewed_moment = cast(dict[str, object], reviewed_moment)
        primary_improvement = coach_card["primary_improvement"]
        primary_habit = payload["primary_next_game_habit"]
        coach_card_habit = coach_card["primary_next_game_habit"]
        if not isinstance(primary_improvement, dict) or not isinstance(primary_habit, dict):
            raise AssertionError("primary improvement and habit payloads must be objects")
        if not isinstance(coach_card_habit, dict):
            raise AssertionError("Coach Card primary habit payload must be an object")
        primary_improvement = cast(dict[str, object], primary_improvement)
        primary_habit = cast(dict[str, object], primary_habit)
        coach_card_habit = cast(dict[str, object], coach_card_habit)

        self.assertEqual(primary_habit, coach_card_habit)
        self.assertEqual(reviewed_moment["primary_habit_id"], primary_habit["id"])
        self.assertEqual(primary_improvement["claim_id"], primary_habit["source_claim_id"])
        self.assertEqual(3, primary_habit["attempt_window_count"])
        self.assertFalse(primary_habit["memory_written"])
        self.assertIsInstance(primary_habit["habit_text"], str)
        self.assertNotIn("primary_next_game_habits", payload)
        self.assertNotIn("primary_next_game_habits", coach_card)

        validation = validate_timeline_report_schema(report)

        self.assertTrue(validation.ok)
        self.assertEqual((), validation.errors)

    def test_report_schema_rejects_missing_mismatched_or_multiple_primary_habits__T_L2_CT_013(
        self,
    ) -> None:
        report = published_result().player_match_report
        if report is None:
            raise AssertionError("published Coach Card synthesis must include a report row")

        missing_payload = dict(report.report_payload)
        missing_payload.pop("primary_next_game_habit")
        missing_report = replace(report, report_payload=missing_payload)

        missing_validation = validate_timeline_report_schema(missing_report)

        self.assertFalse(missing_validation.ok)
        self.assertIn("missing_report_primary_next_game_habit", missing_validation.errors)

        payload = dict(report.report_payload)
        top_level_habit = payload["primary_next_game_habit"]
        if not isinstance(top_level_habit, dict):
            raise AssertionError("top-level habit payload must be an object")
        top_level_habit = cast(dict[str, object], top_level_habit)
        drifted_habit: dict[str, object] = {
            **top_level_habit,
            "source_claim_id": "secondary-claim",
        }
        payload["primary_next_game_habit"] = drifted_habit
        payload["primary_next_game_habits"] = [top_level_habit, drifted_habit]
        drifted_report = replace(report, report_payload=payload)

        drifted_validation = validate_timeline_report_schema(drifted_report)

        self.assertFalse(drifted_validation.ok)
        self.assertIn("primary_habit_claim_mismatch", drifted_validation.errors)
        self.assertIn("primary_habit_not_tied_to_primary_improvement", drifted_validation.errors)
        self.assertIn("primary_habit_payload_mismatch", drifted_validation.errors)
        self.assertIn("multiple_primary_next_game_habits", drifted_validation.errors)
