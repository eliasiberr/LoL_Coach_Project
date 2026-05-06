import unittest
from dataclasses import replace

import pytest

from app.riot import (
    RiotApiError,
    TimelineCandidateClaim,
    TimelineCandidateClaimEvidenceRef,
    validate_vod_claim_evidence_compatibility,
    write_vod_confirmed_claims_under_canonical_finding,
)

pytestmark = pytest.mark.layer_3b


def _vod_evidence_ref(
    *,
    claim_id: str,
    evidence_item_id: str,
    evidence_scope: str = "replay_world_vod",
    player_pov_required: bool = False,
    clip_visibly_supports_claim: bool = True,
    alignment_confidence_sufficient: bool = True,
) -> TimelineCandidateClaimEvidenceRef:
    return TimelineCandidateClaimEvidenceRef(
        id=f"{claim_id}-evidence-ref",
        claim_id=claim_id,
        tenant_id="tenant-1",
        user_id="user-1",
        evidence_item_id=evidence_item_id,
        evidence_item_source_object_id="vod-source-object-1",
        ref_role="primary",
        evidence_scope=evidence_scope,
        support_label="vod_confirmed",
        retrieval_allowed=True,
        source_deleted_at=None,
        compatibility={
            "clip_visibly_supports_claim": clip_visibly_supports_claim,
            "alignment_confidence_sufficient": alignment_confidence_sufficient,
            "player_pov_required": player_pov_required,
        },
    )


def _vod_claim(
    *,
    claim_id: str,
    claim_order: int,
    claim_role: str,
    claim_type: str,
    claim_text: str,
    evidence_item_id: str,
    evidence_scope: str = "replay_world_vod",
    player_pov_required: bool = False,
) -> TimelineCandidateClaim:
    return TimelineCandidateClaim(
        id=claim_id,
        tenant_id="tenant-1",
        user_id="user-1",
        riot_match_id="NA1_12345",
        user_match_subject_id="subject-1",
        review_window_id="review-window-dragon-setup",
        claim_order=claim_order,
        claim_role=claim_role,
        claim_type=claim_type,
        claim_text=claim_text,
        support_label="vod_confirmed",
        confidence=0.91,
        confidence_reason="Rendered selected-window clip visibly supports this claim.",
        known=("The rendered clip covers game time 18:20-19:05.",),
        inferred=("The claim is limited to visible replay-world actions in that window.",),
        unknown=("Camera attention and cursor intent still require player-POV evidence.",),
        repeatable_cue=None,
        data_limitations=("Replay-world VOD is not player-POV evidence.",),
        evidence_refs=(
            _vod_evidence_ref(
                claim_id=claim_id,
                evidence_item_id=evidence_item_id,
                evidence_scope=evidence_scope,
                player_pov_required=player_pov_required,
            ),
        ),
    )


