import unittest
from collections.abc import Mapping

from app.riot import (
    RiotApiError,
    RiotJsonResponse,
    RiotPlatformRoute,
    RiotRegionalRoute,
    build_match_v5_match_ids_url,
    clear_ranked_match_summary_cache,
    import_match_list,
    import_ranked_match_summaries,
    match_list_idempotency_key,
)
from app.settings import ApiSettings


def configured_marker() -> str:
    return "configured" + "-for-test"


class RecordingMatchListTransport:
    def __init__(self, response: RiotJsonResponse) -> None:
        self.response = response
        self.url: str | None = None
        self.headers: dict[str, str] = {}
        self.timeout_seconds: float | None = None

    def get_json_response(
        self,
        *,
        url: str,
        headers: Mapping[str, str],
        timeout_seconds: float,
    ) -> RiotJsonResponse:
        self.url = url
        self.headers = dict(headers)
        self.timeout_seconds = timeout_seconds
        return self.response

    def get_json(
        self,
        *,
        url: str,
        headers: Mapping[str, str],
        timeout_seconds: float,
    ) -> Mapping[str, object]:
        raise AssertionError("match list imports must use response metadata")


class TestL1MatchListImport(unittest.TestCase):
    def test_match_v5_url_uses_regional_route_and_ranked_queue__T_L1_IT_006(self) -> None:
        url = build_match_v5_match_ids_url(
            regional_route=RiotRegionalRoute.AMERICAS,
            puuid="puuid/test",
            start=5,
            count=10,
            queue=420,
        )

        self.assertEqual(
            "https://americas.api.riotgames.com"
            "/lol/match/v5/matches/by-puuid/puuid%2Ftest/ids"
            "?start=5&count=10&queue=420",
            url,
        )

    def test_match_v5_url_supports_ranked_type_covering_solo_and_flex__T_L1_IT_006B(
        self,
    ) -> None:
        url = build_match_v5_match_ids_url(
            regional_route=RiotRegionalRoute.EUROPE,
            puuid="puuid-test",
            start=0,
            count=5,
            queue=None,
            queue_type="ranked",
        )

        self.assertEqual(
            "https://europe.api.riotgames.com"
            "/lol/match/v5/matches/by-puuid/puuid-test/ids"
            "?start=0&count=5&type=ranked",
            url,
        )

    def test_match_list_idempotency_key_varies_by_queue_type__T_L1_IT_900B(self) -> None:
        ranked_key = match_list_idempotency_key(
            tenant_id="tenant-1",
            user_id="user-1",
            puuid="puuid-1",
            regional_route=RiotRegionalRoute.AMERICAS,
            start=0,
            count=20,
            queue=None,
            queue_type="ranked",
        )
        untyped_key = match_list_idempotency_key(
            tenant_id="tenant-1",
            user_id="user-1",
            puuid="puuid-1",
            regional_route=RiotRegionalRoute.AMERICAS,
            start=0,
            count=20,
            queue=None,
        )

        self.assertNotEqual(ranked_key, untyped_key)

    def test_match_list_idempotency_key_is_scope_and_request_stable__T_L1_IT_900(
        self,
    ) -> None:
        first_key = match_list_idempotency_key(
            tenant_id="tenant-1",
            user_id="user-1",
            puuid="puuid-1",
            regional_route=RiotRegionalRoute.AMERICAS,
            start=0,
            count=20,
            queue=420,
        )
        second_key = match_list_idempotency_key(
            tenant_id="tenant-1",
            user_id="user-1",
            puuid="puuid-1",
            regional_route=RiotRegionalRoute.AMERICAS,
            start=0,
            count=20,
            queue=420,
        )
        different_user_key = match_list_idempotency_key(
            tenant_id="tenant-1",
            user_id="user-2",
            puuid="puuid-1",
            regional_route=RiotRegionalRoute.AMERICAS,
            start=0,
            count=20,
            queue=420,
        )

        self.assertEqual(first_key, second_key)
        self.assertNotEqual(first_key, different_user_key)
        self.assertEqual(64, len(first_key))

    def test_match_list_import_uses_backend_key_and_suppresses_duplicates__T_L1_IT_006(
        self,
    ) -> None:
        marker = configured_marker()
        transport = RecordingMatchListTransport(
            RiotJsonResponse(
                status_code=200,
                headers={},
                payload=["NA1_1", "NA1_2", "NA1_1"],
            )
        )

        result = import_match_list(
            tenant_id="tenant-1",
            user_id="user-1",
            puuid="puuid-1",
            platform_route=RiotPlatformRoute.NA1,
            settings=ApiSettings(riot_api_key=marker),
            transport=transport,
            start=0,
            count=20,
            queue=420,
        ).as_dict()

        self.assertEqual("imported", result["status"])
        self.assertEqual(("NA1_1", "NA1_2"), result["imported_match_ids"])
        self.assertEqual(("NA1_1",), result["duplicate_match_ids_suppressed"])
        self.assertEqual({"X-Riot-Token": marker}, transport.headers)
        self.assertNotIn(marker, str(result))
        self.assertNotIn("RIOT_API_KEY", str(result))
        self.assertFalse(result["durable_snapshots_written"])
        self.assertFalse(result["report_generation_started"])
        self.assertEqual((), result["future_surfaces_enabled"])

    def test_match_list_import_returns_retry_plan_for_riot_429__T_L1_IT_900(self) -> None:
        transport = RecordingMatchListTransport(
            RiotJsonResponse(
                status_code=429,
                headers={"Retry-After": "7", "X-Rate-Limit-Type": "application"},
                payload={"status": {"message": "Rate Limit Exceeded"}},
            )
        )

        result = import_match_list(
            tenant_id="tenant-1",
            user_id="user-1",
            puuid="puuid-1",
            platform_route=RiotPlatformRoute.NA1,
            settings=ApiSettings(riot_api_key=configured_marker()),
            transport=transport,
            start=0,
            count=20,
            queue=420,
        )

        self.assertEqual("rate_limited", result.status)
        self.assertEqual(7, result.retry_after_seconds)
        self.assertEqual("application", result.rate_limit_type)
        self.assertEqual((), result.imported_match_ids)
        self.assertFalse(result.durable_snapshots_written)
        self.assertFalse(result.report_generation_started)
        self.assertTrue(result.no_duplicate_write_guarantee)
        self.assertIsNotNone(result.rate_limit_retry_plan)
        retry_plan = result.rate_limit_retry_plan
        if retry_plan is None:
            self.fail("T-L0-CC-025 route-aware retry plan was not attached")
        self.assertEqual("match_list", retry_plan.endpoint_family)
        self.assertEqual("na1", retry_plan.platform_route)
        self.assertEqual("americas", retry_plan.regional_route)
        self.assertEqual("match-v5:match-ids-by-puuid", retry_plan.request_url_family)
        self.assertEqual(result.idempotency_key, retry_plan.idempotency_key)
        self.assertTrue(retry_plan.no_duplicate_write_guarantee)
        self.assertFalse(retry_plan.durable_snapshots_written)
        self.assertFalse(retry_plan.derived_metrics_written)
        self.assertFalse(retry_plan.review_windows_written)

    def test_match_list_import_blocks_missing_key_before_http__T_L1_PERF_001(self) -> None:
        transport = RecordingMatchListTransport(
            RiotJsonResponse(status_code=200, headers={}, payload=[])
        )

        with self.assertRaises(RiotApiError):
            import_match_list(
                tenant_id="tenant-1",
                user_id="user-1",
                puuid="puuid-1",
                platform_route=RiotPlatformRoute.NA1,
                settings=ApiSettings(riot_api_key=None),
                transport=transport,
            )

        self.assertIsNone(transport.url)

    def test_match_list_import_rejects_unbounded_requests_before_http__T_L1_PERF_003(
        self,
    ) -> None:
        transport = RecordingMatchListTransport(
            RiotJsonResponse(status_code=200, headers={}, payload=[])
        )

        with self.assertRaises(RiotApiError):
            import_match_list(
                tenant_id="tenant-1",
                user_id="user-1",
                puuid="puuid-1",
                platform_route=RiotPlatformRoute.NA1,
                settings=ApiSettings(riot_api_key=configured_marker()),
                transport=transport,
                count=101,
            )

        self.assertIsNone(transport.url)

        with self.assertRaises(RiotApiError):
            import_match_list(
                tenant_id="tenant-1",
                user_id="user-1",
                puuid="puuid-1",
                platform_route=RiotPlatformRoute.NA1,
                settings=ApiSettings(riot_api_key=configured_marker()),
                transport=transport,
                start=-1,
            )

        self.assertIsNone(transport.url)


