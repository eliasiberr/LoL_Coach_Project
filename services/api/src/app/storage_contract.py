"""Private object-storage contract helpers for VOD/replay assets."""

from __future__ import annotations

import hmac
import re
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from hashlib import sha256
from typing import Final
from urllib.parse import quote

from app.active_match_lockout import (
    ActiveMatchLockoutError,
    assert_post_game_source_session,
)
from app.tenant import TenantScope

MAX_SIGNED_URL_TTL_SECONDS: Final[int] = 15 * 60
DEFAULT_UPLOAD_TTL_SECONDS: Final[int] = MAX_SIGNED_URL_TTL_SECONDS
SELECTED_WINDOW_REVIEW_SCOPE: Final[str] = "selected_window"
LOCAL_SIGNING_SECRET: Final[bytes] = b"lol-coach-local-storage-contract"


class StorageBucket(StrEnum):
    REPLAY_INPUTS = "replay-inputs"
    VOD_UPLOADS = "vod-uploads"
    RENDERED_ASSETS = "rendered-assets"


class UploadIntentKind(StrEnum):
    ROFL_REPLAY = "rofl_replay"
    FALLBACK_VIDEO = "fallback_video"
    RENDERED_REPLAY_VOD = "rendered_replay_vod"


class StoragePrivacyClass(StrEnum):
    PRIVATE_USER_SOURCE = "private_user_source"
    PRIVATE_GENERATED = "private_generated"
    REDACTED_DIAGNOSTIC = "redacted_diagnostic"


class StorageDeleteStatus(StrEnum):
    ACTIVE = "active"
    REVOKE_URLS = "revoke_urls"
    DELETION_PENDING = "deletion_pending"
    DELETED = "deleted"
    DELETE_FAILED = "delete_failed"


class StorageContractError(ValueError):
    def __init__(
        self,
        *,
        error_code: str,
        reason: str,
        blocked_resource: str,
    ) -> None:
        super().__init__(reason)
        self.error_code = error_code
        self.reason = reason
        self.blocked_resource = blocked_resource

    def as_error_detail(self) -> dict[str, str]:
        return {
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_resource": self.blocked_resource,
        }


@dataclass(frozen=True, slots=True)
class PrivateBucketPolicy:
    bucket: StorageBucket
    privacy_class: StoragePrivacyClass
    anonymous_access: str = "none"
    public_acl_allowed: bool = False
    signed_url_required: bool = True

    def as_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["bucket"] = self.bucket.value
        payload["privacy_class"] = self.privacy_class.value
        return payload


@dataclass(frozen=True, slots=True)
class StorageObjectContract:
    storage_object_id: str
    tenant_id: str
    user_id: str
    source_session_id: str
    bucket: StorageBucket
    object_key_token: str
    content_type: str
    byte_size: int
    checksum_sha256: str
    privacy_class: StoragePrivacyClass
    retrieval_allowed: bool = True
    signed_url_allowed: bool = True
    delete_status: StorageDeleteStatus = StorageDeleteStatus.ACTIVE
    retention_expires_at: datetime | None = None
    deletion_requested_at: datetime | None = None

    def revoke_for_source_deletion(self, *, requested_at: datetime) -> StorageObjectContract:
        return replace(
            self,
            retrieval_allowed=False,
            signed_url_allowed=False,
            delete_status=StorageDeleteStatus.REVOKE_URLS,
            deletion_requested_at=requested_at,
        )

    def as_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["bucket"] = self.bucket.value
        payload["privacy_class"] = self.privacy_class.value
        payload["delete_status"] = self.delete_status.value
        payload["retention_expires_at"] = (
            self.retention_expires_at.isoformat() if self.retention_expires_at is not None else None
        )
        payload["deletion_requested_at"] = (
            self.deletion_requested_at.isoformat()
            if self.deletion_requested_at is not None
            else None
        )
        return payload


@dataclass(frozen=True, slots=True)
class SignedUploadIntent:
    intent_kind: UploadIntentKind
    review_scope: str
    method: str
    signed_put_url: str
    signed_url_expires_at: datetime
    max_ttl_seconds: int
    required_checksum_sha256: str
    storage_object: StorageObjectContract
    bucket_policy: PrivateBucketPolicy
    public_bucket_acl_allowed: bool = False
    post_game_only: bool = True
    secrets_exposed: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            "intent_kind": self.intent_kind.value,
            "review_scope": self.review_scope,
            "method": self.method,
            "signed_put_url": self.signed_put_url,
            "signed_url_expires_at": self.signed_url_expires_at.isoformat(),
            "max_ttl_seconds": self.max_ttl_seconds,
            "required_checksum_sha256": self.required_checksum_sha256,
            "storage_object": self.storage_object.as_dict(),
            "bucket_policy": self.bucket_policy.as_dict(),
            "public_bucket_acl_allowed": self.public_bucket_acl_allowed,
            "post_game_only": self.post_game_only,
            "secrets_exposed": self.secrets_exposed,
        }


