import argparse
from datetime import UTC, datetime, timedelta
from typing import Literal

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

from replay_renderer.render_host import (
    PatchRolloverCanaryGateDecision,
    PrivateRenderCanaryEligibilityArtifact,
    RealCurrentPatchRenderCanaryResult,
    RedactedDiagnosticLog,
    RenderAlignmentConfidenceMetric,
    RenderCanaryMonitoringArtifact,
    RenderedOutputUploadPlan,
    RenderEnvironmentReadinessArtifact,
    RenderFailureCode,
    RenderFailureReport,
    RenderHeartbeatEvent,
    RenderHostCapabilities,
    RenderJobMetricSample,
    RenderLeaseExpiryDecision,
    RenderLeasePreview,
    RenderPhase,
    RenderQueueAgeMetric,
    RenderSuccessRateMetric,
    SelectedWindowRenderControlPlan,
    build_alignment_confidence_metrics,
    build_heartbeat_event,
    build_lease_expiry_decision,
    build_real_current_patch_canary_skip,
    build_redacted_diagnostic_log,
    build_render_canary_monitoring_artifact,
    build_render_environment_readiness_artifact,
    build_render_failure_report,
    build_render_queue_age_metrics,
    build_render_success_rate_metrics,
    build_rendered_output_upload_plan,
    build_selected_window_render_control_plan,
    default_render_host_capabilities,
    evaluate_patch_rollover_canary_gate,
    evaluate_private_render_canary_eligibility,
    preview_lease,
)


class CapabilityResponse(BaseModel):
    service: Literal["mock-render-worker"] = "mock-render-worker"
    layer: Literal["L0"] = "L0"
    render_contract_ready: bool = True
    real_render_host_required: bool = False
    supported_profiles: tuple[str, ...] = ("current_patch_720p30",)


app = FastAPI(title="AI LoL Coach Mock Render Worker", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "mock-render-worker"}


@app.get("/capabilities")
def capabilities() -> CapabilityResponse:
    return CapabilityResponse()


@app.get("/render-host/capabilities")
def render_host_capabilities() -> RenderHostCapabilities:
    return default_render_host_capabilities()


@app.get("/render-host/readiness")
def render_host_readiness() -> RenderEnvironmentReadinessArtifact:
    return build_render_environment_readiness_artifact(default_render_host_capabilities())


@app.get("/render-host/leases/preview")
def render_host_lease_preview(
    job_id: str = "job-preview",
    required_client_version: str = "current_patch",
    required_patch_line: str = "current_patch",
    platform_route: str = "na1",
    regional_route: str = "americas",
    environment_family: str = "mock_replay_control",
    render_profile_id: str = "current_patch_720p30",
) -> RenderLeasePreview:
    return preview_lease(
        default_render_host_capabilities(),
        job_id=job_id,
        required_client_version=required_client_version,
        required_patch_line=required_patch_line,
        platform_route=platform_route,
        regional_route=regional_route,
        environment_family=environment_family,
        render_profile_id=render_profile_id,
    )


@app.get("/render-host/heartbeat")
def render_host_heartbeat(
    job_id: str = "job-preview",
    lease_id: str = "lease:job-preview:mock_replay_control",
    phase: RenderPhase = RenderPhase.WORKER_PREFLIGHT,
) -> RenderHeartbeatEvent:
    return build_heartbeat_event(
        job_id=job_id,
        lease_id=lease_id,
        phase=phase,
        worker_id_ref="mock-worker-ref",
    )


@app.get("/render-host/leases/expiry-preview")
def render_host_lease_expiry_preview(
    job_id: str = "job-preview",
    lease_id: str = "lease:job-preview:mock_replay_control",
    current_status: str = "rendering",
    attempt_count: int = 1,
    max_attempts: int = 3,
    source_deleted: bool = False,
) -> RenderLeaseExpiryDecision:
    return build_lease_expiry_decision(
        job_id=job_id,
        lease_id=lease_id,
        current_status=current_status,
        attempt_count=attempt_count,
        max_attempts=max_attempts,
        source_deleted=source_deleted,
    )


@app.get("/render-host/failure-mapping")
def render_host_failure_mapping(
    failure_code: RenderFailureCode = RenderFailureCode.UNSUPPORTED_PATCH,
) -> RenderFailureReport:
    return build_render_failure_report(failure_code)


@app.get("/render-host/patch-rollover-gate-preview")
def render_host_patch_rollover_gate_preview(
    current_patch_render_passed: bool = True,
    patch_rollover_observed: bool = False,
    old_patch_replay_failure_code: RenderFailureCode | None = None,
    render_success_rate_gate_passed: bool = False,
    cost_gate_passed: bool = False,
    policy_gate_passed: bool = False,
) -> PatchRolloverCanaryGateDecision:
    return evaluate_patch_rollover_canary_gate(
        current_patch_render_passed=current_patch_render_passed,
        patch_rollover_observed=patch_rollover_observed,
        old_patch_replay_failure_code=old_patch_replay_failure_code,
        render_success_rate_gate_passed=render_success_rate_gate_passed,
        cost_gate_passed=cost_gate_passed,
        policy_gate_passed=policy_gate_passed,
    )


@app.get("/render-host/canary/eligibility")
def render_host_current_patch_real_canary_eligibility() -> PrivateRenderCanaryEligibilityArtifact:
    return evaluate_private_render_canary_eligibility(
        capabilities=default_render_host_capabilities(),
        real_render_host_configured=False,
        riot_policy_reviewed=False,
        account_session_model_verified=False,
        host_os_gpu_display_ready=False,
        tpm_requirement_satisfied=False,
        codec_recording_ready=False,
        camera_targeting_ready=False,
        private_storage_ready=False,
        active_render_jobs=0,
    )


