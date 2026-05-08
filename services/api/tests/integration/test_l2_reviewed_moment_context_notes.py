import pytest
from fastapi.testclient import TestClient

from app.main import app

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


def timeline_payload() -> dict[str, object]:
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


def test_reviewed_moment_context_endpoint_requires_tenant_scope__T_L2_UX_083() -> None:
    response = TestClient(app).post(
        "/riot/reviewed-moment-context-notes",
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
        raise AssertionError("reviewed moment context notes must require tenant/user scope")


def test_reviewed_moment_context_endpoint_scopes_notes__T_L2_UX_083() -> None:
    response = TestClient(app).post(
        "/riot/reviewed-moment-context-notes",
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
        raise AssertionError("reviewed moment context endpoint must accept scoped requests")
    if payload["layer"] != "L2":
        raise AssertionError("reviewed moment context endpoint must identify L2")
    if payload["status"] != "notes_scoped":
        raise AssertionError("reviewed moment context notes must be scoped")
    if payload["context_level"] != "reviewed_moment_only":
        raise AssertionError("reviewed moment context notes must stay reviewed-moment only")
    if payload["model_synthesis_started"] is not False:
        raise AssertionError("reviewed moment context notes must not start model synthesis")
    if payload["candidate_claims_generated"] is not False:
        raise AssertionError("reviewed moment context notes must not generate claims")
    if payload["coach_card_published"] is not False:
        raise AssertionError("reviewed moment context notes must not publish Coach Cards")
    if payload["report_generation_started"] is not False:
        raise AssertionError("reviewed moment context notes must not generate reports")
    if payload["broad_build_module_enabled"] is not False:
        raise AssertionError("reviewed moment context must not enable broad build modules")
    if payload["broad_rune_module_enabled"] is not False:
        raise AssertionError("reviewed moment context must not enable broad rune modules")
    if payload["broad_matchup_module_enabled"] is not False:
        raise AssertionError("reviewed moment context must not enable broad matchup modules")
    if payload["future_surfaces_enabled"] != []:
        raise AssertionError("reviewed moment context notes must not enable future surfaces")
    note_types = {note["note_type"] for note in payload["notes"]}
    if note_types != {"build", "rune", "matchup"}:
        raise AssertionError("reviewed moment context must include scoped note types")
    if any(note["review_window_id"] != payload["reviewed_moment_id"] for note in payload["notes"]):
        raise AssertionError("all notes must point at the selected reviewed moment")
    if any(note["broad_module_enabled"] is not False for note in payload["notes"]):
        raise AssertionError("notes must not behave like broad modules")
    if any(note["support_label"] not in {"stat_inferred"} for note in payload["notes"]):
        raise AssertionError("notes must use canonical support labels")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("reviewed moment context notes must not enable forbidden surfaces")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("reviewed moment context notes must report no secret exposure")