class TestL3BVodConfirmedCanonicalClaims(unittest.TestCase):
    def test_vod_confirmed_claims_write_under_canonical_findings__T_L3B_UT_028(
        self,
    ) -> None:
        primary_claim = _vod_claim(
            claim_id="vod-claim-primary",
            claim_order=1,
            claim_role="primary_improvement",
            claim_type="positioning_visible_in_clip",
            claim_text="You stepped into river before your support could contest vision.",
            evidence_item_id="vod-evidence-primary",
        )
        positive_claim = _vod_claim(
            claim_id="vod-claim-positive",
            claim_order=2,
            claim_role="positive_behavior",
            claim_type="positive_visible_in_clip",
            claim_text="You kited back after the first engage and preserved flash.",
            evidence_item_id="vod-evidence-positive",
        )

        result = write_vod_confirmed_claims_under_canonical_finding(
            tenant_id="tenant-1",
            user_id="user-1",
            claims=(primary_claim, positive_claim),
        )

        self.assertEqual("vod_confirmed_claims_written", result.status)
        self.assertTrue(result.post_game_only)
        self.assertFalse(result.model_synthesis_started)
        self.assertFalse(result.report_generation_started)
        self.assertFalse(result.memory_written)
        self.assertFalse(result.chat_enabled)
        self.assertEqual((), result.future_surfaces_enabled)
        self.assertEqual(1, len(result.coaching_findings))
        self.assertEqual(2, len(result.coaching_claims))
        self.assertEqual(2, len(result.claim_evidence_refs))

        finding = result.coaching_findings[0]
        self.assertEqual("vod_confirmed_coach_card", finding.finding_type)
        self.assertEqual("vod_confirmed", finding.support_label)
        self.assertTrue(finding.memory_eligible)
        self.assertFalse(finding.memory_occurrence_written)
        self.assertEqual("tenant-1", finding.tenant_id)
        self.assertEqual("user-1", finding.user_id)
        self.assertEqual("NA1_12345", finding.riot_match_id)
        self.assertEqual("subject-1", finding.user_match_subject_id)
        self.assertEqual("review-window-dragon-setup", finding.review_window_id)
        self.assertIn(finding.primary_claim_id, finding.claim_ids)
        self.assertIn(finding.positive_claim_id, finding.claim_ids)
        self.assertEqual({claim.id for claim in result.coaching_claims}, set(finding.claim_ids))
        self.assertEqual(
            {ref.id for ref in result.claim_evidence_refs},
            set(finding.claim_evidence_ref_ids),
        )

        for claim in result.coaching_claims:
            self.assertEqual(finding.id, claim.finding_id)
            self.assertEqual("vod_confirmed", claim.support_label)
            self.assertTrue(claim.memory_eligible)
            self.assertFalse(claim.memory_occurrence_written)
            self.assertTrue(claim.evidence_ref_ids)
            self.assertIn(claim.source_candidate_claim_id, {primary_claim.id, positive_claim.id})
            self.assertIn("player-POV", claim.data_limitations[0])

        for ref in result.claim_evidence_refs:
            self.assertEqual(finding.id, ref.finding_id)
            self.assertIn(ref.claim_id, finding.claim_ids)
            self.assertEqual("replay_world_vod", ref.evidence_scope)
            self.assertEqual("vod_confirmed", ref.support_label)
            self.assertTrue(ref.retrieval_allowed)
            self.assertIsNone(ref.source_deleted_at)

    def test_vod_confirmed_claim_writer_blocks_deleted_or_downgraded_evidence(
        self,
    ) -> None:
        primary_claim = _vod_claim(
            claim_id="vod-claim-primary",
            claim_order=1,
            claim_role="primary_improvement",
            claim_type="positioning_visible_in_clip",
            claim_text="You stepped into river before your support could contest vision.",
            evidence_item_id="vod-evidence-primary",
        )
        positive_claim = _vod_claim(
            claim_id="vod-claim-positive",
            claim_order=2,
            claim_role="positive_behavior",
            claim_type="positive_visible_in_clip",
            claim_text="You kited back after the first engage and preserved flash.",
            evidence_item_id="vod-evidence-positive",
        )
        deleted_ref = replace(
            primary_claim.evidence_refs[0],
            retrieval_allowed=False,
            source_deleted_at="2026-05-05T00:00:00Z",
        )
        deleted_primary = replace(primary_claim, evidence_refs=(deleted_ref,))
        limited_primary = replace(primary_claim, support_label="limited_data")

        with self.assertRaisesRegex(RiotApiError, "deleted or retrieval-disabled"):
            write_vod_confirmed_claims_under_canonical_finding(
                tenant_id="tenant-1",
                user_id="user-1",
                claims=(deleted_primary, positive_claim),
            )

        with self.assertRaisesRegex(RiotApiError, "vod_confirmed support"):
            write_vod_confirmed_claims_under_canonical_finding(
                tenant_id="tenant-1",
                user_id="user-1",
                claims=(limited_primary, positive_claim),
            )

    def test_replay_world_vod_is_not_player_pov_validator__T_L3B_UT_029(
        self,
    ) -> None:
        replay_world_claim = _vod_claim(
            claim_id="vod-claim-player-pov",
            claim_order=1,
            claim_role="primary_improvement",
            claim_type="camera_awareness_requires_player_pov",
            claim_text="You missed this because of camera awareness and cursor movement.",
            evidence_item_id="vod-evidence-replay-world",
            evidence_scope="replay_world_vod",
            player_pov_required=True,
        )
        uploaded_pov_claim = replace(
            replay_world_claim,
            id="vod-claim-uploaded-pov",
            evidence_refs=(
                _vod_evidence_ref(
                    claim_id="vod-claim-uploaded-pov",
                    evidence_item_id="vod-evidence-uploaded-pov",
                    evidence_scope="uploaded_player_pov_vod",
                    player_pov_required=True,
                ),
            ),
        )

        replay_world_decisions = validate_vod_claim_evidence_compatibility(replay_world_claim)
        uploaded_pov_decisions = validate_vod_claim_evidence_compatibility(uploaded_pov_claim)

        self.assertEqual(1, len(replay_world_decisions))
        self.assertFalse(replay_world_decisions[0].allowed)
        self.assertTrue(replay_world_decisions[0].claim_requires_player_pov)
        self.assertEqual(
            "replay_world_vod_not_player_pov",
            replay_world_decisions[0].reason_code,
        )
        self.assertEqual(
            "uploaded_player_pov_vod",
            replay_world_decisions[0].required_evidence_scope,
        )
        self.assertEqual("limited_data", replay_world_decisions[0].support_label_downgrade)

        self.assertEqual(1, len(uploaded_pov_decisions))
        self.assertTrue(uploaded_pov_decisions[0].allowed)
        self.assertTrue(uploaded_pov_decisions[0].claim_requires_player_pov)
        self.assertEqual(
            "uploaded_player_pov_vod",
            uploaded_pov_decisions[0].evidence_scope,
        )

        positive_claim = _vod_claim(
            claim_id="vod-claim-positive",
            claim_order=2,
            claim_role="positive_behavior",
            claim_type="positive_visible_in_clip",
            claim_text="You kited back after the first engage and preserved flash.",
            evidence_item_id="vod-evidence-positive",
        )

        with self.assertRaisesRegex(RiotApiError, "replay_world_vod_not_player_pov"):
            write_vod_confirmed_claims_under_canonical_finding(
                tenant_id="tenant-1",
                user_id="user-1",
                claims=(replay_world_claim, positive_claim),
            )

    def test_low_alignment_vod_cannot_write_vod_confirmed_claims__T_L3B_IT_038(
        self,
    ) -> None:
        low_alignment_claim = _vod_claim(
            claim_id="vod-claim-low-alignment",
            claim_order=1,
            claim_role="primary_improvement",
            claim_type="positioning_visible_in_clip",
            claim_text="You stepped into river before your support could contest vision.",
            evidence_item_id="vod-evidence-low-alignment",
        )
        low_alignment_ref = replace(
            low_alignment_claim.evidence_refs[0],
            compatibility={
                "clip_visibly_supports_claim": True,
                "alignment_confidence_sufficient": False,
                "alignment_confidence": 0.42,
                "player_pov_required": False,
            },
        )
        low_alignment_claim = replace(
            low_alignment_claim,
            evidence_refs=(low_alignment_ref,),
        )
        not_visible_claim = _vod_claim(
            claim_id="vod-claim-not-visible",
            claim_order=1,
            claim_role="primary_improvement",
            claim_type="positioning_visible_in_clip",
            claim_text="The selected clip does not actually show the claimed play.",
            evidence_item_id="vod-evidence-not-visible",
        )
        not_visible_ref = replace(
            not_visible_claim.evidence_refs[0],
            compatibility={
                "clip_visibly_supports_claim": False,
                "alignment_confidence_sufficient": True,
                "alignment_confidence": 0.92,
                "player_pov_required": False,
            },
        )
        not_visible_claim = replace(not_visible_claim, evidence_refs=(not_visible_ref,))
        positive_claim = _vod_claim(
            claim_id="vod-claim-positive",
            claim_order=2,
            claim_role="positive_behavior",
            claim_type="positive_visible_in_clip",
            claim_text="You kited back after the first engage and preserved flash.",
            evidence_item_id="vod-evidence-positive",
        )

        with self.assertRaisesRegex(RiotApiError, "vod_claim_alignment_confidence_low"):
            write_vod_confirmed_claims_under_canonical_finding(
                tenant_id="tenant-1",
                user_id="user-1",
                claims=(low_alignment_claim, positive_claim),
            )

        with self.assertRaisesRegex(RiotApiError, "vod_claim_evidence_not_visibly_supported"):
            write_vod_confirmed_claims_under_canonical_finding(
                tenant_id="tenant-1",
                user_id="user-1",
                claims=(not_visible_claim, positive_claim),
            )
