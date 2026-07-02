import sys
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from replay_renderer.mock_worker import app
from replay_renderer.render_host import (
    CURRENT_PATCH_LINE,
    REAL_RENDER_ENVIRONMENT_FAMILY,
    SUPPORTED_ENVIRONMENT_FAMILY,
    RenderedOutputUploadPlan,
    RenderFailureCode,
    RenderJobMetricSample,
    build_alignment_confidence_metrics,
    build_real_current_patch_canary_skip,
    build_render_canary_monitoring_artifact,
    build_render_queue_age_metrics,
    build_render_success_rate_metrics,
    default_render_host_capabilities,
    evaluate_private_render_canary_eligibility,
    execute_real_current_patch_render_canary,
    real_canary_satisfies_beta_replay_proof,
    render_job_metric_sample_satisfies_beta_replay_proof,
)

REAL_RENDER_CANARY_METRIC_TDD_IDS = (
    "T-L3B-IT-021",
    "T-L3B-PERF-015",
    "T-L3B-PERF-017",
    "T-L3A-CT-012",
    "T-L0-CC-026",
    "T-L3B-IT-038",
)


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_real_current_patch_canary_executes_selected_window_and_emits_beta_proof__T_L3B_IT_010_T_L3B_IT_021_T_L3B_PERF_015_T_L3B_PERF_017_T_L3B_IT_038_T_L3A_CT_012_T_L0_CC_026_T_L0_IT_061(  # noqa: E501
    tmp_path: Path,
) -> None:
    if len(REAL_RENDER_CANARY_METRIC_TDD_IDS) != 6:
        raise AssertionError("real render canary metric TDD IDs must stay exact-searchable")

    replay_path = tmp_path / "current-patch-ranked-adc.rofl"
    output_path = tmp_path / "selected-window.webm"
    replay_path.write_bytes(b"ROFL current patch private replay input")
    queued_at = datetime(2026, 5, 8, 9, 0, tzinfo=UTC)
    leased_at = queued_at + timedelta(seconds=20)

    def private_storage_put(plan: RenderedOutputUploadPlan, rendered_output_path: Path) -> str:
        if not plan.private_by_default or plan.public_acl_allowed or plan.share_link_allowed:
            raise AssertionError("real canary output must upload to private storage only")
        if not plan.checksum_verification_required:
            raise AssertionError("real canary storage upload must require checksum verification")
        return sha256(rendered_output_path.read_bytes()).hexdigest()

    result = execute_real_current_patch_render_canary(
        job_id="real-canary-current-patch",
        replay_input_path=replay_path,
        replay_input_ref="private-rofl-object-current-patch",
        target_participant_puuid="subject-puuid",
        selected_window_start_ms=120_000,
        selected_window_end_ms=150_000,
        render_command=(
            sys.executable,
            "-c",
            (
                "from pathlib import Path; import sys; "
                "Path(sys.argv[2]).write_bytes(b'real selected window webm bytes')"
            ),
            "{replay_input_path}",
            "{rendered_output_path}",
        ),
        rendered_output_path=output_path,
        storage_object_ref="private-rendered-output-current-patch",
        private_storage_put=private_storage_put,
        observed_duration_ms=30_000,
        alignment_confidence=0.91,
        queued_at=queued_at,
        leased_at=leased_at,
    )

    if result.status != "passed" or result.render_job_status != "completed":
        raise AssertionError("current patch canary must produce a completed real render proof")
    if result.environment_family != REAL_RENDER_ENVIRONMENT_FAMILY:
        raise AssertionError("real canary proof must use the real render environment family")
    if not result.post_game_only or not result.selected_window_only or not result.server_side_only:
        raise AssertionError("real canary must stay post-game, selected-window, and server-side")
    if result.full_game_rendering_allowed or result.live_client_control_allowed:
        raise AssertionError("real canary must not open full-game or live-client control")
    if not result.private_storage_upload_verified or result.upload_plan is None:
        raise AssertionError("real canary proof must verify private object-storage upload")
    if result.upload_plan.content_type != "video/webm":
        raise AssertionError("real canary output must verify a renderable video content type")
    control_plan = result.control_plan
    if control_plan is None:
        raise AssertionError("real canary proof must include selected-window control plan")
    if result.observed_duration_ms != control_plan.capture_duration_ms:
        raise AssertionError("real canary must verify selected-window duration alignment")
    metric_sample = result.metric_sample
    if metric_sample is None or metric_sample.sample_source != "real_current_patch_canary":
        raise AssertionError("real canary must emit a metric sample marked as real")
    if metric_sample.render_wall_clock_seconds is None:
        raise AssertionError("real canary must record wall-clock render duration")
    if metric_sample.clip_duration_seconds != 30.0:
        raise AssertionError("real canary must record selected-window clip duration")
    if not real_canary_satisfies_beta_replay_proof(result):
        raise AssertionError("successful real canary result must satisfy beta replay proof")

    success_metrics = build_render_success_rate_metrics((metric_sample,))
    queue_metrics = build_render_queue_age_metrics(
        (metric_sample,),
        observed_at=leased_at + timedelta(seconds=5),
    )
    alignment_metrics = build_alignment_confidence_metrics((metric_sample,))
    monitoring_artifact = build_render_canary_monitoring_artifact(
        (metric_sample,),
        observed_at=leased_at + timedelta(seconds=5),
    )
    if success_metrics[0].success_rate != 1.0:
        raise AssertionError("real canary success must feed render success-rate metrics")
    if queue_metrics[0].median_queue_age_seconds != 20.0:
        raise AssertionError("real canary queue timestamps must feed queue-age metrics")
    if alignment_metrics[0].vod_confirmed_eligible_jobs != 1:
        raise AssertionError("real canary alignment must feed VOD-confirmed eligibility metrics")

    if monitoring_artifact.schema_version != "render_canary_monitoring.v1":
        raise AssertionError("real canary monitoring artifact must be versioned")
    if monitoring_artifact.sample_count != 1 or monitoring_artifact.real_canary_sample_count != 1:
        raise AssertionError("monitoring artifact must count real canary samples")
    if monitoring_artifact.patch_line != CURRENT_PATCH_LINE:
        raise AssertionError("monitoring artifact must identify patch line")
    if monitoring_artifact.client_version != CURRENT_PATCH_LINE:
        raise AssertionError("monitoring artifact must identify client version")
    if monitoring_artifact.environment_family != REAL_RENDER_ENVIRONMENT_FAMILY:
        raise AssertionError("monitoring artifact must identify real environment family")
    if monitoring_artifact.artifact_source != "real_canary_job_samples":
        raise AssertionError("monitoring artifact must identify real canary job samples")
    if monitoring_artifact.median_render_queue_age_seconds != 20.0:
        raise AssertionError("monitoring artifact must expose median queue age")
    if monitoring_artifact.render_success_rate_by_patch_environment is None:
        raise AssertionError("monitoring artifact must expose render success-rate metric")
    if monitoring_artifact.render_alignment_confidence_distribution is None:
        raise AssertionError("monitoring artifact must expose alignment confidence distribution")
    if monitoring_artifact.fallback_video_rate != 0.0:
        raise AssertionError("successful selected-window canary must not count fallback video")
    if monitoring_artifact.render_wall_clock_seconds_per_clip_second is None:
        raise AssertionError("monitoring artifact must expose render wall-clock rate")
    if not monitoring_artifact.beta_replay_proof_ready:
        raise AssertionError("real monitored artifact must satisfy beta replay proof")
    if (
        monitoring_artifact.mock_sample_count != 0
        or monitoring_artifact.real_canary_sample_count != 1
    ):
        raise AssertionError(
            "real canary monitoring artifact must distinguish real from mock samples"
        )


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_real_canary_skips_only_with_explicit_capability_reason__T_L3B_IT_010() -> None:
    skipped = build_real_current_patch_canary_skip(
        job_id="real-canary-skip",
        capability_reason="no compatible current-patch League client image is installed",
    )

    if skipped.status != "skipped":
        raise AssertionError("capability-gated real canary must be explicit skipped proof")
    if skipped.capability_reason is None or "League client" not in skipped.capability_reason:
        raise AssertionError("real canary skip must preserve an auditable capability reason")
    if real_canary_satisfies_beta_replay_proof(skipped):
        raise AssertionError("skipped real canary must not satisfy beta replay proof")
    with pytest.raises(ValueError, match="explicit capability reason"):
        build_real_current_patch_canary_skip(job_id="real-canary-skip", capability_reason=" ")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_real_canary_consumes_eligibility_artifact_before_running_render_command__T_L3B_PERF_013(
    tmp_path: Path,
) -> None:
    replay_path = tmp_path / "current-patch-ranked-adc.rofl"
    output_path = tmp_path / "selected-window.webm"
    replay_path.write_bytes(b"ROFL current patch private replay input")
    eligibility = evaluate_private_render_canary_eligibility(
        capabilities=default_render_host_capabilities(),
        riot_policy_reviewed=False,
        account_session_model_verified=False,
        host_os_gpu_display_ready=True,
        tpm_requirement_satisfied=True,
        codec_recording_ready=True,
        camera_targeting_ready=True,
        private_storage_ready=True,
        active_render_jobs=0,
    )

    result = execute_real_current_patch_render_canary(
        job_id="real-canary-eligibility-gated",
        replay_input_path=replay_path,
        replay_input_ref="private-rofl-object-current-patch",
        target_participant_puuid="subject-puuid",
        selected_window_start_ms=120_000,
        selected_window_end_ms=150_000,
        render_command=(sys.executable, "-c", "raise SystemExit('should not run')"),
        rendered_output_path=output_path,
        storage_object_ref="private-rendered-output-current-patch",
        private_storage_put=lambda _plan, _path: "unused",
        eligibility=eligibility,
    )

    if result.status != "skipped":
        raise AssertionError("not-ready eligibility artifact must skip real canary execution")
    if result.failure_code is not None:
        raise AssertionError("eligibility skip is a capability gate, not a fake render failure")
    if (
        result.capability_reason is None
        or "riot_policy_not_reviewed" not in result.capability_reason
    ):
        raise AssertionError("skip must preserve the concrete eligibility blocker")
    if output_path.exists():
        raise AssertionError("render command must not run when eligibility is blocked")
    if real_canary_satisfies_beta_replay_proof(result):
        raise AssertionError("eligibility-skipped canary must not satisfy beta proof")


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_mock_render_samples_cannot_satisfy_real_canary_beta_proof__T_L3B_IT_038() -> None:
    mock_sample = RenderJobMetricSample(
        job_id="mock-sample",
        patch_line=CURRENT_PATCH_LINE,
        client_version=CURRENT_PATCH_LINE,
        environment_family=SUPPORTED_ENVIRONMENT_FAMILY,
        status="completed",
        private_storage_verified=True,
        sample_source="mock_contract_fixture",
    )
    real_sample_without_storage = RenderJobMetricSample(
        job_id="real-sample-without-storage",
        patch_line=CURRENT_PATCH_LINE,
        client_version=CURRENT_PATCH_LINE,
        environment_family=REAL_RENDER_ENVIRONMENT_FAMILY,
        status="completed",
        private_storage_verified=False,
        sample_source="real_current_patch_canary",
    )

    if render_job_metric_sample_satisfies_beta_replay_proof(mock_sample):
        raise AssertionError("mock render samples must not satisfy beta replay proof")
    if render_job_metric_sample_satisfies_beta_replay_proof(real_sample_without_storage):
        raise AssertionError("real samples without private-storage verification must not pass")
    failed_real_sample = RenderJobMetricSample(
        job_id="real-failed-alignment",
        patch_line=CURRENT_PATCH_LINE,
        client_version=CURRENT_PATCH_LINE,
        environment_family=REAL_RENDER_ENVIRONMENT_FAMILY,
        status="failed_final",
        failure_code=RenderFailureCode.ALIGNMENT_LOW,
        fallback_video_used=True,
        private_storage_verified=True,
        sample_source="real_current_patch_canary",
    )
    failed_artifact = build_render_canary_monitoring_artifact(
        (failed_real_sample,),
        observed_at=datetime(2026, 5, 8, 12, 0, tzinfo=UTC),
    )

    if failed_artifact.failure_code_distribution != {"alignment_low": 1}:
        raise AssertionError("monitoring artifact must expose failure-code distribution")
    if failed_artifact.fallback_video_rate != 1.0:
        raise AssertionError("monitoring artifact must expose fallback-video rate")
    if failed_artifact.beta_replay_proof_ready:
        raise AssertionError("failed canary artifact must not satisfy beta replay proof")

    with pytest.raises(ValueError, match="mock_replay_control"):
        build_real_current_patch_canary_skip(
            job_id="mock-env-skip",
            capability_reason="mock environment cannot run the real canary",
            environment_family=SUPPORTED_ENVIRONMENT_FAMILY,
        )