class RoutingRankedSummariesTransport:
    """Serves the ranked id list and per-match details, recording every URL."""

    def __init__(self) -> None:
        self.urls: list[str] = []

    def get_json_response(
        self,
        *,
        url: str,
        headers: Mapping[str, str],
        timeout_seconds: float,
    ) -> RiotJsonResponse:
        self.urls.append(url)
        if "/ids?" in url:
            return RiotJsonResponse(
                status_code=200,
                headers={},
                payload=["EUW1_1001", "EUW1_1002"],
            )
        riot_match_id = url.rsplit("/", 1)[-1]
        queue_id = 420 if riot_match_id.endswith("1001") else 440
        return RiotJsonResponse(
            status_code=200,
            headers={},
            payload={
                "metadata": {"matchId": riot_match_id},
                "info": {
                    "queueId": queue_id,
                    "gameDuration": 2127,
                    "gameCreation": 1_760_000_000_000,
                    "participants": [
                        {
                            "puuid": "puuid-ranked-summaries",
                            "championName": "Riven",
                            "teamPosition": "JUNGLE",
                            "win": queue_id == 420,
                            "kills": 11,
                            "deaths": 3,
                            "assists": 6,
                            "totalMinionsKilled": 42,
                            "neutralMinionsKilled": 138,
                        }
                    ],
                },
            },
        )


