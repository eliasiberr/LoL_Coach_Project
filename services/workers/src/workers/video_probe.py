from __future__ import annotations

import json
import subprocess
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from fractions import Fraction
from pathlib import Path
from typing import Final, cast

from workers.active_match_lockout import assert_worker_post_game_job
from workers.source_lifecycle import require_worker_source_retrieval_allowed
from workers.tenant_scope import WorkerTenantScope, require_worker_tenant_scope

VIDEO_PROBE_JOB_KIND: Final[str] = "vod_replay_analysis_scheduling"
FFPROBE_BINARY: Final[str] = "ffprobe"
MAX_PRIVATE_BETA_VIDEO_DURATION_MS: Final[int] = 160_000
MAX_PRIVATE_BETA_VIDEO_BYTES: Final[int] = 500 * 1024 * 1024
EMPTY_METADATA_MAPPING: Final[Mapping[str, object]] = {}


class VodAssetOrigin(StrEnum):
    UPLOADED_PLAYER_POV_VOD = "uploaded_player_pov_vod"
    REPLAY_WORLD_VOD = "replay_world_vod"


class VideoProbeState(StrEnum):
    READY_FOR_ANALYSIS = "ready_for_analysis"
    INVALID_FILE = "invalid_file"
    PROBE_FAILED = "probe_failed"


@dataclass(frozen=True, slots=True)
class VideoProbePolicy:
    max_duration_ms: int = MAX_PRIVATE_BETA_VIDEO_DURATION_MS
    max_byte_size: int = MAX_PRIVATE_BETA_VIDEO_BYTES
    ffprobe_timeout_seconds: int = 10


@dataclass(frozen=True, slots=True)
class VideoProbeInput:
    tenant_id: str
    user_id: str
    source_session_id: str
    source_session_state: str
    source_object_id: str
    source_lifecycle_status: str
    retrieval_allowed: bool
    model_context_allowed: bool
    vod_asset_id: str
    storage_object_id: str
    asset_origin: VodAssetOrigin
    current_state: str
    local_file_path: str
    content_type: str
    byte_size: int
    checksum_sha256: str

    def worker_payload(self) -> dict[str, object]:
        return {
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
            "source_session_id": self.source_session_id,
            "source_session_state": self.source_session_state,
            "job_kind": VIDEO_PROBE_JOB_KIND,
            "source_object_id": self.source_object_id,
            "source_lifecycle_status": self.source_lifecycle_status,
            "retrieval_allowed": self.retrieval_allowed,
            "model_context_allowed": self.model_context_allowed,
        }


@dataclass(frozen=True, slots=True)
class FFprobeCommandResult:
    args: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str


@dataclass(frozen=True, slots=True)
class VideoProbeMetadata:
    duration_ms: int
    width_px: int
    height_px: int
    frame_rate: float
    codec_name: str
    contains_audio: bool
    format_name: str | None = None
    bit_rate: int | None = None

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def _empty_metadata_json() -> dict[str, object]:
    return {}


@dataclass(frozen=True, slots=True)
class VideoProbeResult:
    tenant_id: str
    user_id: str
    source_session_id: str
    vod_asset_id: str
    storage_object_id: str
    asset_origin: VodAssetOrigin
    previous_state: str
    next_state: VideoProbeState
    analysis_allowed: bool
    signed_url_allowed: bool
    retrieval_allowed: bool
    audio_processing_allowed: bool
    post_game_only: bool
    secrets_exposed: bool
    probed_at: datetime
    ffprobe_args: tuple[str, ...]
    state_transition_anchors: tuple[str, ...]
    metadata: VideoProbeMetadata | None = None
    metadata_json: dict[str, object] = field(default_factory=_empty_metadata_json)
    error_code: str | None = None
    failure_reason: str | None = None

    def as_dict(self) -> dict[str, object]:
        return {
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
            "source_session_id": self.source_session_id,
            "vod_asset_id": self.vod_asset_id,
            "storage_object_id": self.storage_object_id,
            "asset_origin": self.asset_origin.value,
            "previous_state": self.previous_state,
            "next_state": self.next_state.value,
            "analysis_allowed": self.analysis_allowed,
            "signed_url_allowed": self.signed_url_allowed,
            "retrieval_allowed": self.retrieval_allowed,
            "audio_processing_allowed": self.audio_processing_allowed,
            "post_game_only": self.post_game_only,
            "secrets_exposed": self.secrets_exposed,
            "probed_at": self.probed_at.isoformat(),
            "ffprobe_args": self.ffprobe_args,
            "state_transition_anchors": self.state_transition_anchors,
            "metadata": None if self.metadata is None else self.metadata.as_dict(),
            "metadata_json": self.metadata_json,
            "error_code": self.error_code,
            "failure_reason": self.failure_reason,
        }


FFprobeRunner = Callable[[tuple[str, ...], int], FFprobeCommandResult]
DEFAULT_VIDEO_PROBE_POLICY: Final[VideoProbePolicy] = VideoProbePolicy()


