from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage_contract import (
    MAX_SIGNED_URL_TTL_SECONDS,
    FallbackVideoReason,
    RedactedSharingState,
    StorageBucket,
    StorageContractError,
    StorageDeleteStatus,
    UploadIntentKind,
    UploadRetentionPolicy,
    create_fallback_video_upload_path,
    create_private_upload_intent,
    private_bucket_policy_values,
    revoke_storage_object_for_source_deletion,
    verify_signed_put_url,
)
from app.tenant import require_tenant_scope

pytestmark = pytest.mark.layer_3a

CHECKSUM = "a" * 64


def expect_equal(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"expected {expected!r}, got {actual!r}")


def expect_true(value: object, message: str) -> None:
    if value is not True:
        raise AssertionError(message)


def expect_false(value: object, message: str) -> None:
    if value is not False:
        raise AssertionError(message)


def test_private_upload_intent_contract__T_L3A_CC_010() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")
    now = datetime(2026, 5, 5, tzinfo=UTC)

    intent = create_private_upload_intent(
        scope=scope,
        source_session_id="source-session-1",
        source_session_state="post_game_eligible",
        intent_kind=UploadIntentKind.ROFL_REPLAY,
        review_scope="selected_window",
        original_filename="NA1-1234567890.rofl",
        content_type="application/octet-stream",
        byte_size=1024,
        checksum_sha256=CHECKSUM.upper(),
        processing_consent_confirmed=True,
        now=now,
        ttl_seconds=3600,
    )

    expect_equal(intent.intent_kind, UploadIntentKind.ROFL_REPLAY)
    expect_equal(intent.review_scope, "selected_window")
    expect_equal(intent.method, "PUT")
    expect_equal(intent.max_ttl_seconds, MAX_SIGNED_URL_TTL_SECONDS)
    expect_equal(intent.required_checksum_sha256, CHECKSUM)
    expect_equal(intent.storage_object.bucket, StorageBucket.REPLAY_INPUTS)
    expect_equal(intent.storage_object.tenant_id, "tenant-a")
    expect_equal(intent.storage_object.user_id, "user-a")
    expect_equal(intent.storage_object.checksum_sha256, CHECKSUM)
    expect_equal(
        intent.consent_contract.retention_policy, UploadRetentionPolicy.DELETE_AFTER_REVIEW
    )
    expect_equal(
        intent.consent_contract.redacted_sharing_state,
        RedactedSharingState.REDACTED_COPY_REQUIRED,
    )
    expect_true(
        intent.consent_contract.private_by_default,
        "VOD/replay uploads must stay private by default",
    )
    expect_equal(
        intent.consent_contract.deletion_propagation_mode,
        "revoke_retrieval_urls_share_links_before_async_delete",
    )
    expect_equal(
        intent.consent_contract.share_link_default_state,
        "disabled_until_redacted_copy_exists",
    )
    expect_true(intent.storage_object.signed_url_allowed, "signed URLs should start allowed")
    expect_false(intent.bucket_policy.public_acl_allowed, "bucket ACL must stay private")
    expect_equal(intent.bucket_policy.anonymous_access, "none")
    expect_false(intent.public_bucket_acl_allowed, "public bucket ACLs must be disabled")
    expect_false(intent.secrets_exposed, "upload intent must not expose secrets")
    expect_true(
        verify_signed_put_url(
            signed_put_url=intent.signed_put_url,
            bucket=intent.storage_object.bucket,
            object_key_token=intent.storage_object.object_key_token,
            checksum_sha256=CHECKSUM,
            expires_at=intent.signed_url_expires_at,
        ),
        "signed PUT URL should verify against its scoped storage object",
    )