class TestL1RankedMatchSummaries(unittest.TestCase):
    def setUp(self) -> None:
        clear_ranked_match_summary_cache()

    def test_summaries_cover_both_ranked_queues_without_timeline_fetches(self) -> None:
        transport = RoutingRankedSummariesTransport()
        result = import_ranked_match_summaries(
            tenant_id="tenant-1",
            user_id="user-1",
            puuid="puuid-ranked-summaries",
            platform_route=RiotPlatformRoute.EUW1,
            settings=ApiSettings(riot_api_key=configured_marker()),
            transport=transport,
            count=20,
        )

        self.assertEqual(result.status, "summaries_imported")
        self.assertEqual(len(result.matches), 2)
        self.assertEqual(result.matches[0].queue_id, 420)
        self.assertEqual(result.matches[1].queue_id, 440)
        self.assertEqual(result.matches[0].champion, "Riven")
        self.assertEqual(result.matches[0].team_position, "JUNGLE")
        self.assertTrue(result.matches[0].win)
        self.assertFalse(result.matches[1].win)
        self.assertEqual(result.matches[0].kills, 11)
        self.assertEqual(result.matches[0].deaths, 3)
        self.assertEqual(result.matches[0].assists, 6)
        # CS = lane minions + jungle monsters.
        self.assertEqual(result.matches[0].cs, 180)
        # One id-list call with type=ranked, one detail call per match, and no
        # timeline URLs at all.
        self.assertIn("type=ranked", transport.urls[0])
        self.assertEqual(len(transport.urls), 3)
        self.assertFalse(any("timeline" in url for url in transport.urls))

    def test_summaries_reuse_immutable_match_detail_cache(self) -> None:
        transport = RoutingRankedSummariesTransport()
        settings = ApiSettings(riot_api_key=configured_marker())
        for _ in range(2):
            result = import_ranked_match_summaries(
                tenant_id="tenant-1",
                user_id="user-1",
                puuid="puuid-ranked-summaries",
                platform_route=RiotPlatformRoute.EUW1,
                settings=settings,
                transport=transport,
                count=20,
            )
            self.assertEqual(len(result.matches), 2)

        # Second lookup refreshes the id list but serves details from cache:
        # 3 calls for the first pass, then only the list call again.
        self.assertEqual(len(transport.urls), 4)
