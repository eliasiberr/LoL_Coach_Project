import unittest

import pytest

from app.vod_review_jobs import (
    VodReviewJobError,
    claim_next_vod_review_job,
    clear_vod_review_job_store,
    get_vod_review_job,
    mark_vod_review_job_ready,
    request_vod_review_job,
    update_vod_review_job_progress,
)

pytestmark = pytest.mark.layer_3a


def _request(
    match_id: str = "EUW1_1",
    *,
    evidence: bool = False,
    duration_s: float | None = None,
) -> dict[str, object]:
    return request_vod_review_job(
        riot_match_id=match_id,
        subject_puuid="subject-puuid",
        subject_champion="Riven",
        platform_route="euw1",
        evidence_already_stored=evidence,
        expected_game_duration_s=duration_s,
    )


class VodReviewJobStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        clear_vod_review_job_store()

    def test_request_creates_requested_job(self) -> None:
        job = _request()
        self.assertEqual(job["status"], "requested")
        self.assertEqual(job["subject_champion"], "Riven")
        self.assertEqual(job["platform_route"], "euw1")
        stored = get_vod_review_job("EUW1_1", "subject-puuid")
        assert stored is not None
        self.assertEqual(stored["status"], "requested")

    def test_request_with_stored_evidence_is_ready_immediately(self) -> None:
        job = _request(evidence=True)
        self.assertEqual(job["status"], "ready")

    def test_request_carries_expected_duration_to_the_claimed_job(self) -> None:
        job = _request(duration_s=1812.0)
        self.assertEqual(job["expected_game_duration_s"], 1812.0)
        claimed = claim_next_vod_review_job("worker-1")
        assert claimed is not None
        self.assertEqual(claimed["expected_game_duration_s"], 1812.0)

    def test_rerequest_backfills_missing_expected_duration(self) -> None:
        job = _request()
        self.assertIsNone(job["expected_game_duration_s"])
        updated = _request(duration_s=1500.0)
        self.assertEqual(updated["expected_game_duration_s"], 1500.0)
        # A later re-request without a duration keeps the stored one.
        kept = _request()
        self.assertEqual(kept["expected_game_duration_s"], 1500.0)

    def test_request_is_idempotent_and_rearms_failures(self) -> None:
        _request()
        claim_next_vod_review_job("worker-1")
        update_vod_review_job_progress(
            riot_match_id="EUW1_1",
            subject_puuid="subject-puuid",
            status="failed",
            failure_code="replay_unavailable",
        )
        rearmed = _request()
        self.assertEqual(rearmed["status"], "requested")
        self.assertIsNone(rearmed["failure_code"])

    def test_claim_hands_out_oldest_requested_job_once(self) -> None:
        _request("EUW1_1")
        _request("EUW1_2")
        first = claim_next_vod_review_job("worker-1")
        assert first is not None
        self.assertEqual(first["riot_match_id"], "EUW1_1")
        self.assertEqual(first["status"], "claimed")
        second = claim_next_vod_review_job("worker-1")
        assert second is not None
        self.assertEqual(second["riot_match_id"], "EUW1_2")
        self.assertIsNone(claim_next_vod_review_job("worker-1"))

    def test_progress_updates_merge_and_validate(self) -> None:
        _request()
        job = update_vod_review_job_progress(
            riot_match_id="EUW1_1",
            subject_puuid="subject-puuid",
            status="capturing",
            detail="capturing frames",
            progress={"frames_captured": 40, "game_time_s": 320.0},
        )
        self.assertEqual(job["status"], "capturing")
        self.assertEqual(job["progress"]["frames_captured"], 40)
        job = update_vod_review_job_progress(
            riot_match_id="EUW1_1",
            subject_puuid="subject-puuid",
            status="analyzing",
            progress={"frames_analyzed": 12, "frames_total": 203},
        )
        # Progress merges instead of replacing so earlier counters survive.
        self.assertEqual(job["progress"]["frames_captured"], 40)
        self.assertEqual(job["progress"]["frames_total"], 203)
        with self.assertRaises(VodReviewJobError):
            update_vod_review_job_progress(
                riot_match_id="EUW1_1",
                subject_puuid="subject-puuid",
                status="not-a-status",
            )
        with self.assertRaises(VodReviewJobError):
            update_vod_review_job_progress(
                riot_match_id="EUW1_1",
                subject_puuid="subject-puuid",
                status="failed",
            )

    def test_mark_ready_flips_tracked_job(self) -> None:
        _request()
        mark_vod_review_job_ready("EUW1_1", "subject-puuid")
        job = get_vod_review_job("EUW1_1", "subject-puuid")
        assert job is not None
        self.assertEqual(job["status"], "ready")
        # No-op without a tracked job.
        mark_vod_review_job_ready("EUW1_untracked", "subject-puuid")


