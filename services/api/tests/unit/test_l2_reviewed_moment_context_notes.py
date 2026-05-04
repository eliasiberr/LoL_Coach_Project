import unittest
from dataclasses import replace

import pytest

from app.riot import (
    DerivedMatchCandidate,
    RiotPlatformRoute,
    derive_l1_metrics_and_review_windows,
    generate_l2_reviewed_moment_context_notes,
    normalize_match_detail_subject_rows,
)

pytestmark = pytest.mark.layer_2


def match_detail_payload() -> dict[str, object]:
    return {
        "metadata": {"matchId": "NA1_l2_context"},
        "info": {
            "queueId": 420,
            "gameCreation": 1_766_000_000_000,
            "gameDuration": 1800,
            "gameVersion": "16.9.1",
            "participants": [
                {
                    "participantId": 1,
                    "puuid": "subject-puuid",
                    "teamId": 100,
                    "championId": 222,
                    "championName": "Jinx",
                    "teamPosition": "BOTTOM",
                    "individualPosition": "BOTTOM",
                    "win": False,
                    "kills": 4,
                    "deaths": 5,
                    "assists": 7,
                    "item0": 6672,
                    "item1": 3006,
                    "item2": 3031,
                    "item3": 0,
                    "item4": 0,
                    "item5": 0,
                    "item6": 3363,
                    "perks": {
                        "styles": [
                            {
                                "style": 8000,
                                "selections": [
                                    {"perk": 8005},
                                    {"perk": 9111},
                                ],
                            }
                        ]
                    },
                },
                {
                    "participantId": 2,
                    "puuid": "enemy-puuid",
                    "teamId": 200,
                    "championId": 145,
                    "championName": "KaiSa",
                    "teamPosition": "BOTTOM",
                    "individualPosition": "BOTTOM",
                    "win": True,
                    "kills": 9,
                    "deaths": 3,
                    "assists": 8,
                },
            ],
        },
    }


def timeline_payload(*, selected_window: bool = True) -> dict[str, object]:
    events: list[dict[str, object]] = []
    if selected_window:
        events = [
            {
                "type": "CHAMPION_KILL",
                "timestamp": 620_000,
                "victimId": 1,
                "killerId": 2,
            },
            {
                "type": "ELITE_MONSTER_KILL",
                "timestamp": 670_000,
                "killerId": 2,
                "monsterType": "DRAGON",
            },
        ]
    return {
        "metadata": {"matchId": "NA1_l2_context"},
        "info": {
            "frames": [
                {
                    "timestamp": 0,
                    "participantFrames": {
                        "1": {"totalGold": 500, "minionsKilled": 0, "jungleMinionsKilled": 0},
                        "2": {"totalGold": 500, "minionsKilled": 0, "jungleMinionsKilled": 0},
                    },
                    "events": [],
                },
                {
                    "timestamp": 600_000,
                    "participantFrames": {
                        "1": {"totalGold": 5000, "minionsKilled": 70, "jungleMinionsKilled": 0},
                        "2": {"totalGold": 5000, "minionsKilled": 65, "jungleMinionsKilled": 0},
                    },
                    "events": [],
                },
                {
                    "timestamp": 900_000,
                    "participantFrames": {
                        "1": {"totalGold": 7600, "minionsKilled": 100, "jungleMinionsKilled": 0},
                        "2": {"totalGold": 8500, "minionsKilled": 92, "jungleMinionsKilled": 0},
                    },
                    "events": events,
                },
            ]
        },
    }


def derived_candidate(
    *,
    tenant_id: str = "tenant-1",
    user_id: str = "user-1",
    selected_window: bool = True,
) -> DerivedMatchCandidate:
    normalized = normalize_match_detail_subject_rows(
        tenant_id=tenant_id,
        user_id=user_id,
        match_detail_payload=match_detail_payload(),
        platform_route=RiotPlatformRoute.NA1,
        subject_puuid="subject-puuid",
        manual_lookup_session_id="manual-1",
    )
    derived_result = derive_l1_metrics_and_review_windows(
        tenant_id=tenant_id,
        user_id=user_id,
        match_row=normalized.match,
        participants=normalized.participants,
        user_match_subject=normalized.user_match_subject,
        timeline_payload=timeline_payload(selected_window=selected_window),
        source_object_id="timeline-source-1",
    )
    return DerivedMatchCandidate(
        match=normalized.match,
        participants=normalized.participants,
        user_match_subject=normalized.user_match_subject,
        derived_result=derived_result,
    )


