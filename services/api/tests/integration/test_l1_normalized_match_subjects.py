from fastapi.testclient import TestClient

from app.main import app


def ranked_match_payload() -> dict[str, object]:
    return {
        "metadata": {"matchId": "NA1_1"},
        "info": {
            "queueId": 420,
            "gameCreation": 1_766_000_000_000,
            "gameDuration": 1800,
            "gameVersion": "16.9.1",
            "participants": [
                {
                    "participantId": 7,
                    "puuid": "subject-puuid",
                    "riotIdGameName": "Carry",
                    "riotIdTagline": "NA1",
                    "teamId": 200,
                    "championId": 145,
                    "championName": "KaiSa",
                    "teamPosition": "BOTTOM",
                    "individualPosition": "BOTTOM",
                    "win": True,
                    "kills": 9,
                    "deaths": 3,
                    "assists": 8,
                }
            ],
        },
    }


def test_normalized_match_subject_endpoint_requires_tenant_scope__T_L1_SEC_011() -> None:
    response = TestClient(app).post(
        "/riot/normalized-match-subjects",
        json={
            "match_detail_payload": ranked_match_payload(),
            "platform_route": "na1",
            "subject_puuid": "subject-puuid",
        },
    )

    if response.status_code != 403:
        raise AssertionError("normalized match subject endpoint must require tenant/user scope")


def test_normalized_match_subject_endpoint_returns_manual_preview_rows__T_L1_UT_074() -> None:
    response = TestClient(app).post(
        "/riot/normalized-match-subjects",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={
            "match_detail_payload": ranked_match_payload(),
            "platform_route": "na1",
            "subject_puuid": "subject-puuid",
            "verification_level": "manual_preview",
            "manual_lookup_session_id": "manual-1",
            "riot_account_link_id": "link-should-not-stick",
        },
    )
    payload = response.json()

    if response.status_code != 202:
        raise AssertionError("normalized match subject endpoint must accept scoped L1 requests")
    if payload["tenant_id"] != "tenant-1" or payload["user_id"] != "user-1":
        raise AssertionError("normalized match subject endpoint must echo tenant/user scope")
    if payload["match"]["queue_scope"] != "ranked_solo_duo":
        raise AssertionError("normalized match rows must preserve ranked queue scope")
    if payload["participants"][0]["team_position"] != "BOTTOM":
        raise AssertionError("normalized participant rows must preserve team position")
    subject = payload["user_match_subject"]
    if subject["subject_scope"] != "manual_preview_target":
        raise AssertionError("manual lookup subjects must stay manual-preview scoped")
    if subject["riot_account_link_id"] is not None:
        raise AssertionError("manual lookup subjects must not keep account ownership links")
    if subject["durable_features_allowed"] is not False:
        raise AssertionError("manual lookup subjects must not unlock durable features")
    if subject["memory_allowed"] is not False or subject["private_chat_allowed"] is not False:
        raise AssertionError("manual lookup subjects must not unlock memory or private chat")
    if subject["ownership_claim_allowed"] is not False:
        raise AssertionError("manual lookup subjects must not unlock ownership claims")
    if subject["paid_history_allowed"] is not False:
        raise AssertionError("manual lookup subjects must not unlock paid account history")
    if subject["share_profile_allowed"] is not False:
        raise AssertionError("manual lookup subjects must not unlock shareable profiles")
    if payload["report_generation_started"] is not False:
        raise AssertionError("normalization must not start report generation")
    if payload["future_surfaces_enabled"] != []:
        raise AssertionError("normalization must not enable future surfaces")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("normalization must not enable forbidden surfaces")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("normalization must report no secret exposure")


def test_normalized_match_subject_endpoint_maps_invalid_payload__T_L1_UT_074() -> None:
    response = TestClient(app).post(
        "/riot/normalized-match-subjects",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={
            "match_detail_payload": {"metadata": {"matchId": "NA1_1"}, "info": {"queueId": 450}},
            "platform_route": "na1",
            "subject_puuid": "subject-puuid",
        },
    )

    if response.status_code != 422:
        raise AssertionError("invalid normalization payloads should map to validation errors")
    if response.json()["detail"]["error_code"] != "riot_match_normalization_failed":
        raise AssertionError("normalization errors must have a stable API error code")
