import unittest

import pytest

from app.coach_notebook import build_coach_minute_notebook
from app.vod_observations import (
    VOD_DATA_NOTE,
    VodObservationValidationError,
    clear_vod_observation_store,
    get_vod_observation_evidence,
    merge_vod_observations_into_notebook,
    store_vod_observation_evidence,
    validate_vod_observation_evidence,
)
from tests.unit.test_l2_timeline_candidate_claims import (
    match_detail_payload,
    timeline_payload,
)

pytestmark = pytest.mark.layer_3a


def _evidence(riot_match_id: str = "NA1_1") -> dict[str, object]:
    return {
        "vod_schema_version": "vod-observation-evidence-v1",
        "riot_match_id": riot_match_id,
        "subject_puuid": "subject-puuid",
        "subject_champion": "Ezreal",
        "vision_model": "gpt-4o-2024-08-06",
        "frames_captured": 200,
        "frames_analyzed": 2,
        "frames_discarded": [],
        "frame_observations": [
            {
                "frame": "f_00625000.png",
                "game_s": 625.0,
                "selection_reason": "subject_ChampionKill",
                "hud_clock": "10:25",
                "subject_on_screen": True,
                "minimap_read": "Enemy icons cluster mid; bot river is dark.",
                "observations": [
                    {
                        "category": "positioning",
                        "claim": "Ezreal stands past his own wave with no ally within a screen.",
                        "visible_basis": "subject rendered ahead of the minion line, allies absent",
                        "confidence": 0.9,
                    }
                ],
            },
            {
                "frame": "f_00655000.png",
                "game_s": 655.0,
                "selection_reason": "coverage_sweep",
                "hud_clock": "10:55",
                "subject_on_screen": False,
                "minimap_read": "",
                "observations": [],
            },
        ],
        "usage": {"input_tokens": 2000, "output_tokens": 300},
        "data_limitations": ["Sampled frames, not continuous video."],
    }


class VodObservationValidationTests(unittest.TestCase):
    def test_valid_payload_passes(self) -> None:
        validate_vod_observation_evidence(_evidence())

    def test_wrong_schema_version_fails(self) -> None:
        payload = _evidence()
        payload["vod_schema_version"] = "vod-observation-evidence-v0"
        with self.assertRaises(VodObservationValidationError):
            validate_vod_observation_evidence(payload)

    def test_missing_frames_fail(self) -> None:
        payload = _evidence()
        payload["frame_observations"] = []
        with self.assertRaises(VodObservationValidationError):
            validate_vod_observation_evidence(payload)


class VodObservationStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        clear_vod_observation_store()

    def test_store_and_get_round_trip(self) -> None:
        stored = store_vod_observation_evidence(_evidence())
        self.assertTrue(stored["stored"])
        found = get_vod_observation_evidence("NA1_1", "subject-puuid")
        assert found is not None
        self.assertEqual(found["subject_champion"], "Ezreal")
        self.assertIsNone(get_vod_observation_evidence("NA1_other", "subject-puuid"))


class VodNotebookMergeTests(unittest.TestCase):
    def _notebook(self) -> dict[str, object]:
        return build_coach_minute_notebook(
            match_detail_payload=match_detail_payload(),
            timeline_payload=timeline_payload(),
            subject_puuid="subject-puuid",
        )

    def test_merge_adds_vod_facts_pattern_and_data_note(self) -> None:
        notebook = merge_vod_observations_into_notebook(self._notebook(), _evidence())
        minutes = notebook["minutes"]
        bucket = minutes[10]  # 625s -> minute 10
        vod_facts = [f for f in bucket["facts"] if f.get("basis") == "vod_frame"]
        self.assertEqual(len(vod_facts), 2)  # claim + minimap read
        self.assertEqual(vod_facts[0]["timestamp"], "10:25")
        self.assertIn("seen on the replay", vod_facts[0]["text"])
        self.assertIn("Minimap at 10:25", vod_facts[1]["text"])
        patterns = notebook["patterns"]
        self.assertIn("vod_coverage", patterns)
        self.assertIn("2 replay frame(s) analyzed", patterns["vod_coverage"]["summary"])
        self.assertIn(VOD_DATA_NOTE, notebook["data_notes"])

    def test_frames_without_observations_add_nothing(self) -> None:
        notebook = merge_vod_observations_into_notebook(self._notebook(), _evidence())
        bucket = minutes = notebook["minutes"][10 + 0]
        quiet_bucket = notebook["minutes"][int(655 // 60)]
        # 655s frame had no observations and no minimap read: bucket 10 holds
        # only the 625s facts.
        vod_facts_all = [
            fact
            for minute in notebook["minutes"]
            for fact in minute["facts"]
            if fact.get("basis") == "vod_frame"
        ]
        self.assertEqual(len(vod_facts_all), 2)
        del bucket, minutes, quiet_bucket


class VodEndpointRouteTests(unittest.TestCase):
    def setUp(self) -> None:
        clear_vod_observation_store()

    def test_report_route_merges_stored_vod_evidence(self) -> None:
        import os
        from unittest.mock import patch

        from fastapi.testclient import TestClient

        from app.main import app

        client = TestClient(app)
        headers = {"X-Tenant-Id": "tenant-1", "X-User-Id": "user-1"}
        ingest = client.post(
            "/vod-replay/vod-observation-evidence",
            headers=headers,
            json={"evidence": _evidence()},
        )
        self.assertEqual(ingest.status_code, 202)
        self.assertEqual(ingest.json()["status"], "vod_observation_evidence_stored")

        with patch.dict(os.environ, {"COACH_MODEL_SYNTHESIS_ENABLED": "false"}):
            response = client.post(
                "/riot/timeline-coach-card-reports",
                headers=headers,
                json={
                    "match_detail_payload": match_detail_payload(),
                    "timeline_payload": timeline_payload(),
                    "platform_route": "na1",
                    "subject_puuid": "subject-puuid",
                    "source_session_id": "route-test-session",
                    "source_session_state": "post_game_eligible",
                    "manual_lookup_session_id": "manual-route-test",
                    "synthesis_mode": "model_with_fallback",
                },
            )
        self.assertEqual(response.status_code, 202)
        body = response.json()
        notebook = body["player_match_report"]["report_payload"]["minute_notebook"]
        vod_facts = [
            fact
            for minute in notebook["minutes"]
            for fact in minute["facts"]
            if fact.get("basis") == "vod_frame"
        ]
        self.assertGreaterEqual(len(vod_facts), 1)
        self.assertIn("vod_coverage", notebook["patterns"])

    def test_invalid_evidence_rejected(self) -> None:
        from fastapi.testclient import TestClient

        from app.main import app

        client = TestClient(app)
        response = client.post(
            "/vod-replay/vod-observation-evidence",
            headers={"X-Tenant-Id": "tenant-1", "X-User-Id": "user-1"},
            json={"evidence": {"vod_schema_version": "nope"}},
        )
        self.assertEqual(response.status_code, 422)
        self.assertEqual(
            response.json()["detail"]["error_code"], "vod_observation_evidence_invalid"
        )


if __name__ == "__main__":
    unittest.main()