def test_fallback_video_uses_private_vod_upload_bucket__T_L3A_CC_010() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")

    intent = create_private_upload_intent(
        scope=scope,
        source_session_id="source-session-1",
        source_session_state="published",
        intent_kind=UploadIntentKind.FALLBACK_VIDEO,
        review_scope="selected_window",
        original_filename="review-window.webm",
        content_type="video/webm",
        byte_size=4096,
        checksum_sha256=CHECKSUM,
        processing_consent_confirmed=True,
        retention_policy=UploadRetentionPolicy.RETAIN_PRIVATE_UNTIL_SOURCE_DELETE,
    )

    expect_equal(intent.storage_object.bucket, StorageBucket.VOD_UPLOADS)
    expect_equal(intent.storage_object.privacy_class.value, "private_user_source")
    expect_equal(
        intent.consent_contract.retention_policy,
        UploadRetentionPolicy.RETAIN_PRIVATE_UNTIL_SOURCE_DELETE,
    )
    expect_true(
        intent.storage_object.object_key_token.startswith(
            "tenant-a/user-a/source-session-1/fallback_video/"
        ),
        "fallback video object key should stay tenant/user/source scoped",
    )


def test_fallback_video_upload_path_creates_selected_window_vod_pipeline__T_L3A_IT_039() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")

    fallback_path = create_fallback_video_upload_path(
        scope=scope,
        source_session_id="source-session-1",
        source_session_state="processing",
        review_window_id="review-window-1",
        fallback_reason=FallbackVideoReason.UNSUPPORTED_PATCH,
        original_filename="review-window.mp4",
        content_type="video/mp4",
        byte_size=4096,
        checksum_sha256=CHECKSUM,
        processing_consent_confirmed=True,
        retention_policy=UploadRetentionPolicy.RETAIN_PRIVATE_UNTIL_SOURCE_DELETE,
        audio_processing_allowed=True,
        parent_replay_render_job_id="render-job-1",
        parent_replay_render_status="needs_supported_environment",
    )

    expect_equal(fallback_path.fallback_reason, FallbackVideoReason.UNSUPPORTED_PATCH)
    expect_true(
        fallback_path.same_selected_window_only,
        "fallback video must stay scoped to the reviewed window",
    )
    expect_false(
        fallback_path.render_host_required,
        "fallback video path must not depend on render-host success",
    )
    expect_true(
        fallback_path.preserve_timeline_card,
        "fallback path must preserve the existing timeline card",
    )
    expect_false(
        fallback_path.billing_decision_allowed,
        "fallback upload path must not consume credits before a usable review",
    )
    expect_equal(fallback_path.upload_intent.intent_kind, UploadIntentKind.FALLBACK_VIDEO)
    expect_equal(fallback_path.upload_intent.review_scope, "selected_window")
    expect_equal(fallback_path.upload_intent.storage_object.bucket, StorageBucket.VOD_UPLOADS)
    expect_equal(fallback_path.vod_asset.asset_origin, "uploaded_player_pov_vod")
    expect_equal(fallback_path.vod_asset.state, "upload_pending")
    expect_equal(fallback_path.vod_asset.review_window_id, "review-window-1")
    expect_equal(fallback_path.vod_asset.parent_replay_render_job_id, "render-job-1")
    expect_equal(
        fallback_path.vod_asset.parent_replay_render_status,
        "needs_supported_environment",
    )
    expect_false(
        fallback_path.vod_asset.analysis_allowed,
        "analysis waits for upload/probe validation",
    )
    expect_true(
        fallback_path.vod_asset.audio_processing_allowed,
        "fallback video audio processing follows explicit consent",
    )
    expect_equal(
        fallback_path.vod_asset.retention_policy,
        UploadRetentionPolicy.RETAIN_PRIVATE_UNTIL_SOURCE_DELETE,
    )
    expect_equal(
        fallback_path.vod_asset.redacted_sharing_state,
        RedactedSharingState.REDACTED_COPY_REQUIRED,
    )
    expect_equal(
        fallback_path.vod_asset.share_link_default_state,
        "disabled_until_redacted_copy_exists",
    )
    expect_equal(fallback_path.vod_analysis_job.status, "created")
    expect_equal(fallback_path.vod_analysis_job.review_unit_state, "not_required_private_beta")
    expect_false(
        fallback_path.vod_analysis_job.publication_allowed,
        "fallback path alone must not publish findings",
    )
    expect_false(
        fallback_path.vod_analysis_job.credit_consumption_allowed,
        "fallback path alone must not consume credits",
    )
    expect_equal(fallback_path.vod_analysis_job.coverage_scope, "selected_window")


