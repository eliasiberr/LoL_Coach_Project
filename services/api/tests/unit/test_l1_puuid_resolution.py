import unittest
from collections.abc import Mapping

from app.riot import (
    RiotApiError,
    RiotJsonResponse,
    RiotPlatformRoute,
    RiotRegionalRoute,
    build_account_v1_riot_id_url,
    resolve_riot_id_to_puuid,
)
from app.settings import ApiSettings


def configured_marker() -> str:
    return "configured" + "-for-test"


class RecordingTransport:
    def __init__(self, payload: Mapping[str, object] | None = None) -> None:
        self.payload = payload or {
            "puuid": "puuid-test-123",
            "gameName": "Lane Test",
            "tagLine": "NA1",
        }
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
        return RiotJsonResponse(status_code=200, headers={}, payload=self.payload)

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
        return self.payload


class TestL1PuuidResolution(unittest.TestCase):
    def test_account_v1_url_uses_regional_route_and_encoded_riot_id__T_L1_UX_017(
        self,
    ) -> None:
        url = build_account_v1_riot_id_url(
            regional_route=RiotRegionalRoute.AMERICAS,
            game_name="Lane/Tester",
            tag_line="N A",
        )

        self.assertEqual(
            "https://americas.api.riotgames.com"
            "/riot/account/v1/accounts/by-riot-id/Lane%2FTester/N%20A",
            url,
        )

    def test_resolve_riot_id_to_puuid_uses_server_key_header_only__T_L1_UX_017(
        self,
    ) -> None:
        marker = configured_marker()
        transport = RecordingTransport()

        resolution = resolve_riot_id_to_puuid(
            game_name="Lane Test",
            tag_line="NA1",
            platform_route=RiotPlatformRoute.NA1,
            settings=ApiSettings(riot_api_key=marker),
            transport=transport,
        ).as_dict()

        self.assertEqual("puuid-test-123", resolution["puuid"])
        self.assertEqual("Lane Test#NA1", resolution["requested_riot_id"])
        self.assertEqual("americas", resolution["regional_route"])
        self.assertEqual({"X-Riot-Token": marker}, transport.headers)
        self.assertNotIn(marker, str(resolution))
        self.assertNotIn("RIOT_API_KEY", str(resolution))

    def test_puuid_resolution_stays_manual_preview_without_durable_claims__T_L1_UT_001(
        self,
    ) -> None:
        resolution = resolve_riot_id_to_puuid(
            game_name="Lane Test",
            tag_line="NA1",
            platform_route=RiotPlatformRoute.NA1,
            settings=ApiSettings(riot_api_key=configured_marker()),
            transport=RecordingTransport(),
        )

        self.assertEqual("manual_preview", resolution.verification_level)
        self.assertEqual("selected participant", resolution.subject_label)
        self.assertEqual("riot_account_profiles", resolution.profile_table)
        self.assertEqual("user_riot_account_links", resolution.account_link_table)
        self.assertFalse(resolution.ownership_claim_allowed)
        self.assertFalse(resolution.durable_features_allowed)
        self.assertFalse(resolution.memory_promotion_allowed)
        self.assertFalse(resolution.private_chat_allowed)
        self.assertFalse(resolution.paid_history_allowed)
        self.assertFalse(resolution.shareable_profile_allowed)
        self.assertFalse(resolution.vod_account_link_allowed)
        self.assertTrue(resolution.post_game_only)

    def test_missing_riot_key_blocks_resolution_before_http__T_L1_IT_006(self) -> None:
        transport = RecordingTransport()

        with self.assertRaises(RiotApiError) as exc:
            resolve_riot_id_to_puuid(
                game_name="Lane Test",
                tag_line="NA1",
                platform_route=RiotPlatformRoute.NA1,
                settings=ApiSettings(riot_api_key=None),
                transport=transport,
            )

        self.assertEqual(503, exc.exception.status_code)
        self.assertIsNone(transport.url)

    def test_missing_puuid_is_a_resolution_error__T_L1_IT_006(self) -> None:
        with self.assertRaises(RiotApiError):
            resolve_riot_id_to_puuid(
                game_name="Lane Test",
                tag_line="NA1",
                platform_route=RiotPlatformRoute.NA1,
                settings=ApiSettings(riot_api_key=configured_marker()),
                transport=RecordingTransport({"gameName": "Lane Test", "tagLine": "NA1"}),
            )
