import pytest
from fastapi.testclient import TestClient

from app.main import app

pytestmark = pytest.mark.layer_2


def match_detail_payload() -> dict[str, object]:
    return {
        "metadata": {"matchId": "NA1_l2_win_condition"},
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
        "metadata": {"matchId": "NA1_l2_win_condition"},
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


def test_adc_win_condition_endpoint_requires_tenant_scope__T_L2_IT_023() -> None:
    response = TestClient(app).post(
        "/riot/adc-win-condition-notes",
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
        raise AssertionError("ADC win-condition note must require tenant/user scope")


def test_adc_win_condition_endpoint_returns_scoped_note__T_L2_IT_023() -> None:
    response = TestClient(app).post(
        "/riot/adc-win-condition-notes",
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
        raise AssertionError("ADC win-condition endpoint must accept scoped requests")
    if payload["layer"] != "L2":
        raise AssertionError("ADC win-condition endpoint must identify L2")
    if payload["status"] != "note_scoped":
        raise AssertionError("ADC win-condition endpoint must return a scoped note")
    if payload["note_level"] != "reviewed_moment_only":
        raise AssertionError("ADC win-condition note must stay reviewed-moment only")
    if payload["note"]["support_label"] != "knowledge_based":
        raise AssertionError("ADC win-condition note must use canonical knowledge support")
    if payload["note"]["confidence_label"] != "medium":
        raise AssertionError("ADC win-condition note must include a confidence label")
    if "Win-condition read" not in payload["note"]["note_text"]:
        raise AssertionError("ADC win-condition note must include a short win-condition read")
    if "Timeline-only data cannot prove" not in payload["note"]["unknown"][0]:
        raise AssertionError("ADC win-condition note must disclose timeline limits")
    if payload["model_synthesis_started"] is not False:
        raise AssertionError("ADC win-condition note must not start model synthesis")
    if payload["candidate_claims_generated"] is not False:
        raise AssertionError("ADC win-condition note must not generate candidate claims")
    if payload["coach_card_published"] is not False:
        raise AssertionError("ADC win-condition note must not publish Coach Cards")
    if payload["report_generation_started"] is not False:
        raise AssertionError("ADC win-condition note must not generate reports")
    if payload["broad_win_condition_module_enabled"] is not False:
        raise AssertionError("ADC win-condition note must not enable a broad module")
    if payload["future_surfaces_enabled"] != []:
        raise AssertionError("ADC win-condition note must not enable future surfaces")
    decisions = {
        decision["claim_family"]: decision for decision in payload["compatibility_decisions"]
    }
    if decisions["wave_state"]["compatible"] is not False:
        raise AssertionError("timeline-only compatibility must block wave-state claims")
    if decisions["camera_awareness"]["requires_player_pov"] is not True:
        raise AssertionError("camera-awareness compatibility must require player POV")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("ADC win-condition note must not enable forbidden surfaces")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("ADC win-condition note must report no secret exposure")
