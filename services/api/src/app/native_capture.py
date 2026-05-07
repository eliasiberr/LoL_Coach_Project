"""Layer 8 native/local capture entry-gate contracts."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from hashlib import sha256
from typing import Final, Literal

from app.active_match_lockout import (
    ActiveMatchLockoutError,
    assert_post_game_source_session,
    is_operational_capture_status_allowed,
)
from app.tenant import TenantScope, assert_tenant_match

LAYER_8_READINESS_MANIFEST_VERSION: Final[str] = "l8.readiness.v1"
LAYER_8_NATIVE_CAPTURE_SCHEMA_VERSION: Final[str] = "l8.native-capture-contract.v1"
MAX_UPLOAD_TOKEN_TTL_SECONDS: Final[int] = 900
MIN_MATCH_LINK_CONFIDENCE: Final[float] = 0.75
ALLOWED_ACTIVE_UI_FIELDS: Final[frozenset[str]] = frozenset(
    {
        "game_detected",
        "logging_active",
        "recording_active",
        "local_storage_state",
        "upload_pending",
        "privacy_controls_available",
        "stop_capture_available",
        "analysis_after_match_message",
    }
)
FORBIDDEN_ACTIVE_UI_FIELDS: Final[frozenset[str]] = frozenset(
    {
        "tactical_recommendation",
        "map_prompt",
        "live_matchup_advice",
        "live_stats",
        "score",
        "gold",
        "cs",
        "objective_timer",
        "item_state",
        "ability_state",
        "summoner_spell_state",
        "enemy_tracking",
        "performance_label",
        "warning",
        "report_preview",
        "evidence_drawer",
        "coach_chat",
    }
)
PROHIBITED_LOCAL_LOG_FIELDS: Final[frozenset[str]] = frozenset(
    {
        "chat_logs",
        "keystrokes",
        "mouse_input",
        "microphone_audio",
        "screenshots",
        "unrelated_files",
        "broad_filesystem_data",
        "riot_api_key",
        "server_secret",
    }
)
LAYER_8_ENTRY_CRITERIA_IDS: Final[tuple[str, ...]] = (
    "FR-§16-L8-017",
    "FR-§16-L8-018",
    "FR-§16-L8-019",
    "FR-§16-L8-020",
    "FR-§16-L8-021",
    "FR-§16-L8-022",
    "FR-§16-L8-023",
    "FR-§16-L8-024",
    "FR-§16-L8-025",
)

LocalCaptureStateValue = Literal[
    "DISCONNECTED",
    "LINKED_IDLE",
    "CAPTURING_IN_GAME",
    "MATCH_ENDED_PENDING_UPLOAD",
    "UPLOADING_POST_GAME",
    "PROCESSING_POST_GAME",
    "REPORT_READY",
]
LocalUploadState = Literal["queued_locally", "accepted_post_game", "duplicate", "late_matched"]
LocalStorageState = Literal["healthy", "low_space", "blocked", "unknown"]
NativeCaptureBlockedResource = Literal[
    "layer_8_readiness",
    "native_capture_ui",
    "local_log_upload",
    "local_log_storage",
    "upload_token",
    "device_pairing_token",
    "match_linking",
    "source_session",
    "secrets",
]


class LocalCaptureState(StrEnum):
    DISCONNECTED = "DISCONNECTED"
    LINKED_IDLE = "LINKED_IDLE"
    CAPTURING_IN_GAME = "CAPTURING_IN_GAME"
    MATCH_ENDED_PENDING_UPLOAD = "MATCH_ENDED_PENDING_UPLOAD"
    UPLOADING_POST_GAME = "UPLOADING_POST_GAME"
    PROCESSING_POST_GAME = "PROCESSING_POST_GAME"
    REPORT_READY = "REPORT_READY"


@dataclass(frozen=True, slots=True)
class Layer8GateViolation:
    check_id: str
    error_code: str
    reason: str
    blocked_resource: NativeCaptureBlockedResource | str

    def as_quality_check_row(self) -> dict[str, str]:
        return {
            "check_id": self.check_id,
            "status": "blocked",
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_resource": self.blocked_resource,
        }


class Layer8NativeCaptureError(ValueError):
    def __init__(self, violation: Layer8GateViolation) -> None:
        super().__init__(violation.reason)
        self.violation = violation


@dataclass(frozen=True, slots=True)
class Layer8ReadinessCriterion:
    criterion_id: str
    test_id: str
    description: str
    passed: bool
    evidence: str


@dataclass(frozen=True, slots=True)
class Layer8ReadinessManifest:
    schema_version: str
    generated_by: str
    criteria: tuple[Layer8ReadinessCriterion, ...]
    ready_for_layer_8: bool
    blocking_criteria: tuple[str, ...]

    def as_dict(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "generated_by": self.generated_by,
            "ready_for_layer_8": self.ready_for_layer_8,
            "blocking_criteria": list(self.blocking_criteria),
            "criteria": [
                {
                    "criterion_id": criterion.criterion_id,
                    "test_id": criterion.test_id,
                    "description": criterion.description,
                    "passed": criterion.passed,
                    "evidence": criterion.evidence,
                }
                for criterion in self.criteria
            ],
        }


@dataclass(frozen=True, slots=True)
class ActiveCaptureStatusSurface:
    game_detected: bool
    logging_active: bool
    recording_active: bool
    local_storage_state: LocalStorageState
    upload_pending: bool
    privacy_controls_available: bool
    stop_capture_available: bool
    analysis_after_match_message: str
    extra_fields: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class LiveClientDataRecord:
    tenant_id: str
    user_id: str
    client_session_id: str
    source_session_state: str
    payload_fields: tuple[str, ...]
    quarantined: bool = True


@dataclass(frozen=True, slots=True)
class NativeUploadPolicy:
    auto_record_enabled: bool
    auto_upload_enabled: bool
    upload_opt_in: bool
    source_session_state: str
    client_session_id: str
    batch_index: int
    checksum_sha256: str


@dataclass(frozen=True, slots=True)
class NativeUploadDecision:
    upload_state: LocalUploadState
    idempotency_key: str
    enqueue_report_revision: bool
    support_label: str | None
    mutate_published_report: bool = False


@dataclass(frozen=True, slots=True)
class NativeUploadToken:
    tenant_id: str
    user_id: str
    device_id: str
    ttl_seconds: int
    scopes: tuple[str, ...]
    contains_riot_api_key: bool = False
    contains_server_secret: bool = False


@dataclass(frozen=True, slots=True)
class DevicePairingTokenPolicy:
    device_id: str
    scopes: tuple[str, ...]
    revocable: bool
    rotated_at_login: bool
    ttl_seconds: int
    signed_update_required: bool


@dataclass(frozen=True, slots=True)
class LocalLogPrivacyPolicy:
    collected_fields: tuple[str, ...]
    configured_folder_refs: tuple[str, ...]
    broad_filesystem_scanning: bool
    encrypted_at_rest: bool
    local_delete_controls: bool
    uninstall_delete_local_data: bool


@dataclass(frozen=True, slots=True)
class MatchLinkSignal:
    puuid_match: bool
    observed_start_end_match: bool
    duration_match: bool
    champion_match: bool
    role_match: bool
    platform_region_match: bool


@dataclass(frozen=True, slots=True)
class MatchLinkDecision:
    confidence: float
    matched: bool
    reasons: tuple[str, ...]


def build_layer_8_readiness_manifest(
    criteria: tuple[Layer8ReadinessCriterion, ...],
    *,
    generated_by: str = "T-L8-PERF-900",
) -> Layer8ReadinessManifest:
    criterion_ids = {criterion.criterion_id for criterion in criteria}
    missing = tuple(
        criterion_id
        for criterion_id in LAYER_8_ENTRY_CRITERIA_IDS
        if criterion_id not in criterion_ids
    )
    blocking = [
        criterion.criterion_id
        for criterion in criteria
        if criterion.criterion_id in LAYER_8_ENTRY_CRITERIA_IDS and not criterion.passed
    ]
    blocking.extend(missing)
    return Layer8ReadinessManifest(
        schema_version=LAYER_8_READINESS_MANIFEST_VERSION,
        generated_by=generated_by,
        criteria=criteria,
        ready_for_layer_8=not blocking,
        blocking_criteria=tuple(blocking),
    )


def validate_layer_8_readiness_manifest(
    manifest: Layer8ReadinessManifest,
) -> tuple[Layer8GateViolation, ...]:
    if manifest.ready_for_layer_8 and not manifest.blocking_criteria:
        return ()
    return tuple(
        Layer8GateViolation(
            check_id="T-L8-PERF-900",
            error_code="layer_8_entry_criterion_failed",
            reason=f"Layer 8 entry criterion is not satisfied: {criterion_id}.",
            blocked_resource="layer_8_readiness",
        )
        for criterion_id in manifest.blocking_criteria
    )


def validate_active_capture_status_surface(
    surface: ActiveCaptureStatusSurface,
) -> tuple[Layer8GateViolation, ...]:
    errors: list[Layer8GateViolation] = []
    forbidden = tuple(
        field for field in surface.extra_fields if field in FORBIDDEN_ACTIVE_UI_FIELDS
    )
    unknown = tuple(
        field
        for field in surface.extra_fields
        if field not in ALLOWED_ACTIVE_UI_FIELDS and field not in FORBIDDEN_ACTIVE_UI_FIELDS
    )
    if forbidden:
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-CC-006",
                error_code="forbidden_live_capture_ui_field",
                reason=(
                    f"Active capture UI cannot expose live coaching fields: {', '.join(forbidden)}."
                ),
                blocked_resource="native_capture_ui",
            )
        )
    if unknown:
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-CC-008",
                error_code="unreviewed_live_capture_ui_field",
                reason=f"Active capture UI fields need independent review: {', '.join(unknown)}.",
                blocked_resource="native_capture_ui",
            )
        )
    if "after match" not in surface.analysis_after_match_message.lower():
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-UT-010",
                error_code="missing_post_game_analysis_copy",
                reason="Active capture UI must say analysis is available after the match.",
                blocked_resource="native_capture_ui",
            )
        )
    if not surface.privacy_controls_available or not surface.stop_capture_available:
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-SEC-003",
                error_code="missing_privacy_or_stop_controls",
                reason=(
                    "Active capture UI needs privacy controls and a stop logging/recording control."
                ),
                blocked_resource="native_capture_ui",
            )
        )
    return tuple(errors)


def assert_live_client_record_quarantined(record: LiveClientDataRecord) -> None:
    if (
        is_operational_capture_status_allowed(record.source_session_state)
        and not record.quarantined
    ):
        raise Layer8NativeCaptureError(
            Layer8GateViolation(
                check_id="T-L8-CC-003",
                error_code="live_client_data_not_quarantined",
                reason="Live Client Data records must stay capture-only while a match is active.",
                blocked_resource="local_log_upload",
            )
        )


def assert_l8_post_game_operation(source_session_state: str, *, operation: str) -> None:
    try:
        assert_post_game_source_session(source_session_state, operation=operation)
    except ActiveMatchLockoutError as exc:
        raise Layer8NativeCaptureError(
            Layer8GateViolation(
                check_id="T-L8-UT-024",
                error_code=exc.violation.error_code,
                reason=exc.violation.reason,
                blocked_resource=exc.violation.blocked_operation,
            )
        ) from exc


def validate_local_log_privacy_policy(
    policy: LocalLogPrivacyPolicy,
) -> tuple[Layer8GateViolation, ...]:
    errors: list[Layer8GateViolation] = []
    forbidden_fields = tuple(
        field for field in policy.collected_fields if field in PROHIBITED_LOCAL_LOG_FIELDS
    )
    if forbidden_fields:
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-SEC-001",
                error_code="prohibited_local_log_field",
                reason=f"Local logs cannot collect: {', '.join(forbidden_fields)}.",
                blocked_resource="local_log_storage",
            )
        )
    if policy.broad_filesystem_scanning or not policy.configured_folder_refs:
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-PERF-002",
                error_code="broad_file_scanning_forbidden",
                reason="Native capture may use only explicitly configured folders.",
                blocked_resource="local_log_storage",
            )
        )
    if not policy.encrypted_at_rest or not policy.local_delete_controls:
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-SEC-002",
                error_code="local_log_protection_missing",
                reason="Local logs need protection at rest and local delete controls.",
                blocked_resource="local_log_storage",
            )
        )
    if not policy.uninstall_delete_local_data:
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-SEC-004",
                error_code="uninstall_delete_local_data_missing",
                reason="Uninstall must include a delete-local-data path.",
                blocked_resource="local_log_storage",
            )
        )
    return tuple(errors)


def local_log_idempotency_key(
    *,
    tenant_id: str,
    user_id: str,
    client_session_id: str,
    batch_index: int,
    checksum_sha256: str,
) -> str:
    material = "|".join(
        (
            tenant_id.strip(),
            user_id.strip(),
            client_session_id.strip(),
            str(batch_index),
            checksum_sha256.strip(),
        )
    )
    return sha256(material.encode("utf-8")).hexdigest()


def evaluate_native_upload_policy(
    *,
    scope: TenantScope,
    resource_tenant_id: str,
    resource_user_id: str,
    policy: NativeUploadPolicy,
    late_matched: bool = False,
    duplicate: bool = False,
) -> NativeUploadDecision:
    assert_tenant_match(
        scope,
        resource_tenant_id=resource_tenant_id,
        resource_user_id=resource_user_id,
        resource_name="local_log_upload",
    )
    if policy.auto_upload_enabled and not policy.auto_record_enabled:
        raise Layer8NativeCaptureError(
            Layer8GateViolation(
                check_id="T-L8-IT-002",
                error_code="auto_upload_requires_separate_recording_setting",
                reason="Auto-record and auto-upload must be separate explicit settings.",
                blocked_resource="local_log_upload",
            )
        )
    idempotency_key = local_log_idempotency_key(
        tenant_id=scope.tenant_id,
        user_id=scope.user_id,
        client_session_id=policy.client_session_id,
        batch_index=policy.batch_index,
        checksum_sha256=policy.checksum_sha256,
    )
    if duplicate:
        return NativeUploadDecision(
            upload_state="duplicate",
            idempotency_key=idempotency_key,
            enqueue_report_revision=False,
            support_label=None,
        )
    try:
        assert_post_game_source_session(policy.source_session_state, operation="local_log_upload")
    except ActiveMatchLockoutError:
        return NativeUploadDecision(
            upload_state="queued_locally",
            idempotency_key=idempotency_key,
            enqueue_report_revision=False,
            support_label=None,
        )
    if policy.auto_upload_enabled and not policy.upload_opt_in:
        raise Layer8NativeCaptureError(
            Layer8GateViolation(
                check_id="T-L8-IT-002",
                error_code="auto_upload_requires_explicit_opt_in",
                reason="Auto-upload can run only after match completion and explicit opt-in.",
                blocked_resource="local_log_upload",
            )
        )
    return NativeUploadDecision(
        upload_state="late_matched" if late_matched else "accepted_post_game",
        idempotency_key=idempotency_key,
        enqueue_report_revision=late_matched,
        support_label="local_log_supported" if late_matched else None,
        mutate_published_report=False,
    )


def validate_native_upload_token(token: NativeUploadToken) -> tuple[Layer8GateViolation, ...]:
    errors: list[Layer8GateViolation] = []
    if token.ttl_seconds <= 0 or token.ttl_seconds > MAX_UPLOAD_TOKEN_TTL_SECONDS:
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-CC-012",
                error_code="upload_token_ttl_invalid",
                reason="Native upload tokens must be short-lived.",
                blocked_resource="upload_token",
            )
        )
    if "local_log_upload" not in token.scopes:
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-CC-012",
                error_code="upload_token_scope_missing",
                reason="Native upload tokens require an explicit local_log_upload scope.",
                blocked_resource="upload_token",
            )
        )
    if token.contains_riot_api_key or token.contains_server_secret:
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-CC-013",
                error_code="native_token_secret_exposure",
                reason="Native upload tokens must not contain Riot API keys or server secrets.",
                blocked_resource="secrets",
            )
        )
    return tuple(errors)


def validate_device_pairing_token_policy(
    policy: DevicePairingTokenPolicy,
) -> tuple[Layer8GateViolation, ...]:
    errors: list[Layer8GateViolation] = []
    if not policy.revocable or not policy.rotated_at_login or policy.ttl_seconds <= 0:
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-PERF-003",
                error_code="device_pairing_token_not_revocable_scoped_rotated",
                reason="Device pairing tokens must be revocable, scoped, and rotated.",
                blocked_resource="device_pairing_token",
            )
        )
    if "device_pairing" not in policy.scopes:
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-PERF-004",
                error_code="device_pairing_scope_missing",
                reason="Native device registration requires an explicit device_pairing scope.",
                blocked_resource="device_pairing_token",
            )
        )
    if not policy.signed_update_required:
        errors.append(
            Layer8GateViolation(
                check_id="T-L8-UT-015",
                error_code="signed_native_update_required",
                reason="Native updates must be signed before release.",
                blocked_resource="device_pairing_token",
            )
        )
    return tuple(errors)


def score_match_link(signals: MatchLinkSignal) -> MatchLinkDecision:
    weights = {
        "puuid_match": 0.35,
        "observed_start_end_match": 0.2,
        "duration_match": 0.15,
        "champion_match": 0.1,
        "role_match": 0.1,
        "platform_region_match": 0.1,
    }
    reasons = tuple(field for field in weights if getattr(signals, field))
    confidence = round(
        sum(weight for field, weight in weights.items() if getattr(signals, field)),
        2,
    )
    return MatchLinkDecision(
        confidence=confidence,
        matched=confidence >= MIN_MATCH_LINK_CONFIDENCE,
        reasons=reasons,
    )
