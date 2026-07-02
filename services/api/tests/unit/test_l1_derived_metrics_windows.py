import unittest
from collections.abc import Mapping
from dataclasses import replace
from typing import cast

from app.riot import (
    DerivedMatchCandidate,
    RiotApiError,
    RiotPlatformRoute,
    derive_l1_metrics_and_review_windows,
    filter_ranked_role_match_candidate,
    normalize_match_detail_subject_rows,
    normalized_row_id,
    pick_compact_eligible_matches,
    select_candidate_review_windows,
    summarize_l1_cs_min_trend_by_champion_role,
)

L1_CS_MIN_TREND_TDD_ID = "T-L1-UT-037"


def match_detail_payload(
    *,
    match_id: str = "NA1_1",
    game_creation_ms: int = 1_766_000_000_000,
    champion_id: int = 222,
    champion_name: str = "Jinx",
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
                    "championId": champion_id,
                    "championName": champion_name,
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


def timeline_payload(
    *,
    high_signal: bool = True,
    first_item_purchase_timestamp_ms: int = 300_000,
    subject_cs_at_10: int = 70,
) -> dict[str, object]:
    subject_gold_at_15 = 6000 if high_signal else 6400
    enemy_gold_at_15 = 8500 if high_signal else 6200
    subject_cs_at_15 = max(subject_cs_at_10 + 5, 75)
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
                            "timestamp": first_item_purchase_timestamp_ms,
                            "participantId": 1,
                            "itemId": 6672,
                        }
                    ],
                },
                {
                    "timestamp": 600_000,
                    "participantFrames": {
                        "1": {
                            "totalGold": 5000,
                            "minionsKilled": subject_cs_at_10,
                            "jungleMinionsKilled": 0,
                        },
                        "2": {"totalGold": 5000, "minionsKilled": 65, "jungleMinionsKilled": 0},
                    },
                    "events": [],
                },
                {
                    "timestamp": 900_000,
                    "participantFrames": {
                        "1": {
                            "totalGold": subject_gold_at_15,
                            "minionsKilled": subject_cs_at_15,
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
    champion_id: int = 222,
    champion_name: str = "Jinx",
    subject_position: str = "BOTTOM",
    subject_cs_at_10: int = 70,
    high_signal: bool = True,
    rank_tier: str | None = None,
    rank_context_source: str | None = None,
    tenant_id: str = "tenant-1",
    user_id: str = "user-1",
) -> DerivedMatchCandidate:
    normalized = normalize_match_detail_subject_rows(
        tenant_id=tenant_id,
        user_id=user_id,
        match_detail_payload=match_detail_payload(
            match_id=match_id,
            game_creation_ms=game_creation_ms,
            champion_id=champion_id,
            champion_name=champion_name,
            subject_position=subject_position,
        ),
        platform_route=RiotPlatformRoute.NA1,
        subject_puuid="subject-puuid",
        rank_tier=rank_tier,
        rank_context_source=rank_context_source,
    )
    derived_result = derive_l1_metrics_and_review_windows(
        tenant_id=tenant_id,
        user_id=user_id,
        match_row=normalized.match,
        participants=normalized.participants,
        user_match_subject=normalized.user_match_subject,
        timeline_payload=timeline_payload(
            high_signal=high_signal,
            subject_cs_at_10=subject_cs_at_10,
        ),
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
        self.assertIn("objective_setup", metric_types)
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

    def test_role_rank_depth_context_propagates_through_l1_spine__T_L1_UT_075(
        self,
    ) -> None:
        normalized = normalize_match_detail_subject_rows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_detail_payload=match_detail_payload(
                champion_id=64,
                champion_name="LeeSin",
                subject_position="JUNGLE",
            ),
            platform_route=RiotPlatformRoute.NA1,
            subject_puuid="subject-puuid",
            rank_tier="diamond",
            rank_context_source="user_declared_unverified",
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

        subject = normalized.user_match_subject
        self.assertEqual("jungle", subject.role)
        self.assertEqual("diamond_master", subject.rank_band)
        self.assertEqual("user_declared_unverified", subject.rank_context_source)
        self.assertEqual("diamond", subject.rank_tier)
        self.assertEqual("high_precision_tempo_information_execution", subject.coaching_depth)
        self.assertEqual("jungle_objective_crossmap_farm_tradeoff", subject.role_taxonomy_key)
        self.assertEqual("jungle_reset_before_spawn_timer", subject.habit_pattern_key)
        self.assertIn("user-declared", subject.visible_limits[0])

        for metric in result.derived_metrics:
            coaching_depth_profile = cast(
                Mapping[str, object],
                metric.value_json["coaching_depth_profile"],
            )
            self.assertEqual(subject.role, metric.role)
            self.assertEqual(subject.rank_band, metric.rank_band)
            self.assertEqual(subject.rank_context_source, metric.rank_context_source)
            self.assertEqual(subject.coaching_depth, metric.coaching_depth)
            self.assertEqual(subject.habit_pattern_key, metric.habit_pattern_key)
            self.assertEqual(subject.role, metric.value_json["role"])
            self.assertEqual(subject.rank_band, metric.value_json["rank_band"])
            self.assertEqual(subject.coaching_depth, metric.value_json["coaching_depth"])
            self.assertEqual(
                subject.coaching_depth,
                coaching_depth_profile["profile_key"],
            )

        for evidence in result.evidence_items:
            role_rank_context = cast(Mapping[str, object], evidence.payload["role_rank_context"])
            self.assertEqual(subject.role, evidence.role)
            self.assertEqual(subject.rank_band, evidence.rank_band)
            self.assertEqual(subject.rank_context_source, evidence.rank_context_source)
            self.assertEqual(subject.role, role_rank_context["role"])
            self.assertEqual(subject.rank_band, role_rank_context["rank_band"])

        self.assertTrue(result.review_windows)
        for window in result.review_windows:
            self.assertEqual(subject.role, window.role)
            self.assertEqual(subject.rank_band, window.rank_band)
            self.assertEqual(subject.rank_context_source, window.rank_context_source)
            self.assertEqual(subject.coaching_depth, window.coaching_depth)
            self.assertEqual(subject.habit_pattern_key, window.habit_pattern_key)

    def test_unknown_rank_uses_conservative_default_with_visible_limit__T_L1_UT_075(
        self,
    ) -> None:
        normalized = normalize_match_detail_subject_rows(
            tenant_id="tenant-1",
            user_id="user-1",
            match_detail_payload=match_detail_payload(
                champion_id=412,
                champion_name="Thresh",
                subject_position="UTILITY",
            ),
            platform_route=RiotPlatformRoute.NA1,
            subject_puuid="subject-puuid",
        )

        subject = normalized.user_match_subject

        self.assertEqual("support", subject.role)
        self.assertEqual("gold_platinum_emerald", subject.rank_band)
        self.assertEqual("unknown", subject.rank_context_source)
        self.assertIsNone(subject.rank_tier)
        self.assertEqual("moderate_role_pattern_specificity", subject.coaching_depth)
        self.assertIn("Rank context is unknown", subject.visible_limits[0])

    def test_citation_ids_are_stable_for_mapping_payload_order__T_L1_UT_075(self) -> None:
        self.assertEqual(
            normalized_row_id("evidence-item", {"b": 2, "a": 1}),
            normalized_row_id("evidence-item", {"a": 1, "b": 2}),
        )

    def test_cs_min_trend_groups_by_champion_and_role__T_L1_UT_037(self) -> None:
        self.assertEqual("T-L1-UT-037", L1_CS_MIN_TREND_TDD_ID)

        result = summarize_l1_cs_min_trend_by_champion_role(
            tenant_id="tenant-1",
            user_id="user-1",
            champion_name="Jinx",
            role="BOTTOM",
            candidates=(
                derived_candidate(
                    match_id="NA1_jinx_bottom_1",
                    game_creation_ms=1_766_000_000_000,
                    subject_cs_at_10=70,
                ),
                derived_candidate(
                    match_id="NA1_jinx_bottom_2",
                    game_creation_ms=1_766_086_400_000,
                    subject_cs_at_10=82,
                ),
                derived_candidate(
                    match_id="NA1_ashe_bottom",
                    game_creation_ms=1_766_172_800_000,
                    champion_id=22,
                    champion_name="Ashe",
                    subject_cs_at_10=88,
                ),
                derived_candidate(
                    match_id="NA1_jinx_top",
                    game_creation_ms=1_766_259_200_000,
                    subject_position="TOP",
                    subject_cs_at_10=90,
                ),
            ),
        )

        self.assertEqual("summarized", result.status)
        self.assertEqual("champion_role", result.trend_scope)
        self.assertEqual("Jinx", result.champion_name)
        self.assertEqual("BOTTOM", result.role)
        self.assertEqual(2, len(result.trend_points))
        self.assertEqual(
            ("NA1_jinx_bottom_1", "NA1_jinx_bottom_2"),
            tuple(point.riot_match_id for point in result.trend_points),
        )
        self.assertTrue(all(point.tenant_id == "tenant-1" for point in result.trend_points))
        self.assertTrue(all(point.user_id == "user-1" for point in result.trend_points))
        self.assertTrue(all(point.champion_name == "Jinx" for point in result.trend_points))
        self.assertTrue(all(point.role == "BOTTOM" for point in result.trend_points))
        self.assertEqual((7.0, 8.2), tuple(point.cs_per_min_10 for point in result.trend_points))
        self.assertTrue(all(len(point.input_digest) == 64 for point in result.trend_points))

        self.assertEqual(2, result.summary.match_count)
        self.assertEqual(7.6, result.summary.average_cs_per_min_10)
        self.assertEqual(8.2, result.summary.best_cs_per_min_10)
        self.assertEqual(7.0, result.summary.worst_cs_per_min_10)
        self.assertEqual(8.2, result.summary.latest_cs_per_min_10)
        self.assertEqual(7.0, result.summary.previous_cs_per_min_10)
        self.assertEqual(1.2, result.summary.latest_delta_cs_per_min_10)
        self.assertEqual(
            ("NA1_jinx_bottom_1", "NA1_jinx_bottom_2"),
            result.summary.source_match_ids,
        )
        self.assertEqual(2, len(result.summary.source_metric_ids))
        self.assertEqual(2, len(result.summary.source_evidence_item_ids))
        self.assertEqual(2, len(result.summary.source_metric_input_digests))
        self.assertEqual("tenant-1", result.summary.tenant_id)
        self.assertEqual("user-1", result.summary.user_id)
        self.assertEqual("Jinx", result.summary.champion_name)
        self.assertEqual("BOTTOM", result.summary.role)
        self.assertEqual("stat_inferred", result.summary.support_label)
        self.assertTrue(result.post_game_only)
        self.assertFalse(result.model_synthesis_started)
        self.assertFalse(result.report_generation_started)

        with self.assertRaisesRegex(RiotApiError, "crossed tenant scope"):
            summarize_l1_cs_min_trend_by_champion_role(
                tenant_id="tenant-1",
                user_id="user-1",
                champion_name="Jinx",
                role="BOTTOM",
                candidates=(
                    derived_candidate(
                        match_id="NA1_cross_tenant",
                        tenant_id="tenant-2",
                    ),
                ),
            )

    def test_picks_compact_eligible_ranked_role_match__T_L1_UT_076(self) -> None:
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
        self.assertEqual(2, len(result.filter_decisions))
        self.assertTrue(result.filter_decisions[0].eligible)
        self.assertEqual("eligible_ranked_role", result.filter_decisions[0].reason_code)
        self.assertFalse(result.claims_generated)
        self.assertFalse(result.report_generation_started)
        self.assertEqual((), result.future_surfaces_enabled)

    def test_filters_ranked_role_matches__T_L1_UT_077(self) -> None:
        eligible_candidate = derived_candidate(match_id="NA1_adc")
        eligible_decision = filter_ranked_role_match_candidate(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=eligible_candidate,
        )

        role_decisions = {
            position: filter_ranked_role_match_candidate(
                tenant_id="tenant-1",
                user_id="user-1",
                candidate=derived_candidate(
                    match_id=f"NA1_{position.lower()}",
                    subject_position=position,
                    high_signal=True,
                ),
            )
            for position in ("TOP", "JUNGLE", "MIDDLE", "BOTTOM", "UTILITY")
        }
        unranked_candidate = DerivedMatchCandidate(
            match=replace(eligible_candidate.match, queue_scope="normal_draft"),
            participants=eligible_candidate.participants,
            user_match_subject=eligible_candidate.user_match_subject,
            derived_result=eligible_candidate.derived_result,
        )
        unranked_decision = filter_ranked_role_match_candidate(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=unranked_candidate,
        )
        unknown_role_participants = tuple(
            replace(participant, team_position="NONE", individual_position="NONE")
            if participant.participant_id == eligible_candidate.user_match_subject.participant_id
            else participant
            for participant in eligible_candidate.participants
        )
        unknown_role_candidate = DerivedMatchCandidate(
            match=eligible_candidate.match,
            participants=unknown_role_participants,
            user_match_subject=eligible_candidate.user_match_subject,
            derived_result=eligible_candidate.derived_result,
        )
        unknown_role_decision = filter_ranked_role_match_candidate(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=unknown_role_candidate,
        )

        self.assertTrue(eligible_decision.eligible)
        self.assertEqual("eligible_ranked_role", eligible_decision.reason_code)
        self.assertEqual("BOTTOM", eligible_decision.subject_position)
        for position, decision in role_decisions.items():
            self.assertTrue(decision.eligible)
            self.assertEqual("eligible_ranked_role", decision.reason_code)
            self.assertEqual(position, decision.subject_position)
        self.assertFalse(unranked_decision.eligible)
        self.assertEqual("unsupported_queue", unranked_decision.reason_code)
        self.assertFalse(unknown_role_decision.eligible)
        self.assertEqual("unsupported_role_position", unknown_role_decision.reason_code)
        self.assertTrue(unranked_decision.post_game_only)
        self.assertFalse(unranked_decision.claims_generated)
        self.assertFalse(unranked_decision.report_generation_started)

    def test_ranked_role_filter_blocks_cross_tenant_candidates__T_L1_CC_012(self) -> None:
        candidate = derived_candidate(
            match_id="NA1_cross",
            tenant_id="tenant-2",
            user_id="user-1",
        )

        with self.assertRaises(RiotApiError) as exc:
            filter_ranked_role_match_candidate(
                tenant_id="tenant-1",
                user_id="user-1",
                candidate=candidate,
            )

        self.assertEqual(403, exc.exception.status_code)
        self.assertIn("crossed tenant scope", str(exc.exception))

    def test_picker_accepts_non_bottom_subjects__T_L1_UX_016(self) -> None:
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

        self.assertEqual(1, len(result.eligible_matches))
        self.assertEqual((), result.rejected_match_ids)
        self.assertEqual(1, len(result.filter_decisions))
        self.assertEqual("eligible_ranked_role", result.filter_decisions[0].reason_code)
        self.assertEqual("MIDDLE", result.filter_decisions[0].subject_position)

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
        self.assertNotIn("_".join(("supported", "by", "timeline")), support_labels)
        self.assertNotIn("_".join(("inferred", "from", "stats")), support_labels)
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
        self.assertIn("objective_setup", window_types)
        self.assertIn("farm_drop", window_types)
        self.assertIn("major_swing", window_types)
        self.assertTrue(all(window.status == "candidate" for window in result.review_windows))
        self.assertTrue(all(window.end_ms > window.start_ms for window in result.review_windows))
        self.assertTrue(
            all(window.primary_evidence_item_id is not None for window in result.review_windows)
        )
        self.assertEqual("death_before_objective", result.review_windows[0].window_type)
        self.assertEqual("objective_setup", result.review_windows[1].window_type)
        self.assertEqual(
            tuple(result.review_windows),
            select_candidate_review_windows(result.review_windows),
        )

    def test_selects_reset_candidate_review_windows__T_L1_UX_019(self) -> None:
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
            timeline_payload=timeline_payload(first_item_purchase_timestamp_ms=720_000),
            source_object_id="timeline-source-1",
        )

        reset_windows = [
            window for window in result.review_windows if window.window_type == "bad_reset"
        ]
        reset_metrics = [
            metric for metric in result.derived_metrics if metric.metric_type == "reset_timing"
        ]
        self.assertEqual(1, len(reset_windows))
        self.assertEqual(1, len(reset_metrics))
        self.assertEqual("candidate", reset_windows[0].status)
        self.assertIsNotNone(reset_windows[0].primary_evidence_item_id)
        self.assertGreater(reset_windows[0].end_ms, reset_windows[0].start_ms)

    def test_role_taxonomy_adjusts_candidate_window_ranking__T_L1_UX_019(self) -> None:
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
        template = result.review_windows[0]
        reset_window = replace(
            template,
            id="window-reset",
            window_type="bad_reset",
            start_ms=600_000,
            end_ms=645_000,
        )
        objective_window = replace(
            template,
            id="window-objective",
            window_type="objective_setup",
            start_ms=600_000,
            end_ms=645_000,
        )

        adc_order = select_candidate_review_windows(
            [
                replace(objective_window, role="adc"),
                replace(reset_window, role="adc"),
            ]
        )
        self.assertEqual("bad_reset", adc_order[0].window_type)

        jungle_order = select_candidate_review_windows(
            [
                replace(objective_window, role="jungle"),
                replace(reset_window, role="jungle"),
            ]
        )
        self.assertEqual("objective_setup", jungle_order[0].window_type)

        support_order = select_candidate_review_windows(
            [
                replace(objective_window, role="support"),
                replace(reset_window, role="support"),
            ]
        )
        self.assertEqual("objective_setup", support_order[0].window_type)
