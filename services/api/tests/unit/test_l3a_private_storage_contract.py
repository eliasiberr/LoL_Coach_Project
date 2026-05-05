from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage_contract import (
    MAX_SIGNED_URL_TTL_SECONDS,
    StorageBucket,
    StorageContractError,
    StorageDeleteStatus,
    UploadIntentKind,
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
    )

    expect_equal(intent.storage_object.bucket, StorageBucket.VOD_UPLOADS)
    expect_equal(intent.storage_object.privacy_class.value, "private_user_source")
    expect_true(
        intent.storage_object.object_key_token.startswith(
            "tenant-a/user-a/source-session-1/fallback_video/"
        ),
        "fallback video object key should stay tenant/user/source scoped",
    )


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
        )
    expect_equal(bad_checksum.value.error_code, "checksum_sha256_required")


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
        },
    )

    expect_equal(response.status_code, 409)
    expect_equal(response.json()["detail"]["error_code"], "not_yet_post_game")
