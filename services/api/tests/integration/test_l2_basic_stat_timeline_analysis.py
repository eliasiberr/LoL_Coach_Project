import pytest
from fastapi.testclient import TestClient

from app.main import app

pytestmark = pytest.mark.layer_2


def match_detail_payload() -> dict[str, object]:
    return {
        "metadata": {"matchId": "NA1_l2_stats"},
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


def timeline_payload() -> dict[str, object]:
    return {
        "metadata": {"matchId": "NA1_l2_stats"},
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
                    "timestamp": 900_000,
                    "participantFrames": {
                        "1": {"totalGold": 6000, "minionsKilled": 75, "jungleMinionsKilled": 0},
                        "2": {"totalGold": 8500, "minionsKilled": 92, "jungleMinionsKilled": 0},
                    },
                    "events": [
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
                    ],
                },
            ]
        },
    }


def test_basic_stat_timeline_endpoint_requires_tenant_scope__T_L2_UT_339() -> None:
    response = TestClient(app).post(
        "/riot/basic-stat-timeline-analysis",
        json={
            "match_detail_payload": match_detail_payload(),
            "timeline_payload": timeline_payload(),
            "platform_route": "na1",
            "subject_puuid": "subject-puuid",
            "source_session_id": "source-session-1",
            "source_session_state": "post_game_eligible",
            "source_object_id": "timeline-source-1",
        },
    )

    if response.status_code != 403:
        raise AssertionError("basic stat/timeline analysis must require tenant/user scope")


def test_basic_stat_timeline_endpoint_returns_analysis_signals__T_L2_UT_339() -> None:
    response = TestClient(app).post(
        "/riot/basic-stat-timeline-analysis",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={
            "match_detail_payload": match_detail_payload(),
            "timeline_payload": timeline_payload(),
            "platform_route": "na1",
            "subject_puuid": "subject-puuid",
            "verification_level": "manual_preview",
            "manual_lookup_session_id": "manual-1",
            "source_session_id": "source-session-1",
            "source_session_state": "post_game_eligible",
            "source_object_id": "timeline-source-1",
        },
    )
    payload = response.json()

    if response.status_code != 202:
        raise AssertionError("basic stat/timeline analysis endpoint must accept scoped requests")
    if payload["layer"] != "L2":
        raise AssertionError("basic stat/timeline analysis endpoint must identify L2")
    if payload["status"] != "analyzed":
        raise AssertionError("basic stat/timeline analysis must return analyzed status")
    if payload["analysis_level"] != "timeline_only":
        raise AssertionError("basic stat/timeline analysis must stay timeline-only")
    if payload["model_synthesis_started"] is not False:
        raise AssertionError("basic stat/timeline analysis must not start model synthesis")
    if payload["candidate_claims_generated"] is not False:
        raise AssertionError("basic stat/timeline analysis must not generate claims")
    if payload["coach_card_published"] is not False:
        raise AssertionError("basic stat/timeline analysis must not publish Coach Cards")
    if payload["report_generation_started"] is not False:
        raise AssertionError("basic stat/timeline analysis must not generate reports")
    if payload["future_surfaces_enabled"] != []:
        raise AssertionError("basic stat/timeline analysis must not enable future surfaces")
    if not payload["signals"]:
        raise AssertionError("basic stat/timeline analysis must return signals")
    top_signal = payload["signals"][0]
    if top_signal["id"] not in {payload["top_signal_id"]}:
        raise AssertionError("basic stat/timeline analysis must identify the top signal")
    if top_signal["signal_type"] not in {"death_before_objective"}:
        raise AssertionError("basic stat/timeline analysis must prioritize high-impact timing")
    if top_signal["support_label"] not in {"timeline_supported"}:
        raise AssertionError("top signal must use canonical timeline support")
    if "Timeline/stat analysis cannot prove" not in top_signal["unknown"][0]:
        raise AssertionError("basic stat/timeline signals must disclose timeline limitations")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("basic stat/timeline analysis must not enable forbidden surfaces")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("basic stat/timeline analysis must report no secret exposure")
