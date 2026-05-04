import unittest
from dataclasses import replace
from typing import cast

import pytest
from fastapi.testclient import TestClient

from app.active_match_lockout import (
    COACHING_CAPABLE_OPERATIONS,
    ActiveMatchLockoutError,
    assert_post_game_source_session,
)
from app.main import app
from app.riot import (
    L2_TIMELINE_CANDIDATE_CLAIM_GATE_IDS,
    TimelineCandidateClaim,
    generate_timeline_candidate_claims,
    synthesize_timeline_coach_card_report,
    validate_timeline_candidate_claims,
)
from tests.integration.test_l2_timeline_candidate_claims import (
    match_detail_payload,
    timeline_payload,
)
from tests.unit.test_l2_timeline_candidate_claims import derived_candidate

pytestmark = pytest.mark.layer_2


def _valid_claims() -> tuple[TimelineCandidateClaim, TimelineCandidateClaim]:
    generated = generate_timeline_candidate_claims(
        tenant_id="tenant-1",
        user_id="user-1",
        candidate=derived_candidate(),
    )
    primary = next(
        claim for claim in generated.candidate_claims if claim.claim_role == "primary_improvement"
    )
    positive = next(
        claim for claim in generated.candidate_claims if claim.claim_role == "positive_behavior"
    )
    return primary, positive