PRIVATE_BUCKET_POLICIES: Final[dict[StorageBucket, PrivateBucketPolicy]] = {
    StorageBucket.REPLAY_INPUTS: PrivateBucketPolicy(
        bucket=StorageBucket.REPLAY_INPUTS,
        privacy_class=StoragePrivacyClass.PRIVATE_USER_SOURCE,
    ),
    StorageBucket.VOD_UPLOADS: PrivateBucketPolicy(
        bucket=StorageBucket.VOD_UPLOADS,
        privacy_class=StoragePrivacyClass.PRIVATE_USER_SOURCE,
    ),
    StorageBucket.RENDERED_ASSETS: PrivateBucketPolicy(
        bucket=StorageBucket.RENDERED_ASSETS,
        privacy_class=StoragePrivacyClass.PRIVATE_GENERATED,
    ),
}

UPLOAD_KIND_BUCKETS: Final[dict[UploadIntentKind, StorageBucket]] = {
    UploadIntentKind.ROFL_REPLAY: StorageBucket.REPLAY_INPUTS,
    UploadIntentKind.FALLBACK_VIDEO: StorageBucket.VOD_UPLOADS,
    UploadIntentKind.RENDERED_REPLAY_VOD: StorageBucket.RENDERED_ASSETS,
}

UPLOAD_KIND_CONTENT_TYPES: Final[dict[UploadIntentKind, frozenset[str]]] = {
    UploadIntentKind.ROFL_REPLAY: frozenset({"application/octet-stream"}),
    UploadIntentKind.FALLBACK_VIDEO: frozenset({"video/mp4", "video/webm", "video/quicktime"}),
    UploadIntentKind.RENDERED_REPLAY_VOD: frozenset({"video/mp4", "video/webm"}),
}


def private_bucket_policy_values() -> tuple[dict[str, object], ...]:
    return tuple(policy.as_dict() for policy in PRIVATE_BUCKET_POLICIES.values())


def create_private_upload_intent(
    *,
    scope: TenantScope,
    source_session_id: str,
    source_session_state: str,
    intent_kind: UploadIntentKind,
    review_scope: str,
    original_filename: str,
    content_type: str,
    byte_size: int,
    checksum_sha256: str,
    now: datetime | None = None,
    ttl_seconds: int = DEFAULT_UPLOAD_TTL_SECONDS,
) -> SignedUploadIntent:
    try:
        assert_post_game_source_session(
            source_session_state,
            operation="vod_replay_analysis_scheduling",
        )
    except ActiveMatchLockoutError as exc:
        raise StorageContractError(
            error_code=exc.violation.error_code,
            reason=exc.violation.reason,
            blocked_resource="vod_replay_upload_intent",
        ) from exc

    if review_scope != SELECTED_WINDOW_REVIEW_SCOPE:
        raise StorageContractError(
            error_code="unsupported_review_scope",
            reason="VOD/replay upload intents are limited to the selected review window",
            blocked_resource="review_scope",
        )
    _validate_upload_content(intent_kind, original_filename, content_type, byte_size)
    normalized_checksum = _validate_checksum(checksum_sha256)
    capped_ttl_seconds = min(max(ttl_seconds, 1), MAX_SIGNED_URL_TTL_SECONDS)
    issued_at = now if now is not None else datetime.now(UTC)
    expires_at = issued_at + timedelta(seconds=capped_ttl_seconds)

    bucket = UPLOAD_KIND_BUCKETS[intent_kind]
    policy = PRIVATE_BUCKET_POLICIES[bucket]
    object_key_token = _build_object_key_token(
        scope=scope,
        source_session_id=source_session_id,
        intent_kind=intent_kind,
        original_filename=original_filename,
        checksum_sha256=normalized_checksum,
    )
    storage_object = StorageObjectContract(
        storage_object_id=_stable_storage_object_id(
            scope=scope,
            source_session_id=source_session_id,
            intent_kind=intent_kind,
            checksum_sha256=normalized_checksum,
        ),
        tenant_id=scope.tenant_id,
        user_id=scope.user_id,
        source_session_id=source_session_id,
        bucket=bucket,
        object_key_token=object_key_token,
        content_type=content_type,
        byte_size=byte_size,
        checksum_sha256=normalized_checksum,
        privacy_class=policy.privacy_class,
        retention_expires_at=issued_at + timedelta(days=30),
    )

    return SignedUploadIntent(
        intent_kind=intent_kind,
        review_scope=review_scope,
        method="PUT",
        signed_put_url=_build_signed_put_url(
            bucket=bucket,
            object_key_token=object_key_token,
            checksum_sha256=normalized_checksum,
            expires_at=expires_at,
        ),
        signed_url_expires_at=expires_at,
        max_ttl_seconds=capped_ttl_seconds,
        required_checksum_sha256=normalized_checksum,
        storage_object=storage_object,
        bucket_policy=policy,
    )