def test_fallback_video_upload_path_blocks_active_or_deleted_sources__T_L3A_IT_039() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")

    with pytest.raises(StorageContractError) as active_source:
        create_fallback_video_upload_path(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="active",
            review_window_id="review-window-1",
            fallback_reason=FallbackVideoReason.PIPELINE_VALIDATION,
            original_filename="review-window.webm",
            content_type="video/webm",
            byte_size=4096,
            checksum_sha256=CHECKSUM,
            processing_consent_confirmed=True,
        )
    expect_equal(active_source.value.error_code, "not_yet_post_game")

    with pytest.raises(StorageContractError) as deleted_source:
        create_fallback_video_upload_path(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="published",
            review_window_id="review-window-1",
            fallback_reason=FallbackVideoReason.RENDER_FAILED_FINAL,
            original_filename="review-window.webm",
            content_type="video/webm",
            byte_size=4096,
            checksum_sha256=CHECKSUM,
            processing_consent_confirmed=True,
            parent_replay_render_status="source_deleted",
        )
    expect_equal(deleted_source.value.error_code, "source_deleted")
    expect_equal(deleted_source.value.blocked_resource, "fallback_video_upload_path")


def test_deleted_source_revokes_storage_retrieval_and_signed_urls__T_L3A_CC_010() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")
    intent = create_private_upload_intent(
        scope=scope,
        source_session_id="source-session-1",
        source_session_state="processing",
        intent_kind=UploadIntentKind.FALLBACK_VIDEO,
        review_scope="selected_window",
        original_filename="review-window.mp4",
        content_type="video/mp4",
        byte_size=4096,
        checksum_sha256=CHECKSUM,
        processing_consent_confirmed=True,
    )

    revoked = revoke_storage_object_for_source_deletion(
        intent.storage_object,
        requested_at=datetime(2026, 5, 5, tzinfo=UTC),
    )

    expect_false(revoked.retrieval_allowed, "deleted source must revoke retrieval")
    expect_false(revoked.signed_url_allowed, "deleted source must revoke signed URLs")
    expect_equal(revoked.delete_status, StorageDeleteStatus.REVOKE_URLS)
    expect_equal(revoked.deletion_requested_at, datetime(2026, 5, 5, tzinfo=UTC))


def test_upload_intent_rejects_active_or_unfinalized_sessions__T_L3A_CC_010() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")

    with pytest.raises(StorageContractError) as raised:
        create_private_upload_intent(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="active",
            intent_kind=UploadIntentKind.ROFL_REPLAY,
            review_scope="selected_window",
            original_filename="match.rofl",
            content_type="application/octet-stream",
            byte_size=1024,
            checksum_sha256=CHECKSUM,
            processing_consent_confirmed=True,
        )

    expect_equal(raised.value.error_code, "not_yet_post_game")
    expect_equal(raised.value.blocked_resource, "vod_replay_upload_intent")


def test_upload_intent_rejects_bad_scope_or_checksum__T_L3A_CC_010() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")

    with pytest.raises(StorageContractError) as bad_scope:
        create_private_upload_intent(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="post_game_eligible",
            intent_kind=UploadIntentKind.ROFL_REPLAY,
            review_scope="full_game",
            original_filename="match.rofl",
            content_type="application/octet-stream",
            byte_size=1024,
            checksum_sha256=CHECKSUM,
            processing_consent_confirmed=True,
        )
    expect_equal(bad_scope.value.error_code, "unsupported_review_scope")

    with pytest.raises(StorageContractError) as bad_checksum:
        create_private_upload_intent(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="post_game_eligible",
            intent_kind=UploadIntentKind.ROFL_REPLAY,
            review_scope="selected_window",
            original_filename="match.rofl",
            content_type="application/octet-stream",
            byte_size=1024,
            checksum_sha256="not-a-sha",
            processing_consent_confirmed=True,
        )
    expect_equal(bad_checksum.value.error_code, "checksum_sha256_required")


