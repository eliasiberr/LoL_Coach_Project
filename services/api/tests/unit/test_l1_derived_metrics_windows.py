import unittest

from app.riot import (
    DerivedMatchCandidate,
    RiotPlatformRoute,
    derive_l1_metrics_and_review_windows,
    normalize_match_detail_subject_rows,
    normalized_row_id,
    pick_compact_eligible_matches,
)


def match_detail_payload(
    *,
    match_id: str = "NA1_1",
    game_creation_ms: int = 1_766_000_000_000,
    subject_position: str = "BOTTOM",
) -> dict[str, object]:
    return {
        "metadata": {"matchId": match_id},
        "info": {
            "queueId": 420,
            "gameCreation": game_creation_ms,
            "gameDuration": 1800,
            "gameVersion": "16.9.1",
            "participants": [
                {
                    "participantId": 1,
                    "puuid": "subject-puuid",
                    "teamId": 100,
                    "championId": 222,
                    "championName": "Jinx",
                    "teamPosition": subject_position,
                    "individualPosition": subject_position,
                    "win": False,
                    "kills": 4,
                    "deaths": 5,
                    "assists": 7,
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


def timeline_payload(*, high_signal: bool = True) -> dict[str, object]:
    subject_gold_at_15 = 6000 if high_signal else 6400
    enemy_gold_at_15 = 8500 if high_signal else 6200
    events: list[dict[str, object]] = []
    if high_signal:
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
        "metadata": {"matchId": "NA1_1"},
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
                    "timestamp": 300_000,
                    "participantFrames": {
                        "1": {"totalGold": 2800, "minionsKilled": 38, "jungleMinionsKilled": 0},
                        "2": {"totalGold": 2800, "minionsKilled": 36, "jungleMinionsKilled": 0},
                    },
                    "events": [
                        {
                            "type": "ITEM_PURCHASED",
                            "timestamp": 300_000,
                            "participantId": 1,
                            "itemId": 6672,
                        }
                    ],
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
                        "1": {
                            "totalGold": subject_gold_at_15,
                            "minionsKilled": 75,
                            "jungleMinionsKilled": 0,
                        },
                        "2": {
                            "totalGold": enemy_gold_at_15,
                            "minionsKilled": 92,
                            "jungleMinionsKilled": 0,
                        },
                    },
                    "events": events,
                },
            ]
        },
    }


def derived_candidate(
    *,
    match_id: str,
    game_creation_ms: int = 1_766_000_000_000,
    subject_position: str = "BOTTOM",
    high_signal: bool = True,
) -> DerivedMatchCandidate:
    normalized = normalize_match_detail_subject_rows(
        tenant_id="tenant-1",
        user_id="user-1",
        match_detail_payload=match_detail_payload(
            match_id=match_id,
            game_creation_ms=game_creation_ms,
            subject_position=subject_position,
        ),
        platform_route=RiotPlatformRoute.NA1,
        subject_puuid="subject-puuid",
    )
    derived_result = derive_l1_metrics_and_review_windows(
        tenant_id="tenant-1",
        user_id="user-1",
        match_row=normalized.match,
        participants=normalized.participants,
        user_match_subject=normalized.user_match_subject,
        timeline_payload=timeline_payload(high_signal=high_signal),
        source_object_id="timeline-source-1",
    )
    return DerivedMatchCandidate(
        match=normalized.match,
        participants=normalized.participants,
        user_match_subject=normalized.user_match_subject,
        derived_result=derived_result,
    )


