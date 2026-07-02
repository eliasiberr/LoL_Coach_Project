import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.review_window_selection import (
    MAX_REVIEW_WINDOW_CANDIDATES,
    ReviewWindowCandidate,
    ReviewWindowSelectionContractError,
    evaluate_review_window_evidence_compatibility,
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
    role: str = "support",
    rank_band: str = "gold_platinum_emerald",
    coaching_depth: str = "moderate_role_pattern_specificity",
    role_taxonomy_key: str = "support_vision_denial_objective_ward_timing",
    habit_pattern_key: str = "support_setup_vision_before_objective",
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
        role=role,
        rank_band=rank_band,
        rank_context_source="test_fixture",
        coaching_depth=coaching_depth,
        role_taxonomy_key=role_taxonomy_key,
        habit_pattern_key=habit_pattern_key,
        source_requirements=(
            evaluate_review_window_evidence_compatibility("objective_setup", "replay_world_vod"),
            evaluate_review_window_evidence_compatibility(
                "camera_map_awareness", "replay_world_vod"
            ),
        ),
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
    role: str = "support",
    rank_band: str = "gold_platinum_emerald",
    coaching_depth: str = "moderate_role_pattern_specificity",
    role_taxonomy_key: str = "support_vision_denial_objective_ward_timing",
    habit_pattern_key: str = "support_setup_vision_before_objective",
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
        "role": role,
        "rank_band": rank_band,
        "rank_context_source": "test_fixture",
        "coaching_depth": coaching_depth,
        "role_taxonomy_key": role_taxonomy_key,
        "habit_pattern_key": habit_pattern_key,
        "source_requirements": [
            {"claim_class": "objective_setup", "evidence_scope": "replay_world_vod"},
            {"claim_class": "camera_map_awareness", "evidence_scope": "replay_world_vod"},
        ],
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
    expect_equal(selection.role, "support")
    expect_equal(selection.rank_band, "gold_platinum_emerald")
    expect_equal(selection.rank_context_source, "test_fixture")
    expect_equal(selection.coaching_depth, "moderate_role_pattern_specificity")
    expect_equal(selection.role_taxonomy_key, "support_vision_denial_objective_ward_timing")
    expect_equal(selection.habit_pattern_key, "support_setup_vision_before_objective")
    expect_equal(selection.selected_candidate.role, "support")
    expect_equal(selection.selected_candidate.source_requirements[0].claim_class, "objective_setup")
    expect_true(
        selection.selected_candidate.source_requirements[0].compatible,
        "replay-world VOD should support visible objective setup inside the selected window",
    )
    expect_false(
        selection.selected_candidate.source_requirements[1].compatible,
        "replay-world VOD must not satisfy player-POV camera/map awareness claims",
    )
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
    expect_equal(payload["role"], "support")
    expect_equal(payload["rank_band"], "gold_platinum_emerald")
    expect_equal(payload["rank_context_source"], "test_fixture")
    expect_equal(payload["coaching_depth"], "moderate_role_pattern_specificity")
    expect_equal(payload["role_taxonomy_key"], "support_vision_denial_objective_ward_timing")
    expect_equal(payload["habit_pattern_key"], "support_setup_vision_before_objective")
    expect_equal(
        payload["selected_candidate"]["source_requirements"][0]["claim_class"], "objective_setup"
    )
    expect_true(
        payload["selected_candidate"]["source_requirements"][0]["compatible"],
        "API response should preserve compatible replay-world game-world claim requirements",
    )
    expect_false(
        payload["selected_candidate"]["source_requirements"][1]["compatible"],
        "API response must keep player-POV-only claim classes incompatible with replay-world VOD",
    )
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


def test_review_window_selection_requires_role_rank_depth_metadata() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")

    with pytest.raises(ReviewWindowSelectionContractError) as role_error:
        select_review_window_for_vod_processing(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="post_game_eligible",
            candidates=(review_window_candidate("review-window-dragon", role="bot"),),
        )
    expect_equal(role_error.value.error_code, "candidate_role_invalid")

    with pytest.raises(ReviewWindowSelectionContractError) as depth_error:
        select_review_window_for_vod_processing(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="post_game_eligible",
            candidates=(
                review_window_candidate(
                    "review-window-dragon",
                    rank_band="diamond_master",
                    coaching_depth="single_fundamental_plain_language",
                ),
            ),
        )
    expect_equal(depth_error.value.error_code, "candidate_coaching_depth_mismatch")

    with pytest.raises(ReviewWindowSelectionContractError) as taxonomy_error:
        select_review_window_for_vod_processing(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="post_game_eligible",
            candidates=(
                review_window_candidate(
                    "review-window-dragon",
                    role_taxonomy_key="adc_teamfight_spacing_damage_window",
                ),
            ),
        )
    expect_equal(taxonomy_error.value.error_code, "candidate_role_taxonomy_mismatch")


def test_review_window_selection_carries_taxonomy_for_all_roles_without_extra_windows() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")
    role_cases = (
        (
            "top",
            "top_side_lane_pressure_objective_timing",
            "top_reset_or_hover_before_objective",
        ),
        (
            "jungle",
            "jungle_objective_crossmap_farm_tradeoff",
            "jungle_reset_before_spawn_timer",
        ),
        ("mid", "mid_wave_priority_crash_roam_or_hold", "mid_push_or_reset_before_roam"),
        ("adc", "adc_farm_retention_cs_reset_item_spike", "adc_reset_before_objective"),
        (
            "support",
            "support_vision_denial_objective_ward_timing",
            "support_setup_vision_before_objective",
        ),
    )

    for role, taxonomy_key, habit_key in role_cases:
        selection = select_review_window_for_vod_processing(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="post_game_eligible",
            candidates=(
                review_window_candidate(
                    f"review-window-{role}",
                    role=role,
                    role_taxonomy_key=taxonomy_key,
                    habit_pattern_key=habit_key,
                ),
            ),
        )

        expect_equal(selection.role, role)
        expect_equal(selection.render_window_count, 1)
        expect_false(
            selection.full_game_rendering_allowed,
            "role-specific selected-window ranking must not open full-game rendering",
        )
        expect_false(
            selection.native_capture_allowed,
            "role-specific selected-window ranking must not require native capture",
        )


def test_review_window_evidence_compatibility_preserves_replay_world_boundary() -> None:
    replay_world_supported_classes = (
        "visible_game_world_state",
        "visible_action_timing",
        "champion_positions",
        "fight_flow",
        "wave_state",
        "spacing",
        "cooldown_trading",
        "target_selection",
        "fight_entry",
        "mechanical_execution",
        "objective_setup",
        "visible_cooldown_usage",
        "visible_target_selection",
    )
    player_pov_only_classes = (
        "camera_map_awareness",
        "camera_position",
        "cursor_attention",
        "screen_attention",
        "cursor_visible_mechanics",
        "missed_screen_information",
        "original_ui_state",
        "comms",
        "intent",
        "player_pov_mechanics",
    )

    for claim_class in replay_world_supported_classes:
        compatibility = evaluate_review_window_evidence_compatibility(
            claim_class,
            "replay_world_vod",
        )
        expect_true(
            compatibility.compatible,
            f"{claim_class} should be compatible with replay-world selected-window VOD",
        )
        expect_false(
            compatibility.requires_player_pov,
            f"{claim_class} should not require player POV when replay-world VOD is enough",
        )

    for claim_class in player_pov_only_classes:
        replay_world = evaluate_review_window_evidence_compatibility(
            claim_class,
            "replay_world_vod",
        )
        player_pov = evaluate_review_window_evidence_compatibility(
            claim_class,
            "uploaded_player_pov_vod",
        )

        expect_false(
            replay_world.compatible,
            f"{claim_class} must not be compatible with replay-world VOD",
        )
        expect_true(
            replay_world.requires_player_pov,
            f"{claim_class} should require uploaded player-POV evidence",
        )
        expect_true(player_pov.compatible, f"{claim_class} should pass with player POV")

    missing_vod = evaluate_review_window_evidence_compatibility("wave_state", "timeline")
    expect_false(missing_vod.compatible, "timeline-only wave-state claim must stay limited")
    expect_equal(missing_vod.downgraded_support_label, "limited_data")
