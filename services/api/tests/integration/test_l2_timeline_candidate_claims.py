import pytest
from fastapi.testclient import TestClient

from app.main import app

pytestmark = pytest.mark.layer_2


def match_detail_payload() -> dict[str, object]:
    return {
        "metadata": {"matchId": "NA1_l2"},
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
        "metadata": {"matchId": "NA1_l2"},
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


def test_timeline_candidate_claim_endpoint_requires_tenant_scope__T_L2_CC_024() -> None:
    response = TestClient(app).post(
        "/riot/timeline-candidate-claims",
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
        raise AssertionError("timeline candidate claims must require tenant/user scope")


def test_timeline_candidate_claim_endpoint_returns_draft_claims__T_L2_E2E_001() -> None:
    response = TestClient(app).post(
        "/riot/timeline-candidate-claims",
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
        raise AssertionError("timeline candidate claim endpoint must accept scoped requests")
    if payload["layer"] != "L2":
        raise AssertionError("timeline candidate claim endpoint must identify L2")
    if payload["status"] != "candidate_claims_validated":
        raise AssertionError("timeline candidate claim endpoint must validate generated claims")
    if payload["quality_checks"] != []:
        raise AssertionError("valid deterministic claims must have no blocking quality checks")
    if payload["model_synthesis_started"] is not False:
        raise AssertionError("P2a candidate claims must not start model synthesis")
    if payload["coach_card_published"] is not False:
        raise AssertionError("P2a candidate claims must not publish Coach Cards")
    if payload["report_generation_started"] is not False:
        raise AssertionError("P2a candidate claims must not generate reports")
    if payload["future_surfaces_enabled"] != []:
        raise AssertionError("P2a candidate claims must not enable future surfaces")
    claim_roles = {claim["claim_role"] for claim in payload["candidate_claims"]}
    if "primary_improvement" not in claim_roles:
        raise AssertionError("timeline candidate claims must include a primary improvement")
    if "positive_behavior" not in claim_roles:
        raise AssertionError("timeline candidate claims must include a positive candidate")
    primary_claim = next(
        claim
        for claim in payload["candidate_claims"]
        if claim["claim_role"] == "primary_improvement"
    )
    if primary_claim["support_label"] != "timeline_supported":
        raise AssertionError("primary timeline claim must use timeline_supported")
    if primary_claim["evidence_refs"][0]["evidence_scope"] != "riot_timeline":
        raise AssertionError("primary timeline claim must cite Riot timeline evidence")
    if primary_claim["requires_vod"] is not False:
        raise AssertionError("timeline-supported claim must not require VOD")
    if primary_claim["hidden_information_risk"] is not False:
        raise AssertionError("timeline-supported claim must not use hidden information")
    if "Timeline data cannot prove" not in primary_claim["unknown"][0]:
        raise AssertionError("timeline claim must disclose VOD/player-POV limitations")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("timeline candidate claim endpoint must not enable forbidden surfaces")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("timeline candidate claim endpoint must report no secret exposure")