def probe_vod_asset_metadata(
    probe_input: VideoProbeInput,
    *,
    command_runner: FFprobeRunner | None = None,
    policy: VideoProbePolicy = DEFAULT_VIDEO_PROBE_POLICY,
    now: datetime | None = None,
) -> VideoProbeResult:
    payload = probe_input.worker_payload()
    scope = require_worker_tenant_scope(payload)
    assert_worker_post_game_job(payload)
    require_worker_source_retrieval_allowed(
        scope,
        payload,
        resource_name="vod_asset_probe",
    )
    if command_runner is None:
        command_runner = run_ffprobe

    probed_at = now if now is not None else datetime.now(UTC)
    ffprobe_args = build_ffprobe_args(probe_input.local_file_path)

    if probe_input.current_state not in {"checksum_verified", "probing"}:
        return _failure_result(
            scope=scope,
            probe_input=probe_input,
            probed_at=probed_at,
            ffprobe_args=ffprobe_args,
            state=VideoProbeState.PROBE_FAILED,
            error_code="vod_asset_state_not_probeable",
            failure_reason="only checksum-verified or probing VOD assets can be metadata-probed",
        )
    if probe_input.byte_size > policy.max_byte_size:
        return _failure_result(
            scope=scope,
            probe_input=probe_input,
            probed_at=probed_at,
            ffprobe_args=ffprobe_args,
            state=VideoProbeState.INVALID_FILE,
            error_code="video_file_too_large",
            failure_reason="VOD asset exceeds the private-beta metadata probe size limit",
        )

    command_result = command_runner(ffprobe_args, policy.ffprobe_timeout_seconds)
    if command_result.returncode != 0:
        return _failure_result(
            scope=scope,
            probe_input=probe_input,
            probed_at=probed_at,
            ffprobe_args=command_result.args,
            state=VideoProbeState.PROBE_FAILED,
            error_code="ffprobe_failed",
            failure_reason=_redacted_probe_error(command_result.stderr),
        )

    try:
        raw_metadata = _json_object(command_result.stdout)
        metadata = _parse_ffprobe_metadata(raw_metadata)
    except (TypeError, ValueError) as exc:
        return _failure_result(
            scope=scope,
            probe_input=probe_input,
            probed_at=probed_at,
            ffprobe_args=command_result.args,
            state=VideoProbeState.PROBE_FAILED,
            error_code="ffprobe_metadata_invalid",
            failure_reason=str(exc),
        )

    if metadata.duration_ms > policy.max_duration_ms:
        return _failure_result(
            scope=scope,
            probe_input=probe_input,
            probed_at=probed_at,
            ffprobe_args=command_result.args,
            state=VideoProbeState.INVALID_FILE,
            error_code="video_duration_too_long",
            failure_reason="VOD asset exceeds the selected-window private-beta duration limit",
            metadata=metadata,
            metadata_json=raw_metadata,
        )

    return VideoProbeResult(
        tenant_id=scope.tenant_id,
        user_id=scope.user_id,
        source_session_id=probe_input.source_session_id,
        vod_asset_id=probe_input.vod_asset_id,
        storage_object_id=probe_input.storage_object_id,
        asset_origin=probe_input.asset_origin,
        previous_state=probe_input.current_state,
        next_state=VideoProbeState.READY_FOR_ANALYSIS,
        analysis_allowed=True,
        signed_url_allowed=True,
        retrieval_allowed=True,
        audio_processing_allowed=False,
        post_game_only=True,
        secrets_exposed=False,
        probed_at=probed_at,
        ffprobe_args=command_result.args,
        state_transition_anchors=_success_transition_anchors(probe_input.current_state),
        metadata=metadata,
        metadata_json=raw_metadata,
    )


def build_ffprobe_args(local_file_path: str) -> tuple[str, ...]:
    return (
        FFPROBE_BINARY,
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(Path(local_file_path)),
    )


def run_ffprobe(args: tuple[str, ...], timeout_seconds: int) -> FFprobeCommandResult:
    completed = subprocess.run(
        list(args),
        capture_output=True,
        check=False,
        text=True,
        timeout=timeout_seconds,
    )
    return FFprobeCommandResult(
        args=args,
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
    )


def _parse_ffprobe_metadata(raw_metadata: Mapping[str, object]) -> VideoProbeMetadata:
    streams_value = raw_metadata.get("streams")
    if not isinstance(streams_value, list):
        raise ValueError("ffprobe output is missing streams")
    streams = cast(list[object], streams_value)

    video_stream = _first_stream(streams, codec_type="video")
    if video_stream is None:
        raise ValueError("ffprobe output does not contain a video stream")

    format_value = raw_metadata.get("format")
    format_metadata: Mapping[str, object]
    if isinstance(format_value, Mapping):
        format_metadata = cast(Mapping[str, object], format_value)
    else:
        format_metadata = EMPTY_METADATA_MAPPING

    duration_ms = _duration_ms(video_stream, format_metadata)
    width_px = _positive_int(video_stream.get("width"), "video width")
    height_px = _positive_int(video_stream.get("height"), "video height")
    frame_rate = _frame_rate(video_stream)
    codec_name = _required_string(video_stream.get("codec_name"), "video codec")
    audio_stream = _first_stream(streams, codec_type="audio")
    format_name = _optional_string(format_metadata.get("format_name"))
    bit_rate = _optional_positive_int(format_metadata.get("bit_rate"))

    return VideoProbeMetadata(
        duration_ms=duration_ms,
        width_px=width_px,
        height_px=height_px,
        frame_rate=frame_rate,
        codec_name=codec_name,
        contains_audio=audio_stream is not None,
        format_name=format_name,
        bit_rate=bit_rate,
    )


