import unittest
from typing import cast

from workers.active_match_lockout import (
    WORKER_COACHING_JOB_KINDS,
    WORKER_POST_GAME_RETRIEVABLE_STATES,
    WorkerActiveMatchLockoutError,
    WorkerPostGameEligibleState,
    assert_worker_post_game_job,
    build_worker_post_game_retrieval_filters,
    worker_can_claim_job,
)


class TestWorkerActiveMatchLockout(unittest.TestCase):
    def test_worker_does_not_claim_active_or_unfinalized_jobs(self) -> None:
        blocked_states = ("created", "ingesting", "unfinalized")

        for state in blocked_states:
            for job_kind in WORKER_COACHING_JOB_KINDS:
                payload = {"source_session_state": state, "job_kind": job_kind}
                with self.subTest(state=state, job_kind=job_kind):
                    self.assertFalse(worker_can_claim_job(payload))

                    with self.assertRaises(WorkerActiveMatchLockoutError) as exc_info:
                        assert_worker_post_game_job(payload)

                    violation = exc_info.exception.violation

                    self.assertEqual(violation.error_code, "not_yet_post_game")
                    self.assertEqual(violation.blocked_job_kind, job_kind)
                    self.assertEqual(violation.source_session_state, state)
                    self.assertEqual(violation.as_quality_check_row()["status"], "blocked")

    def test_worker_claims_only_post_game_jobs(self) -> None:
        for state in WORKER_POST_GAME_RETRIEVABLE_STATES:
            payload = {"source_session_state": state, "job_kind": "chat_retrieval"}
            with self.subTest(state=state):
                allowed = assert_worker_post_game_job(payload)

                self.assertTrue(worker_can_claim_job(payload))
                self.assertEqual(allowed, state)

    def test_worker_retrieval_filters_exclude_active_sessions(self) -> None:
        filters = build_worker_post_game_retrieval_filters()
        source_session_states = cast(
            tuple[WorkerPostGameEligibleState, ...],
            filters["source_session_states"],
        )

        self.assertEqual(source_session_states, ("post_game_eligible", "processing", "published"))
        self.assertTrue(filters["exclude_active_or_unfinalized"])
        self.assertNotIn("created", source_session_states)
        self.assertNotIn("ingesting", source_session_states)
        self.assertNotIn("unfinalized", source_session_states)
