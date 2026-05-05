import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.review_window_selection import (
    MAX_REVIEW_WINDOW_CANDIDATES,
    ReviewWindowCandidate,
    ReviewWindowSelectionContractError,
    select_review_window_for_vod_processing,
)
from app.tenant import require_tenant_scope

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


def review_window_candidate(
    review_window_id: str,
    *,
    tenant_id: str = "tenant-a",
    user_id: str = "user-a",
    source_session_id: str = "source-session-1",
    start_ms: int = 1_100_000,
    end_ms: int = 1_145_000,
    priority: int = 80,
    support_label: str = "timeline_supported",
) -> ReviewWindowCandidate:
    candidate_end_ms = end_ms if end_ms > start_ms else start_ms + 45_000
    return ReviewWindowCandidate(
        review_window_id=review_window_id,
        tenant_id=tenant_id,
        user_id=user_id,
        source_session_id=source_session_id,
        match_id="NA1_1234567890",
        start_ms=start_ms,
        end_ms=candidate_end_ms,
        selection_reason="Dragon setup after support reset.",
        support_label=support_label,
        evidence_scope="riot_timeline",
        primary_evidence_item_id=f"evidence-{review_window_id}",
        priority=priority,
    )


def review_window_candidate_payload(
    review_window_id: str,
    *,
    tenant_id: str = "tenant-a",
    user_id: str = "user-a",
    source_session_id: str = "source-session-1",
    start_ms: int = 1_100_000,
    end_ms: int = 1_145_000,
    priority: int = 80,
) -> dict[str, object]:
    return {
        "review_window_id": review_window_id,
        "tenant_id": tenant_id,
        "user_id": user_id,
        "source_session_id": source_session_id,
        "match_id": "NA1_1234567890",
        "start_ms": start_ms,
        "end_ms": end_ms,
        "selection_reason": "Dragon setup after support reset.",
        "support_label": "timeline_supported",
        "evidence_scope": "riot_timeline",
        "primary_evidence_item_id": f"evidence-{review_window_id}",
        "priority": priority,
        "status": "candidate",
    }


def test_review_window_selection_picks_one_ranked_candidate__T_L3A_UX_042() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")

    selection = select_review_window_for_vod_processing(
        scope=scope,
        source_session_id="source-session-1",
        source_session_state="processing",
        candidates=(
            review_window_candidate("review-window-reset", start_ms=900_000, priority=30),
            review_window_candidate("review-window-dragon", start_ms=1_100_000, priority=90),
            review_window_candidate("review-window-farm", start_ms=1_350_000, priority=40),
        ),
    )

    expect_equal(selection.review_scope, "selected_window")
    expect_equal(selection.selected_review_window_id, "review-window-dragon")
    expect_equal(selection.selection_source.value, "system_recommended")
    expect_equal(selection.candidate_count, 3)
    expect_equal(selection.max_candidate_count, MAX_REVIEW_WINDOW_CANDIDATES)
    expect_equal(selection.render_window_count, 1)
    expect_false(
        selection.full_game_rendering_allowed,
        "review-window selection must not permit full-game rendering",
    )
    expect_false(selection.native_capture_allowed, "review-window selection must not permit native")
    expect_false(selection.secrets_exposed, "selection contract must not expose secrets")
    expect_true(selection.post_game_only, "selection contract must stay post-game only")


def test_review_window_selection_allows_user_candidate_choice__T_L3A_UX_042() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")

    selection = select_review_window_for_vod_processing(
        scope=scope,
        source_session_id="source-session-1",
        source_session_state="published",
        candidates=(
            review_window_candidate("review-window-dragon", priority=90),
            review_window_candidate("review-window-reset", start_ms=900_000, priority=30),
        ),
        requested_review_window_id="review-window-reset",
    )

    expect_equal(selection.selected_review_window_id, "review-window-reset")
    expect_equal(selection.selection_source.value, "user_selected_from_candidate_set")
    expect_equal(selection.render_window_count, 1)


def test_review_window_selection_rejects_full_game_and_active_sessions__T_L3A_UX_042() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")

    with pytest.raises(ReviewWindowSelectionContractError) as full_game_error:
        select_review_window_for_vod_processing(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="post_game_eligible",
            candidates=(review_window_candidate("review-window-dragon"),),
            full_game_rendering_requested=True,
        )
    expect_equal(full_game_error.value.error_code, "full_game_rendering_forbidden")

    with pytest.raises(ReviewWindowSelectionContractError) as active_source_error:
        select_review_window_for_vod_processing(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="unfinalized",
            candidates=(review_window_candidate("review-window-dragon"),),
        )
    expect_equal(active_source_error.value.error_code, "not_yet_post_game")


def test_review_window_selection_requires_tenant_filtered_candidates__T_L3A_UX_042() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")

    with pytest.raises(ReviewWindowSelectionContractError) as scope_error:
        select_review_window_for_vod_processing(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="post_game_eligible",
            candidates=(
                review_window_candidate(
                    "review-window-cross-tenant",
                    tenant_id="tenant-b",
                ),
            ),
        )

    expect_equal(scope_error.value.error_code, "candidate_scope_violation")


def test_review_window_selection_api_returns_single_window_contract__T_L3A_UX_042() -> None:
    response = TestClient(app).post(
        "/vod-replay/review-window-selections",
        headers={"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"},
        json={
            "source_session_id": "source-session-1",
            "source_session_state": "post_game_eligible",
            "candidates": [
                review_window_candidate_payload("review-window-reset", priority=30),
                review_window_candidate_payload("review-window-dragon", priority=90),
            ],
            "requested_review_window_id": "review-window-reset",
            "requested_review_scope": "selected_window",
        },
    )

    expect_equal(response.status_code, 202)
    payload = response.json()
    expect_equal(payload["status"], "review_window_selection_created")
    expect_equal(payload["layer"], "L3A")
    expect_equal(payload["tenant_id"], "tenant-a")
    expect_equal(payload["user_id"], "user-a")
    expect_equal(payload["selected_review_window_id"], "review-window-reset")
    expect_equal(payload["selection_source"], "user_selected_from_candidate_set")
    expect_equal(payload["review_scope"], "selected_window")
    expect_equal(payload["candidate_count"], 2)
    expect_equal(payload["render_window_count"], 1)
    expect_false(payload["full_game_rendering_allowed"], "API must not permit full-game rendering")
    expect_false(payload["native_capture_allowed"], "API must not permit native capture")
    expect_false(payload["secrets_exposed"], "API must not expose secrets")
    expect_equal(payload["forbidden_surfaces_enabled"], [])
    if "RIOT_API_KEY" in response.text or "SUPABASE_SERVICE_ROLE_KEY" in response.text:
        raise AssertionError("review-window selection response must not leak provider secret names")


def test_review_window_selection_api_rejects_cross_user_candidate__T_L3A_UX_042() -> None:
    response = TestClient(app).post(
        "/vod-replay/review-window-selections",
        headers={"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"},
        json={
            "source_session_id": "source-session-1",
            "source_session_state": "post_game_eligible",
            "candidates": [
                review_window_candidate_payload("review-window-cross-user", user_id="user-b")
            ],
            "requested_review_scope": "selected_window",
        },
    )

    expect_equal(response.status_code, 409)
    expect_equal(response.json()["detail"]["error_code"], "candidate_scope_violation")
