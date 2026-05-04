import unittest
from dataclasses import replace
from typing import cast

import pytest

from app.riot import (
    TimelineCandidateClaim,
    generate_timeline_candidate_claims,
    synthesize_timeline_coach_card_report,
    validate_timeline_candidate_claims,
    validate_timeline_report_schema,
)
from tests.unit.test_l2_timeline_candidate_claims import derived_candidate
from tests.unit.test_l2_timeline_coach_card_synthesis import published_result

pytestmark = pytest.mark.layer_2


class TestL2BlockGenericUnsupportedClaims(unittest.TestCase):
    def test_blocks_generic_visual_hidden_live_and_role_mismatch_claims__T_L2_CC_021(
        self,
    ) -> None:
        valid_claim = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        ).candidate_claims[0]
        invalid_claims: tuple[TimelineCandidateClaim, ...] = (
            replace(valid_claim, claim_text="Improve your positioning and play better."),
            replace(
                valid_claim,
                claim_text="As the top laner in this Bronze player review, you should split.",
            ),
            replace(valid_claim, requires_vod=True),
            replace(valid_claim, hidden_information_risk=True),
            replace(valid_claim, claim_text="Go dragon now."),
        )

        validation = validate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            claims=invalid_claims,
        )
        error_codes = {check.error_code for check in validation.quality_checks}

        self.assertFalse(validation.ok)
        self.assertIn("candidate_claim_generic_prose", error_codes)
        self.assertIn("candidate_claim_role_rank_mismatch", error_codes)
        self.assertIn("timeline_candidate_requires_vod", error_codes)
        self.assertIn("timeline_candidate_hidden_information_risk", error_codes)
        self.assertIn("candidate_claim_live_advice_language", error_codes)
        for check in validation.quality_checks:
            self.assertTrue(check.blocking)
            self.assertFalse(check.downstream_publication_allowed)
            self.assertFalse(check.downstream_memory_allowed)
            self.assertFalse(check.downstream_chat_allowed)

    def test_blocks_timeline_only_visual_pov_and_hidden_information_text(
        self,
    ) -> None:
        valid_claim = generate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
        ).candidate_claims[0]
        invalid_claims: tuple[TimelineCandidateClaim, ...] = (
            replace(valid_claim, claim_text="Your wave state and spacing were bad here."),
            replace(valid_claim, claim_text="You missed this because of camera awareness."),
            replace(valid_claim, claim_text="The enemy jungler pathing was hidden from you."),
        )

        validation = validate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            claims=invalid_claims,
        )
        error_codes = {check.error_code for check in validation.quality_checks}

        self.assertFalse(validation.ok)
        self.assertIn("timeline_claim_requires_visual_evidence", error_codes)
        self.assertIn("timeline_claim_requires_player_pov", error_codes)
        self.assertIn("timeline_claim_hidden_information_text", error_codes)
        for check in validation.quality_checks:
            self.assertTrue(check.blocking)
            self.assertFalse(check.downstream_publication_allowed)
            self.assertFalse(check.downstream_memory_allowed)
            self.assertFalse(check.downstream_chat_allowed)

    def test_blocks_missing_positive_behavior_and_next_game_habit__T_L2_CC_021(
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
        limited_positive = replace(positive_claim, support_label="limited_data")

        limited_result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=(primary_claim, limited_positive),
        )

        self.assertEqual("coach_card_blocked", limited_result.status)
        self.assertFalse(limited_result.coach_card_published)
        self.assertIsNone(limited_result.player_match_report)
        self.assertTrue(
            any(
                check.error_code == "positive_behavior_limited_data"
                for check in limited_result.quality_checks
            )
        )

        published_report = published_result().player_match_report
        if published_report is None:
            raise AssertionError("published Coach Card synthesis must include a report row")
        coach_card = published_report.report_payload["coach_card"]
        if not isinstance(coach_card, dict):
            raise AssertionError("Coach Card payload must be an object")
        coach_card = cast(dict[str, object], coach_card)
        missing_habit_card = dict(coach_card)
        missing_habit_card.pop("primary_next_game_habit")
        missing_habit_report = replace(
            published_report,
            report_payload={
                **published_report.report_payload,
                "coach_card": missing_habit_card,
            },
        )

        validation = validate_timeline_report_schema(missing_habit_report)

        self.assertFalse(validation.ok)
        self.assertIn("missing_primary_next_game_habit", validation.errors)