class TestL1DerivedMetricsWindows(unittest.TestCase):
    def test_derives_citation_worthy_metrics__T_L1_UT_075(self) -> None:
        normalized = normalize_match_detail_subject_rows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_detail_payload=match_detail_payload(),
            platform_route=RiotPlatformRoute.NA1,
            subject_puuid="subject-puuid",
        )

        result = derive_l1_metrics_and_review_windows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_row=normalized.match,
            participants=normalized.participants,
            user_match_subject=normalized.user_match_subject,
            timeline_payload=timeline_payload(),
            source_object_id="timeline-source-1",
        )

        metric_types = {metric.metric_type for metric in result.derived_metrics}
        self.assertIn("cs_phase", metric_types)
        self.assertIn("death_before_objective", metric_types)
        self.assertIn("item_timing", metric_types)
        self.assertIn("objective_participation", metric_types)
        self.assertIn("unspent_gold_before_fight", metric_types)
        self.assertTrue(all(metric.tenant_id == "tenant-1" for metric in result.derived_metrics))
        self.assertTrue(all(len(metric.input_digest) == 64 for metric in result.derived_metrics))
        self.assertFalse(result.claims_generated)
        self.assertFalse(result.report_generation_started)
        self.assertEqual((), result.future_surfaces_enabled)

    def test_metric_evidence_payloads_cite_derived_metric_rows__T_L1_UT_075(self) -> None:
        normalized = normalize_match_detail_subject_rows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_detail_payload=match_detail_payload(),
            platform_route=RiotPlatformRoute.NA1,
            subject_puuid="subject-puuid",
        )

        result = derive_l1_metrics_and_review_windows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_row=normalized.match,
            participants=normalized.participants,
            user_match_subject=normalized.user_match_subject,
            timeline_payload=timeline_payload(),
            source_object_id="timeline-source-1",
        )

        metric_ids_by_type = {metric.metric_type: metric.id for metric in result.derived_metrics}
        evidence_payloads_by_metric_type = {
            str(evidence.payload.get("metric_type")): evidence.payload
            for evidence in result.evidence_items
            if evidence.payload.get("metric_type") is not None
        }
        self.assertEqual(set(metric_ids_by_type), set(evidence_payloads_by_metric_type))
        for metric_type, metric_id in metric_ids_by_type.items():
            self.assertEqual(
                metric_id,
                evidence_payloads_by_metric_type[metric_type].get("metric_id"),
            )

    def test_citation_ids_are_stable_for_mapping_payload_order__T_L1_UT_075(self) -> None:
        self.assertEqual(
            normalized_row_id("evidence-item", {"b": 2, "a": 1}),
            normalized_row_id("evidence-item", {"a": 1, "b": 2}),
        )

    def test_picks_compact_eligible_ranked_adc_match__T_L1_UT_076(self) -> None:
        result = pick_compact_eligible_matches(
            tenant_id="tenant-1",
            user_id="user-1",
            candidates=(
                derived_candidate(match_id="NA1_low", high_signal=False),
                derived_candidate(match_id="NA1_high", high_signal=True),
            ),
            limit=1,
        )

        self.assertEqual("picked", result.status)
        self.assertEqual(1, len(result.eligible_matches))
        pick = result.eligible_matches[0]
        self.assertEqual("NA1_high", pick.riot_match_id)
        self.assertEqual("Jinx", pick.champion_name)
        self.assertEqual("ranked_solo_duo", pick.queue_scope)
        self.assertEqual("death_before_objective", pick.primary_window_type)
        self.assertIsNotNone(pick.primary_evidence_item_id)
        self.assertGreaterEqual(pick.candidate_window_count, 1)
        self.assertFalse(result.claims_generated)
        self.assertFalse(result.report_generation_started)
        self.assertEqual((), result.future_surfaces_enabled)

    def test_picker_rejects_non_bottom_subjects__T_L1_UX_016(self) -> None:
        result = pick_compact_eligible_matches(
            tenant_id="tenant-1",
            user_id="user-1",
            candidates=(
                derived_candidate(
                    match_id="NA1_mid",
                    subject_position="MIDDLE",
                    high_signal=True,
                ),
            ),
        )

        self.assertEqual((), result.eligible_matches)
        self.assertEqual(("NA1_mid",), result.rejected_match_ids)

    def test_evidence_items_use_canonical_support_labels__T_L1_UT_073(self) -> None:
        normalized = normalize_match_detail_subject_rows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_detail_payload=match_detail_payload(),
            platform_route=RiotPlatformRoute.NA1,
            subject_puuid="subject-puuid",
        )

        result = derive_l1_metrics_and_review_windows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_row=normalized.match,
            participants=normalized.participants,
            user_match_subject=normalized.user_match_subject,
            timeline_payload=timeline_payload(),
            source_object_id="timeline-source-1",
        )

        support_labels = {evidence.support_label for evidence in result.evidence_items}
        self.assertLessEqual(support_labels, {"timeline_supported", "stat_inferred"})
        self.assertNotIn("supported_by_timeline", support_labels)
        self.assertNotIn("inferred_from_stats", support_labels)
        self.assertTrue(all(evidence.retrieval_allowed for evidence in result.evidence_items))

    def test_selects_candidate_review_windows__T_L1_UX_019(self) -> None:
        normalized = normalize_match_detail_subject_rows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_detail_payload=match_detail_payload(),
            platform_route=RiotPlatformRoute.NA1,
            subject_puuid="subject-puuid",
        )

        result = derive_l1_metrics_and_review_windows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_row=normalized.match,
            participants=normalized.participants,
            user_match_subject=normalized.user_match_subject,
            timeline_payload=timeline_payload(),
            source_object_id="timeline-source-1",
        )

        window_types = {window.window_type for window in result.review_windows}
        self.assertIn("death_before_objective", window_types)
        self.assertIn("farm_drop", window_types)
        self.assertIn("major_swing", window_types)
        self.assertTrue(all(window.status == "candidate" for window in result.review_windows))
        self.assertTrue(all(window.end_ms > window.start_ms for window in result.review_windows))
        self.assertTrue(
            all(window.primary_evidence_item_id is not None for window in result.review_windows)
        )
