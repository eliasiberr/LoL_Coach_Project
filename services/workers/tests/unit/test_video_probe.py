import json
import unittest
from datetime import UTC, datetime

import pytest

from workers.active_match_lockout import WorkerActiveMatchLockoutError
from workers.source_lifecycle import WorkerSourceLifecycleError
from workers.video_probe import (
    FFprobeCommandResult,
    VideoProbeInput,
    VideoProbePolicy,
    VodAssetOrigin,
    build_ffprobe_args,
    probe_vod_asset_metadata,
)

pytestmark = pytest.mark.layer_3a

NOW = datetime(2026, 5, 5, tzinfo=UTC)


def successful_ffprobe_stdout(
    *,
    duration_seconds: str = "44.500000",
    codec_name: str = "h264",
    contains_audio: bool = True,
) -> str:
    streams: list[dict[str, object]] = [
        {
            "codec_type": "video",
            "codec_name": codec_name,
            "width": 1920,
            "height": 1080,
            "avg_frame_rate": "30000/1001",
            "duration": duration_seconds,
        }
    ]
    if contains_audio:
        streams.append({"codec_type": "audio", "codec_name": "aac"})
    return json.dumps(
        {
            "streams": streams,
            "format": {
                "duration": duration_seconds,
                "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
                "bit_rate": "4500000",
            },
        }
    )


def probe_input(
    *,
    asset_origin: VodAssetOrigin = VodAssetOrigin.UPLOADED_PLAYER_POV_VOD,
    source_session_state: str = "processing",
    source_lifecycle_status: str = "published",
    retrieval_allowed: bool = True,
    model_context_allowed: bool = True,
    current_state: str = "checksum_verified",
    byte_size: int = 4_096,
) -> VideoProbeInput:
    return VideoProbeInput(
        tenant_id="tenant-a",
        user_id="user-a",
        source_session_id="source-session-1",
        source_session_state=source_session_state,
        source_object_id="source-object-1",
        source_lifecycle_status=source_lifecycle_status,
        retrieval_allowed=retrieval_allowed,
        model_context_allowed=model_context_allowed,
        vod_asset_id="vod-asset-1",
        storage_object_id="storage-object-1",
        asset_origin=asset_origin,
        current_state=current_state,
        local_file_path="/private/vod-assets/review-window.mp4",
        content_type="video/mp4",
        byte_size=byte_size,
        checksum_sha256="a" * 64,
    )