class VodReviewEndpointTests(unittest.TestCase):
    def setUp(self) -> None:
        clear_vod_review_job_store()
        from app.vod_observations import clear_vod_observation_store

        clear_vod_observation_store()

    def _client(self):
        from fastapi.testclient import TestClient

        from app.main import app

        return TestClient(app)

    @property
    def _headers(self) -> dict[str, str]:
        return {"X-Tenant-Id": "tenant-1", "X-User-Id": "user-1"}

    def test_request_claim_progress_status_round_trip(self) -> None:
        client = self._client()
        requested = client.post(
            "/vod-review/requests",
            headers=self._headers,
            json={
                "riot_match_id": "EUW1_9",
                "subject_puuid": "subject-puuid",
                "subject_champion": "Riven",
                "platform_route": "euw1",
                "expected_game_duration_s": 1745,
            },
        )
        self.assertEqual(requested.status_code, 202)
        self.assertEqual(requested.json()["job"]["status"], "requested")
        self.assertEqual(requested.json()["job"]["expected_game_duration_s"], 1745)
        self.assertFalse(requested.json()["evidence_ready"])

        claimed = client.post(
            "/vod-review/claims",
            headers=self._headers,
            json={"worker_id": "mac-worker-1"},
        )
        self.assertEqual(claimed.status_code, 202)
        self.assertEqual(claimed.json()["job"]["riot_match_id"], "EUW1_9")

        progress = client.post(
            "/vod-review/progress",
            headers=self._headers,
            json={
                "riot_match_id": "EUW1_9",
                "subject_puuid": "subject-puuid",
                "status": "capturing",
                "detail": "capturing frames at 8x replay speed",
                "progress": {"frames_captured": 10, "speed_x": 7.8, "eta_s": 145},
            },
        )
        self.assertEqual(progress.status_code, 202)

        status_response = client.get(
            "/vod-review/status",
            headers=self._headers,
            params={"riot_match_id": "EUW1_9", "subject_puuid": "subject-puuid"},
        )
        self.assertEqual(status_response.status_code, 200)
        body = status_response.json()
        self.assertEqual(body["job"]["status"], "capturing")
        self.assertEqual(body["job"]["progress"]["speed_x"], 7.8)
        self.assertEqual(body["job"]["progress"]["eta_s"], 145)
        self.assertFalse(body["evidence_ready"])

    def test_evidence_ingest_marks_job_ready(self) -> None:
        client = self._client()
        client.post(
            "/vod-review/requests",
            headers=self._headers,
            json={
                "riot_match_id": "EUW1_10",
                "subject_puuid": "subject-puuid",
                "subject_champion": "Riven",
                "platform_route": "euw1",
            },
        )
        evidence = {
            "vod_schema_version": "vod-observation-evidence-v1",
            "riot_match_id": "EUW1_10",
            "subject_puuid": "subject-puuid",
            "subject_champion": "Riven",
            "frame_observations": [
                {"game_s": 62.0, "observations": [], "minimap_read": ""}
            ],
        }
        ingest = client.post(
            "/vod-replay/vod-observation-evidence",
            headers=self._headers,
            json={"evidence": evidence},
        )
        self.assertEqual(ingest.status_code, 202)
        status_response = client.get(
            "/vod-review/status",
            headers=self._headers,
            params={"riot_match_id": "EUW1_10", "subject_puuid": "subject-puuid"},
        )
        body = status_response.json()
        self.assertEqual(body["job"]["status"], "ready")
        self.assertTrue(body["evidence_ready"])

    def test_progress_for_unknown_job_is_404(self) -> None:
        client = self._client()
        response = client.post(
            "/vod-review/progress",
            headers=self._headers,
            json={
                "riot_match_id": "EUW1_none",
                "subject_puuid": "subject-puuid",
                "status": "capturing",
            },
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json()["detail"]["error_code"], "vod_review_job_not_found"
        )


