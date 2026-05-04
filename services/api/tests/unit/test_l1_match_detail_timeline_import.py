import unittest
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import cast

from app.riot import (
    RiotApiError,
    RiotJsonResponse,
    RiotPlatformRoute,
    RiotRawSnapshotType,
    RiotRegionalRoute,
    build_match_v5_match_detail_url,
    build_match_v5_match_timeline_url,
    import_match_detail_and_timeline,
    raw_snapshot_payload_hash,
)
from app.settings import ApiSettings


def configured_marker() -> str:
    return "configured" + "-for-test"


class RecordingMatchDetailTimelineTransport:
    def __init__(self, responses: tuple[RiotJsonResponse, ...]) -> None:
        self.responses = list(responses)
        self.urls: list[str] = []
        self.headers: list[dict[str, str]] = []
        self.timeout_seconds: list[float] = []

    def get_json_response(
        self,
        *,
        url: str,
        headers: Mapping[str, str],
        timeout_seconds: float,
    ) -> RiotJsonResponse:
        self.urls.append(url)
        self.headers.append(dict(headers))
        self.timeout_seconds.append(timeout_seconds)
        return self.responses.pop(0)

    def get_json(
        self,
        *,
        url: str,
        headers: Mapping[str, str],
        timeout_seconds: float,
    ) -> Mapping[str, object]:
        raise AssertionError("match detail/timeline imports must use response metadata")


class TestL1MatchDetailTimelineImport(unittest.TestCase):
    def test_match_detail_and_timeline_urls_use_regional_route__T_L1_IT_007(self) -> None:
        detail_url = build_match_v5_match_detail_url(
            regional_route=RiotRegionalRoute.AMERICAS,
            riot_match_id="NA1_123/test",
        )
        timeline_url = build_match_v5_match_timeline_url(
            regional_route=RiotRegionalRoute.AMERICAS,
            riot_match_id="NA1_123/test",
        )

        self.assertEqual(
            "https://americas.api.riotgames.com/lol/match/v5/matches/NA1_123%2Ftest",
            detail_url,
        )
        self.assertEqual(
            "https://americas.api.riotgames.com/lol/match/v5/matches/NA1_123%2Ftest/timeline",
            timeline_url,
        )

    def test_raw_snapshot_hash_is_canonical_and_payload_addressed__T_L1_UT_073(self) -> None:
        first_hash = raw_snapshot_payload_hash({"metadata": {"matchId": "NA1_1"}, "info": {}})
        same_payload_hash = raw_snapshot_payload_hash(
            {"info": {}, "metadata": {"matchId": "NA1_1"}}
        )
        different_payload_hash = raw_snapshot_payload_hash(
            {"metadata": {"matchId": "NA1_1"}, "info": {"gameDuration": 1}}
        )

        self.assertEqual(first_hash, same_payload_hash)
        self.assertNotEqual(first_hash, different_payload_hash)
        self.assertEqual(64, len(first_hash))

    def test_import_stores_detail_and_timeline_snapshots__T_L1_IT_007(self) -> None:
        marker = configured_marker()
        fetched_at = datetime(2026, 5, 4, 12, 0, tzinfo=UTC)
        transport = RecordingMatchDetailTimelineTransport(
            (
                RiotJsonResponse(
                    status_code=200,
                    headers={},
                    payload={"metadata": {"matchId": "NA1_1"}, "info": {"queueId": 420}},
                ),
                RiotJsonResponse(
                    status_code=200,
                    headers={},
                    payload={"metadata": {"matchId": "NA1_1"}, "info": {"frames": []}},
                ),
            )
        )

        result = import_match_detail_and_timeline(
            tenant_id="tenant-1",
            user_id="user-1",
            source_session_id="source-session-1",
            riot_match_id="NA1_1",
            platform_route=RiotPlatformRoute.NA1,
            settings=ApiSettings(riot_api_key=marker),
            transport=transport,
            fetched_at=fetched_at,
        ).as_dict()

        self.assertEqual("snapshots_stored", result["status"])
        self.assertEqual(
            [
                "https://americas.api.riotgames.com/lol/match/v5/matches/NA1_1",
                "https://americas.api.riotgames.com/lol/match/v5/matches/NA1_1/timeline",
            ],
            transport.urls,
        )
        self.assertEqual([{"X-Riot-Token": marker}, {"X-Riot-Token": marker}], transport.headers)
        self.assertNotIn(marker, str(result))
        self.assertNotIn("RIOT_API_KEY", str(result))
        self.assertTrue(result["durable_snapshots_written"])
        self.assertFalse(result["report_generation_started"])
        self.assertEqual((), result["future_surfaces_enabled"])

        detail_snapshot = cast(dict[str, object], result["match_detail_snapshot"])
        timeline_snapshot = cast(dict[str, object], result["match_timeline_snapshot"])
        self.assertIsInstance(detail_snapshot, dict)
        self.assertIsInstance(timeline_snapshot, dict)
        self.assertEqual(RiotRawSnapshotType.MATCH_DETAIL.value, detail_snapshot["snapshot_type"])
        self.assertEqual(
            RiotRawSnapshotType.MATCH_TIMELINE.value,
            timeline_snapshot["snapshot_type"],
        )
        self.assertEqual("tenant-1", detail_snapshot["tenant_id"])
        self.assertEqual("user-1", timeline_snapshot["user_id"])
        self.assertEqual("source-session-1", detail_snapshot["source_session_id"])
        self.assertEqual("NA1_1", timeline_snapshot["riot_match_id"])
        self.assertNotEqual(detail_snapshot["payload_sha256"], timeline_snapshot["payload_sha256"])
        self.assertNotEqual(
            detail_snapshot["idempotency_key"],
            timeline_snapshot["idempotency_key"],
        )
        self.assertTrue(detail_snapshot["post_game_only"])
        self.assertTrue(timeline_snapshot["retrieval_allowed"])
        self.assertTrue(timeline_snapshot["model_context_allowed"])

    def test_import_blocks_missing_key_before_http__T_L1_IT_007(self) -> None:
        transport = RecordingMatchDetailTimelineTransport(
            (RiotJsonResponse(status_code=200, headers={}, payload={}),)
        )

        with self.assertRaises(RiotApiError):
            import_match_detail_and_timeline(
                tenant_id="tenant-1",
                user_id="user-1",
                source_session_id="source-session-1",
                riot_match_id="NA1_1",
                platform_route=RiotPlatformRoute.NA1,
                settings=ApiSettings(riot_api_key=None),
                transport=transport,
            )

        self.assertEqual([], transport.urls)

    def test_import_rejects_non_object_payloads__T_L1_IT_007(self) -> None:
        transport = RecordingMatchDetailTimelineTransport(
            (RiotJsonResponse(status_code=200, headers={}, payload=[]),)
        )

        with self.assertRaises(RiotApiError):
            import_match_detail_and_timeline(
                tenant_id="tenant-1",
                user_id="user-1",
                source_session_id="source-session-1",
                riot_match_id="NA1_1",
                platform_route=RiotPlatformRoute.NA1,
                settings=ApiSettings(riot_api_key=configured_marker()),
                transport=transport,
            )