def test_upload_intent_requires_explicit_consent_and_safe_audio_policy__T_L3A_SEC_028() -> None:
    scope = require_tenant_scope("tenant-a", "user-a")

    with pytest.raises(StorageContractError) as missing_consent:
        create_private_upload_intent(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="post_game_eligible",
            intent_kind=UploadIntentKind.FALLBACK_VIDEO,
            review_scope="selected_window",
            original_filename="review-window.mp4",
            content_type="video/mp4",
            byte_size=4096,
            checksum_sha256=CHECKSUM,
            processing_consent_confirmed=False,
        )
    expect_equal(missing_consent.value.error_code, "vod_upload_consent_required")
    expect_equal(missing_consent.value.blocked_resource, "upload_consent")

    with pytest.raises(StorageContractError) as rofl_audio:
        create_private_upload_intent(
            scope=scope,
            source_session_id="source-session-1",
            source_session_state="post_game_eligible",
            intent_kind=UploadIntentKind.ROFL_REPLAY,
            review_scope="selected_window",
            original_filename="match.rofl",
            content_type="application/octet-stream",
            byte_size=1024,
            checksum_sha256=CHECKSUM,
            processing_consent_confirmed=True,
            audio_processing_allowed=True,
        )
    expect_equal(rofl_audio.value.error_code, "audio_processing_not_applicable")


def test_private_bucket_policy_manifest_has_no_public_acls__T_L3A_CC_010() -> None:
    policies = private_bucket_policy_values()

    expect_equal(
        {policy["bucket"] for policy in policies},
        {"replay-inputs", "vod-uploads", "rendered-assets"},
    )
    for policy in policies:
        expect_equal(policy["anonymous_access"], "none")
        expect_false(policy["public_acl_allowed"], "bucket ACL must stay private")
        expect_true(policy["signed_url_required"], "private assets require signed URLs")


def test_upload_intent_api_returns_private_scoped_contract__T_L3A_CC_010() -> None:
    response = TestClient(app).post(
        "/vod-replay/upload-intents",
        headers={"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"},
        json={
            "source_session_id": "source-session-1",
            "source_session_state": "post_game_eligible",
            "intent_kind": "rofl_replay",
            "review_scope": "selected_window",
            "original_filename": "match.rofl",
            "content_type": "application/octet-stream",
            "byte_size": 1024,
            "checksum_sha256": CHECKSUM,
            "processing_consent_confirmed": True,
            "retention_policy": "delete_after_review",
            "audio_processing_allowed": False,
            "redacted_sharing_state": "redacted_copy_required",
        },
    )

    expect_equal(response.status_code, 202)
    payload = response.json()
    expect_equal(payload["layer"], "L3A")
    expect_equal(payload["tenant_id"], "tenant-a")
    expect_equal(payload["user_id"], "user-a")
    expect_true(payload["post_game_only"], "upload intent must stay post-game only")
    expect_false(payload["secrets_exposed"], "upload intent must not expose secrets")
    expect_false(payload["public_bucket_acl_allowed"], "public bucket ACLs must be disabled")
    expect_equal(payload["storage_object"]["bucket"], "replay-inputs")
    expect_equal(payload["storage_object"]["checksum_sha256"], CHECKSUM)
    expect_true(
        payload["consent_contract"]["processing_consent_confirmed"],
        "API upload intent must carry explicit consent",
    )
    expect_equal(payload["consent_contract"]["retention_policy"], "delete_after_review")
    expect_equal(
        payload["consent_contract"]["redacted_sharing_state"],
        "redacted_copy_required",
    )
    expect_equal(
        payload["consent_contract"]["deletion_propagation_mode"],
        "revoke_retrieval_urls_share_links_before_async_delete",
    )
    expect_equal(payload["forbidden_surfaces_enabled"], [])
    if "RIOT_API_KEY" in response.text or "SUPABASE_SERVICE_ROLE_KEY" in response.text:
        raise AssertionError("upload intent response must not leak provider secret names")


