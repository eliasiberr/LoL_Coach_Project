import unittest
from typing import Any, cast

from fastapi import HTTPException

from app.active_match_lockout import (
    COACHING_CAPABLE_OPERATIONS,
    POST_GAME_RETRIEVABLE_STATES,
    ActiveMatchLockoutError,
    PostGameEligibleState,
    assert_post_game_source_session,
    build_post_game_retrieval_filters,
    is_operational_capture_status_allowed,
    post_game_http_exception,
)


class TestActiveMatchLockout(unittest.TestCase):
    def test_coaching_operations_fail_closed_for_active_or_unfinalized_sessions(self) -> None:
        blocked_states = ("created", "ingesting", "unfinalized")

        for state in blocked_states:
            for operation in COACHING_CAPABLE_OPERATIONS:
                with self.subTest(state=state, operation=operation):
                    with self.assertRaises(ActiveMatchLockoutError) as exc_info:
                        assert_post_game_source_session(state, operation=operation)

                    violation = exc_info.exception.violation

                    self.assertEqual(violation.error_code, "not_yet_post_game")
                    self.assertEqual(violation.blocked_operation, operation)
                    self.assertEqual(violation.source_session_state, state)
                    self.assertEqual(violation.as_quality_check_row()["status"], "blocked")

    def test_post_game_retrievable_states_are_the_only_allowed_states(self) -> None:
        for state in POST_GAME_RETRIEVABLE_STATES:
            with self.subTest(state=state):
                allowed = assert_post_game_source_session(state, operation="chat_retrieval")

                self.assertEqual(allowed, state)

    def test_retrieval_filters_exclude_active_and_unfinalized_source_sessions(self) -> None:
        filters = build_post_game_retrieval_filters()
        source_session_states = cast(
            tuple[PostGameEligibleState, ...],
            filters["source_session_states"],
        )

        self.assertEqual(source_session_states, ("post_game_eligible", "processing", "published"))
        self.assertTrue(filters["exclude_active_or_unfinalized"])
        self.assertNotIn("created", source_session_states)
        self.assertNotIn("ingesting", source_session_states)
        self.assertNotIn("unfinalized", source_session_states)

    def test_only_operational_capture_status_is_allowed_during_active_capture(self) -> None:
        self.assertTrue(is_operational_capture_status_allowed("capturing_in_game"))
        self.assertTrue(is_operational_capture_status_allowed("active"))
        self.assertFalse(is_operational_capture_status_allowed("post_game_eligible"))

    def test_http_exception_uses_not_yet_post_game_error_code(self) -> None:
        with self.assertRaises(ActiveMatchLockoutError) as exc_info:
            assert_post_game_source_session("created", operation="report_generation")

        http_exc = post_game_http_exception(exc_info.exception)
        detail = cast(dict[str, Any], http_exc.detail)

        self.assertIsInstance(http_exc, HTTPException)
        self.assertEqual(http_exc.status_code, 409)
        self.assertEqual(detail["error_code"], "not_yet_post_game")