class TestVideoProbe(unittest.TestCase):
    def test_ffprobe_args_are_metadata_only_and_local_to_private_asset__T_L3A_IT_040(
        self,
    ) -> None:
        args = build_ffprobe_args("/private/vod-assets/review-window.mp4")

        self.assertEqual(args[0], "ffprobe")
        self.assertIn("-show_format", args)
        self.assertIn("-show_streams", args)
        self.assertEqual(args[-1], "/private/vod-assets/review-window.mp4")
        self.assertNotIn("RIOT_API_KEY", " ".join(args))
        self.assertNotIn("SUPABASE_SERVICE_ROLE_KEY", " ".join(args))

    def test_worker_probes_uploaded_and_rendered_videos_with_same_contract__T_L3A_IT_040(
        self,
    ) -> None:
        calls: list[tuple[str, ...]] = []

        def runner(args: tuple[str, ...], timeout_seconds: int) -> FFprobeCommandResult:
            calls.append(args)
            self.assertEqual(timeout_seconds, 10)
            return FFprobeCommandResult(
                args=args,
                returncode=0,
                stdout=successful_ffprobe_stdout(),
                stderr="",
            )

        for origin in (
            VodAssetOrigin.UPLOADED_PLAYER_POV_VOD,
            VodAssetOrigin.REPLAY_WORLD_VOD,
        ):
            with self.subTest(origin=origin.value):
                result = probe_vod_asset_metadata(
                    probe_input(asset_origin=origin),
                    command_runner=runner,
                    now=NOW,
                )

                self.assertEqual(result.next_state.value, "ready_for_analysis")
                self.assertEqual(result.asset_origin, origin)
                self.assertTrue(result.analysis_allowed)
                self.assertTrue(result.signed_url_allowed)
                self.assertTrue(result.retrieval_allowed)
                self.assertTrue(result.post_game_only)
                self.assertFalse(result.secrets_exposed)
                self.assertFalse(result.audio_processing_allowed)
                self.assertEqual(
                    result.state_transition_anchors,
                    ("ST-§10.0-VA-004", "ST-§10.0-VA-005"),
                )
                self.assertIsNotNone(result.metadata)
                metadata = result.metadata
                if metadata is None:
                    self.fail("successful probes must include parsed video metadata")
                self.assertEqual(metadata.duration_ms, 44_500)
                self.assertEqual(metadata.width_px, 1920)
                self.assertEqual(metadata.height_px, 1080)
                self.assertEqual(metadata.frame_rate, 29.97)
                self.assertEqual(metadata.codec_name, "h264")
                self.assertTrue(metadata.contains_audio)

        self.assertEqual(len(calls), 2)

    def test_worker_blocks_active_source_before_ffprobe__T_L3A_IT_040(self) -> None:
        def runner(_args: tuple[str, ...], _timeout_seconds: int) -> FFprobeCommandResult:
            raise AssertionError("active source sessions must not reach ffprobe")

        with self.assertRaises(WorkerActiveMatchLockoutError) as raised:
            probe_vod_asset_metadata(
                probe_input(source_session_state="unfinalized"),
                command_runner=runner,
                now=NOW,
            )

        self.assertEqual(raised.exception.violation.error_code, "not_yet_post_game")

    def test_worker_blocks_deleted_source_before_ffprobe__T_L3A_IT_040(self) -> None:
        def runner(_args: tuple[str, ...], _timeout_seconds: int) -> FFprobeCommandResult:
            raise AssertionError("deleted sources must not reach ffprobe")

        with self.assertRaises(WorkerSourceLifecycleError) as raised:
            probe_vod_asset_metadata(
                probe_input(
                    source_lifecycle_status="retrieval_disabled",
                    retrieval_allowed=False,
                    model_context_allowed=False,
                ),
                command_runner=runner,
                now=NOW,
            )

        self.assertEqual(raised.exception.violation.error_code, "source_retrieval_disabled")

    def test_ffprobe_failure_marks_probe_failed_without_analysis__T_L3A_IT_040(self) -> None:
        def runner(args: tuple[str, ...], _timeout_seconds: int) -> FFprobeCommandResult:
            return FFprobeCommandResult(
                args=args,
                returncode=1,
                stdout="",
                stderr="moov atom not found",
            )

        result = probe_vod_asset_metadata(
            probe_input(current_state="probing"),
            command_runner=runner,
            now=NOW,
        )

        self.assertEqual(result.next_state.value, "probe_failed")
        self.assertEqual(result.error_code, "ffprobe_failed")
        self.assertEqual(result.failure_reason, "moov atom not found")
        self.assertFalse(result.analysis_allowed)
        self.assertFalse(result.signed_url_allowed)
        self.assertEqual(result.state_transition_anchors, ("ST-§10.0-VA-TERMINAL",))

    def test_duration_limit_marks_invalid_file_before_analysis__T_L3A_IT_040(self) -> None:
        def runner(args: tuple[str, ...], _timeout_seconds: int) -> FFprobeCommandResult:
            return FFprobeCommandResult(
                args=args,
                returncode=0,
                stdout=successful_ffprobe_stdout(duration_seconds="180.000000"),
                stderr="",
            )

        result = probe_vod_asset_metadata(
            probe_input(),
            command_runner=runner,
            policy=VideoProbePolicy(max_duration_ms=160_000),
            now=NOW,
        )

        self.assertEqual(result.next_state.value, "invalid_file")
        self.assertEqual(result.error_code, "video_duration_too_long")
        self.assertFalse(result.analysis_allowed)
        self.assertFalse(result.signed_url_allowed)
        self.assertIsNotNone(result.metadata)

    def test_size_limit_marks_invalid_file_without_running_ffprobe__T_L3A_IT_040(self) -> None:
        def runner(_args: tuple[str, ...], _timeout_seconds: int) -> FFprobeCommandResult:
            raise AssertionError("over-size VOD assets must fail before ffprobe")

        result = probe_vod_asset_metadata(
            probe_input(byte_size=9_999),
            command_runner=runner,
            policy=VideoProbePolicy(max_byte_size=4_096),
            now=NOW,
        )

        self.assertEqual(result.next_state.value, "invalid_file")
        self.assertEqual(result.error_code, "video_file_too_large")
        self.assertFalse(result.analysis_allowed)
        self.assertFalse(result.signed_url_allowed)