class TestL2ReviewedMomentContextNotes(unittest.TestCase):
    def test_generates_only_reviewed_moment_context_notes__T_L2_UX_083(self) -> None:
        result = generate_l2_reviewed_moment_context_notes(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
            match_detail_payload=match_detail_payload(),
        )

        self.assertEqual("notes_scoped", result.status)
        self.assertEqual("reviewed_moment_only", result.context_level)
        self.assertIsNotNone(result.reviewed_moment_id)
        self.assertFalse(result.model_synthesis_started)
        self.assertFalse(result.candidate_claims_generated)
        self.assertFalse(result.coach_card_published)
        self.assertFalse(result.report_generation_started)
        self.assertFalse(result.broad_build_module_enabled)
        self.assertFalse(result.broad_rune_module_enabled)
        self.assertFalse(result.broad_matchup_module_enabled)
        self.assertEqual((), result.future_surfaces_enabled)
        note_types = {note.note_type for note in result.notes}
        self.assertEqual({"build", "rune", "matchup"}, note_types)
        self.assertTrue(all(note.directly_affects_reviewed_moment for note in result.notes))
        self.assertTrue(all(not note.broad_module_enabled for note in result.notes))

    def test_context_notes_carry_evidence_and_limits__T_L2_UX_083(self) -> None:
        result = generate_l2_reviewed_moment_context_notes(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(),
            match_detail_payload=match_detail_payload(),
        )

        for note in result.notes:
            self.assertEqual("stat_inferred", note.support_label)
            self.assertTrue(note.evidence_item_id)
            self.assertEqual(result.reviewed_moment_id, note.review_window_id)
            self.assertTrue(note.known)
            self.assertTrue(note.inferred)
            self.assertTrue(note.unknown)
            self.assertFalse(note.hidden_information_risk)
            self.assertTrue(note.post_game_only)
        matchup_note = next(note for note in result.notes if note.note_type == "matchup")
        self.assertIn("Jinx", matchup_note.summary)
        self.assertIn("KaiSa", matchup_note.summary)
        rune_note = next(note for note in result.notes if note.note_type == "rune")
        self.assertIn("keystone_id=8005", rune_note.known)
        build_note = next(note for note in result.notes if note.note_type == "build")
        self.assertIn("6672", build_note.known[1])

    def test_context_notes_require_selected_window_and_enabled_evidence__T_L2_UX_083(self) -> None:
        no_window_result = generate_l2_reviewed_moment_context_notes(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=derived_candidate(selected_window=False),
            match_detail_payload=match_detail_payload(),
        )
        self.assertEqual("no_reviewed_moment", no_window_result.status)
        self.assertEqual((), no_window_result.notes)

        candidate = derived_candidate()
        disabled_evidence = tuple(
            replace(evidence, retrieval_allowed=False)
            for evidence in candidate.derived_result.evidence_items
        )
        disabled_candidate = DerivedMatchCandidate(
            match=candidate.match,
            participants=candidate.participants,
            user_match_subject=candidate.user_match_subject,
            derived_result=replace(candidate.derived_result, evidence_items=disabled_evidence),
        )
        disabled_result = generate_l2_reviewed_moment_context_notes(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=disabled_candidate,
            match_detail_payload=match_detail_payload(),
        )
        self.assertEqual("evidence_unavailable", disabled_result.status)
        self.assertEqual((), disabled_result.notes)

    def test_context_notes_block_cross_tenant_candidates__T_L2_UX_083(self) -> None:
        with self.assertRaisesRegex(Exception, "crossed tenant scope"):
            generate_l2_reviewed_moment_context_notes(
                tenant_id="tenant-1",
                user_id="user-1",
                candidate=derived_candidate(tenant_id="tenant-2"),
                match_detail_payload=match_detail_payload(),
            )