def revoke_storage_object_for_source_deletion(
    storage_object: StorageObjectContract,
    *,
    requested_at: datetime | None = None,
) -> StorageObjectContract:
    return storage_object.revoke_for_source_deletion(
        requested_at=requested_at if requested_at is not None else datetime.now(UTC)
    )


def verify_signed_put_url(
    *,
    signed_put_url: str,
    bucket: StorageBucket,
    object_key_token: str,
    checksum_sha256: str,
    expires_at: datetime,
) -> bool:
    expected_url = _build_signed_put_url(
        bucket=bucket,
        object_key_token=object_key_token,
        checksum_sha256=checksum_sha256,
        expires_at=expires_at,
    )
    return hmac.compare_digest(signed_put_url, expected_url)


def _validate_upload_content(
    intent_kind: UploadIntentKind,
    original_filename: str,
    content_type: str,
    byte_size: int,
) -> None:
    if byte_size <= 0:
        raise StorageContractError(
            error_code="invalid_upload_size",
            reason="uploaded replay/VOD objects must declare a positive byte size",
            blocked_resource="storage_object",
        )
    allowed_content_types = UPLOAD_KIND_CONTENT_TYPES[intent_kind]
    if content_type not in allowed_content_types:
        raise StorageContractError(
            error_code="unsupported_upload_content_type",
            reason=f"{intent_kind.value} does not allow content type {content_type!r}",
            blocked_resource="storage_object",
        )
    lower_filename = original_filename.lower()
    if intent_kind is UploadIntentKind.ROFL_REPLAY and not lower_filename.endswith(".rofl"):
        raise StorageContractError(
            error_code="invalid_replay_filename",
            reason="replay upload intents must target a .rofl file",
            blocked_resource="replay_asset",
        )
    if intent_kind is UploadIntentKind.FALLBACK_VIDEO and not lower_filename.endswith(
        (".mp4", ".webm", ".mov")
    ):
        raise StorageContractError(
            error_code="invalid_vod_filename",
            reason="fallback VOD upload intents must target a video file",
            blocked_resource="vod_asset",
        )


def _validate_checksum(checksum_sha256: str) -> str:
    normalized = checksum_sha256.strip().lower()
    if re.fullmatch(r"[0-9a-f]{64}", normalized) is None:
        raise StorageContractError(
            error_code="checksum_sha256_required",
            reason="upload intents require a 64-character SHA-256 checksum",
            blocked_resource="storage_object",
        )
    return normalized


def _build_object_key_token(
    *,
    scope: TenantScope,
    source_session_id: str,
    intent_kind: UploadIntentKind,
    original_filename: str,
    checksum_sha256: str,
) -> str:
    safe_filename = re.sub(r"[^A-Za-z0-9._-]+", "_", original_filename.strip())[:120]
    digest = sha256(
        "|".join(
            (
                scope.tenant_id,
                scope.user_id,
                source_session_id,
                intent_kind.value,
                checksum_sha256,
                safe_filename,
            )
        ).encode("utf-8")
    ).hexdigest()[:32]
    return (
        f"{scope.tenant_id}/{scope.user_id}/{source_session_id}/"
        f"{intent_kind.value}/{digest}/{safe_filename}"
    )


def _stable_storage_object_id(
    *,
    scope: TenantScope,
    source_session_id: str,
    intent_kind: UploadIntentKind,
    checksum_sha256: str,
) -> str:
    digest = sha256(
        "|".join(
            (
                scope.tenant_id,
                scope.user_id,
                source_session_id,
                intent_kind.value,
                checksum_sha256,
            )
        ).encode("utf-8")
    ).hexdigest()[:24]
    return f"storage-{digest}"


def _build_signed_put_url(
    *,
    bucket: StorageBucket,
    object_key_token: str,
    checksum_sha256: str,
    expires_at: datetime,
) -> str:
    expires_unix = int(expires_at.timestamp())
    canonical = f"PUT\n{bucket.value}\n{object_key_token}\n{checksum_sha256}\n{expires_unix}"
    signature = hmac.new(LOCAL_SIGNING_SECRET, canonical.encode("utf-8"), sha256).hexdigest()
    return (
        f"http://localhost:9000/{bucket.value}/{quote(object_key_token)}"
        f"?X-Amz-Algorithm=HMAC-SHA256"
        f"&X-Amz-Expires={expires_unix}"
        f"&X-Amz-Signature={signature}"
    )