@pytest.mark.layer_3b
@pytest.mark.l3b
def test_mock_worker_exposes_real_canary_as_explicit_skip_not_success__T_L3B_IT_010() -> None:
    client = TestClient(app)
    payload = client.get("/render-host/canary/current-patch").json()

    if payload["status"] != "skipped":
        raise AssertionError("mock worker real-canary endpoint must not fake a success")
    if payload["environment_family"] != REAL_RENDER_ENVIRONMENT_FAMILY:
        raise AssertionError("mock worker skip must identify the real target environment")
    if payload["private_storage_upload_verified"]:
        raise AssertionError("mock worker skip must not claim private storage upload")
    if payload["mock_samples_allowed_for_beta_replay_proof"]:
        raise AssertionError("mock worker must state mock samples do not satisfy beta proof")

    metrics_payload = client.get("/render-host/metrics/real-current-patch-canary").json()
    if metrics_payload["schema_version"] != "render_canary_monitoring.v1":
        raise AssertionError("mock worker must expose the monitored artifact schema")
    if metrics_payload["environment_family"] != SUPPORTED_ENVIRONMENT_FAMILY:
        raise AssertionError("mock worker metrics must identify mock sample provenance")
    if metrics_payload["artifact_source"] != "mock_contract_fixture_samples":
        raise AssertionError("mock worker metrics must identify fixture artifact source")
    if metrics_payload["mock_sample_count"] != 1:
        raise AssertionError("mock worker metrics must mark mock samples")
    if metrics_payload["beta_replay_proof_ready"]:
        raise AssertionError("mock metrics endpoint must not satisfy beta replay proof")
