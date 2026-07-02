import unittest
from collections.abc import Mapping
from typing import cast

import pytest

from app.riot import (
    DEFAULT_COACHING_DEPTH,
    DEFAULT_RANK_BAND,
    FLEX_ONLY_RANK_VISIBLE_LIMIT,
    UNRANKED_RANK_VISIBLE_LIMIT,
    RiotApiError,
    RiotJsonResponse,
    RiotPlatformRoute,
    RiotRateLimitedError,
    build_league_v4_entries_by_puuid_url,
    fetch_verified_rank_context,
    league_entries_idempotency_key,
)
from app.settings import ApiSettings

pytestmark = pytest.mark.layer_1


def configured_marker() -> str:
    return "configured" + "-for-test"


class RecordingTransport:
    def __init__(
        self,
        payload: object = None,
        *,
        status_code: int = 200,
        response_headers: Mapping[str, str] | None = None,
    ) -> None:
        self.payload = (
            payload
            if payload is not None
            else [
                {
                    "queueType": "RANKED_SOLO_5x5",
                    "tier": "GOLD",
                    "rank": "II",
                    "leaguePoints": 54,
                    "wins": 120,
                    "losses": 118,
                }
            ]
        )
        self.status_code = status_code
        self.response_headers = dict(response_headers or {})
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
        return RiotJsonResponse(
            status_code=self.status_code,
            headers=self.response_headers,
            payload=self.payload,
        )

    def get_json(
        self,
        *,
        url: str,
        headers: Mapping[str, str],
        timeout_seconds: float,
    ) -> Mapping[str, object]:
        self.url = url
        self.headers = dict(headers)
        self.timeout_seconds = timeout_seconds
        payload = self.payload
        if isinstance(payload, Mapping):
            return cast("Mapping[str, object]", payload)
        return {}


class VerifiedRankContextUrlTests(unittest.TestCase):
    def test_league_v4_url_targets_platform_route_host(self) -> None:
        url = build_league_v4_entries_by_puuid_url(
            platform_route=RiotPlatformRoute.NA1,
            puuid="puuid-abc",
        )
        self.assertEqual(
            url,
            "https://na1.api.riotgames.com/lol/league/v4/entries/by-puuid/puuid-abc",
        )

    def test_league_v4_url_encodes_puuid(self) -> None:
        url = build_league_v4_entries_by_puuid_url(
            platform_route=RiotPlatformRoute.EUW1,
            puuid="puuid/with special",
        )
        self.assertIn("/lol/league/v4/entries/by-puuid/puuid%2Fwith%20special", url)

    def test_idempotency_key_is_stable_per_puuid_and_platform(self) -> None:
        first = league_entries_idempotency_key(
            puuid="puuid-abc",
            platform_route=RiotPlatformRoute.NA1,
        )
        second = league_entries_idempotency_key(
            puuid="puuid-abc",
            platform_route=RiotPlatformRoute.NA1,
        )
        other_platform = league_entries_idempotency_key(
            puuid="puuid-abc",
            platform_route=RiotPlatformRoute.EUW1,
        )
        self.assertEqual(first, second)
        self.assertNotEqual(first, other_platform)


class VerifiedRankContextFetchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = ApiSettings(riot_api_key=configured_marker())

    def test_solo_queue_entry_resolves_verified_rank_context(self) -> None:
        transport = RecordingTransport()
        context = fetch_verified_rank_context(
            puuid="puuid-abc",
            platform_route=RiotPlatformRoute.NA1,
            settings=self.settings,
            transport=transport,
        )
        self.assertEqual(context.rank_context_source, "verified_riot_ranked_tier")
        self.assertEqual(context.queue_type, "RANKED_SOLO_5x5")
        self.assertEqual(context.rank_tier, "gold")
        self.assertEqual(context.rank_band, "gold_platinum_emerald")
        self.assertEqual(context.coaching_depth, "moderate_role_pattern_specificity")
        self.assertEqual(context.rank_division, "II")
        self.assertEqual(context.league_points, 54)
        self.assertEqual(context.wins, 120)
        self.assertEqual(context.losses, 118)
        self.assertEqual(context.visible_limits, ())
        self.assertEqual(
            transport.url,
            "https://na1.api.riotgames.com/lol/league/v4/entries/by-puuid/puuid-abc",
        )
        self.assertEqual(transport.headers.get("X-Riot-Token"), configured_marker())

    def test_flex_entry_fallback_carries_visible_limit(self) -> None:
        transport = RecordingTransport(
            [
                {
                    "queueType": "RANKED_FLEX_SR",
                    "tier": "DIAMOND",
                    "rank": "IV",
                    "leaguePoints": 12,
                    "wins": 40,
                    "losses": 31,
                }
            ]
        )
        context = fetch_verified_rank_context(
            puuid="puuid-abc",
            platform_route=RiotPlatformRoute.NA1,
            settings=self.settings,
            transport=transport,
        )
        self.assertEqual(context.rank_context_source, "verified_riot_ranked_tier")
        self.assertEqual(context.queue_type, "RANKED_FLEX_SR")
        self.assertEqual(context.rank_band, "diamond_master")
        self.assertIn(FLEX_ONLY_RANK_VISIBLE_LIMIT, context.visible_limits)

    def test_solo_entry_preferred_over_flex_entry(self) -> None:
        transport = RecordingTransport(
            [
                {
                    "queueType": "RANKED_FLEX_SR",
                    "tier": "DIAMOND",
                    "rank": "IV",
                },
                {
                    "queueType": "RANKED_SOLO_5x5",
                    "tier": "SILVER",
                    "rank": "I",
                },
            ]
        )
        context = fetch_verified_rank_context(
            puuid="puuid-abc",
            platform_route=RiotPlatformRoute.NA1,
            settings=self.settings,
            transport=transport,
        )
        self.assertEqual(context.queue_type, "RANKED_SOLO_5x5")
        self.assertEqual(context.rank_band, "iron_bronze_silver")
        self.assertEqual(context.visible_limits, ())

    def test_unranked_account_downgrades_to_unknown_context(self) -> None:
        transport = RecordingTransport([])
        context = fetch_verified_rank_context(
            puuid="puuid-abc",
            platform_route=RiotPlatformRoute.NA1,
            settings=self.settings,
            transport=transport,
        )
        self.assertEqual(context.rank_context_source, "unknown")
        self.assertIsNone(context.rank_tier)
        self.assertEqual(context.rank_band, DEFAULT_RANK_BAND)
        self.assertEqual(context.coaching_depth, DEFAULT_COACHING_DEPTH)
        self.assertIn(UNRANKED_RANK_VISIBLE_LIMIT, context.visible_limits)

    def test_league_404_downgrades_to_unknown_context(self) -> None:
        transport = RecordingTransport({"status": "not found"}, status_code=404)
        context = fetch_verified_rank_context(
            puuid="puuid-abc",
            platform_route=RiotPlatformRoute.NA1,
            settings=self.settings,
            transport=transport,
        )
        self.assertEqual(context.rank_context_source, "unknown")
        self.assertIn(UNRANKED_RANK_VISIBLE_LIMIT, context.visible_limits)

    def test_unrecognized_tier_downgrades_to_unknown_context(self) -> None:
        transport = RecordingTransport([{"queueType": "RANKED_SOLO_5x5", "tier": "WOOD"}])
        context = fetch_verified_rank_context(
            puuid="puuid-abc",
            platform_route=RiotPlatformRoute.NA1,
            settings=self.settings,
            transport=transport,
        )
        self.assertEqual(context.rank_context_source, "unknown")

    def test_rate_limited_response_raises_retry_plan(self) -> None:
        transport = RecordingTransport(
            {"status": "rate limited"},
            status_code=429,
            response_headers={"Retry-After": "7", "X-Rate-Limit-Type": "application"},
        )
        with self.assertRaises(RiotRateLimitedError) as caught:
            fetch_verified_rank_context(
                puuid="puuid-abc",
                platform_route=RiotPlatformRoute.NA1,
                settings=self.settings,
                transport=transport,
            )
        retry_plan = caught.exception.retry_plan
        self.assertEqual(retry_plan.endpoint_family, "league_entries")
        self.assertEqual(retry_plan.request_url_family, "league-v4:entries-by-puuid")
        self.assertEqual(retry_plan.retry_after_seconds, 7)
        self.assertEqual(retry_plan.rate_limit_type, "application")

    def test_missing_riot_api_key_fails_closed(self) -> None:
        transport = RecordingTransport()
        with self.assertRaises(RiotApiError) as caught:
            fetch_verified_rank_context(
                puuid="puuid-abc",
                platform_route=RiotPlatformRoute.NA1,
                settings=ApiSettings(riot_api_key=None),
                transport=transport,
            )
        self.assertEqual(caught.exception.status_code, 503)
        self.assertIsNone(transport.url)

    def test_blank_puuid_is_rejected(self) -> None:
        with self.assertRaises(RiotApiError) as caught:
            fetch_verified_rank_context(
                puuid="   ",
                platform_route=RiotPlatformRoute.NA1,
                settings=self.settings,
                transport=RecordingTransport(),
            )
        self.assertEqual(caught.exception.status_code, 422)

    def test_invalid_payload_shape_is_rejected(self) -> None:
        transport = RecordingTransport({"unexpected": "mapping"})
        with self.assertRaises(RiotApiError):
            fetch_verified_rank_context(
                puuid="puuid-abc",
                platform_route=RiotPlatformRoute.NA1,
                settings=self.settings,
                transport=transport,
            )

    def test_server_error_is_surfaced(self) -> None:
        transport = RecordingTransport({"status": "boom"}, status_code=500)
        with self.assertRaises(RiotApiError) as caught:
            fetch_verified_rank_context(
                puuid="puuid-abc",
                platform_route=RiotPlatformRoute.NA1,
                settings=self.settings,
                transport=transport,
            )
        self.assertEqual(caught.exception.status_code, 500)

    def test_result_payload_does_not_leak_riot_api_key(self) -> None:
        transport = RecordingTransport()
        context = fetch_verified_rank_context(
            puuid="puuid-abc",
            platform_route=RiotPlatformRoute.NA1,
            settings=self.settings,
            transport=transport,
        )
        flattened = str(context.as_dict())
        self.assertNotIn(configured_marker(), flattened)


if __name__ == "__main__":
    unittest.main()
