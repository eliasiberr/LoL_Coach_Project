import pytest
from fastapi.testclient import TestClient

from app.main import app

pytestmark = pytest.mark.layer_2


def match_detail_payload() -> dict[str, object]:
    return {
        "metadata": {"matchId": "NA1_l2_cs_tracker"},
        "info": {
            "queueId": 420,
            "gameCreation": 1_766_000_000_000,
            "gameDuration": 1500,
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
        "metadata": {"matchId": "NA1_l2_cs_tracker"},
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
                        "1": {"totalGold": 6000, "minionsKilled": 75, "jungleMinionsKilled": 0},
                        "2": {"totalGold": 8500, "minionsKilled": 92, "jungleMinionsKilled": 0},
                    },
                    "events": [],
                },
                {
                    "timestamp": 1_200_000,
                    "participantFrames": {
                        "1": {
                            "totalGold": 9_000,
                            "minionsKilled": 120,
                            "jungleMinionsKilled": 0,
                        },
                        "2": {
                            "totalGold": 10_000,
                            "minionsKilled": 125,
                            "jungleMinionsKilled": 0,
                        },
                    },
                    "events": [],
                },
                {
                    "timestamp": 1_500_000,
                    "participantFrames": {
                        "1": {
                            "totalGold": 11_000,
                            "minionsKilled": 138,
                            "jungleMinionsKilled": 0,
                        },
                        "2": {
                            "totalGold": 12_500,
                            "minionsKilled": 158,
                            "jungleMinionsKilled": 0,
                        },
                    },
                    "events": [],
                },
            ]
        },
    }


def test_cs_min_phase_tracker_endpoint_requires_tenant_scope__T_L2_UT_340() -> None:
    response = TestClient(app).post(
        "/riot/cs-min-phase-trackers",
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
        raise AssertionError("CS/min phase tracker must require tenant/user scope")


def test_cs_min_phase_tracker_endpoint_returns_phase_segments__T_L2_UT_340() -> None:
    response = TestClient(app).post(
        "/riot/cs-min-phase-trackers",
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
        raise AssertionError("CS/min phase tracker endpoint must accept scoped requests")
    if payload["layer"] != "L2":
        raise AssertionError("CS/min phase tracker endpoint must identify L2")
    if payload["status"] != "tracked":
        raise AssertionError("CS/min phase tracker must return tracked status")
    if payload["tracker_level"] != "timeline_stat_only":
        raise AssertionError("CS/min phase tracker must stay timeline/stat only")
    if payload["model_synthesis_started"] is not False:
        raise AssertionError("CS/min phase tracker must not start model synthesis")
    if payload["candidate_claims_generated"] is not False:
        raise AssertionError("CS/min phase tracker must not generate claims")
    if payload["coach_card_published"] is not False:
        raise AssertionError("CS/min phase tracker must not publish Coach Cards")
    if payload["report_generation_started"] is not False:
        raise AssertionError("CS/min phase tracker must not generate reports")
    if payload["future_surfaces_enabled"] != []:
        raise AssertionError("CS/min phase tracker must not enable future surfaces")
    if len(payload["phases"]) != 4:
        raise AssertionError("CS/min phase tracker must return expected phase segments")
    phase_by_key = {phase["phase_key"]: phase for phase in payload["phases"]}
    if phase_by_key["post_lane_10_15"]["id"] not in {payload["weakest_phase_id"]}:
        raise AssertionError("CS/min phase tracker must identify weakest phase")
    if phase_by_key["post_lane_10_15"]["cs_per_min"] != 1.0:
        raise AssertionError("CS/min phase tracker must calculate CS per minute")
    if phase_by_key["post_lane_10_15"]["support_label"] not in {"stat_inferred"}:
        raise AssertionError("CS/min phase tracker must use canonical stat support")
    if "cannot prove wave state" not in phase_by_key["post_lane_10_15"]["unknown"][0]:
        raise AssertionError("CS/min phase tracker must disclose timeline/stat limits")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("CS/min phase tracker must not enable forbidden surfaces")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("CS/min phase tracker must report no secret exposure")
