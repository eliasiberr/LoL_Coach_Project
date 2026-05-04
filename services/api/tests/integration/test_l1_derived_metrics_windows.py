from fastapi.testclient import TestClient

from app.main import app


def match_detail_payload(
    *,
    match_id: str = "NA1_1",
    subject_position: str = "BOTTOM",
) -> dict[str, object]:
    return {
        "metadata": {"matchId": match_id},
        "info": {
            "queueId": 420,
            "gameCreation": 1_766_000_000_000,
            "gameDuration": 1800,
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


def timeline_payload() -> dict[str, object]:
    return {
        "metadata": {"matchId": "NA1_1"},
        "info": {
            "frames": [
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


def test_derived_review_windows_endpoint_requires_tenant_scope__T_L1_IT_010() -> None:
    response = TestClient(app).post(
        "/riot/derived-review-windows",
        json={
            "match_detail_payload": match_detail_payload(),
            "timeline_payload": timeline_payload(),
            "platform_route": "na1",
            "subject_puuid": "subject-puuid",
        },
    )

    if response.status_code != 403:
        raise AssertionError("derived review-window endpoint must require tenant/user scope")


def test_derived_review_windows_endpoint_returns_l1_rows__T_L1_UX_019() -> None:
    response = TestClient(app).post(
        "/riot/derived-review-windows",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={
            "match_detail_payload": match_detail_payload(),
            "timeline_payload": timeline_payload(),
            "platform_route": "na1",
            "subject_puuid": "subject-puuid",
            "source_object_id": "timeline-source-1",
        },
    )
    payload = response.json()

    if response.status_code != 202:
        raise AssertionError("derived review-window endpoint must accept scoped L1 requests")
    if payload["tenant_id"] != "tenant-1" or payload["user_id"] != "user-1":
        raise AssertionError("derived review-window endpoint must echo tenant/user scope")
    if payload["status"] != "derived":
        raise AssertionError("derived review-window endpoint must expose derived status")
    if not payload["derived_metrics"]:
        raise AssertionError("derived review-window endpoint must return derived metric rows")
    if not payload["evidence_items"]:
        raise AssertionError("derived review-window endpoint must return evidence item rows")
    if not payload["review_windows"]:
        raise AssertionError("derived review-window endpoint must return candidate review windows")
    window_types = {window["window_type"] for window in payload["review_windows"]}
    if "objective_setup" not in window_types:
        raise AssertionError("derived review-window endpoint must expose objective setup windows")
    if "death_before_objective" not in window_types:
        raise AssertionError("derived review-window endpoint must expose death windows")
    if payload["review_windows"][0]["window_type"] != "death_before_objective":
        raise AssertionError(
            "derived review-window endpoint must order candidate windows by priority"
        )
    if payload["claims_generated"] is not False:
        raise AssertionError("L1 derivation must not generate coaching claims")
    if payload["report_generation_started"] is not False:
        raise AssertionError("L1 derivation must not start report generation")
    if payload["future_surfaces_enabled"] != []:
        raise AssertionError("L1 derivation must not enable future surfaces")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("L1 derivation must not enable forbidden surfaces")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("L1 derivation must report no secret exposure")


def test_derived_review_windows_endpoint_maps_invalid_payload__T_L1_UT_075() -> None:
    response = TestClient(app).post(
        "/riot/derived-review-windows",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={
            "match_detail_payload": match_detail_payload(),
            "timeline_payload": {"metadata": {"matchId": "NA1_1"}, "info": {"frames": "bad"}},
            "platform_route": "na1",
            "subject_puuid": "subject-puuid",
        },
    )

    if response.status_code != 422:
        raise AssertionError("invalid derivation payloads should map to validation errors")
    if response.json()["detail"]["error_code"] != "riot_derived_review_windows_failed":
        raise AssertionError("derived review-window errors must have a stable API error code")


def test_eligible_match_picker_returns_compact_l1_picks__T_L1_UT_076() -> None:
    response = TestClient(app).post(
        "/riot/eligible-match-picks",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={
            "limit": 1,
            "candidates": [
                {
                    "match_detail_payload": match_detail_payload(match_id="NA1_eligible"),
                    "timeline_payload": timeline_payload(),
                    "platform_route": "na1",
                    "subject_puuid": "subject-puuid",
                    "source_object_id": "timeline-source-1",
                }
            ],
        },
    )
    payload = response.json()

    if response.status_code != 202:
        raise AssertionError("eligible match picker endpoint must accept scoped L1 requests")
    if payload["tenant_id"] != "tenant-1" or payload["user_id"] != "user-1":
        raise AssertionError("eligible match picker endpoint must echo tenant/user scope")
    if payload["status"] != "picked":
        raise AssertionError("eligible match picker must expose picked status")
    picks = payload["eligible_matches"]
    if len(picks) != 1:
        raise AssertionError("eligible match picker must return one compact pick")
    pick = picks[0]
    if pick["riot_match_id"] != "NA1_eligible":
        raise AssertionError("eligible match picker returned the wrong match")
    if "derived_metrics" in pick or "evidence_items" in pick or "review_windows" in pick:
        raise AssertionError("eligible match pick must stay compact and avoid raw row dumps")
    if pick["primary_window_type"] != "death_before_objective":
        raise AssertionError("eligible match picker must identify ranked ADC review windows")
    filter_decisions = payload["filter_decisions"]
    if len(filter_decisions) != 1:
        raise AssertionError("eligible match picker must expose one ranked ADC filter decision")
    if filter_decisions[0]["reason_code"] != "eligible_ranked_adc":
        raise AssertionError("eligible match picker must confirm the ranked ADC filter reason")
    if payload["claims_generated"] is not False:
        raise AssertionError("eligible match picker must not generate coaching claims")
    if payload["report_generation_started"] is not False:
        raise AssertionError("eligible match picker must not start report generation")
    if payload["future_surfaces_enabled"] != []:
        raise AssertionError("eligible match picker must not enable future surfaces")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("eligible match picker must not enable forbidden surfaces")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("eligible match picker must report no secret exposure")


def test_eligible_match_picker_rejects_non_adc_subject__T_L1_UT_077() -> None:
    response = TestClient(app).post(
        "/riot/eligible-match-picks",
        headers={"x-tenant-id": "tenant-1", "x-user-id": "user-1"},
        json={
            "limit": 1,
            "candidates": [
                {
                    "match_detail_payload": match_detail_payload(
                        match_id="NA1_mid",
                        subject_position="MIDDLE",
                    ),
                    "timeline_payload": timeline_payload(),
                    "platform_route": "na1",
                    "subject_puuid": "subject-puuid",
                    "source_object_id": "timeline-source-1",
                }
            ],
        },
    )
    payload = response.json()

    if response.status_code != 202:
        raise AssertionError("eligible match picker endpoint must accept scoped filter requests")
    if payload["eligible_matches"] != []:
        raise AssertionError("non-ADC subjects must not enter compact eligible picks")
    if payload["rejected_match_ids"] != ["NA1_mid"]:
        raise AssertionError("non-ADC subjects must be auditable as rejected match IDs")
    filter_decisions = payload["filter_decisions"]
    if len(filter_decisions) != 1:
        raise AssertionError("eligible match picker must expose the ranked ADC filter decision")
    if filter_decisions[0]["reason_code"] != "subject_not_bottom":
        raise AssertionError("eligible match picker must explain non-ADC rejection")


def test_eligible_match_picker_requires_tenant_scope__T_L1_CC_012() -> None:
    response = TestClient(app).post(
        "/riot/eligible-match-picks",
        json={
            "limit": 1,
            "candidates": [
                {
                    "match_detail_payload": match_detail_payload(match_id="NA1_scope"),
                    "timeline_payload": timeline_payload(),
                    "platform_route": "na1",
                    "subject_puuid": "subject-puuid",
                    "source_object_id": "timeline-source-1",
                }
            ],
        },
    )

    if response.status_code != 403:
        raise AssertionError("eligible match picker endpoint must require tenant/user scope")
