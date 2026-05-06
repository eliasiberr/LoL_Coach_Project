import unittest

import pytest

from app.entitlements import (
    Layer35EvidenceGapCTA,
    Layer35LockedPreview,
    layer_3_5_evidence_gap_ctas,
    layer_3_5_locked_previews,
    layer_3_5_public_packaging_gate,
    layer_3_5_review_unit_message,
)

pytestmark = pytest.mark.layer_3_5


class TestLayer35EvidenceGapPackaging(unittest.TestCase):
    def test_state_backed_ctas_cover_timeline_stat_render_and_player_pov_gaps(self) -> None:
        ctas = {cta.gap_key: cta for cta in layer_3_5_evidence_gap_ctas()}

        self.assertEqual(
            {"camera_awareness", "spacing", "target_selection", "wave_state"}, set(ctas)
        )
        self.assertEqual("timeline_supported", ctas["wave_state"].finding_support_label)
        self.assertEqual("stat_inferred", ctas["target_selection"].finding_support_label)
        self.assertEqual("timeline_supported", ctas["spacing"].finding_support_label)
        self.assertEqual("limited_data", ctas["camera_awareness"].finding_support_label)
        self.assertEqual("uploaded_player_pov_vod", ctas["camera_awareness"].required_source)
        self.assertEqual(
            {
                "core_continuity_interest",
                "fallback_video_interest",
                "replay_upload_interest",
                "second_review_interest",
            },
            {cta.analytics_trigger for cta in ctas.values()},
        )
        self.assertTrue(all(cta.visible_to_player for cta in ctas.values()))
        self.assertTrue(
            all(
                cta.public_vod_cta_scope == "selected_window_visual_confirmation_only"
                for cta in ctas.values()
            )
        )
        self.assertTrue(all(not cta.paid_enforcement_active for cta in ctas.values()))
        self.assertTrue(all(not cta.broad_replay_promise_visible for cta in ctas.values()))
        self.assertIn("selected-window visual confirmation", ctas["wave_state"].player_copy)
        self.assertIn("uploaded player-POV evidence", ctas["camera_awareness"].player_copy)

        with self.assertRaises(ValueError):
            Layer35EvidenceGapCTA(
                gap_key="camera_awareness",
                finding_support_label="limited_data",
                player_copy="Replay-world VOD can prove camera awareness",
                required_source="replay_or_uploaded_vod",
                analytics_trigger="core_continuity_interest",
            )

        with self.assertRaises(ValueError):
            Layer35EvidenceGapCTA(
                gap_key="wave_state",
                finding_support_label="timeline_supported",
                player_copy="Add selected-window proof",
                required_source="replay_or_uploaded_vod",
                analytics_trigger="replay_upload_interest",
                broad_replay_promise_visible=True,
            )

    def test_locked_previews_stay_below_complete_card_and_habit_without_paid_gate(self) -> None:
        previews = {preview.preview_key: preview for preview in layer_3_5_locked_previews()}

        self.assertEqual(
            {"controlled_followup", "mistake_continuity", "vod_confirmation"},
            set(previews),
        )
        self.assertTrue(
            all(
                preview.placement_state == "visible_below_complete_card_and_habit"
                for preview in previews.values()
            )
        )
        self.assertTrue(all(not preview.paid_enforcement_active for preview in previews.values()))
        self.assertIn("Selected-window video", previews["vod_confirmation"].player_copy)

        with self.assertRaises(ValueError):
            Layer35LockedPreview(
                preview_key="invalid",
                title="Unlock the real review",
                player_copy="bad copy",
            )

        with self.assertRaises(ValueError):
            Layer35LockedPreview(
                preview_key="invalid",
                title="Premature paid preview",
                player_copy="selected-window proof",
                paid_enforcement_active=True,
            )

    def test_public_packaging_gate_blocks_l5_billing_and_broad_vod_promises(self) -> None:
        gate = layer_3_5_public_packaging_gate()

        self.assertEqual("state_backed_cta", gate.missing_evidence_cta_state)
        self.assertEqual(
            "visible_below_complete_card_and_habit",
            gate.locked_section_preview_state,
        )
        self.assertEqual(
            "success_failure_fallback_limited_data_explained",
            gate.replay_render_state_proof,
        )
        self.assertEqual(
            "selected_window_visual_confirmation_only",
            gate.public_vod_cta_scope,
        )
        self.assertEqual("not_started", gate.billing_enforcement_state)
        self.assertEqual("absent", gate.stripe_checkout_state)
        self.assertEqual("absent", gate.paid_credit_consumption_state)

        with self.assertRaises(ValueError):
            type(gate)(public_vod_cta_scope="state_backed_cta")

        with self.assertRaises(ValueError):
            type(gate)(stripe_checkout_state="state_backed_cta")

    def test_review_unit_message_matches_hold_release_partial_and_fallback_behavior(self) -> None:
        message = layer_3_5_review_unit_message()

        self.assertEqual("private_beta_selected_window_hold", message.state)
        self.assertFalse(message.consumes_real_credit)
        self.assertFalse(message.paid_enforcement_active)
        self.assertIn("selected-window VOD review", message.user_message)
        self.assertIn("release it", message.user_message)
        self.assertIn("usable partial reviews ask", message.user_message)
        self.assertEqual(
            "one_review_unit_can_map_to_one_future_selected_window_vod_credit",
            message.future_credit_mapping,
        )