@app.get("/render-host/canary/current-patch")
def render_host_current_patch_real_canary() -> RealCurrentPatchRenderCanaryResult:
    return build_real_current_patch_canary_skip(
        job_id="real-canary-not-configured",
        capability_reason="mock worker has no real League client or replay render host configured",
    )


@app.get("/render-host/metrics/real-current-patch-canary")
def render_host_real_current_patch_canary_metrics() -> RenderCanaryMonitoringArtifact:
    observed_at = datetime(2026, 5, 8, 12, 0, tzinfo=UTC)
    return build_render_canary_monitoring_artifact(
        (
            RenderJobMetricSample(
                job_id="mock-contract-sample",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="completed",
                sample_source="mock_contract_fixture",
                private_storage_verified=True,
            ),
        ),
        observed_at=observed_at,
        environment_family="mock_replay_control",
    )


@app.get("/render-host/selected-window-control-preview")
def render_host_selected_window_control_preview(
    job_id: str = "job-preview",
    lease_id: str = "lease:job-preview:mock_replay_control",
    replay_input_ref: str = "private-replay-object-ref",
    output_recording_ref: str = "private-selected-window-output-ref",
    target_participant_puuid: str = "subject-puuid",
    selected_window_start_ms: int = 120000,
    selected_window_end_ms: int = 150000,
) -> SelectedWindowRenderControlPlan:
    return build_selected_window_render_control_plan(
        job_id=job_id,
        lease_id=lease_id,
        replay_input_ref=replay_input_ref,
        output_recording_ref=output_recording_ref,
        target_participant_puuid=target_participant_puuid,
        selected_window_start_ms=selected_window_start_ms,
        selected_window_end_ms=selected_window_end_ms,
    )


@app.get("/render-host/rendered-output-upload-preview")
def render_host_rendered_output_upload_preview(
    job_id: str = "job-preview",
    lease_id: str = "lease:job-preview:mock_replay_control",
    rendered_output_ref: str = "worker-rendered-output-ref",
    storage_object_ref: str = "private-rendered-output-object-ref",
    content_type: str = "video/webm",
    byte_size: int = 1234567,
    checksum_sha256: str = "a" * 64,
) -> RenderedOutputUploadPlan:
    return build_rendered_output_upload_plan(
        job_id=job_id,
        lease_id=lease_id,
        rendered_output_ref=rendered_output_ref,
        storage_object_ref=storage_object_ref,
        content_type=content_type,
        byte_size=byte_size,
        checksum_sha256=checksum_sha256,
    )


@app.get("/render-host/diagnostic-log-preview")
def render_host_diagnostic_log_preview() -> RedactedDiagnosticLog:
    return build_redacted_diagnostic_log(
        event_name="worker_preflight_checked",
        phase=RenderPhase.WORKER_PREFLIGHT,
        severity="info",
        message="Replay API checked with input_signed_get_url=https://example.invalid/private",
        fields={
            "input_signed_get_url_ref": "secret-ref://input",
            "raw_url": "https://example.invalid/replay.rofl?token=secret",
            "worker_id_ref": "mock-worker-ref",
        },
    )


@app.get("/render-host/metrics/render-success-rate")
def render_host_success_rate_metrics() -> tuple[RenderSuccessRateMetric, ...]:
    return build_render_success_rate_metrics(
        (
            RenderJobMetricSample(
                job_id="job-current-success",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="completed",
            ),
            RenderJobMetricSample(
                job_id="job-current-failed",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="failed_final",
            ),
            RenderJobMetricSample(
                job_id="job-ignored-active",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="rendering",
            ),
        )
    )


@app.get("/render-host/metrics/render-queue-age")
def render_host_queue_age_metrics() -> tuple[RenderQueueAgeMetric, ...]:
    observed_at = datetime(2026, 5, 5, 12, 0, tzinfo=UTC)
    return build_render_queue_age_metrics(
        (
            RenderJobMetricSample(
                job_id="job-waiting-30s",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="queued",
                queued_at=observed_at - timedelta(seconds=30),
            ),
            RenderJobMetricSample(
                job_id="job-leased-90s",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="leased",
                queued_at=observed_at - timedelta(seconds=120),
                leased_at=observed_at - timedelta(seconds=30),
            ),
            RenderJobMetricSample(
                job_id="job-without-queued-at",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="created",
            ),
        ),
        observed_at=observed_at,
    )


@app.get("/render-host/metrics/alignment-confidence")
def render_host_alignment_confidence_metrics() -> tuple[RenderAlignmentConfidenceMetric, ...]:
    return build_alignment_confidence_metrics(
        (
            RenderJobMetricSample(
                job_id="job-high-alignment",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="completed",
                alignment_confidence=0.94,
            ),
            RenderJobMetricSample(
                job_id="job-medium-alignment",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="completed",
                alignment_confidence=0.81,
            ),
            RenderJobMetricSample(
                job_id="job-low-alignment",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="completed_partial",
                alignment_confidence=0.58,
            ),
            RenderJobMetricSample(
                job_id="job-unobserved-alignment",
                patch_line="current_patch",
                client_version="current_patch",
                environment_family="mock_replay_control",
                status="rendering",
            ),
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local mock render worker.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=9087, type=int)
    args = parser.parse_args()
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