def _failure_result(
    *,
    scope: WorkerTenantScope,
    probe_input: VideoProbeInput,
    probed_at: datetime,
    ffprobe_args: tuple[str, ...],
    state: VideoProbeState,
    error_code: str,
    failure_reason: str,
    metadata: VideoProbeMetadata | None = None,
    metadata_json: dict[str, object] | None = None,
) -> VideoProbeResult:
    return VideoProbeResult(
        tenant_id=scope.tenant_id,
        user_id=scope.user_id,
        source_session_id=probe_input.source_session_id,
        vod_asset_id=probe_input.vod_asset_id,
        storage_object_id=probe_input.storage_object_id,
        asset_origin=probe_input.asset_origin,
        previous_state=probe_input.current_state,
        next_state=state,
        analysis_allowed=False,
        signed_url_allowed=False,
        retrieval_allowed=True,
        audio_processing_allowed=False,
        post_game_only=True,
        secrets_exposed=False,
        probed_at=probed_at,
        ffprobe_args=ffprobe_args,
        state_transition_anchors=_failure_transition_anchors(probe_input.current_state, state),
        metadata=metadata,
        metadata_json={} if metadata_json is None else metadata_json,
        error_code=error_code,
        failure_reason=failure_reason,
    )


def _success_transition_anchors(current_state: str) -> tuple[str, ...]:
    if current_state == "checksum_verified":
        return ("ST-§10.0-VA-004", "ST-§10.0-VA-005")
    return ("ST-§10.0-VA-005",)


def _failure_transition_anchors(current_state: str, state: VideoProbeState) -> tuple[str, ...]:
    if state == VideoProbeState.INVALID_FILE and current_state in {"uploaded", "checksum_verified"}:
        return ("ST-§10.0-VA-TERMINAL",)
    if state == VideoProbeState.PROBE_FAILED and current_state == "probing":
        return ("ST-§10.0-VA-TERMINAL",)
    return ("ST-§10.0-VA-TERMINAL",)


def _json_object(raw_json: str) -> dict[str, object]:
    try:
        parsed = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise ValueError("ffprobe output must be valid JSON") from exc
    if not isinstance(parsed, dict):
        raise ValueError("ffprobe output must be a JSON object")
    return cast(dict[str, object], parsed)


def _first_stream(streams: list[object], *, codec_type: str) -> Mapping[str, object] | None:
    for stream in streams:
        if isinstance(stream, Mapping):
            stream_mapping = cast(Mapping[str, object], stream)
            if stream_mapping.get("codec_type") == codec_type:
                return stream_mapping
    return None


def _duration_ms(
    video_stream: Mapping[str, object],
    format_metadata: Mapping[str, object],
) -> int:
    raw_duration = video_stream.get("duration") or format_metadata.get("duration")
    duration_seconds = _positive_float(raw_duration, "video duration")
    return round(duration_seconds * 1000)


def _frame_rate(video_stream: Mapping[str, object]) -> float:
    raw_rate = video_stream.get("avg_frame_rate") or video_stream.get("r_frame_rate")
    if not isinstance(raw_rate, str) or not raw_rate.strip() or raw_rate == "0/0":
        raise ValueError("ffprobe output is missing frame rate")
    rate = Fraction(raw_rate)
    if rate <= 0:
        raise ValueError("ffprobe frame rate must be positive")
    return round(float(rate), 3)


def _positive_float(value: object, field_name: str) -> float:
    if isinstance(value, int | float) or (isinstance(value, str) and value.strip()):
        parsed = float(value)
    else:
        raise ValueError(f"ffprobe output is missing {field_name}")
    if parsed <= 0:
        raise ValueError(f"ffprobe {field_name} must be positive")
    return parsed


def _positive_int(value: object, field_name: str) -> int:
    if not isinstance(value, int) or value <= 0:
        raise ValueError(f"ffprobe {field_name} must be a positive integer")
    return value


def _required_string(value: object, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"ffprobe output is missing {field_name}")
    return value.strip()


def _optional_string(value: object) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    return value.strip()


def _optional_positive_int(value: object) -> int | None:
    if value is None:
        return None
    if isinstance(value, int) and value > 0:
        return value
    if isinstance(value, str) and value.isdigit():
        return int(value)
    return None


def _redacted_probe_error(stderr: str) -> str:
    stripped = stderr.strip()
    if not stripped:
        return "ffprobe exited without metadata"
    return stripped[:240]