class TestL2LayerVerticalGate(unittest.TestCase):
    def test_l2_vertical_smoke_publishes_one_scoped_coach_card__T_L2_CC_020_T_L2_E2E_001(
        self,
    ) -> None:
        response = TestClient(app).post(
            "/riot/timeline-coach-card-reports",
            headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
            json={
                "match_detail_payload": match_detail_payload(),
                "timeline_payload": timeline_payload(),
                "platform_route": "na1",
                "subject_puuid": "subject-puuid",
                "verification_level": "manual_preview",
                "manual_lookup_session_id": "manual-1",
                "source_object_id": "timeline-source-1",
            },
        )
        payload = response.json()

        self.assertEqual(202, response.status_code)
        self.assertEqual("L2", payload["layer"])
        self.assertEqual("coach_card_published", payload["status"])
        self.assertTrue(payload["coach_card_published"])
        self.assertFalse(payload["model_synthesis_started"])
        self.assertFalse(payload["memory_written"])
        self.assertFalse(payload["chat_enabled"])
        self.assertEqual([], payload["future_surfaces_enabled"])
        self.assertEqual([], payload["forbidden_surfaces_enabled"])
        self.assertFalse(payload["secrets_exposed"])
        self.assertEqual(1, len(payload["reviewed_moments"]))
        self.assertEqual(1, len(payload["coaching_findings"]))
        self.assertGreater(len(payload["claim_evidence_refs"]), 0)

        subject = payload["normalized_rows"]["user_match_subject"]
        for durable_flag in (
            "ownership_verified",
            "durable_features_allowed",
            "memory_allowed",
            "private_chat_allowed",
            "paid_history_allowed",
            "share_profile_allowed",
        ):
            self.assertFalse(subject[durable_flag])

        report = cast(dict[str, object], payload["player_match_report"])
        report_payload = cast(dict[str, object], report["report_payload"])
        coach_card = cast(dict[str, object], report_payload["coach_card"])
        habit = cast(dict[str, object], report_payload["primary_next_game_habit"])
        data_receipt = cast(dict[str, object], report_payload["data_receipt"])
        limitations = cast(list[str], data_receipt["limitations"])

        self.assertEqual(report_payload["primary_finding_id"], report["primary_finding_id"])
        self.assertEqual(report_payload["claim_ids"], report["claim_ids"])
        self.assertTrue(
            {
                "coach_verdict",
                "positive_behavior",
                "primary_improvement",
                "primary_next_game_habit",
            }.issubset(set(coach_card))
        )
        self.assertIsInstance(report_payload["reviewed_moment"], dict)
        self.assertIsInstance(report_payload["data_receipt"], dict)
        self.assertEqual(3, habit["attempt_window_count"])
        self.assertFalse(habit["memory_written"])
        self.assertEqual("passed", report_payload["quality_status"])
        self.assertEqual([], report_payload["future_surfaces_enabled"])
        self.assertEqual(["uploaded_player_pov_vod"], data_receipt["evidence_missing"])
        self.assertTrue(any("Timeline data cannot prove" in item for item in limitations))

    def test_l2_gate_registry_keeps_cross_cutting_acceptance_ids__T_L2_CC_022_to_031(
        self,
    ) -> None:
        required_ids = {
            "T-L2-CC-020",
            "T-L2-CC-022",
            "T-L2-CC-023",
            "T-L2-CC-024",
            "T-L2-CC-025",
            "T-L2-CC-026",
            "T-L2-CC-027",
            "T-L2-CC-028",
            "T-L2-CC-029",
            "T-L2-CC-030",
            "T-L2-CC-031",
        }

        self.assertTrue(required_ids.issubset(set(L2_TIMELINE_CANDIDATE_CLAIM_GATE_IDS)))

    def test_l2_candidate_quality_blocks_boundary_violations__T_L2_CC_022_to_031(
        self,
    ) -> None:
        primary, _positive = _valid_claims()
        deleted_ref = replace(
            primary.evidence_refs[0],
            retrieval_allowed=False,
            source_deleted_at="2026-05-04T00:00:00Z",
        )
        invalid_claims = (
            replace(primary, tenant_id="tenant-2"),
            replace(primary, evidence_refs=()),
            replace(primary, support_label="confirmed_from_vod"),
            replace(primary, support_label="vod_confirmed"),
            replace(primary, requires_vod=True),
            replace(primary, hidden_information_risk=True),
            replace(
                primary,
                evidence_refs=(deleted_ref,),
                source_deleted_at="2026-05-04T00:00:00Z",
            ),
            replace(primary, claim_text="Go dragon now."),
            replace(primary, claim_text="Your true MMR proves this game was unwinnable."),
        )

        validation = validate_timeline_candidate_claims(
            tenant_id="tenant-1",
            user_id="user-1",
            claims=invalid_claims,
        )
        error_codes = {check.error_code for check in validation.quality_checks}

        self.assertFalse(validation.ok)
        self.assertIn("candidate_claim_scope_mismatch", error_codes)
        self.assertIn("candidate_claim_without_primary_evidence", error_codes)
        self.assertIn("legacy_support_label", error_codes)
        self.assertIn("timeline_claim_cannot_be_vod_confirmed", error_codes)
        self.assertIn("timeline_candidate_requires_vod", error_codes)
        self.assertIn("timeline_candidate_hidden_information_risk", error_codes)
        self.assertIn("candidate_claim_source_deleted", error_codes)
        self.assertIn("candidate_claim_evidence_disabled", error_codes)
        self.assertIn("candidate_claim_live_advice_language", error_codes)
        self.assertIn("candidate_claim_alternate_mmr_language", error_codes)
        for check in validation.quality_checks:
            self.assertTrue(check.blocking)
            self.assertFalse(check.downstream_publication_allowed)
            self.assertFalse(check.downstream_memory_allowed)
            self.assertFalse(check.downstream_chat_allowed)

    def test_l2_active_source_sessions_fail_closed__T_CC_CC_900(self) -> None:
        for state in ("created", "ingesting", "unfinalized"):
            for operation in COACHING_CAPABLE_OPERATIONS:
                with self.assertRaises(ActiveMatchLockoutError) as exc_info:
                    assert_post_game_source_session(state, operation=operation)

                violation = exc_info.exception.violation
                self.assertEqual("not_yet_post_game", violation.error_code)
                self.assertEqual(operation, violation.blocked_operation)
                self.assertEqual(state, violation.source_session_state)
                self.assertEqual("blocked", violation.as_quality_check_row()["status"])

    def test_l2_role_rank_violation_regenerates_affected_module__T_L2_IT_902(
        self,
    ) -> None:
        primary, positive = _valid_claims()
        invalid_primary = replace(
            primary,
            claim_text="As the top laner in this Bronze player review, you should split.",
        )

        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
            candidate_claims=(invalid_primary, positive),
        )

        self.assertEqual("coach_card_blocked", result.status)
        self.assertFalse(result.coach_card_published)
        self.assertIsNone(result.player_match_report)
        self.assertIn("regenerate_affected_module_with_role_rank_context", result.retry_actions)
        self.assertTrue(
            any(
                check.error_code == "candidate_claim_role_rank_mismatch"
                for check in result.quality_checks
            )
        )
        self.assertEqual(2, len(result.quality_attempts))

    def test_l2_overlong_material_collapses_before_publication__T_L2_IT_903(
        self,
    ) -> None:
        primary, positive = _valid_claims()
        low_impact_note = replace(
            positive,
            id=f"{positive.id}-low-impact-note",
            claim_order=3,
            claim_role="secondary_note",
            claim_type="low_impact_note",
            claim_text="Low impact note: you preserved farm after the reviewed reset.",
        )

        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
            candidate_claims=(primary, positive, low_impact_note),
        )

        self.assertEqual("coach_card_published", result.status)
        self.assertIn("rerank_and_collapse_low_impact_findings", result.retry_actions)
        self.assertEqual(1, len(result.coaching_findings))
        self.assertEqual(2, len(result.coaching_claims))
        report = result.player_match_report
        if report is None:
            raise AssertionError("published Coach Card synthesis must include a report row")
        self.assertIsNone(report.report_payload.get("primary_next_game_habits"))

    def test_l2_live_hidden_deleted_and_mmr_violations_fail_closed__T_L2_IT_904(
        self,
    ) -> None:
        primary, positive = _valid_claims()
        invalid_primary = replace(
            primary,
            claim_text="Go dragon now because your true MMR proves the matchmaker was wrong.",
        )

        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
            candidate_claims=(invalid_primary, positive),
        )

        self.assertEqual("coach_card_blocked", result.status)
        self.assertFalse(result.coach_card_published)
        self.assertIsNone(result.player_match_report)
        self.assertFalse(result.memory_written)
        self.assertFalse(result.chat_enabled)
        self.assertEqual(("prompt_schema_correction_required",), result.retry_actions)
        self.assertEqual(1, len(result.quality_attempts))

    def test_l2_primary_habit_publication_constraint_rolls_back__T_L2_IT_905(
        self,
    ) -> None:
        primary, positive = _valid_claims()
        duplicate_primary = replace(
            primary,
            id=f"{primary.id}-duplicate",
            claim_order=3,
            claim_text=f"{primary.claim_text} Duplicate primary.",
        )

        zero_primary = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
            candidate_claims=(positive,),
        )
        multiple_primary = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
            candidate_claims=(primary, duplicate_primary, positive),
        )

        for result in (zero_primary, multiple_primary):
            self.assertEqual("coach_card_blocked", result.status)
            self.assertFalse(result.coach_card_published)
            self.assertIsNone(result.player_match_report)
            self.assertEqual((), result.reviewed_moments)
            self.assertEqual((), result.coaching_findings)
            self.assertTrue(any(check.check_id == "T-L2-IT-905" for check in result.quality_checks))
