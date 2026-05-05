import pytest

from app.replay_contract import resolve_vod_analysis_review_unit

pytestmark = pytest.mark.layer_3a


def expect_equal(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"expected {expected!r}, got {actual!r}")


def expect_true(value: object, message: str) -> None:
    if value is not True:
        raise AssertionError(message)


def expect_false(value: object, message: str) -> None:
    if value is not False:
        raise AssertionError(message)


def test_partial_result_requires_acceptance_before_review_unit_consumption__T_L3A_CT_018() -> None:
    resolution = resolve_vod_analysis_review_unit(
        status="quality_checking",
        completed_partial=True,
        limited_data=False,
        usable_review=True,
        current_review_unit_state="held",
    )

    expect_equal(resolution.next_status, "awaiting_user_acceptance_for_partial")
    expect_true(resolution.completed_partial, "partial coverage must stay explicit")
    expect_false(resolution.limited_data, "partial coverage must not imply limited data")
    expect_true(resolution.user_acceptance_required, "partial reviews need user acceptance")
    expect_false(
        resolution.publication_allowed, "partial reviews must not publish before acceptance"
    )
    expect_false(
        resolution.credit_consumption_allowed,
        "partial reviews must not consume a review unit before acceptance",
    )
    expect_equal(resolution.review_unit_state, "held")
    expect_equal(resolution.review_unit_action, "hold_until_user_accepts_partial")
    expect_equal(
        resolution.next_actions,
        (
            "accept_partial_result",
            "retry",
            "upload_fallback_video",
            "continue_timeline_only",
            "release_review_unit",
        ),
    )


def test_limited_data_requires_acceptance_without_completed_partial__T_L3A_CT_018() -> None:
    resolution = resolve_vod_analysis_review_unit(
        status="quality_checking",
        completed_partial=False,
        limited_data=True,
        usable_review=True,
        current_review_unit_state="held",
    )

    expect_equal(resolution.next_status, "awaiting_user_acceptance_for_partial")
    expect_false(resolution.completed_partial, "limited data must not imply failed windows")
    expect_true(resolution.limited_data, "weak evidence must stay explicit")
    expect_true(resolution.user_acceptance_required, "limited data reviews need acceptance")
    expect_false(
        resolution.credit_consumption_allowed,
        "limited data reviews must not consume before acceptance",
    )


def test_partial_plus_limited_consumes_only_after_user_acceptance__T_L3A_CT_018() -> None:
    pending = resolve_vod_analysis_review_unit(
        status="awaiting_user_acceptance_for_partial",
        completed_partial=True,
        limited_data=True,
        usable_review=True,
        current_review_unit_state="held",
    )
    accepted = resolve_vod_analysis_review_unit(
        status="awaiting_user_acceptance_for_partial",
        completed_partial=True,
        limited_data=True,
        usable_review=True,
        user_accepted_partial=True,
        current_review_unit_state="held",
    )

    expect_true(pending.user_acceptance_required, "partial limited review starts pending")
    expect_false(pending.publication_allowed, "pending partial limited review cannot publish")
    expect_false(
        pending.credit_consumption_allowed, "pending partial limited review cannot consume"
    )
    expect_equal(accepted.next_status, "publishing")
    expect_true(accepted.publication_allowed, "accepted partial limited review may publish")
    expect_true(accepted.credit_consumption_allowed, "accepted partial limited review may consume")
    expect_equal(accepted.review_unit_state, "consumed")
    expect_equal(accepted.review_unit_action, "consume_review_unit")


def test_no_usable_review_restores_review_unit_and_blocks_publication__T_L3A_CT_018() -> None:
    resolution = resolve_vod_analysis_review_unit(
        status="quality_checking",
        completed_partial=True,
        limited_data=True,
        usable_review=False,
        current_review_unit_state="held",
    )

    expect_equal(resolution.next_status, "needs_more_context")
    expect_false(resolution.publication_allowed, "no-usable-review outcome cannot publish")
    expect_false(
        resolution.credit_consumption_allowed,
        "no-usable-review outcome cannot consume review units",
    )
    expect_equal(resolution.review_unit_state, "released")
    expect_equal(resolution.review_unit_action, "restore_review_unit")
    expect_equal(
        resolution.next_actions,
        ("retry", "upload_fallback_video", "continue_timeline_only"),
    )


def test_private_beta_usage_records_without_credit_consumption__T_L3A_CT_018() -> None:
    resolution = resolve_vod_analysis_review_unit(
        status="awaiting_user_acceptance_for_partial",
        completed_partial=True,
        usable_review=True,
        user_accepted_partial=True,
        current_review_unit_state="not_required_private_beta",
    )

    expect_equal(resolution.next_status, "publishing")
    expect_true(resolution.publication_allowed, "accepted private-beta partial can publish")
    expect_false(
        resolution.credit_consumption_allowed,
        "private beta must not pretend to consume paid credits",
    )
    expect_equal(resolution.review_unit_state, "not_required_private_beta")
    expect_equal(resolution.review_unit_action, "record_private_beta_usage_without_consumption")


@pytest.mark.layer_3b
def test_technical_render_failure_restores_review_unit_without_publication__T_L3B_CT_009() -> None:
    resolution = resolve_vod_analysis_review_unit(
        status="failed_final",
        usable_review=False,
        current_review_unit_state="held",
    )

    expect_equal(resolution.next_status, "failed_final")
    expect_false(resolution.publication_allowed, "technical failures must not publish")
    expect_false(
        resolution.credit_consumption_allowed,
        "technical failures must not consume paid credits or review units",
    )
    expect_equal(resolution.review_unit_state, "released")
    expect_equal(resolution.review_unit_action, "restore_review_unit")
    expect_equal(
        resolution.next_actions,
        ("retry", "upload_fallback_video", "continue_timeline_only"),
    )