def test_upload_intent_api_blocks_active_source_sessions__T_L3A_CC_010() -> None:
    response = TestClient(app).post(
        "/vod-replay/upload-intents",
        headers={"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"},
        json={
            "source_session_id": "source-session-1",
            "source_session_state": "unfinalized",
            "intent_kind": "rofl_replay",
            "review_scope": "selected_window",
            "original_filename": "match.rofl",
            "content_type": "application/octet-stream",
            "byte_size": 1024,
            "checksum_sha256": CHECKSUM,
            "processing_consent_confirmed": True,
            "retention_policy": "delete_after_review",
        },
    )

    expect_equal(response.status_code, 409)
    expect_equal(response.json()["detail"]["error_code"], "not_yet_post_game")


def test_fallback_video_upload_path_api_returns_pipeline_contract__T_L3A_IT_039() -> None:
    response = TestClient(app).post(
        "/vod-replay/fallback-video-upload-paths",
        headers={"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"},
        json={
            "source_session_id": "source-session-1",
            "source_session_state": "post_game_eligible",
            "review_window_id": "review-window-1",
            "fallback_reason": "replay_api_unavailable",
            "original_filename": "review-window.mov",
            "content_type": "video/quicktime",
            "byte_size": 8192,
            "checksum_sha256": CHECKSUM,
            "processing_consent_confirmed": True,
            "retention_policy": "retain_private_until_source_delete",
            "audio_processing_allowed": True,
            "redacted_sharing_state": "redacted_copy_required",
            "parent_replay_render_job_id": "render-job-1",
            "parent_replay_render_status": "failed_retryable",
        },
    )

    expect_equal(response.status_code, 202)
    payload = response.json()
    expect_equal(payload["status"], "fallback_video_upload_path_created")
    expect_equal(payload["layer"], "L3A")
    expect_equal(payload["tenant_id"], "tenant-a")
    expect_equal(payload["user_id"], "user-a")
    expect_equal(payload["fallback_reason"], "replay_api_unavailable")
    expect_true(payload["same_selected_window_only"], "fallback path must stay window-scoped")
    expect_false(payload["render_host_required"], "fallback path must bypass render host")
    expect_false(payload["billing_decision_allowed"], "fallback path must not decide billing")
    expect_true(payload["post_game_only"], "fallback path must stay post-game only")
    expect_false(payload["secrets_exposed"], "fallback path must not expose secrets")
    expect_equal(payload["upload_intent"]["intent_kind"], "fallback_video")
    expect_equal(payload["upload_intent"]["storage_object"]["bucket"], "vod-uploads")
    expect_equal(
        payload["upload_intent"]["consent_contract"]["retention_policy"],
        "retain_private_until_source_delete",
    )
    expect_true(
        payload["upload_intent"]["consent_contract"]["audio_processing_allowed"],
        "fallback video audio processing must require explicit consent",
    )
    expect_equal(payload["vod_asset"]["asset_origin"], "uploaded_player_pov_vod")
    expect_equal(payload["vod_asset"]["state"], "upload_pending")
    expect_equal(payload["vod_asset"]["review_scope"], "selected_window")
    expect_true(payload["vod_asset"]["private_by_default"], "VOD assets must default private")
    expect_equal(payload["vod_asset"]["retention_policy"], "retain_private_until_source_delete")
    expect_equal(payload["vod_asset"]["redacted_sharing_state"], "redacted_copy_required")
    expect_equal(
        payload["vod_asset"]["share_link_default_state"],
        "disabled_until_redacted_copy_exists",
    )
    expect_equal(payload["vod_analysis_job"]["status"], "created")
    expect_equal(payload["vod_analysis_job"]["review_unit_state"], "not_required_private_beta")
    expect_false(
        payload["vod_analysis_job"]["credit_consumption_allowed"],
        "API fallback path must not consume review units",
    )
    expect_equal(payload["forbidden_surfaces_enabled"], [])
    if "RIOT_API_KEY" in response.text or "SUPABASE_SERVICE_ROLE_KEY" in response.text:
        raise AssertionError("fallback path response must not leak provider secret names")