class ReportDepthTests(unittest.TestCase):
    def setUp(self) -> None:
        clear_vod_review_job_store()
        from app.vod_observations import clear_vod_observation_store

        clear_vod_observation_store()

    def _report_request_body(self, depth: str) -> dict[str, object]:
        from tests.unit.test_l2_timeline_candidate_claims import (
            match_detail_payload,
            timeline_payload,
        )

        return {
            "match_detail_payload": match_detail_payload(),
            "timeline_payload": timeline_payload(),
            "platform_route": "na1",
            "subject_puuid": "subject-puuid",
            "source_session_id": "depth-test-session",
            "source_session_state": "post_game_eligible",
            "manual_lookup_session_id": "manual-depth-test",
            "synthesis_mode": "deterministic",
            "analysis_depth": depth,
        }

    def _evidence(self, riot_match_id: str) -> dict[str, object]:
        return {
            "vod_schema_version": "vod-observation-evidence-v1",
            "riot_match_id": riot_match_id,
            "subject_puuid": "subject-puuid",
            "subject_champion": "Ezreal",
            "frame_observations": [
                {
                    "game_s": 625.0,
                    "hud_clock": "10:25",
                    "subject_on_screen": True,
                    "minimap_read": "Enemy icons cluster mid.",
                    "observations": [
                        {
                            "category": "positioning",
                            "claim": "Ezreal stands past his own wave alone.",
                            "visible_basis": "subject ahead of minion line",
                            "confidence": 0.9,
                        }
                    ],
                }
            ],
        }

    def _riot_match_id(self) -> str:
        from tests.unit.test_l2_timeline_candidate_claims import match_detail_payload

        return str(match_detail_payload()["metadata"]["matchId"])

    def test_deep_without_evidence_is_409_with_job_pointer(self) -> None:
        from fastapi.testclient import TestClient

        from app.main import app

        client = TestClient(app)
        response = client.post(
            "/riot/timeline-coach-card-reports",
            headers={"X-Tenant-Id": "tenant-1", "X-User-Id": "user-1"},
            json=self._report_request_body("deep"),
        )
        self.assertEqual(response.status_code, 409)
        detail = response.json()["detail"]
        self.assertEqual(detail["error_code"], "vod_evidence_missing")
        self.assertIn("vod_review_job", detail)

    def test_general_excludes_vod_facts_even_when_evidence_exists(self) -> None:
        from fastapi.testclient import TestClient

        from app.main import app

        client = TestClient(app)
        headers = {"X-Tenant-Id": "tenant-1", "X-User-Id": "user-1"}
        client.post(
            "/vod-replay/vod-observation-evidence",
            headers=headers,
            json={"evidence": self._evidence(self._riot_match_id())},
        )
        response = client.post(
            "/riot/timeline-coach-card-reports",
            headers=headers,
            json=self._report_request_body("general"),
        )
        self.assertEqual(response.status_code, 202)
        body = response.json()
        self.assertEqual(body["analysis_depth"], "general")
        self.assertFalse(body["vod_evidence_used"])
        notebook = body["player_match_report"]["report_payload"]["minute_notebook"]
        vod_facts = [
            fact
            for minute in notebook["minutes"]
            for fact in minute["facts"]
            if fact.get("basis") == "vod_frame"
        ]
        self.assertEqual(vod_facts, [])

    def test_deep_with_evidence_merges_vod_facts(self) -> None:
        from fastapi.testclient import TestClient

        from app.main import app

        client = TestClient(app)
        headers = {"X-Tenant-Id": "tenant-1", "X-User-Id": "user-1"}
        client.post(
            "/vod-replay/vod-observation-evidence",
            headers=headers,
            json={"evidence": self._evidence(self._riot_match_id())},
        )
        response = client.post(
            "/riot/timeline-coach-card-reports",
            headers=headers,
            json=self._report_request_body("deep"),
        )
        self.assertEqual(response.status_code, 202)
        body = response.json()
        self.assertEqual(body["analysis_depth"], "deep")
        self.assertTrue(body["vod_evidence_used"])
        notebook = body["player_match_report"]["report_payload"]["minute_notebook"]
        vod_facts = [
            fact
            for minute in notebook["minutes"]
            for fact in minute["facts"]
            if fact.get("basis") == "vod_frame"
        ]
        self.assertGreaterEqual(len(vod_facts), 1)


if __name__ == "__main__":
    unittest.main()
