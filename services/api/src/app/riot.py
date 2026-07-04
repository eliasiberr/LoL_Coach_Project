import json
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from hashlib import sha256
from hmac import compare_digest
from http.client import HTTPException as HttpClientException
from http.client import HTTPSConnection
from time import perf_counter
from typing import Final, Protocol, cast
from urllib.parse import quote, urlencode, urlsplit

from app.settings import ApiSettings


class RiotPlatformRoute(StrEnum):
    BR1 = "br1"
    EUN1 = "eun1"
    EUW1 = "euw1"
    JP1 = "jp1"
    KR = "kr"
    LA1 = "la1"
    LA2 = "la2"
    NA1 = "na1"
    OC1 = "oc1"
    PH2 = "ph2"
    RU = "ru"
    SG2 = "sg2"
    TH2 = "th2"
    TR1 = "tr1"
    TW2 = "tw2"
    VN2 = "vn2"


class RiotRegionalRoute(StrEnum):
    AMERICAS = "americas"
    ASIA = "asia"
    EUROPE = "europe"
    SEA = "sea"


class RiotVerificationLevel(StrEnum):
    MANUAL_PREVIEW = "manual_preview"
    RSO_VERIFIED = "rso_verified"
    APPROVED_VERIFIED = "approved_verified"


class RiotRawSnapshotType(StrEnum):
    MATCH_DETAIL = "match_detail"
    MATCH_TIMELINE = "match_timeline"


class MatchQueueScope(StrEnum):
    RANKED_SOLO_DUO = "ranked_solo_duo"
    RANKED_FLEX = "ranked_flex"


class UserMatchSubjectScope(StrEnum):
    MANUAL_PREVIEW_TARGET = "manual_preview_target"
    VERIFIED_USER = "verified_user"
    SAMPLE = "sample"


class ManualPreviewDurableFeatureSurface(StrEnum):
    MISTAKE_PATTERN_OCCURRENCE = "mistake_pattern_occurrences"
    ACTIVE_HABIT = "active_habits"
    COACH_CHAT_THREAD = "coach_chat_threads"
    PRIVATE_REVIEWED_HISTORY_CHAT = "private_reviewed_history_chat"
    SHARE_LINK = "share_links"
    SHAREABLE_PROGRESS_PROFILE = "shareable_progress_profiles"
    PAID_ACCOUNT_HISTORY = "paid_account_history"
    ACCOUNT_OWNERSHIP_CLAIM = "account_ownership_claim"
    VOD_ACCOUNT_LINK = "vod_account_link"


L4_MANUAL_PREVIEW_DURABLE_FEATURE_SURFACES: tuple[ManualPreviewDurableFeatureSurface, ...] = (
    ManualPreviewDurableFeatureSurface.MISTAKE_PATTERN_OCCURRENCE,
    ManualPreviewDurableFeatureSurface.ACTIVE_HABIT,
    ManualPreviewDurableFeatureSurface.PRIVATE_REVIEWED_HISTORY_CHAT,
    ManualPreviewDurableFeatureSurface.PAID_ACCOUNT_HISTORY,
    ManualPreviewDurableFeatureSurface.SHAREABLE_PROGRESS_PROFILE,
)


class L1EvidenceScope(StrEnum):
    RIOT_TIMELINE = "riot_timeline"
    RIOT_MATCH_DETAIL = "riot_match_detail"
    REPLAY_WORLD_VOD = "replay_world_vod"
    UPLOADED_PLAYER_POV_VOD = "uploaded_player_pov_vod"


REGIONAL_ROUTE_BY_PLATFORM: dict[RiotPlatformRoute, RiotRegionalRoute] = {
    RiotPlatformRoute.BR1: RiotRegionalRoute.AMERICAS,
    RiotPlatformRoute.LA1: RiotRegionalRoute.AMERICAS,
    RiotPlatformRoute.LA2: RiotRegionalRoute.AMERICAS,
    RiotPlatformRoute.NA1: RiotRegionalRoute.AMERICAS,
    RiotPlatformRoute.OC1: RiotRegionalRoute.SEA,
    RiotPlatformRoute.PH2: RiotRegionalRoute.SEA,
    RiotPlatformRoute.SG2: RiotRegionalRoute.SEA,
    RiotPlatformRoute.TH2: RiotRegionalRoute.SEA,
    RiotPlatformRoute.TW2: RiotRegionalRoute.SEA,
    RiotPlatformRoute.VN2: RiotRegionalRoute.SEA,
    RiotPlatformRoute.EUN1: RiotRegionalRoute.EUROPE,
    RiotPlatformRoute.EUW1: RiotRegionalRoute.EUROPE,
    RiotPlatformRoute.RU: RiotRegionalRoute.EUROPE,
    RiotPlatformRoute.TR1: RiotRegionalRoute.EUROPE,
    RiotPlatformRoute.JP1: RiotRegionalRoute.ASIA,
    RiotPlatformRoute.KR: RiotRegionalRoute.ASIA,
}


QUEUE_SCOPE_BY_QUEUE_ID: dict[int, MatchQueueScope] = {
    420: MatchQueueScope.RANKED_SOLO_DUO,
    440: MatchQueueScope.RANKED_FLEX,
}

L1_COMPLIANCE_GATE_IDS: tuple[str, ...] = (
    "T-L1-CC-010",
    "T-L1-CC-011",
    "T-L1-CC-012",
    "T-L1-CC-013",
    "T-L1-CC-014",
    "T-L1-CC-015",
    "T-L1-CC-016",
    "T-L1-CC-017",
    "T-L1-CC-018",
    "T-L1-CC-019",
    "T-L1-UT-078",
)

L1_PERFORMANCE_GATE_IDS: tuple[str, ...] = (
    "T-L1-PERF-001",
    "T-L1-PERF-002",
    "T-L1-PERF-003",
)

CANONICAL_SUPPORT_LABELS: tuple[str, ...] = (
    "vod_confirmed",
    "timeline_supported",
    "local_log_supported",
    "stat_inferred",
    "knowledge_based",
    "limited_data",
)

L2_TIMELINE_CANDIDATE_CLAIM_GATE_IDS: tuple[str, ...] = (
    "T-L2-CC-020",
    "T-L2-CC-022",
    "T-L2-CC-023",
    "T-L2-CC-024",
    "T-L2-CC-025",
    "T-L2-CC-026",
    "T-L2-CC-027",
    "T-L2-CC-028",
    "T-L2-CC-029",
    "T-L2-CC-030",
    "T-L2-CC-031",
    "T-L2-UT-341",
    "T-L2-CT-012",
    "T-L2-UT-339",
    "T-L2-CT-009",
    "T-L2-CT-010",
    "T-L2-CT-011",
)

# Remakes and early surrenders end before there is enough play to coach
# honestly; the report blocks with an explanatory gate instead of erroring.
MIN_REVIEWABLE_GAME_DURATION_SECONDS = 300

L2_TIMELINE_REPORT_SCHEMA_VERSION = "l2.timeline-coach-card.v1"
L2_TIMELINE_REVIEW_WINDOW_SCHEMA_VERSION = "l2.review-window.v1"
L2_TIMELINE_FINDING_SCHEMA_VERSION = "l2.coaching-finding.v1"
L2_TIMELINE_EVIDENCE_SCHEMA_VERSION = "l2.evidence-ref.v1"
L2_TIMELINE_QUALITY_CHECK_SCHEMA_VERSION = "l2.quality-check.v1"
L2_TIMELINE_REPORT_GENERATOR_VERSION = "timeline-coach-card-deterministic.v1"

ROLE_BY_RIOT_POSITION: Final[dict[str, str]] = {
    "TOP": "top",
    "JUNGLE": "jungle",
    "MIDDLE": "mid",
    "BOTTOM": "adc",
    "UTILITY": "support",
}
RANK_BAND_BY_TIER: Final[dict[str, str]] = {
    "iron": "iron_bronze_silver",
    "bronze": "iron_bronze_silver",
    "silver": "iron_bronze_silver",
    "gold": "gold_platinum_emerald",
    "platinum": "gold_platinum_emerald",
    "emerald": "gold_platinum_emerald",
    "diamond": "diamond_master",
    "master": "diamond_master",
    "grandmaster": "grandmaster_challenger",
    "challenger": "grandmaster_challenger",
}
COACHING_DEPTH_PROFILES: Final[dict[str, dict[str, object]]] = {
    "iron_bronze_silver": {
        "profile_key": "single_fundamental_plain_language",
        "rank_band": "iron_bronze_silver",
        "candidate_selection": "Pick one observable fundamental mistake or repeatable strength.",
        "model_context": "Use plain language, minimal theory, and avoid overload.",
        "validation": "Block unsupported precision and require a clear next-game habit.",
        "final_prose": "Short, concrete, and focused on one visible cue.",
        "habit_generation": "One observable habit with a simple success metric.",
        "memory_matching": "Match broad role pattern plus repeated outcome.",
    },
    "gold_platinum_emerald": {
        "profile_key": "moderate_role_pattern_specificity",
        "rank_band": "gold_platinum_emerald",
        "candidate_selection": (
            "Prefer timing, reset, objective, wave, vision, and fight-entry patterns."
        ),
        "model_context": "Use moderate role specificity and explain the tradeoff.",
        "validation": "Require role/rank fit and evidence limits before publication.",
        "final_prose": "Tie the moment to a role responsibility without sprawling.",
        "habit_generation": "One role-specific habit that can be checked over three ranked games.",
        "memory_matching": "Match role taxonomy, habit key, and selected-window outcome.",
    },
    "diamond_master": {
        "profile_key": "high_precision_tempo_information_execution",
        "rank_band": "diamond_master",
        "candidate_selection": (
            "Prefer tempo, matchup windows, information use, sequencing, and execution tradeoffs."
        ),
        "model_context": "Use precise League vocabulary only when the evidence supports it.",
        "validation": "Block shallow generic advice and unsupported visual claims.",
        "final_prose": "Be specific about timing, alternative, and consequence.",
        "habit_generation": "One precise checkpoint that reduces repeat decision errors.",
        "memory_matching": "Match fine-grained role taxonomy and rank-depth profile.",
    },
    "grandmaster_challenger": {
        "profile_key": "intricate_evidence_backed_decision_tree",
        "rank_band": "grandmaster_challenger",
        "candidate_selection": (
            "Prefer small high-leverage errors with strong evidence and explicit limits."
        ),
        "model_context": (
            "Use decision-tree reasoning, but cite what is known, inferred, and unknown."
        ),
        "validation": "Require stronger support and visible uncertainty for intricate claims.",
        "final_prose": "Precise, evidence-backed, and explicit about narrow alternatives.",
        "habit_generation": "One high-signal habit linked to a repeat decision branch.",
        "memory_matching": "Match exact role taxonomy, habit key, and evidence strength.",
    },
}
SUPPORTED_RANK_CONTEXT_SOURCES: Final[frozenset[str]] = frozenset(
    {"verified_riot_ranked_tier", "user_declared_unverified", "unknown", "test_fixture"}
)
DEFAULT_RANK_BAND: Final[str] = "gold_platinum_emerald"
DEFAULT_COACHING_DEPTH: Final[str] = "moderate_role_pattern_specificity"
UNKNOWN_RANK_VISIBLE_LIMIT: Final[str] = (
    "Rank context is unknown; coaching uses conservative Gold-Platinum-Emerald depth and "
    "must not infer exact rank."
)
USER_DECLARED_RANK_VISIBLE_LIMIT: Final[str] = (
    "Rank tier was user-declared and unverified; it calibrates coaching language only and "
    "does not unlock durable paid history, private profile, VOD ownership, or account claims."
)
ROLE_TAXONOMY_KEY_BY_ROLE: Final[dict[str, str]] = {
    "top": "top_side_lane_pressure_objective_timing",
    "jungle": "jungle_objective_crossmap_farm_tradeoff",
    "mid": "mid_river_objective_jungle_entrance_skirmish",
    "adc": "adc_farm_retention_cs_reset_item_spike",
    "support": "support_vision_denial_objective_ward_timing",
}
HABIT_PATTERN_KEY_BY_ROLE: Final[dict[str, str]] = {
    "top": "top_reset_or_hover_before_objective",
    "jungle": "jungle_reset_before_spawn_timer",
    "mid": "mid_reset_before_objective_timer",
    "adc": "adc_reset_before_objective",
    "support": "support_setup_vision_before_objective",
}


class RiotApiError(RuntimeError):
    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


def _coaching_depth_profile(rank_band: str) -> dict[str, object]:
    try:
        return dict(COACHING_DEPTH_PROFILES[rank_band])
    except KeyError:
        return dict(COACHING_DEPTH_PROFILES[DEFAULT_RANK_BAND])


def _default_coaching_depth_profile() -> dict[str, object]:
    return _coaching_depth_profile(DEFAULT_RANK_BAND)


def _visible_limits_for_rank_context(
    *,
    rank_context_source: str,
    rank_tier: str | None,
) -> tuple[str, ...]:
    limits: list[str] = []
    if rank_context_source == "unknown":
        limits.append(UNKNOWN_RANK_VISIBLE_LIMIT)
    if rank_context_source == "user_declared_unverified":
        limits.append(USER_DECLARED_RANK_VISIBLE_LIMIT)
    if rank_tier is None:
        limits.append("No exact ranked tier is available on the evidence spine.")
    return tuple(dict.fromkeys(limits))


def _rank_band_for_rank_tier(rank_tier: str | None) -> str:
    if rank_tier is None:
        return DEFAULT_RANK_BAND
    normalized_tier = rank_tier.strip().lower().replace(" ", "_")
    try:
        return RANK_BAND_BY_TIER[normalized_tier]
    except KeyError as exc:
        raise RiotApiError(
            "rank tier must be one of Iron, Bronze, Silver, Gold, Platinum, Emerald, "
            "Diamond, Master, Grandmaster, or Challenger",
            status_code=422,
        ) from exc


def _normalized_rank_context_source(
    *,
    rank_context_source: str | None,
    rank_tier: str | None,
    verification_level: RiotVerificationLevel,
) -> str:
    if rank_context_source is not None and rank_context_source.strip():
        normalized_source = rank_context_source.strip().lower()
    elif rank_tier is None:
        normalized_source = "unknown"
    elif verification_level is RiotVerificationLevel.MANUAL_PREVIEW:
        normalized_source = "user_declared_unverified"
    else:
        normalized_source = "verified_riot_ranked_tier"

    if normalized_source not in SUPPORTED_RANK_CONTEXT_SOURCES:
        raise RiotApiError("rank context source is not supported", status_code=422)
    if normalized_source == "verified_riot_ranked_tier" and rank_tier is None:
        raise RiotApiError("verified Riot rank context requires rank_tier", status_code=422)
    if normalized_source == "unknown" and rank_tier is not None:
        raise RiotApiError("unknown rank context cannot include rank_tier", status_code=422)
    return normalized_source


def _normalized_rank_tier(rank_tier: str | None) -> str | None:
    if rank_tier is None:
        return None
    normalized = rank_tier.strip().lower().replace(" ", "_")
    if not normalized:
        return None
    _rank_band_for_rank_tier(normalized)
    return normalized


def _role_key_for_participant(participant: "NormalizedMatchParticipantRow") -> str:
    subject_position = _ranked_subject_position(participant)
    role = ROLE_BY_RIOT_POSITION.get(subject_position)
    if role is None:
        # Remake leftovers and AFK/DC data can leave the subject without a
        # mapped position. Coach with role-neutral language instead of making
        # the match unreviewable; taxonomy and habit lookups fall back safely.
        return "unknown"
    return role


def _role_taxonomy_key_for_context(*, role: str, window_type: str | None = None) -> str:
    if role == "adc" and window_type == "death_before_objective":
        return "adc_farm_retention_cs_reset_item_spike"
    if role == "jungle" and window_type == "farm_drop":
        return "jungle_clear_camp_tempo_recall"
    return ROLE_TAXONOMY_KEY_BY_ROLE.get(role, "adc_farm_retention_cs_reset_item_spike")


def _habit_pattern_key_for_role(role: str) -> str:
    return HABIT_PATTERN_KEY_BY_ROLE.get(role, "adc_reset_before_objective")


def _role_rank_context_payload(row: object) -> dict[str, object]:
    rank_band = str(getattr(row, "rank_band", DEFAULT_RANK_BAND))
    return {
        "role": str(getattr(row, "role", "adc")),
        "rank_band": rank_band,
        "rank_context_source": str(getattr(row, "rank_context_source", "unknown")),
        "rank_tier": getattr(row, "rank_tier", None),
        "coaching_depth": getattr(row, "coaching_depth", DEFAULT_COACHING_DEPTH),
        "coaching_depth_profile": dict(
            cast(Mapping[str, object], getattr(row, "coaching_depth_profile", {}))
            or _coaching_depth_profile(rank_band)
        ),
        "role_taxonomy_key": str(
            getattr(row, "role_taxonomy_key", _role_taxonomy_key_for_context(role="adc"))
        ),
        "habit_pattern_key": str(
            getattr(row, "habit_pattern_key", _habit_pattern_key_for_role("adc"))
        ),
        "visible_limits": list(cast(tuple[str, ...], getattr(row, "visible_limits", ()))),
    }


def _role_rank_context_value(
    context: Mapping[str, object] | None,
    key: str,
) -> object | None:
    if context is None:
        return None
    return context.get(key)


@dataclass(frozen=True, slots=True)
class RiotRateLimitRetryPlan:
    endpoint_family: str
    platform_route: str | None
    regional_route: str
    request_url_family: str
    retry_after_seconds: int
    rate_limit_type: str | None
    idempotency_key: str
    no_duplicate_write_guarantee: bool = True
    durable_snapshots_written: bool = False
    derived_metrics_written: bool = False
    review_windows_written: bool = False

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


class RiotRateLimitedError(RiotApiError):
    def __init__(self, retry_plan: RiotRateLimitRetryPlan) -> None:
        super().__init__(
            f"Riot API rate limited: {retry_plan.endpoint_family}",
            status_code=429,
        )
        self.retry_plan = retry_plan


class RiotAccountTransport(Protocol):
    def get_json_response(
        self,
        *,
        url: str,
        headers: Mapping[str, str],
        timeout_seconds: float,
    ) -> "RiotJsonResponse": ...

    def get_json(
        self,
        *,
        url: str,
        headers: Mapping[str, str],
        timeout_seconds: float,
    ) -> Mapping[str, object]: ...


@dataclass(frozen=True, slots=True)
class RiotJsonResponse:
    status_code: int
    headers: Mapping[str, str]
    payload: object


class UrllibRiotAccountTransport:
    def get_json_response(
        self,
        *,
        url: str,
        headers: Mapping[str, str],
        timeout_seconds: float,
    ) -> RiotJsonResponse:
        parsed_url = urlsplit(url)
        if parsed_url.scheme != "https" or parsed_url.hostname is None:
            raise RiotApiError("Riot API URL must use HTTPS")
        if not parsed_url.hostname.endswith(".api.riotgames.com"):
            raise RiotApiError("Riot API URL host is not allowed")

        connection = HTTPSConnection(parsed_url.hostname, timeout=timeout_seconds)
        path = parsed_url.path
        if parsed_url.query:
            path = f"{path}?{parsed_url.query}"
        try:
            connection.request("GET", path, headers=dict(headers))
            response = connection.getresponse()
            response_headers = {key.lower(): value for key, value in response.getheaders()}
            raw_payload = response.read().decode("utf-8")
        except (OSError, HttpClientException) as exc:
            raise RiotApiError("Riot API lookup could not be completed") from exc
        finally:
            connection.close()

        payload: object = None
        if raw_payload:
            try:
                payload = json.JSONDecoder().decode(raw_payload)
            except json.JSONDecodeError as exc:
                raise RiotApiError("Riot API lookup returned invalid JSON") from exc

        return RiotJsonResponse(
            status_code=response.status,
            headers=response_headers,
            payload=payload,
        )

    def get_json(
        self,
        *,
        url: str,
        headers: Mapping[str, str],
        timeout_seconds: float,
    ) -> Mapping[str, object]:
        response = self.get_json_response(
            url=url,
            headers=headers,
            timeout_seconds=timeout_seconds,
        )
        if response.status_code >= 400:
            raise RiotApiError("Riot account lookup failed", status_code=response.status_code)
        payload = response.payload
        if not isinstance(payload, dict):
            raise RiotApiError("Riot account lookup returned an invalid payload")
        return cast(Mapping[str, object], payload)


@dataclass(frozen=True, slots=True)
class RiotAccountOwnershipTables:
    profile_table: str = "riot_account_profiles"
    account_link_table: str = "user_riot_account_links"
    profile_is_global_riot_identity: bool = True
    profile_contains_tenant_scope: bool = False
    profile_contains_ownership_claim: bool = False
    account_link_contains_tenant_scope: bool = True
    account_link_contains_ownership_verification: bool = True

    def as_dict(self) -> dict[str, str | bool]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ManualPreviewPolicy:
    verification_level: str = "manual_preview"
    subject_label: str = "selected participant"
    durable_features_allowed: bool = False
    ownership_verified: bool = False
    memory_promotion_allowed: bool = False
    private_chat_allowed: bool = False
    paid_history_allowed: bool = False
    shareable_profile_allowed: bool = False
    vod_account_link_allowed: bool = False

    def as_dict(self) -> dict[str, str | bool]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class UserMatchSubjectPolicy:
    subject_label: str
    verification_level: str
    ownership_claim_allowed: bool
    durable_features_allowed: bool
    memory_promotion_allowed: bool
    private_chat_allowed: bool
    paid_history_allowed: bool
    share_link_allowed: bool
    later_layer_surfaces_enabled: bool = False

    def as_dict(self) -> dict[str, str | bool]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ManualLookupPreview:
    manual_lookup_session_id: str
    flow_label: str
    preview_label: str
    requested_riot_id: str
    platform_route: str
    regional_route: str
    verification_level: str
    subject_label: str
    retention_expires_at: str
    durable_features_allowed: bool
    ownership_claim_allowed: bool
    public_custom_match_history_visible: bool
    custom_match_history_opt_in_required: bool
    memory_promotion_allowed: bool
    private_chat_allowed: bool
    paid_history_allowed: bool
    shareable_profile_allowed: bool
    vod_account_link_allowed: bool
    post_game_only: bool = True
    public_history_reason: str = (
        "public custom-match history stays hidden unless the relevant player opts in"
    )

    def as_dict(self) -> dict[str, str | bool]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ManualPreviewDurableFeatureGateDecision:
    user_match_subject_id: str
    verification_level: str
    requested_surface: str
    allowed: bool
    reason_code: str
    reason: str
    no_durable_row_written: bool = True
    post_game_only: bool = True
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class SavedProfileAccountLinkGateDecision:
    user_match_subject_id: str
    verification_level: str
    allowed: bool
    reason_code: str
    reason: str
    ownership_verified: bool
    riot_account_profile_id: str | None
    riot_account_link_id: str | None
    durable_features_allowed: bool
    no_saved_profile_row_written: bool = True
    post_game_only: bool = True
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class L1EvidenceScopeBoundaryDecision:
    evidence_scope: str
    claim_requires_player_pov: bool
    allowed: bool
    reason_code: str
    reason: str
    support_label_downgrade: str | None
    post_game_only: bool = True
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class PuuidResolution:
    requested_riot_id: str
    puuid: str
    game_name: str
    tag_line: str
    platform_route: str
    regional_route: str
    account_v1_url: str
    verification_level: str
    subject_label: str
    profile_table: str
    account_link_table: str
    ownership_claim_allowed: bool
    durable_features_allowed: bool
    memory_promotion_allowed: bool
    private_chat_allowed: bool
    paid_history_allowed: bool
    shareable_profile_allowed: bool
    vod_account_link_allowed: bool
    post_game_only: bool = True

    def as_dict(self) -> dict[str, str | bool]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class MatchListImportResult:
    status: str
    puuid: str
    platform_route: str
    regional_route: str
    match_v5_url: str
    idempotency_key: str
    imported_match_ids: tuple[str, ...]
    duplicate_match_ids_suppressed: tuple[str, ...]
    requested_count: int
    start: int
    retry_after_seconds: int | None
    rate_limit_type: str | None
    rate_limit_retry_plan: RiotRateLimitRetryPlan | None = None
    endpoint_family: str = "match_list"
    request_url_family: str = "match-v5:match-ids-by-puuid"
    no_duplicate_write_guarantee: bool = True
    post_game_only: bool = True
    durable_snapshots_written: bool = False
    report_generation_started: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class RiotRawSnapshot:
    id: str
    tenant_id: str
    user_id: str
    source_session_id: str
    riot_match_id: str
    platform_route: str
    regional_route: str
    snapshot_type: str
    payload: Mapping[str, object]
    payload_sha256: str
    idempotency_key: str
    fetched_at: str
    post_game_only: bool = True
    retrieval_allowed: bool = True
    model_context_allowed: bool = True

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class MatchDetailTimelineImportResult:
    status: str
    riot_match_id: str
    platform_route: str
    regional_route: str
    source_session_id: str
    match_detail_url: str
    match_timeline_url: str
    match_detail_snapshot: RiotRawSnapshot
    match_timeline_snapshot: RiotRawSnapshot
    post_game_only: bool = True
    durable_snapshots_written: bool = True
    report_generation_started: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class NormalizedMatchRow:
    riot_match_id: str
    platform_route: str
    regional_route: str
    queue_scope: str
    game_version: str | None
    game_creation_ms: int
    game_duration_seconds: int
    ended_at: str | None

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class NormalizedMatchParticipantRow:
    id: str
    riot_match_id: str
    participant_id: int
    puuid: str
    riot_id_game_name: str | None
    riot_id_tag_line: str | None
    team_id: int
    champion_id: int
    champion_name: str
    team_position: str
    individual_position: str
    win: bool
    kills: int
    deaths: int
    assists: int

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class NormalizedUserMatchSubjectRow:
    id: str
    tenant_id: str
    user_id: str
    riot_account_profile_id: str | None
    riot_account_link_id: str | None
    manual_lookup_session_id: str | None
    riot_match_id: str
    participant_id: int
    puuid: str
    subject_scope: str
    verification_level: str
    ownership_verified: bool
    ownership_claim_allowed: bool
    durable_features_allowed: bool
    memory_allowed: bool
    private_chat_allowed: bool
    paid_history_allowed: bool
    share_profile_allowed: bool
    retention_expires_at: str | None
    role: str = "adc"
    rank_band: str = DEFAULT_RANK_BAND
    rank_context_source: str = "unknown"
    rank_tier: str | None = None
    coaching_depth: str = DEFAULT_COACHING_DEPTH
    coaching_depth_profile: Mapping[str, object] = field(
        default_factory=_default_coaching_depth_profile
    )
    role_taxonomy_key: str = "adc_farm_retention_cs_reset_item_spike"
    habit_pattern_key: str = "adc_reset_before_objective"
    visible_limits: tuple[str, ...] = (UNKNOWN_RANK_VISIBLE_LIMIT,)

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class NormalizedMatchSubjectRowsResult:
    status: str
    match: NormalizedMatchRow
    participants: tuple[NormalizedMatchParticipantRow, ...]
    user_match_subject: NormalizedUserMatchSubjectRow
    post_game_only: bool = True
    durable_rows_ready: bool = True
    report_generation_started: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class DerivedMetricRow:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    user_match_subject_id: str
    metric_type: str
    window_start_ms: int | None
    window_end_ms: int | None
    value_json: Mapping[str, object]
    input_digest: str
    role: str = "adc"
    rank_band: str = DEFAULT_RANK_BAND
    rank_context_source: str = "unknown"
    rank_tier: str | None = None
    coaching_depth: str = DEFAULT_COACHING_DEPTH
    coaching_depth_profile: Mapping[str, object] = field(
        default_factory=_default_coaching_depth_profile
    )
    role_taxonomy_key: str = "adc_farm_retention_cs_reset_item_spike"
    habit_pattern_key: str = "adc_reset_before_objective"
    visible_limits: tuple[str, ...] = (UNKNOWN_RANK_VISIBLE_LIMIT,)

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class EvidenceItemRow:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    user_match_subject_id: str
    source_object_id: str | None
    evidence_type: str
    support_label: str
    summary: str
    payload: Mapping[str, object]
    role: str = "adc"
    rank_band: str = DEFAULT_RANK_BAND
    rank_context_source: str = "unknown"
    rank_tier: str | None = None
    coaching_depth: str = DEFAULT_COACHING_DEPTH
    coaching_depth_profile: Mapping[str, object] = field(
        default_factory=_default_coaching_depth_profile
    )
    role_taxonomy_key: str = "adc_farm_retention_cs_reset_item_spike"
    habit_pattern_key: str = "adc_reset_before_objective"
    visible_limits: tuple[str, ...] = (UNKNOWN_RANK_VISIBLE_LIMIT,)
    retrieval_allowed: bool = True
    source_deleted_at: str | None = None

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ReviewWindowRow:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    match_id: str
    user_match_subject_id: str
    schema_version: str
    window_type: str
    status: str
    start_ms: int
    end_ms: int
    primary_evidence_item_id: str | None
    selection_reason: str | None
    support_label: str
    evidence_scope: str
    role: str = "adc"
    rank_band: str = DEFAULT_RANK_BAND
    rank_context_source: str = "unknown"
    rank_tier: str | None = None
    coaching_depth: str = DEFAULT_COACHING_DEPTH
    coaching_depth_profile: Mapping[str, object] = field(
        default_factory=_default_coaching_depth_profile
    )
    role_taxonomy_key: str = "adc_farm_retention_cs_reset_item_spike"
    habit_pattern_key: str = "adc_reset_before_objective"
    visible_limits: tuple[str, ...] = (UNKNOWN_RANK_VISIBLE_LIMIT,)
    source_mode: str = "riot_timeline"
    post_game_only: bool = True
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class DerivedMetricsReviewWindowsResult:
    status: str
    derived_metrics: tuple[DerivedMetricRow, ...]
    evidence_items: tuple[EvidenceItemRow, ...]
    review_windows: tuple[ReviewWindowRow, ...]
    post_game_only: bool = True
    claims_generated: bool = False
    report_generation_started: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class DerivedMatchCandidate:
    match: NormalizedMatchRow
    participants: tuple[NormalizedMatchParticipantRow, ...]
    user_match_subject: NormalizedUserMatchSubjectRow
    derived_result: DerivedMetricsReviewWindowsResult


@dataclass(frozen=True, slots=True)
class RankedRoleMatchFilterDecision:
    riot_match_id: str
    tenant_id: str
    user_id: str
    eligible: bool
    reason_code: str
    reason: str
    queue_scope: str
    subject_position: str
    champion_name: str
    role: str = "adc"
    rank_band: str = DEFAULT_RANK_BAND
    rank_context_source: str = "unknown"
    rank_tier: str | None = None
    coaching_depth: str = DEFAULT_COACHING_DEPTH
    role_taxonomy_key: str = "adc_farm_retention_cs_reset_item_spike"
    habit_pattern_key: str = "adc_reset_before_objective"
    visible_limits: tuple[str, ...] = (UNKNOWN_RANK_VISIBLE_LIMIT,)
    post_game_only: bool = True
    claims_generated: bool = False
    report_generation_started: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class CompactEligibleMatchPick:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    user_match_subject_id: str
    champion_name: str
    queue_scope: str
    ended_at: str | None
    primary_window_type: str
    primary_window_start_ms: int
    primary_window_end_ms: int
    primary_evidence_item_id: str | None
    candidate_window_count: int
    selection_score: int
    selection_reason: str
    role: str = "adc"
    rank_band: str = DEFAULT_RANK_BAND
    rank_context_source: str = "unknown"
    rank_tier: str | None = None
    coaching_depth: str = DEFAULT_COACHING_DEPTH
    role_taxonomy_key: str = "adc_farm_retention_cs_reset_item_spike"
    habit_pattern_key: str = "adc_reset_before_objective"
    visible_limits: tuple[str, ...] = (UNKNOWN_RANK_VISIBLE_LIMIT,)

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class CompactEligibleMatchPickerResult:
    status: str
    eligible_matches: tuple[CompactEligibleMatchPick, ...]
    rejected_match_ids: tuple[str, ...]
    filter_decisions: tuple[RankedRoleMatchFilterDecision, ...]
    post_game_only: bool = True
    claims_generated: bool = False
    report_generation_started: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TimelineCandidateClaimEvidenceRef:
    id: str
    claim_id: str
    tenant_id: str
    user_id: str
    evidence_item_id: str
    evidence_item_source_object_id: str | None
    ref_role: str
    evidence_scope: str
    support_label: str
    retrieval_allowed: bool
    source_deleted_at: str | None
    compatibility: Mapping[str, object]

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TimelineCandidateClaim:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    user_match_subject_id: str
    review_window_id: str
    claim_order: int
    claim_role: str
    claim_type: str
    claim_text: str
    support_label: str
    confidence: float
    confidence_reason: str
    known: tuple[str, ...]
    inferred: tuple[str, ...]
    unknown: tuple[str, ...]
    repeatable_cue: str | None
    data_limitations: tuple[str, ...]
    evidence_refs: tuple[TimelineCandidateClaimEvidenceRef, ...]
    role: str = "adc"
    rank_band: str = DEFAULT_RANK_BAND
    rank_context_source: str = "unknown"
    rank_tier: str | None = None
    coaching_depth: str = DEFAULT_COACHING_DEPTH
    coaching_depth_profile: Mapping[str, object] = field(
        default_factory=_default_coaching_depth_profile
    )
    role_taxonomy_key: str = "adc_farm_retention_cs_reset_item_spike"
    habit_pattern_key: str = "adc_reset_before_objective"
    visible_limits: tuple[str, ...] = (UNKNOWN_RANK_VISIBLE_LIMIT,)
    requires_vod: bool = False
    requires_local_log: bool = False
    hidden_information_risk: bool = False
    quality_status: str = "candidate"
    publication_status: str = "draft"
    source_deleted_at: str | None = None
    post_game_only: bool = True
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TimelineCandidateClaimQualityCheck:
    id: str
    tenant_id: str
    user_id: str
    check_id: str
    gate_class: str
    status: str
    error_code: str | None
    reason: str
    blocking: bool
    downstream_publication_allowed: bool
    downstream_memory_allowed: bool
    downstream_chat_allowed: bool
    claim_id: str | None = None
    evidence_item_id: str | None = None
    source_deleted_at: str | None = None

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TimelineCandidateClaimValidationResult:
    ok: bool
    quality_checks: tuple[TimelineCandidateClaimQualityCheck, ...]

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TimelineCandidateClaimGenerationResult:
    status: str
    candidate_claims: tuple[TimelineCandidateClaim, ...]
    quality_checks: tuple[TimelineCandidateClaimQualityCheck, ...]
    post_game_only: bool = True
    model_synthesis_started: bool = False
    coach_card_published: bool = False
    report_generation_started: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ClaimEvidenceRefRow:
    id: str
    tenant_id: str
    user_id: str
    finding_id: str
    claim_id: str
    evidence_item_id: str
    evidence_item_source_object_id: str | None
    ref_role: str
    evidence_scope: str
    support_label: str
    retrieval_allowed: bool
    source_deleted_at: str | None

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class CoachingClaimRow:
    id: str
    tenant_id: str
    user_id: str
    finding_id: str
    source_candidate_claim_id: str
    riot_match_id: str
    user_match_subject_id: str
    review_window_id: str
    claim_role: str
    claim_type: str
    claim_text: str
    support_label: str
    confidence: float
    confidence_reason: str
    known: tuple[str, ...]
    inferred: tuple[str, ...]
    unknown: tuple[str, ...]
    evidence_ref_ids: tuple[str, ...]
    data_limitations: tuple[str, ...]
    role: str = "adc"
    rank_band: str = DEFAULT_RANK_BAND
    rank_context_source: str = "unknown"
    rank_tier: str | None = None
    coaching_depth: str = DEFAULT_COACHING_DEPTH
    coaching_depth_profile: Mapping[str, object] = field(
        default_factory=_default_coaching_depth_profile
    )
    role_taxonomy_key: str = "adc_farm_retention_cs_reset_item_spike"
    habit_pattern_key: str = "adc_reset_before_objective"
    visible_limits: tuple[str, ...] = (UNKNOWN_RANK_VISIBLE_LIMIT,)
    memory_eligible: bool = False
    memory_occurrence_written: bool = False

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class CoachingFindingRow:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    user_match_subject_id: str
    review_window_id: str
    finding_type: str
    title: str
    summary: str
    primary_claim_id: str
    positive_claim_id: str
    claim_ids: tuple[str, ...]
    claim_evidence_ref_ids: tuple[str, ...]
    support_label: str
    confidence: float
    known: tuple[str, ...]
    inferred: tuple[str, ...]
    unknown: tuple[str, ...]
    role: str = "adc"
    rank_band: str = DEFAULT_RANK_BAND
    rank_context_source: str = "unknown"
    rank_tier: str | None = None
    coaching_depth: str = DEFAULT_COACHING_DEPTH
    coaching_depth_profile: Mapping[str, object] = field(
        default_factory=_default_coaching_depth_profile
    )
    role_taxonomy_key: str = "adc_farm_retention_cs_reset_item_spike"
    habit_pattern_key: str = "adc_reset_before_objective"
    visible_limits: tuple[str, ...] = (UNKNOWN_RANK_VISIBLE_LIMIT,)
    source_deleted_at: str | None = None
    memory_eligible: bool = False
    memory_occurrence_written: bool = False

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ReviewedMomentRow:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    match_id: str
    user_match_subject_id: str
    review_window_id: str
    source_mode: str
    title: str
    coach_verdict: str
    primary_finding_id: str
    positive_finding_id: str
    primary_habit_id: str | None
    quality_status: str
    role: str = "adc"
    rank_band: str = DEFAULT_RANK_BAND
    rank_context_source: str = "unknown"
    rank_tier: str | None = None
    coaching_depth: str = DEFAULT_COACHING_DEPTH
    coaching_depth_profile: Mapping[str, object] = field(
        default_factory=_default_coaching_depth_profile
    )
    role_taxonomy_key: str = "adc_farm_retention_cs_reset_item_spike"
    habit_pattern_key: str = "adc_reset_before_objective"
    visible_limits: tuple[str, ...] = (UNKNOWN_RANK_VISIBLE_LIMIT,)
    post_game_only: bool = True
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TimelineCoachCardQualityAttempt:
    id: str
    tenant_id: str
    user_id: str
    attempt_number: int
    gate_class: str
    status: str
    quality_check_ids: tuple[str, ...]
    retry_action: str

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class PlayerMatchReportRow:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    user_match_subject_id: str
    report_schema_version: str
    finding_schema_version: str
    evidence_schema_version: str
    quality_check_schema_version: str
    input_digest: str
    supersedes_report_id: str | None
    reviewed_moment_id: str
    review_window_id: str
    primary_finding_id: str
    finding_ids: tuple[str, ...]
    claim_ids: tuple[str, ...]
    claim_evidence_ref_ids: tuple[str, ...]
    quality_check_ids: tuple[str, ...]
    report_payload: Mapping[str, object]
    publication_status: str
    quality_status: str
    generator_version: str
    role: str = "adc"
    rank_band: str = DEFAULT_RANK_BAND
    rank_context_source: str = "unknown"
    rank_tier: str | None = None
    coaching_depth: str = DEFAULT_COACHING_DEPTH
    coaching_depth_profile: Mapping[str, object] = field(
        default_factory=_default_coaching_depth_profile
    )
    role_taxonomy_key: str = "adc_farm_retention_cs_reset_item_spike"
    habit_pattern_key: str = "adc_reset_before_objective"
    visible_limits: tuple[str, ...] = (UNKNOWN_RANK_VISIBLE_LIMIT,)
    memory_written: bool = False
    chat_enabled: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TimelineReportSchemaValidationResult:
    ok: bool
    errors: tuple[str, ...]
    report_schema_version: str | None
    reviewed_moment_schema_valid: bool
    review_window_schema_valid: bool

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TimelineReviewWindowSchemaValidationResult:
    ok: bool
    errors: tuple[str, ...]
    review_window_schema_version: str | None

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TimelineCoachCardSynthesisResult:
    status: str
    reviewed_moments: tuple[ReviewedMomentRow, ...]
    review_windows: tuple[ReviewWindowRow, ...]
    coaching_findings: tuple[CoachingFindingRow, ...]
    coaching_claims: tuple[CoachingClaimRow, ...]
    claim_evidence_refs: tuple[ClaimEvidenceRefRow, ...]
    player_match_report: PlayerMatchReportRow | None
    quality_checks: tuple[TimelineCandidateClaimQualityCheck, ...]
    quality_attempts: tuple[TimelineCoachCardQualityAttempt, ...]
    positive_behavior_status: str
    retry_actions: tuple[str, ...]
    generation_latency_ms: float
    post_game_only: bool = True
    model_synthesis_started: bool = False
    coach_card_published: bool = False
    report_generation_started: bool = True
    memory_written: bool = False
    chat_enabled: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class VodConfirmedCanonicalFindingWriteResult:
    status: str
    coaching_findings: tuple[CoachingFindingRow, ...]
    coaching_claims: tuple[CoachingClaimRow, ...]
    claim_evidence_refs: tuple[ClaimEvidenceRefRow, ...]
    post_game_only: bool = True
    model_synthesis_started: bool = False
    report_generation_started: bool = False
    memory_written: bool = False
    chat_enabled: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class VodClaimEvidenceCompatibilityDecision:
    claim_id: str
    evidence_item_id: str
    evidence_scope: str
    claim_requires_player_pov: bool
    allowed: bool
    reason_code: str
    reason: str
    required_evidence_scope: str | None
    support_label_downgrade: str | None

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class BasicStatTimelineAnalysisSignal:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    user_match_subject_id: str
    signal_type: str
    support_label: str
    priority_score: int
    title: str
    summary: str
    evidence_item_id: str
    review_window_id: str | None
    metric_ids: tuple[str, ...]
    known: tuple[str, ...]
    inferred: tuple[str, ...]
    unknown: tuple[str, ...]
    needs_vod_for_upgrade: bool
    hidden_information_risk: bool = False
    post_game_only: bool = True

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class CsMinPhaseSegment:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    user_match_subject_id: str
    phase_key: str
    phase_label: str
    start_ms: int
    end_ms: int
    start_cs: int
    end_cs: int
    cs_gained: int
    duration_minutes: float
    cs_per_min: float
    support_label: str
    evidence_item_id: str
    metric_ids: tuple[str, ...]
    known: tuple[str, ...]
    inferred: tuple[str, ...]
    unknown: tuple[str, ...]
    status: str = "tracked"
    needs_vod_for_upgrade: bool = False
    hidden_information_risk: bool = False
    post_game_only: bool = True

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class CsMinPhaseTrackerResult:
    status: str
    tracker_level: str
    phases: tuple[CsMinPhaseSegment, ...]
    weakest_phase_id: str | None
    post_game_only: bool = True
    model_synthesis_started: bool = False
    candidate_claims_generated: bool = False
    coach_card_published: bool = False
    report_generation_started: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class CsMinTrendPoint:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    user_match_subject_id: str
    champion_name: str
    role: str
    game_creation_ms: int
    ended_at: str | None
    cs_at_10: int
    cs_per_min_10: float
    metric_id: str
    evidence_item_id: str
    source_object_id: str | None
    metric_input_digest: str
    input_digest: str
    support_label: str = "stat_inferred"
    post_game_only: bool = True

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class CsMinTrendSummary:
    id: str
    tenant_id: str
    user_id: str
    champion_name: str
    role: str
    match_count: int
    average_cs_per_min_10: float | None
    best_cs_per_min_10: float | None
    worst_cs_per_min_10: float | None
    latest_cs_per_min_10: float | None
    previous_cs_per_min_10: float | None
    latest_delta_cs_per_min_10: float | None
    source_match_ids: tuple[str, ...]
    source_metric_ids: tuple[str, ...]
    source_evidence_item_ids: tuple[str, ...]
    source_object_ids: tuple[str, ...]
    source_metric_input_digests: tuple[str, ...]
    input_digest: str
    support_label: str = "stat_inferred"
    post_game_only: bool = True

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class CsMinTrendResult:
    status: str
    trend_scope: str
    champion_name: str
    role: str
    trend_points: tuple[CsMinTrendPoint, ...]
    summary: CsMinTrendSummary
    post_game_only: bool = True
    model_synthesis_started: bool = False
    candidate_claims_generated: bool = False
    coach_card_published: bool = False
    report_generation_started: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ReviewedMomentContextNote:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    user_match_subject_id: str
    review_window_id: str
    review_window_type: str
    note_type: str
    title: str
    summary: str
    support_label: str
    evidence_item_id: str
    known: tuple[str, ...]
    inferred: tuple[str, ...]
    unknown: tuple[str, ...]
    directly_affects_reviewed_moment: bool = True
    broad_module_enabled: bool = False
    hidden_information_risk: bool = False
    post_game_only: bool = True

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ReviewedMomentContextNotesResult:
    status: str
    context_level: str
    reviewed_moment_id: str | None
    notes: tuple[ReviewedMomentContextNote, ...]
    post_game_only: bool = True
    model_synthesis_started: bool = False
    candidate_claims_generated: bool = False
    coach_card_published: bool = False
    report_generation_started: bool = False
    broad_build_module_enabled: bool = False
    broad_rune_module_enabled: bool = False
    broad_matchup_module_enabled: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TimelineSourceClaimCompatibilityDecision:
    id: str
    claim_family: str
    source_scope: str
    requested_support_label: str
    compatible: bool
    reason_code: str
    reason: str
    downgraded_support_label: str | None = None
    requires_vod: bool = False
    requires_player_pov: bool = False
    hidden_information_risk: bool = False

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class AdcWinConditionConfidenceNote:
    id: str
    tenant_id: str
    user_id: str
    riot_match_id: str
    user_match_subject_id: str
    review_window_id: str
    review_window_type: str
    note_text: str
    adc_job_to_be_done: str
    win_condition_read: str
    confidence_label: str
    confidence_score: float
    confidence_reason: str
    support_label: str
    evidence_item_id: str
    known: tuple[str, ...]
    inferred: tuple[str, ...]
    unknown: tuple[str, ...]
    hidden_information_risk: bool = False
    post_game_only: bool = True

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class AdcWinConditionNoteResult:
    status: str
    note_level: str
    note: AdcWinConditionConfidenceNote | None
    compatibility_decisions: tuple[TimelineSourceClaimCompatibilityDecision, ...]
    post_game_only: bool = True
    model_synthesis_started: bool = False
    candidate_claims_generated: bool = False
    coach_card_published: bool = False
    report_generation_started: bool = False
    broad_win_condition_module_enabled: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class BasicStatTimelineAnalysisResult:
    status: str
    analysis_level: str
    signals: tuple[BasicStatTimelineAnalysisSignal, ...]
    top_signal_id: str | None
    post_game_only: bool = True
    model_synthesis_started: bool = False
    candidate_claims_generated: bool = False
    coach_card_published: bool = False
    report_generation_started: bool = False
    future_surfaces_enabled: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def build_user_match_subject_policy(
    verification_level: RiotVerificationLevel,
) -> UserMatchSubjectPolicy:
    if verification_level is RiotVerificationLevel.MANUAL_PREVIEW:
        policy = ManualPreviewPolicy()
        return UserMatchSubjectPolicy(
            subject_label="selected_participant",
            verification_level=verification_level.value,
            ownership_claim_allowed=False,
            durable_features_allowed=policy.durable_features_allowed,
            memory_promotion_allowed=policy.memory_promotion_allowed,
            private_chat_allowed=policy.private_chat_allowed,
            paid_history_allowed=policy.paid_history_allowed,
            share_link_allowed=policy.shareable_profile_allowed,
        )

    return UserMatchSubjectPolicy(
        subject_label="verified_user",
        verification_level=verification_level.value,
        ownership_claim_allowed=True,
        durable_features_allowed=True,
        memory_promotion_allowed=True,
        private_chat_allowed=True,
        paid_history_allowed=True,
        share_link_allowed=True,
    )


def evaluate_manual_preview_durable_feature_gate(
    *,
    user_match_subject: NormalizedUserMatchSubjectRow,
    requested_surface: ManualPreviewDurableFeatureSurface,
) -> ManualPreviewDurableFeatureGateDecision:
    if user_match_subject.verification_level == RiotVerificationLevel.MANUAL_PREVIEW.value:
        return ManualPreviewDurableFeatureGateDecision(
            user_match_subject_id=user_match_subject.id,
            verification_level=user_match_subject.verification_level,
            requested_surface=requested_surface.value,
            allowed=False,
            reason_code="manual_preview_not_durable",
            reason=(
                "Manual-preview subjects cannot create durable memory, private chat, "
                "share links, paid history, VOD account links, or ownership claims."
            ),
        )

    allowed_by_surface = {
        ManualPreviewDurableFeatureSurface.MISTAKE_PATTERN_OCCURRENCE: (
            user_match_subject.durable_features_allowed and user_match_subject.memory_allowed
        ),
        ManualPreviewDurableFeatureSurface.ACTIVE_HABIT: (
            user_match_subject.durable_features_allowed and user_match_subject.memory_allowed
        ),
        ManualPreviewDurableFeatureSurface.COACH_CHAT_THREAD: (
            user_match_subject.durable_features_allowed and user_match_subject.private_chat_allowed
        ),
        ManualPreviewDurableFeatureSurface.PRIVATE_REVIEWED_HISTORY_CHAT: (
            user_match_subject.durable_features_allowed and user_match_subject.private_chat_allowed
        ),
        ManualPreviewDurableFeatureSurface.SHARE_LINK: (
            user_match_subject.durable_features_allowed and user_match_subject.share_profile_allowed
        ),
        ManualPreviewDurableFeatureSurface.SHAREABLE_PROGRESS_PROFILE: (
            user_match_subject.durable_features_allowed and user_match_subject.share_profile_allowed
        ),
        ManualPreviewDurableFeatureSurface.PAID_ACCOUNT_HISTORY: (
            user_match_subject.durable_features_allowed
            and user_match_subject.paid_history_allowed
            and user_match_subject.ownership_verified
        ),
        ManualPreviewDurableFeatureSurface.ACCOUNT_OWNERSHIP_CLAIM: (
            user_match_subject.ownership_claim_allowed and user_match_subject.ownership_verified
        ),
        ManualPreviewDurableFeatureSurface.VOD_ACCOUNT_LINK: (
            user_match_subject.durable_features_allowed and user_match_subject.ownership_verified
        ),
    }
    allowed = allowed_by_surface[requested_surface]
    if not allowed:
        return ManualPreviewDurableFeatureGateDecision(
            user_match_subject_id=user_match_subject.id,
            verification_level=user_match_subject.verification_level,
            requested_surface=requested_surface.value,
            allowed=False,
            reason_code="subject_not_eligible_for_durable_surface",
            reason="The user match subject is not eligible for the requested durable surface.",
        )

    return ManualPreviewDurableFeatureGateDecision(
        user_match_subject_id=user_match_subject.id,
        verification_level=user_match_subject.verification_level,
        requested_surface=requested_surface.value,
        allowed=True,
        reason_code="subject_durable_surface_allowed",
        reason="The verified user match subject carries the required durable-surface flags.",
        no_durable_row_written=False,
    )


def evaluate_l4_manual_preview_durable_feature_gates(
    *,
    user_match_subject: NormalizedUserMatchSubjectRow,
) -> tuple[ManualPreviewDurableFeatureGateDecision, ...]:
    return tuple(
        evaluate_manual_preview_durable_feature_gate(
            user_match_subject=user_match_subject,
            requested_surface=requested_surface,
        )
        for requested_surface in L4_MANUAL_PREVIEW_DURABLE_FEATURE_SURFACES
    )


def assert_manual_preview_durable_feature_blocked(
    *,
    user_match_subject: NormalizedUserMatchSubjectRow,
    requested_surface: ManualPreviewDurableFeatureSurface,
) -> ManualPreviewDurableFeatureGateDecision:
    decision = evaluate_manual_preview_durable_feature_gate(
        user_match_subject=user_match_subject,
        requested_surface=requested_surface,
    )
    if not decision.allowed:
        raise RiotApiError(decision.reason, status_code=403)
    return decision


def evaluate_saved_profile_account_link_gate(
    *,
    user_match_subject: NormalizedUserMatchSubjectRow,
) -> SavedProfileAccountLinkGateDecision:
    if user_match_subject.verification_level == RiotVerificationLevel.MANUAL_PREVIEW.value:
        return SavedProfileAccountLinkGateDecision(
            user_match_subject_id=user_match_subject.id,
            verification_level=user_match_subject.verification_level,
            allowed=False,
            reason_code="manual_preview_not_saved_profile_eligible",
            reason=(
                "Manual-preview subjects cannot create production saved profiles until "
                "RSO or another approved ownership-verification flow upgrades the subject."
            ),
            ownership_verified=user_match_subject.ownership_verified,
            riot_account_profile_id=user_match_subject.riot_account_profile_id,
            riot_account_link_id=user_match_subject.riot_account_link_id,
            durable_features_allowed=user_match_subject.durable_features_allowed,
        )

    if user_match_subject.verification_level not in {
        RiotVerificationLevel.RSO_VERIFIED.value,
        RiotVerificationLevel.APPROVED_VERIFIED.value,
    }:
        return SavedProfileAccountLinkGateDecision(
            user_match_subject_id=user_match_subject.id,
            verification_level=user_match_subject.verification_level,
            allowed=False,
            reason_code="unknown_ownership_verification_level",
            reason="Production saved profiles require a recognized ownership-verification level.",
            ownership_verified=user_match_subject.ownership_verified,
            riot_account_profile_id=user_match_subject.riot_account_profile_id,
            riot_account_link_id=user_match_subject.riot_account_link_id,
            durable_features_allowed=user_match_subject.durable_features_allowed,
        )

    missing_account_link = (
        user_match_subject.riot_account_profile_id is None
        or user_match_subject.riot_account_link_id is None
    )
    if (
        user_match_subject.subject_scope != UserMatchSubjectScope.VERIFIED_USER.value
        or not user_match_subject.ownership_verified
        or not user_match_subject.durable_features_allowed
        or missing_account_link
    ):
        return SavedProfileAccountLinkGateDecision(
            user_match_subject_id=user_match_subject.id,
            verification_level=user_match_subject.verification_level,
            allowed=False,
            reason_code="missing_verified_account_link",
            reason=(
                "Production saved profiles require verified ownership plus both "
                "riot_account_profile_id and user_riot_account_link_id."
            ),
            ownership_verified=user_match_subject.ownership_verified,
            riot_account_profile_id=user_match_subject.riot_account_profile_id,
            riot_account_link_id=user_match_subject.riot_account_link_id,
            durable_features_allowed=user_match_subject.durable_features_allowed,
        )

    return SavedProfileAccountLinkGateDecision(
        user_match_subject_id=user_match_subject.id,
        verification_level=user_match_subject.verification_level,
        allowed=True,
        reason_code="verified_account_link_saved_profile_allowed",
        reason="The subject has a verified account profile and user account-link row.",
        ownership_verified=user_match_subject.ownership_verified,
        riot_account_profile_id=user_match_subject.riot_account_profile_id,
        riot_account_link_id=user_match_subject.riot_account_link_id,
        durable_features_allowed=user_match_subject.durable_features_allowed,
        no_saved_profile_row_written=False,
    )


def evaluate_l1_evidence_scope_boundary(
    *,
    evidence_scope: L1EvidenceScope,
    claim_requires_player_pov: bool,
) -> L1EvidenceScopeBoundaryDecision:
    if evidence_scope is L1EvidenceScope.REPLAY_WORLD_VOD and claim_requires_player_pov:
        return L1EvidenceScopeBoundaryDecision(
            evidence_scope=evidence_scope.value,
            claim_requires_player_pov=claim_requires_player_pov,
            allowed=False,
            reason_code="replay_world_vod_not_player_pov",
            reason="Replay-rendered world VOD cannot support player-POV-only claims.",
            support_label_downgrade="limited_data",
        )

    if evidence_scope in {
        L1EvidenceScope.REPLAY_WORLD_VOD,
        L1EvidenceScope.UPLOADED_PLAYER_POV_VOD,
    }:
        return L1EvidenceScopeBoundaryDecision(
            evidence_scope=evidence_scope.value,
            claim_requires_player_pov=claim_requires_player_pov,
            allowed=False,
            reason_code="vod_evidence_not_available_in_l1",
            reason="Layer 1 is Riot timeline/import only and cannot attach VOD evidence.",
            support_label_downgrade="limited_data",
        )

    return L1EvidenceScopeBoundaryDecision(
        evidence_scope=evidence_scope.value,
        claim_requires_player_pov=claim_requires_player_pov,
        allowed=True,
        reason_code="l1_riot_evidence_scope_allowed",
        reason="Layer 1 may use Riot match-detail and timeline evidence only.",
        support_label_downgrade=None,
    )


def build_match_v5_match_ids_url(
    *,
    regional_route: RiotRegionalRoute,
    puuid: str,
    start: int = 0,
    count: int = 20,
    queue: int | None = 420,
    queue_type: str | None = None,
) -> str:
    query: dict[str, int | str] = {"start": start, "count": count}
    if queue is not None:
        query["queue"] = queue
    if queue_type is not None:
        # Riot's `type` filter (e.g. "ranked" = Solo/Duo 420 + Flex 440 in one
        # recency-ordered list) composes with or replaces the single-queue filter.
        query["type"] = queue_type
    return (
        f"https://{regional_route.value}.api.riotgames.com"
        f"/lol/match/v5/matches/by-puuid/{quote(puuid.strip(), safe='')}/ids"
        f"?{urlencode(query)}"
    )


def build_match_v5_match_detail_url(
    *,
    regional_route: RiotRegionalRoute,
    riot_match_id: str,
) -> str:
    return (
        f"https://{regional_route.value}.api.riotgames.com"
        f"/lol/match/v5/matches/{quote(riot_match_id.strip(), safe='')}"
    )


def build_match_v5_match_timeline_url(
    *,
    regional_route: RiotRegionalRoute,
    riot_match_id: str,
) -> str:
    return (
        f"https://{regional_route.value}.api.riotgames.com"
        f"/lol/match/v5/matches/{quote(riot_match_id.strip(), safe='')}/timeline"
    )


def match_list_idempotency_key(
    *,
    tenant_id: str,
    user_id: str,
    puuid: str,
    regional_route: RiotRegionalRoute,
    start: int,
    count: int,
    queue: int | None,
    queue_type: str | None = None,
) -> str:
    queue_value = "all" if queue is None else str(queue)
    queue_type_value = "any" if queue_type is None else queue_type
    raw_key = "|".join(
        (
            "match-list",
            tenant_id.strip(),
            user_id.strip(),
            puuid.strip(),
            regional_route.value,
            str(start),
            str(count),
            queue_value,
            queue_type_value,
        )
    )
    return sha256(raw_key.encode("utf-8")).hexdigest()


def raw_snapshot_payload_hash(payload: Mapping[str, object]) -> str:
    canonical_payload = json.dumps(
        payload,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    )
    return sha256(canonical_payload.encode("utf-8")).hexdigest()


def raw_snapshot_idempotency_key(
    *,
    tenant_id: str,
    user_id: str,
    source_session_id: str,
    riot_match_id: str,
    snapshot_type: RiotRawSnapshotType,
) -> str:
    raw_key = "|".join(
        (
            "riot-raw-snapshot",
            tenant_id.strip(),
            user_id.strip(),
            source_session_id.strip(),
            riot_match_id.strip(),
            snapshot_type.value,
        )
    )
    return sha256(raw_key.encode("utf-8")).hexdigest()


def account_lookup_idempotency_key(
    *,
    game_name: str,
    tag_line: str,
    regional_route: RiotRegionalRoute,
) -> str:
    raw_key = "|".join(
        (
            "account-v1-riot-id",
            game_name.strip(),
            tag_line.strip(),
            regional_route.value,
        )
    )
    return sha256(raw_key.encode("utf-8")).hexdigest()


def league_entries_idempotency_key(
    *,
    puuid: str,
    platform_route: RiotPlatformRoute,
) -> str:
    raw_key = "|".join(
        (
            "league-v4-entries-by-puuid",
            puuid.strip(),
            platform_route.value,
        )
    )
    return sha256(raw_key.encode("utf-8")).hexdigest()


def build_riot_raw_snapshot(
    *,
    tenant_id: str,
    user_id: str,
    source_session_id: str,
    riot_match_id: str,
    platform_route: RiotPlatformRoute,
    regional_route: RiotRegionalRoute,
    snapshot_type: RiotRawSnapshotType,
    payload: Mapping[str, object],
    fetched_at: datetime | None = None,
) -> RiotRawSnapshot:
    resolved_fetched_at = fetched_at if fetched_at is not None else datetime.now(UTC)
    payload_sha256 = raw_snapshot_payload_hash(payload)
    idempotency_key = raw_snapshot_idempotency_key(
        tenant_id=tenant_id,
        user_id=user_id,
        source_session_id=source_session_id,
        riot_match_id=riot_match_id,
        snapshot_type=snapshot_type,
    )
    snapshot_id = sha256("|".join((idempotency_key, payload_sha256)).encode("utf-8")).hexdigest()
    return RiotRawSnapshot(
        id=snapshot_id,
        tenant_id=tenant_id,
        user_id=user_id,
        source_session_id=source_session_id,
        riot_match_id=riot_match_id,
        platform_route=platform_route.value,
        regional_route=regional_route.value,
        snapshot_type=snapshot_type.value,
        payload=payload,
        payload_sha256=payload_sha256,
        idempotency_key=idempotency_key,
        fetched_at=resolved_fetched_at.isoformat(),
    )


def _required_mapping(payload: Mapping[str, object], key: str) -> Mapping[str, object]:
    value = payload.get(key)
    if not isinstance(value, Mapping):
        raise RiotApiError(f"Riot match detail payload missing object field: {key}")
    return cast(Mapping[str, object], value)


def _required_list(payload: Mapping[str, object], key: str) -> list[object]:
    value = payload.get(key)
    if not isinstance(value, list):
        raise RiotApiError(f"Riot match detail payload missing list field: {key}")
    return cast(list[object], value)


def _required_string(payload: Mapping[str, object], key: str) -> str:
    value = payload.get(key)
    if not isinstance(value, str) or not value.strip():
        raise RiotApiError(f"Riot match detail payload missing string field: {key}")
    return value.strip()


def _optional_string(payload: Mapping[str, object], key: str) -> str | None:
    value = payload.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise RiotApiError(f"Riot match detail payload has invalid string field: {key}")
    stripped_value = value.strip()
    return stripped_value if stripped_value else None


def _position_string(payload: Mapping[str, object], key: str) -> str:
    # Riot legitimately sends empty positions ("") for remakes, AFK/DC
    # participants, and non-position modes. An empty position must degrade to
    # role-unknown coaching, never make the match unreviewable.
    value = payload.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise RiotApiError(f"Riot match detail payload has invalid string field: {key}")
    return value.strip()


def _optional_string_from_keys(payload: Mapping[str, object], keys: tuple[str, ...]) -> str | None:
    for key in keys:
        value = _optional_string(payload, key)
        if value is not None:
            return value
    return None


def _required_int(payload: Mapping[str, object], key: str) -> int:
    value = payload.get(key)
    if isinstance(value, bool) or not isinstance(value, int):
        raise RiotApiError(f"Riot match detail payload missing integer field: {key}")
    return value


def _required_bool(payload: Mapping[str, object], key: str) -> bool:
    value = payload.get(key)
    if not isinstance(value, bool):
        raise RiotApiError(f"Riot match detail payload missing boolean field: {key}")
    return value


def normalize_queue_scope(queue_id: int) -> MatchQueueScope:
    queue_scope = QUEUE_SCOPE_BY_QUEUE_ID.get(queue_id)
    if queue_scope is None:
        raise RiotApiError("match detail is not from a supported ranked queue", status_code=422)
    return queue_scope


def normalized_row_id(*parts: object) -> str:
    raw_key = "|".join(_stable_row_id_part(part) for part in parts)
    return sha256(raw_key.encode("utf-8")).hexdigest()


def _stable_row_id_part(part: object) -> str:
    if isinstance(part, (Mapping, list, tuple)):
        return json.dumps(
            part,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        )
    return str(part).strip()


def normalize_match_row(
    *,
    match_detail_payload: Mapping[str, object],
    platform_route: RiotPlatformRoute,
) -> NormalizedMatchRow:
    metadata = _required_mapping(match_detail_payload, "metadata")
    info = _required_mapping(match_detail_payload, "info")
    riot_match_id = _required_string(metadata, "matchId")
    regional_route = REGIONAL_ROUTE_BY_PLATFORM[platform_route]
    queue_scope = normalize_queue_scope(_required_int(info, "queueId"))
    game_creation_ms = _required_int(info, "gameCreation")
    game_duration_seconds = _required_int(info, "gameDuration")
    ended_at = datetime.fromtimestamp(
        (game_creation_ms / 1000) + game_duration_seconds,
        UTC,
    ).isoformat()

    return NormalizedMatchRow(
        riot_match_id=riot_match_id,
        platform_route=platform_route.value,
        regional_route=regional_route.value,
        queue_scope=queue_scope.value,
        game_version=_optional_string(info, "gameVersion"),
        game_creation_ms=game_creation_ms,
        game_duration_seconds=game_duration_seconds,
        ended_at=ended_at,
    )


def normalize_match_participants(
    *,
    match_detail_payload: Mapping[str, object],
    riot_match_id: str,
) -> tuple[NormalizedMatchParticipantRow, ...]:
    info = _required_mapping(match_detail_payload, "info")
    raw_participants = _required_list(info, "participants")
    normalized_participants: list[NormalizedMatchParticipantRow] = []

    for raw_participant in raw_participants:
        if not isinstance(raw_participant, Mapping):
            raise RiotApiError("Riot match detail participant must be an object")
        participant = cast(Mapping[str, object], raw_participant)
        participant_id = _required_int(participant, "participantId")
        normalized_participants.append(
            NormalizedMatchParticipantRow(
                id=normalized_row_id("match-participant", riot_match_id, participant_id),
                riot_match_id=riot_match_id,
                participant_id=participant_id,
                puuid=_required_string(participant, "puuid"),
                riot_id_game_name=_optional_string_from_keys(
                    participant,
                    ("riotIdGameName", "gameName"),
                ),
                riot_id_tag_line=_optional_string_from_keys(
                    participant,
                    ("riotIdTagline", "riotIdTagLine", "tagLine"),
                ),
                team_id=_required_int(participant, "teamId"),
                champion_id=_required_int(participant, "championId"),
                champion_name=_required_string(participant, "championName"),
                team_position=_position_string(participant, "teamPosition"),
                individual_position=_position_string(participant, "individualPosition"),
                win=_required_bool(participant, "win"),
                kills=_required_int(participant, "kills"),
                deaths=_required_int(participant, "deaths"),
                assists=_required_int(participant, "assists"),
            )
        )

    if not normalized_participants:
        raise RiotApiError("Riot match detail did not include participants")
    return tuple(normalized_participants)


def build_user_match_subject_row(
    *,
    tenant_id: str,
    user_id: str,
    match_row: NormalizedMatchRow,
    participant_row: NormalizedMatchParticipantRow,
    verification_level: RiotVerificationLevel,
    manual_lookup_session_id: str | None = None,
    riot_account_profile_id: str | None = None,
    riot_account_link_id: str | None = None,
    rank_tier: str | None = None,
    rank_context_source: str | None = None,
    requested_at: datetime | None = None,
) -> NormalizedUserMatchSubjectRow:
    timestamp = requested_at if requested_at is not None else datetime.now(UTC)
    role = _role_key_for_participant(participant_row)
    normalized_rank_tier = _normalized_rank_tier(rank_tier)
    normalized_rank_context_source = _normalized_rank_context_source(
        rank_context_source=rank_context_source,
        rank_tier=normalized_rank_tier,
        verification_level=verification_level,
    )
    rank_band = _rank_band_for_rank_tier(normalized_rank_tier)
    coaching_depth_profile = _coaching_depth_profile(rank_band)
    visible_limits = _visible_limits_for_rank_context(
        rank_context_source=normalized_rank_context_source,
        rank_tier=normalized_rank_tier,
    )
    role_taxonomy_key = _role_taxonomy_key_for_context(role=role)
    habit_pattern_key = _habit_pattern_key_for_role(role)
    if verification_level is RiotVerificationLevel.MANUAL_PREVIEW:
        policy = ManualPreviewPolicy()
        subject_scope = UserMatchSubjectScope.MANUAL_PREVIEW_TARGET
        retention_expires_at = (timestamp + timedelta(hours=24)).isoformat()
        ownership_verified = False
        ownership_claim_allowed = False
        durable_features_allowed = policy.durable_features_allowed
        memory_allowed = policy.memory_promotion_allowed
        private_chat_allowed = policy.private_chat_allowed
        paid_history_allowed = policy.paid_history_allowed
        share_profile_allowed = policy.shareable_profile_allowed
        normalized_account_link_id = None
    else:
        if not riot_account_profile_id or not riot_account_profile_id.strip():
            raise RiotApiError(
                "verified saved profiles require a riot_account_profile_id",
                status_code=403,
            )
        if not riot_account_link_id or not riot_account_link_id.strip():
            raise RiotApiError(
                "verified saved profiles require a user_riot_account_link_id",
                status_code=403,
            )
        subject_scope = UserMatchSubjectScope.VERIFIED_USER
        retention_expires_at = None
        ownership_verified = True
        ownership_claim_allowed = True
        durable_features_allowed = True
        memory_allowed = True
        private_chat_allowed = True
        paid_history_allowed = True
        share_profile_allowed = True
        normalized_account_link_id = riot_account_link_id

    return NormalizedUserMatchSubjectRow(
        id=normalized_row_id(
            "user-match-subject",
            tenant_id,
            user_id,
            match_row.riot_match_id,
            participant_row.participant_id,
            participant_row.puuid,
            subject_scope.value,
            verification_level.value,
        ),
        tenant_id=tenant_id,
        user_id=user_id,
        riot_account_profile_id=riot_account_profile_id,
        riot_account_link_id=normalized_account_link_id,
        manual_lookup_session_id=manual_lookup_session_id,
        riot_match_id=match_row.riot_match_id,
        participant_id=participant_row.participant_id,
        puuid=participant_row.puuid,
        subject_scope=subject_scope.value,
        verification_level=verification_level.value,
        ownership_verified=ownership_verified,
        ownership_claim_allowed=ownership_claim_allowed,
        durable_features_allowed=durable_features_allowed,
        memory_allowed=memory_allowed,
        private_chat_allowed=private_chat_allowed,
        paid_history_allowed=paid_history_allowed,
        share_profile_allowed=share_profile_allowed,
        retention_expires_at=retention_expires_at,
        role=role,
        rank_band=rank_band,
        rank_context_source=normalized_rank_context_source,
        rank_tier=normalized_rank_tier,
        coaching_depth=str(coaching_depth_profile["profile_key"]),
        coaching_depth_profile=coaching_depth_profile,
        role_taxonomy_key=role_taxonomy_key,
        habit_pattern_key=habit_pattern_key,
        visible_limits=visible_limits,
    )


def normalize_match_detail_subject_rows(
    *,
    tenant_id: str,
    user_id: str,
    match_detail_payload: Mapping[str, object],
    platform_route: RiotPlatformRoute,
    subject_puuid: str,
    verification_level: RiotVerificationLevel = RiotVerificationLevel.MANUAL_PREVIEW,
    manual_lookup_session_id: str | None = None,
    riot_account_profile_id: str | None = None,
    riot_account_link_id: str | None = None,
    rank_tier: str | None = None,
    rank_context_source: str | None = None,
    requested_at: datetime | None = None,
) -> NormalizedMatchSubjectRowsResult:
    if not subject_puuid.strip():
        raise RiotApiError("subject PUUID is required", status_code=422)

    match_row = normalize_match_row(
        match_detail_payload=match_detail_payload,
        platform_route=platform_route,
    )
    participants = normalize_match_participants(
        match_detail_payload=match_detail_payload,
        riot_match_id=match_row.riot_match_id,
    )
    subject_participant = next(
        (participant for participant in participants if participant.puuid == subject_puuid.strip()),
        None,
    )
    if subject_participant is None:
        raise RiotApiError("subject PUUID was not present in the match detail", status_code=422)

    user_match_subject = build_user_match_subject_row(
        tenant_id=tenant_id,
        user_id=user_id,
        match_row=match_row,
        participant_row=subject_participant,
        verification_level=verification_level,
        manual_lookup_session_id=manual_lookup_session_id,
        riot_account_profile_id=riot_account_profile_id,
        riot_account_link_id=riot_account_link_id,
        rank_tier=rank_tier,
        rank_context_source=rank_context_source,
        requested_at=requested_at,
    )
    return NormalizedMatchSubjectRowsResult(
        status="normalized",
        match=match_row,
        participants=participants,
        user_match_subject=user_match_subject,
    )


def _timeline_frames(timeline_payload: Mapping[str, object]) -> list[Mapping[str, object]]:
    info = _required_mapping(timeline_payload, "info")
    raw_frames = _required_list(info, "frames")
    frames: list[Mapping[str, object]] = []
    for raw_frame in raw_frames:
        if not isinstance(raw_frame, Mapping):
            raise RiotApiError("Riot timeline frame must be an object")
        frames.append(cast(Mapping[str, object], raw_frame))
    return frames


def _frame_timestamp_ms(frame: Mapping[str, object]) -> int:
    return _required_int(frame, "timestamp")


def _frame_events(frame: Mapping[str, object]) -> list[Mapping[str, object]]:
    raw_events = frame.get("events", [])
    if not isinstance(raw_events, list):
        raise RiotApiError("Riot timeline frame events must be a list")
    events: list[Mapping[str, object]] = []
    for raw_event in cast(list[object], raw_events):
        if not isinstance(raw_event, Mapping):
            raise RiotApiError("Riot timeline event must be an object")
        events.append(cast(Mapping[str, object], raw_event))
    return events


def _timeline_events(timeline_payload: Mapping[str, object]) -> tuple[Mapping[str, object], ...]:
    events: list[Mapping[str, object]] = []
    for frame in _timeline_frames(timeline_payload):
        events.extend(_frame_events(frame))
    return tuple(sorted(events, key=lambda event: _required_int(event, "timestamp")))


def _participant_frame(
    frame: Mapping[str, object],
    participant_id: int,
) -> Mapping[str, object] | None:
    participant_frames = _required_mapping(frame, "participantFrames")
    raw_frame = participant_frames.get(str(participant_id))
    if not isinstance(raw_frame, Mapping):
        return None
    return cast(Mapping[str, object], raw_frame)


def _closest_participant_frame_at_or_before(
    frames: list[Mapping[str, object]],
    *,
    participant_id: int,
    timestamp_ms: int,
) -> Mapping[str, object] | None:
    selected_frame: Mapping[str, object] | None = None
    selected_timestamp = -1
    for frame in frames:
        frame_timestamp = _frame_timestamp_ms(frame)
        if frame_timestamp > timestamp_ms or frame_timestamp < selected_timestamp:
            continue
        participant_frame = _participant_frame(frame, participant_id)
        if participant_frame is not None:
            selected_frame = participant_frame
            selected_timestamp = frame_timestamp
    return selected_frame


def _participant_cs_at(
    frames: list[Mapping[str, object]],
    *,
    participant_id: int,
    timestamp_ms: int,
) -> int | None:
    participant_frame = _closest_participant_frame_at_or_before(
        frames,
        participant_id=participant_id,
        timestamp_ms=timestamp_ms,
    )
    if participant_frame is None:
        return None
    minions = _required_int(participant_frame, "minionsKilled")
    jungle_minions = _required_int(participant_frame, "jungleMinionsKilled")
    return minions + jungle_minions


def _participant_cs_checkpoints(
    frames: list[Mapping[str, object]],
    *,
    participant_id: int,
) -> tuple[Mapping[str, object], ...]:
    checkpoints: list[tuple[int, int]] = []
    seen_timestamps: set[int] = set()
    for frame in frames:
        timestamp_ms = _frame_timestamp_ms(frame)
        if timestamp_ms in seen_timestamps:
            continue
        participant_frame = _participant_frame(frame, participant_id)
        if participant_frame is None:
            continue
        minions = _required_int(participant_frame, "minionsKilled")
        jungle_minions = _required_int(participant_frame, "jungleMinionsKilled")
        checkpoints.append((timestamp_ms, minions + jungle_minions))
        seen_timestamps.add(timestamp_ms)
    return tuple(
        {"timestamp_ms": timestamp_ms, "cs": cs} for timestamp_ms, cs in sorted(checkpoints)
    )


def _participant_total_gold_at(
    frames: list[Mapping[str, object]],
    *,
    participant_id: int,
    timestamp_ms: int,
) -> int | None:
    participant_frame = _closest_participant_frame_at_or_before(
        frames,
        participant_id=participant_id,
        timestamp_ms=timestamp_ms,
    )
    if participant_frame is None:
        return None
    return _required_int(participant_frame, "totalGold")


def _event_int(event: Mapping[str, object], key: str) -> int | None:
    value = event.get(key)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int):
        raise RiotApiError(f"Riot timeline event has invalid integer field: {key}")
    return value


def _event_string(event: Mapping[str, object], key: str) -> str | None:
    value = event.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise RiotApiError(f"Riot timeline event has invalid string field: {key}")
    return value


def _assisting_participant_ids(event: Mapping[str, object]) -> tuple[int, ...]:
    raw_ids = event.get("assistingParticipantIds", [])
    if not isinstance(raw_ids, list):
        raise RiotApiError("Riot timeline event assistingParticipantIds must be a list")
    ids: list[int] = []
    for raw_id in cast(list[object], raw_ids):
        if isinstance(raw_id, bool) or not isinstance(raw_id, int):
            raise RiotApiError("Riot timeline assisting participant id must be an integer")
        ids.append(raw_id)
    return tuple(ids)


def _clamped_window(
    *,
    center_ms: int,
    match_duration_ms: int,
    before_ms: int = 45_000,
    after_ms: int = 45_000,
) -> tuple[int, int]:
    start_ms = max(0, center_ms - before_ms)
    end_ms = min(match_duration_ms, center_ms + after_ms)
    if end_ms <= start_ms:
        end_ms = start_ms + 1
    return start_ms, end_ms


def _metric_digest(*payloads: Mapping[str, object]) -> str:
    canonical_payload = json.dumps(
        payloads,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    )
    return sha256(canonical_payload.encode("utf-8")).hexdigest()


def _derived_metric_row(
    *,
    tenant_id: str,
    user_id: str,
    match_row: NormalizedMatchRow,
    subject: NormalizedUserMatchSubjectRow,
    metric_type: str,
    window_start_ms: int | None,
    window_end_ms: int | None,
    value_json: Mapping[str, object],
) -> DerivedMetricRow:
    role_rank_context = _role_rank_context_payload(subject)
    enriched_value_json = {
        **value_json,
        "role": subject.role,
        "rank_band": subject.rank_band,
        "rank_context_source": subject.rank_context_source,
        "rank_tier": subject.rank_tier,
        "coaching_depth": subject.coaching_depth,
        "coaching_depth_profile": dict(subject.coaching_depth_profile),
        "role_taxonomy_key": subject.role_taxonomy_key,
        "habit_pattern_key": subject.habit_pattern_key,
        "visible_limits": list(subject.visible_limits),
        "role_rank_context": role_rank_context,
    }
    input_digest = _metric_digest(enriched_value_json)
    return DerivedMetricRow(
        id=normalized_row_id(
            "derived-metric",
            subject.id,
            metric_type,
            window_start_ms,
            window_end_ms,
            input_digest,
        ),
        tenant_id=tenant_id,
        user_id=user_id,
        riot_match_id=match_row.riot_match_id,
        user_match_subject_id=subject.id,
        metric_type=metric_type,
        window_start_ms=window_start_ms,
        window_end_ms=window_end_ms,
        value_json=enriched_value_json,
        input_digest=input_digest,
        role=subject.role,
        rank_band=subject.rank_band,
        rank_context_source=subject.rank_context_source,
        rank_tier=subject.rank_tier,
        coaching_depth=subject.coaching_depth,
        coaching_depth_profile=subject.coaching_depth_profile,
        role_taxonomy_key=subject.role_taxonomy_key,
        habit_pattern_key=subject.habit_pattern_key,
        visible_limits=subject.visible_limits,
    )


def _evidence_item_row(
    *,
    tenant_id: str,
    user_id: str,
    match_row: NormalizedMatchRow,
    subject: NormalizedUserMatchSubjectRow,
    source_object_id: str | None,
    evidence_type: str,
    support_label: str,
    summary: str,
    payload: Mapping[str, object],
) -> EvidenceItemRow:
    role_rank_context = _role_rank_context_payload(subject)
    enriched_payload = {
        **payload,
        "role": subject.role,
        "rank_band": subject.rank_band,
        "rank_context_source": subject.rank_context_source,
        "rank_tier": subject.rank_tier,
        "coaching_depth": subject.coaching_depth,
        "coaching_depth_profile": dict(subject.coaching_depth_profile),
        "role_taxonomy_key": subject.role_taxonomy_key,
        "habit_pattern_key": subject.habit_pattern_key,
        "visible_limits": list(subject.visible_limits),
        "role_rank_context": role_rank_context,
    }
    return EvidenceItemRow(
        id=normalized_row_id(
            "evidence-item",
            subject.id,
            evidence_type,
            support_label,
            enriched_payload,
        ),
        tenant_id=tenant_id,
        user_id=user_id,
        riot_match_id=match_row.riot_match_id,
        user_match_subject_id=subject.id,
        source_object_id=source_object_id,
        evidence_type=evidence_type,
        support_label=support_label,
        summary=summary,
        payload=enriched_payload,
        role=subject.role,
        rank_band=subject.rank_band,
        rank_context_source=subject.rank_context_source,
        rank_tier=subject.rank_tier,
        coaching_depth=subject.coaching_depth,
        coaching_depth_profile=subject.coaching_depth_profile,
        role_taxonomy_key=subject.role_taxonomy_key,
        habit_pattern_key=subject.habit_pattern_key,
        visible_limits=subject.visible_limits,
    )


def _review_window_row(
    *,
    tenant_id: str,
    user_id: str,
    match_row: NormalizedMatchRow,
    subject: NormalizedUserMatchSubjectRow,
    window_type: str,
    start_ms: int,
    end_ms: int,
    primary_evidence_item_id: str | None,
    selection_reason: str,
    support_label: str,
) -> ReviewWindowRow:
    role_taxonomy_key = _role_taxonomy_key_for_context(
        role=subject.role,
        window_type=window_type,
    )
    habit_pattern_key = _habit_pattern_key_for_role(subject.role)
    return ReviewWindowRow(
        id=normalized_row_id(
            "review-window",
            subject.id,
            window_type,
            start_ms,
            end_ms,
            primary_evidence_item_id,
        ),
        tenant_id=tenant_id,
        user_id=user_id,
        riot_match_id=match_row.riot_match_id,
        match_id=match_row.riot_match_id,
        user_match_subject_id=subject.id,
        schema_version=L2_TIMELINE_REVIEW_WINDOW_SCHEMA_VERSION,
        window_type=window_type,
        status="candidate",
        start_ms=start_ms,
        end_ms=end_ms,
        primary_evidence_item_id=primary_evidence_item_id,
        selection_reason=selection_reason,
        support_label=support_label,
        evidence_scope=L1EvidenceScope.RIOT_TIMELINE.value,
        role=subject.role,
        rank_band=subject.rank_band,
        rank_context_source=subject.rank_context_source,
        rank_tier=subject.rank_tier,
        coaching_depth=subject.coaching_depth,
        coaching_depth_profile=subject.coaching_depth_profile,
        role_taxonomy_key=role_taxonomy_key,
        habit_pattern_key=habit_pattern_key,
        visible_limits=subject.visible_limits,
    )


def _participant_team_id(
    participants: tuple[NormalizedMatchParticipantRow, ...],
    participant_id: int,
) -> int | None:
    for participant in participants:
        if participant.participant_id == participant_id:
            return participant.team_id
    return None


def _team_gold_at(
    frames: list[Mapping[str, object]],
    *,
    participants: tuple[NormalizedMatchParticipantRow, ...],
    team_id: int,
    timestamp_ms: int,
) -> int | None:
    team_total = 0
    participant_count = 0
    for participant in participants:
        if participant.team_id != team_id:
            continue
        total_gold = _participant_total_gold_at(
            frames,
            participant_id=participant.participant_id,
            timestamp_ms=timestamp_ms,
        )
        if total_gold is None:
            return None
        team_total += total_gold
        participant_count += 1
    return team_total if participant_count > 0 else None


def derive_l1_metrics_and_review_windows(
    *,
    tenant_id: str,
    user_id: str,
    match_row: NormalizedMatchRow,
    participants: tuple[NormalizedMatchParticipantRow, ...],
    user_match_subject: NormalizedUserMatchSubjectRow,
    timeline_payload: Mapping[str, object],
    source_object_id: str | None = None,
) -> DerivedMetricsReviewWindowsResult:
    frames = _timeline_frames(timeline_payload)
    events = _timeline_events(timeline_payload)
    match_duration_ms = max(match_row.game_duration_seconds * 1000, 1)
    subject_participant_id = user_match_subject.participant_id
    subject_team_id = _participant_team_id(participants, subject_participant_id)

    metrics: list[DerivedMetricRow] = []
    evidence_items: list[EvidenceItemRow] = []
    review_windows: list[ReviewWindowRow] = []

    cs_checkpoints = _participant_cs_checkpoints(frames, participant_id=subject_participant_id)
    cs_at_0 = _participant_cs_at(frames, participant_id=subject_participant_id, timestamp_ms=0)
    cs_at_10 = _participant_cs_at(
        frames, participant_id=subject_participant_id, timestamp_ms=600_000
    )
    cs_at_15 = _participant_cs_at(
        frames, participant_id=subject_participant_id, timestamp_ms=900_000
    )
    cs_at_20 = _participant_cs_at(
        frames, participant_id=subject_participant_id, timestamp_ms=1_200_000
    )
    cs_at_end = _participant_cs_at(
        frames, participant_id=subject_participant_id, timestamp_ms=match_duration_ms
    )
    if cs_at_10 is not None:
        cs_value: Mapping[str, object] = {
            "cs_at_0": cs_at_0,
            "cs_at_10": cs_at_10,
            "cs_per_min_10": round(cs_at_10 / 10, 2),
            "cs_at_15": cs_at_15,
            "cs_at_20": cs_at_20,
            "cs_at_end": cs_at_end,
            "cs_delta_10_to_15": None if cs_at_15 is None else cs_at_15 - cs_at_10,
            "cs_checkpoints": cs_checkpoints,
        }
        metric = _derived_metric_row(
            tenant_id=tenant_id,
            user_id=user_id,
            match_row=match_row,
            subject=user_match_subject,
            metric_type="cs_phase",
            window_start_ms=0,
            window_end_ms=600_000,
            value_json=cs_value,
        )
        metrics.append(metric)
        evidence_items.append(
            _evidence_item_row(
                tenant_id=tenant_id,
                user_id=user_id,
                match_row=match_row,
                subject=user_match_subject,
                source_object_id=source_object_id,
                evidence_type="derived_metric_window",
                support_label="stat_inferred",
                summary=f"Subject had {cs_at_10} CS at 10 minutes.",
                payload={**cs_value, "metric_id": metric.id, "metric_type": metric.metric_type},
            )
        )
        if cs_at_15 is not None and cs_at_15 - cs_at_10 < 10:
            evidence = evidence_items[-1]
            review_windows.append(
                _review_window_row(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    match_row=match_row,
                    subject=user_match_subject,
                    window_type="farm_drop",
                    start_ms=600_000,
                    end_ms=min(900_000, match_duration_ms),
                    primary_evidence_item_id=evidence.id,
                    selection_reason="Low CS gain from 10 to 15 minutes marks a farm-drop window.",
                    support_label=evidence.support_label,
                )
            )

    objective_events = tuple(
        event
        for event in events
        if _event_string(event, "type") == "ELITE_MONSTER_KILL"
        and _event_string(event, "monsterType") in {"DRAGON", "BARON_NASHOR", "RIFTHERALD"}
    )

    def _objective_display_name(monster_type: str) -> str:
        # Riot enum values like RIFTHERALD/BARON_NASHOR do not tokenize to the
        # human objective names used by coaches and by the uncited-fact term
        # gate; summaries must state the objective the way players say it.
        return {
            "DRAGON": "dragon",
            "RIFTHERALD": "rift herald",
            "BARON_NASHOR": "baron",
        }.get(monster_type, monster_type.lower())

    for objective_event in objective_events[:3]:
        objective_timestamp = _required_int(objective_event, "timestamp")
        objective_type = _event_string(objective_event, "monsterType") or "objective"
        killer_id = _event_int(objective_event, "killerId")
        participant_ids = (killer_id,) + _assisting_participant_ids(objective_event)
        subject_involved = subject_participant_id in participant_ids
        value = {
            "objective_timestamp_ms": objective_timestamp,
            "objective_type": objective_type,
            "subject_involved": subject_involved,
            "killer_id": killer_id,
        }
        metric = _derived_metric_row(
            tenant_id=tenant_id,
            user_id=user_id,
            match_row=match_row,
            subject=user_match_subject,
            metric_type="objective_setup",
            window_start_ms=objective_timestamp,
            window_end_ms=objective_timestamp,
            value_json=value,
        )
        metrics.append(metric)
        evidence = _evidence_item_row(
            tenant_id=tenant_id,
            user_id=user_id,
            match_row=match_row,
            subject=user_match_subject,
            source_object_id=source_object_id,
            evidence_type="riot_timeline_event",
            support_label="timeline_supported",
            summary=(
                "Riot timeline records a "
                f"{_objective_display_name(objective_type)} objective event for setup review."
            ),
            payload={**value, "metric_id": metric.id, "metric_type": metric.metric_type},
        )
        evidence_items.append(evidence)
        start_ms, end_ms = _clamped_window(
            center_ms=objective_timestamp,
            match_duration_ms=match_duration_ms,
            before_ms=75_000,
            after_ms=30_000,
        )
        review_windows.append(
            _review_window_row(
                tenant_id=tenant_id,
                user_id=user_id,
                match_row=match_row,
                subject=user_match_subject,
                window_type="objective_setup",
                start_ms=start_ms,
                end_ms=end_ms,
                primary_evidence_item_id=evidence.id,
                selection_reason=(
                    "A major objective timeline event marks a post-game setup review window."
                ),
                support_label=evidence.support_label,
            )
        )

    for event in events:
        if _event_string(event, "type") != "CHAMPION_KILL":
            continue
        if _event_int(event, "victimId") != subject_participant_id:
            continue
        death_timestamp = _required_int(event, "timestamp")
        next_objective = next(
            (
                objective
                for objective in objective_events
                if 0 <= _required_int(objective, "timestamp") - death_timestamp <= 90_000
            ),
            None,
        )
        if next_objective is None:
            continue
        objective_timestamp = _required_int(next_objective, "timestamp")
        objective_type = _event_string(next_objective, "monsterType") or "objective"
        value: Mapping[str, object] = {
            "death_timestamp_ms": death_timestamp,
            "objective_timestamp_ms": objective_timestamp,
            "objective_type": objective_type,
            "delta_ms": objective_timestamp - death_timestamp,
        }
        metric = _derived_metric_row(
            tenant_id=tenant_id,
            user_id=user_id,
            match_row=match_row,
            subject=user_match_subject,
            metric_type="death_before_objective",
            window_start_ms=death_timestamp,
            window_end_ms=objective_timestamp,
            value_json=value,
        )
        metrics.append(metric)
        evidence = _evidence_item_row(
            tenant_id=tenant_id,
            user_id=user_id,
            match_row=match_row,
            subject=user_match_subject,
            source_object_id=source_object_id,
            evidence_type="riot_timeline_event",
            support_label="timeline_supported",
            summary=(
                f"Subject died {objective_timestamp - death_timestamp}ms before "
                f"{_objective_display_name(objective_type)}."
            ),
            payload={**value, "metric_id": metric.id, "metric_type": metric.metric_type},
        )
        evidence_items.append(evidence)
        start_ms, end_ms = _clamped_window(
            center_ms=death_timestamp,
            match_duration_ms=match_duration_ms,
        )
        review_windows.append(
            _review_window_row(
                tenant_id=tenant_id,
                user_id=user_id,
                match_row=match_row,
                subject=user_match_subject,
                window_type="death_before_objective",
                start_ms=start_ms,
                end_ms=end_ms,
                primary_evidence_item_id=evidence.id,
                selection_reason="A death shortly before a major objective is citation-worthy.",
                support_label=evidence.support_label,
            )
        )

    subject_item_events = tuple(
        event
        for event in events
        if _event_string(event, "type") == "ITEM_PURCHASED"
        and _event_int(event, "participantId") == subject_participant_id
    )
    if subject_item_events:
        first_item_event = subject_item_events[0]
        timestamp = _required_int(first_item_event, "timestamp")
        value = {
            "first_item_purchase_timestamp_ms": timestamp,
            "item_id": _event_int(first_item_event, "itemId"),
        }
        metric = _derived_metric_row(
            tenant_id=tenant_id,
            user_id=user_id,
            match_row=match_row,
            subject=user_match_subject,
            metric_type="item_timing",
            window_start_ms=timestamp,
            window_end_ms=timestamp,
            value_json=value,
        )
        metrics.append(metric)
        evidence_items.append(
            _evidence_item_row(
                tenant_id=tenant_id,
                user_id=user_id,
                match_row=match_row,
                subject=user_match_subject,
                source_object_id=source_object_id,
                evidence_type="riot_timeline_event",
                support_label="timeline_supported",
                summary="Subject item purchase timing is available from the Riot timeline.",
                payload={**value, "metric_id": metric.id, "metric_type": metric.metric_type},
            )
        )
        if timestamp >= 480_000:
            evidence = evidence_items[-1]
            start_ms, end_ms = _clamped_window(
                center_ms=timestamp,
                match_duration_ms=match_duration_ms,
                before_ms=90_000,
                after_ms=30_000,
            )
            reset_value = {
                "first_item_purchase_timestamp_ms": timestamp,
                "item_id": _event_int(first_item_event, "itemId"),
                "reset_signal": "late_first_purchase",
            }
            reset_metric = _derived_metric_row(
                tenant_id=tenant_id,
                user_id=user_id,
                match_row=match_row,
                subject=user_match_subject,
                metric_type="reset_timing",
                window_start_ms=start_ms,
                window_end_ms=end_ms,
                value_json=reset_value,
            )
            metrics.append(reset_metric)
            reset_evidence = _evidence_item_row(
                tenant_id=tenant_id,
                user_id=user_id,
                match_row=match_row,
                subject=user_match_subject,
                source_object_id=source_object_id,
                evidence_type="derived_metric_window",
                support_label="stat_inferred",
                summary="A late first item purchase marks a reset-timing review candidate.",
                payload={
                    **reset_value,
                    "metric_id": reset_metric.id,
                    "metric_type": reset_metric.metric_type,
                    "source_metric_id": metric.id,
                    "source_evidence_item_id": evidence.id,
                },
            )
            evidence_items.append(reset_evidence)
            review_windows.append(
                _review_window_row(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    match_row=match_row,
                    subject=user_match_subject,
                    window_type="bad_reset",
                    start_ms=start_ms,
                    end_ms=end_ms,
                    primary_evidence_item_id=reset_evidence.id,
                    selection_reason=(
                        "Late first item purchase timing marks a conservative reset candidate."
                    ),
                    support_label=reset_evidence.support_label,
                )
            )

    if subject_team_id is not None:
        objective_participation_count = 0
        for event in objective_events:
            killer_id = _event_int(event, "killerId")
            participant_ids = (killer_id,) + _assisting_participant_ids(event)
            if subject_participant_id in participant_ids:
                objective_participation_count += 1
        objective_value = {
            "objective_participation_count": objective_participation_count,
            "tracked_objective_count": len(objective_events),
        }
        metric = _derived_metric_row(
            tenant_id=tenant_id,
            user_id=user_id,
            match_row=match_row,
            subject=user_match_subject,
            metric_type="objective_participation",
            window_start_ms=None,
            window_end_ms=None,
            value_json=objective_value,
        )
        metrics.append(metric)
        evidence_items.append(
            _evidence_item_row(
                tenant_id=tenant_id,
                user_id=user_id,
                match_row=match_row,
                subject=user_match_subject,
                source_object_id=source_object_id,
                evidence_type="derived_metric_window",
                support_label="stat_inferred",
                summary="Timeline objective events summarize subject objective participation.",
                payload={
                    **objective_value,
                    "metric_id": metric.id,
                    "metric_type": metric.metric_type,
                },
            )
        )

        opposing_team_ids = sorted(
            {
                participant.team_id
                for participant in participants
                if participant.team_id != subject_team_id
            }
        )
        opposing_team_id = opposing_team_ids[0] if opposing_team_ids else None
        if opposing_team_id is not None:
            prior_advantage: int | None = None
            prior_timestamp: int | None = None
            for frame in frames:
                timestamp = _frame_timestamp_ms(frame)
                own_gold = _team_gold_at(
                    frames,
                    participants=participants,
                    team_id=subject_team_id,
                    timestamp_ms=timestamp,
                )
                opposing_gold = _team_gold_at(
                    frames,
                    participants=participants,
                    team_id=opposing_team_id,
                    timestamp_ms=timestamp,
                )
                if own_gold is None or opposing_gold is None:
                    continue
                advantage = own_gold - opposing_gold
                if prior_advantage is not None and prior_timestamp is not None:
                    swing = advantage - prior_advantage
                    if swing <= -1500:
                        value = {
                            "start_advantage": prior_advantage,
                            "end_advantage": advantage,
                            "gold_swing": swing,
                            "start_ms": prior_timestamp,
                            "end_ms": timestamp,
                        }
                        metric = _derived_metric_row(
                            tenant_id=tenant_id,
                            user_id=user_id,
                            match_row=match_row,
                            subject=user_match_subject,
                            metric_type="unspent_gold_before_fight",
                            window_start_ms=prior_timestamp,
                            window_end_ms=timestamp,
                            value_json=value,
                        )
                        metrics.append(metric)
                        evidence = _evidence_item_row(
                            tenant_id=tenant_id,
                            user_id=user_id,
                            match_row=match_row,
                            subject=user_match_subject,
                            source_object_id=source_object_id,
                            evidence_type="derived_metric_window",
                            support_label="stat_inferred",
                            summary="Timeline gold frames show a large negative team-gold swing.",
                            payload={
                                **value,
                                "metric_id": metric.id,
                                "metric_type": metric.metric_type,
                            },
                        )
                        evidence_items.append(evidence)
                        review_windows.append(
                            _review_window_row(
                                tenant_id=tenant_id,
                                user_id=user_id,
                                match_row=match_row,
                                subject=user_match_subject,
                                window_type="major_swing",
                                start_ms=prior_timestamp,
                                end_ms=timestamp,
                                primary_evidence_item_id=evidence.id,
                                selection_reason=(
                                    "Large team-gold swing marks a major swing candidate."
                                ),
                                support_label=evidence.support_label,
                            )
                        )
                        break
                prior_advantage = advantage
                prior_timestamp = timestamp

    return DerivedMetricsReviewWindowsResult(
        status="derived",
        derived_metrics=tuple(metrics),
        evidence_items=tuple(evidence_items),
        review_windows=select_candidate_review_windows(review_windows),
    )


REVIEW_WINDOW_SELECTION_WEIGHTS: dict[str, int] = {
    "death_before_objective": 100,
    "objective_setup": 90,
    "major_swing": 85,
    "bad_reset": 70,
    "farm_drop": 55,
}

# Role-taxonomy-weighted adjustments applied on top of the base weights so each
# role surfaces the moments its coaching domains care about most (jungle:
# objective-vs-farm tempo; support: vision/objective prep over CS; ADC: farm
# retention and resets; top: wave/reset tempo; mid: skirmish swings). Ordering
# stays deterministic and exactly one primary window is still selected first.
ROLE_REVIEW_WINDOW_WEIGHT_ADJUSTMENTS: dict[str, dict[str, int]] = {
    "top": {"bad_reset": 25, "farm_drop": 5},
    "jungle": {"objective_setup": 15, "death_before_objective": 5, "farm_drop": -10},
    "mid": {"major_swing": 10, "objective_setup": 5},
    "adc": {"bad_reset": 25, "farm_drop": 15, "death_before_objective": 5},
    "support": {"objective_setup": 15, "death_before_objective": 5, "farm_drop": -25},
}


def role_adjusted_review_window_weight(window: ReviewWindowRow) -> int:
    base_weight = REVIEW_WINDOW_SELECTION_WEIGHTS.get(window.window_type, 10)
    role_adjustments = ROLE_REVIEW_WINDOW_WEIGHT_ADJUSTMENTS.get(window.role, {})
    return base_weight + role_adjustments.get(window.window_type, 0)


def select_candidate_review_windows(
    review_windows: list[ReviewWindowRow] | tuple[ReviewWindowRow, ...],
) -> tuple[ReviewWindowRow, ...]:
    candidate_windows = (
        window
        for window in review_windows
        if window.status == "candidate" and window.primary_evidence_item_id is not None
    )
    return tuple(
        sorted(
            candidate_windows,
            key=lambda window: (
                -role_adjusted_review_window_weight(window),
                window.start_ms,
                window.id,
            ),
        )
    )


def analyze_l2_basic_stat_timeline(
    *,
    tenant_id: str,
    user_id: str,
    candidate: DerivedMatchCandidate,
) -> BasicStatTimelineAnalysisResult:
    _assert_candidate_scope(tenant_id=tenant_id, user_id=user_id, candidate=candidate)
    evidence_by_metric_id = _evidence_by_metric_id(candidate.derived_result.evidence_items)
    window_by_evidence_id = {
        window.primary_evidence_item_id: window
        for window in candidate.derived_result.review_windows
        if window.primary_evidence_item_id is not None
    }
    signals: list[BasicStatTimelineAnalysisSignal] = []

    for metric in candidate.derived_result.derived_metrics:
        evidence = evidence_by_metric_id.get(metric.id)
        if (
            evidence is None
            or not evidence.retrieval_allowed
            or evidence.source_deleted_at is not None
        ):
            continue
        review_window = window_by_evidence_id.get(evidence.id)
        signal = _basic_stat_timeline_signal_from_metric(
            candidate=candidate,
            metric=metric,
            evidence=evidence,
            review_window=review_window,
        )
        if signal is not None:
            signals.append(signal)

    sorted_signals = tuple(
        sorted(
            signals,
            key=lambda signal: (-signal.priority_score, signal.signal_type, signal.id),
        )
    )
    top_signal_id = sorted_signals[0].id if sorted_signals else None
    return BasicStatTimelineAnalysisResult(
        status="analyzed",
        analysis_level="timeline_only",
        signals=sorted_signals,
        top_signal_id=top_signal_id,
    )


def track_l2_cs_min_phases(
    *,
    tenant_id: str,
    user_id: str,
    candidate: DerivedMatchCandidate,
) -> CsMinPhaseTrackerResult:
    _assert_candidate_scope(tenant_id=tenant_id, user_id=user_id, candidate=candidate)
    evidence_by_metric_id = _evidence_by_metric_id(candidate.derived_result.evidence_items)
    phases: list[CsMinPhaseSegment] = []

    for metric in candidate.derived_result.derived_metrics:
        if metric.metric_type != "cs_phase":
            continue
        evidence = evidence_by_metric_id.get(metric.id)
        if (
            evidence is None
            or not evidence.retrieval_allowed
            or evidence.source_deleted_at is not None
        ):
            continue
        phases.extend(
            _cs_min_phase_segments_from_metric(
                metric=metric,
                evidence=evidence,
                match_duration_ms=max(candidate.match.game_duration_seconds * 1000, 1),
            )
        )

    sorted_phases = tuple(
        sorted(phases, key=lambda phase: (phase.start_ms, phase.end_ms, phase.id))
    )
    weakest_phase_id = None
    if sorted_phases:
        weakest_phase = min(
            sorted_phases,
            key=lambda phase: (phase.cs_per_min, -phase.duration_minutes, phase.start_ms),
        )
        weakest_phase_id = weakest_phase.id

    return CsMinPhaseTrackerResult(
        status="tracked",
        tracker_level="timeline_stat_only",
        phases=sorted_phases,
        weakest_phase_id=weakest_phase_id,
    )


def summarize_l1_cs_min_trend_by_champion_role(
    *,
    tenant_id: str,
    user_id: str,
    champion_name: str,
    role: str,
    candidates: Sequence[DerivedMatchCandidate],
) -> CsMinTrendResult:
    requested_champion = champion_name.strip()
    requested_role = role.strip().upper()
    evidence_by_candidate_metric_id: dict[str, EvidenceItemRow] = {}
    points: list[CsMinTrendPoint] = []

    for candidate in candidates:
        _assert_candidate_scope(tenant_id=tenant_id, user_id=user_id, candidate=candidate)
        subject = _subject_participant(
            candidate.participants,
            candidate.user_match_subject.participant_id,
        )
        subject_role = _ranked_subject_position(subject).upper()
        if subject.champion_name.casefold() != requested_champion.casefold():
            continue
        if subject_role != requested_role:
            continue

        evidence_by_candidate_metric_id = _evidence_by_metric_id(
            candidate.derived_result.evidence_items
        )
        for metric in candidate.derived_result.derived_metrics:
            if metric.metric_type != "cs_phase":
                continue
            evidence = evidence_by_candidate_metric_id.get(metric.id)
            if (
                evidence is None
                or not evidence.retrieval_allowed
                or evidence.source_deleted_at is not None
            ):
                continue
            point = _cs_min_trend_point_from_metric(
                candidate=candidate,
                subject=subject,
                metric=metric,
                evidence=evidence,
                requested_role=requested_role,
            )
            if point is not None:
                points.append(point)

    trend_points = tuple(
        sorted(
            points,
            key=lambda point: (point.game_creation_ms, point.riot_match_id, point.id),
        )
    )
    summary = _cs_min_trend_summary(
        tenant_id=tenant_id,
        user_id=user_id,
        champion_name=requested_champion,
        role=requested_role,
        trend_points=trend_points,
    )
    return CsMinTrendResult(
        status="summarized" if trend_points else "no_matching_cs_phase_metrics",
        trend_scope="champion_role",
        champion_name=requested_champion,
        role=requested_role,
        trend_points=trend_points,
        summary=summary,
    )


def _cs_min_trend_point_from_metric(
    *,
    candidate: DerivedMatchCandidate,
    subject: NormalizedMatchParticipantRow,
    metric: DerivedMetricRow,
    evidence: EvidenceItemRow,
    requested_role: str,
) -> CsMinTrendPoint | None:
    raw_cs_at_10 = metric.value_json.get("cs_at_10")
    raw_cs_per_min_10 = metric.value_json.get("cs_per_min_10")
    if (
        isinstance(raw_cs_at_10, bool)
        or isinstance(raw_cs_per_min_10, bool)
        or not isinstance(raw_cs_at_10, int)
        or not isinstance(raw_cs_per_min_10, (int, float))
    ):
        return None

    cs_per_min_10 = round(float(raw_cs_per_min_10), 2)
    input_digest = _metric_digest(
        {
            "riot_match_id": candidate.match.riot_match_id,
            "user_match_subject_id": candidate.user_match_subject.id,
            "champion_name": subject.champion_name,
            "role": requested_role,
            "metric_id": metric.id,
            "evidence_item_id": evidence.id,
            "source_object_id": evidence.source_object_id,
            "metric_input_digest": metric.input_digest,
            "cs_at_10": raw_cs_at_10,
            "cs_per_min_10": cs_per_min_10,
        }
    )
    return CsMinTrendPoint(
        id=normalized_row_id(
            "cs-min-trend-point",
            candidate.user_match_subject.id,
            subject.champion_name,
            requested_role,
            metric.id,
            evidence.id,
            input_digest,
        ),
        tenant_id=metric.tenant_id,
        user_id=metric.user_id,
        riot_match_id=metric.riot_match_id,
        user_match_subject_id=metric.user_match_subject_id,
        champion_name=subject.champion_name,
        role=requested_role,
        game_creation_ms=candidate.match.game_creation_ms,
        ended_at=candidate.match.ended_at,
        cs_at_10=raw_cs_at_10,
        cs_per_min_10=cs_per_min_10,
        metric_id=metric.id,
        evidence_item_id=evidence.id,
        source_object_id=evidence.source_object_id,
        metric_input_digest=metric.input_digest,
        input_digest=input_digest,
    )


def _cs_min_trend_summary(
    *,
    tenant_id: str,
    user_id: str,
    champion_name: str,
    role: str,
    trend_points: tuple[CsMinTrendPoint, ...],
) -> CsMinTrendSummary:
    values = tuple(point.cs_per_min_10 for point in trend_points)
    latest = values[-1] if values else None
    previous = values[-2] if len(values) >= 2 else None
    source_object_ids = tuple(
        sorted(
            {point.source_object_id for point in trend_points if point.source_object_id is not None}
        )
    )
    input_digest = _metric_digest(
        {
            "champion_name": champion_name,
            "role": role,
            "point_input_digests": tuple(point.input_digest for point in trend_points),
        }
    )
    return CsMinTrendSummary(
        id=normalized_row_id("cs-min-trend-summary", tenant_id, user_id, champion_name, role),
        tenant_id=tenant_id,
        user_id=user_id,
        champion_name=champion_name,
        role=role,
        match_count=len(trend_points),
        average_cs_per_min_10=round(sum(values) / len(values), 2) if values else None,
        best_cs_per_min_10=max(values) if values else None,
        worst_cs_per_min_10=min(values) if values else None,
        latest_cs_per_min_10=latest,
        previous_cs_per_min_10=previous,
        latest_delta_cs_per_min_10=(
            round(latest - previous, 2) if latest is not None and previous is not None else None
        ),
        source_match_ids=tuple(point.riot_match_id for point in trend_points),
        source_metric_ids=tuple(point.metric_id for point in trend_points),
        source_evidence_item_ids=tuple(point.evidence_item_id for point in trend_points),
        source_object_ids=source_object_ids,
        source_metric_input_digests=tuple(point.metric_input_digest for point in trend_points),
        input_digest=input_digest,
    )


CS_MIN_PHASE_DEFINITIONS: tuple[tuple[str, str, int, int | None], ...] = (
    ("lane_0_10", "Lane baseline", 0, 600_000),
    ("post_lane_10_15", "Post-lane farm retention", 600_000, 900_000),
    ("mid_game_15_20", "Mid-game farm retention", 900_000, 1_200_000),
    ("late_game_20_end", "Late-game farm retention", 1_200_000, None),
)


def _cs_min_phase_segments_from_metric(
    *,
    metric: DerivedMetricRow,
    evidence: EvidenceItemRow,
    match_duration_ms: int,
) -> tuple[CsMinPhaseSegment, ...]:
    checkpoints = _cs_checkpoints_from_metric(metric)
    if len(checkpoints) < 2:
        return ()

    segments: list[CsMinPhaseSegment] = []
    for phase_key, phase_label, start_target_ms, end_target_ms in CS_MIN_PHASE_DEFINITIONS:
        phase_end_target_ms = match_duration_ms if end_target_ms is None else end_target_ms
        if phase_end_target_ms <= start_target_ms:
            continue
        start_checkpoint = _cs_checkpoint_at_or_before(
            checkpoints,
            timestamp_ms=start_target_ms,
        )
        end_checkpoint = _cs_checkpoint_at_or_before(
            checkpoints,
            timestamp_ms=phase_end_target_ms,
        )
        if start_checkpoint is None or end_checkpoint is None:
            continue

        start_ms, start_cs = start_checkpoint
        end_ms, end_cs = end_checkpoint
        if end_ms <= start_ms:
            continue

        cs_gained = end_cs - start_cs
        duration_minutes = round((end_ms - start_ms) / 60_000, 2)
        if duration_minutes <= 0:
            continue
        cs_per_min = round(cs_gained / duration_minutes, 2)
        known = (
            f"{phase_label} spans {start_ms}ms to {end_ms}ms.",
            f"CS moved from {start_cs} to {end_cs}.",
            f"cs_gained={cs_gained}",
            f"cs_per_min={cs_per_min}",
        )
        inferred = _cs_min_phase_inferred(phase_key=phase_key, cs_per_min=cs_per_min)
        unknown = (
            "CS/min from Riot timeline frames cannot prove wave state, wave access, recall intent, "
            "spacing, mechanics, camera awareness, comms, or matchup plan.",
        )
        segments.append(
            CsMinPhaseSegment(
                id=normalized_row_id("cs-min-phase-segment", metric.id, evidence.id, phase_key),
                tenant_id=metric.tenant_id,
                user_id=metric.user_id,
                riot_match_id=metric.riot_match_id,
                user_match_subject_id=metric.user_match_subject_id,
                phase_key=phase_key,
                phase_label=phase_label,
                start_ms=start_ms,
                end_ms=end_ms,
                start_cs=start_cs,
                end_cs=end_cs,
                cs_gained=cs_gained,
                duration_minutes=duration_minutes,
                cs_per_min=cs_per_min,
                support_label="stat_inferred",
                evidence_item_id=evidence.id,
                metric_ids=(metric.id,),
                known=known,
                inferred=inferred,
                unknown=unknown,
            )
        )
    return tuple(segments)


def _cs_checkpoints_from_metric(metric: DerivedMetricRow) -> tuple[tuple[int, int], ...]:
    raw_checkpoints = metric.value_json.get("cs_checkpoints")
    if not isinstance(raw_checkpoints, (list, tuple)):
        return ()

    checkpoints: list[tuple[int, int]] = []
    for raw_checkpoint in cast(list[object] | tuple[object, ...], raw_checkpoints):
        if not isinstance(raw_checkpoint, Mapping):
            continue
        checkpoint = cast(Mapping[str, object], raw_checkpoint)
        raw_timestamp = checkpoint.get("timestamp_ms")
        raw_cs = checkpoint.get("cs")
        if (
            isinstance(raw_timestamp, bool)
            or isinstance(raw_cs, bool)
            or not isinstance(raw_timestamp, int)
            or not isinstance(raw_cs, int)
        ):
            continue
        checkpoints.append((raw_timestamp, raw_cs))
    return tuple(sorted(set(checkpoints)))


def _cs_checkpoint_at_or_before(
    checkpoints: tuple[tuple[int, int], ...],
    *,
    timestamp_ms: int,
) -> tuple[int, int] | None:
    selected: tuple[int, int] | None = None
    for checkpoint in checkpoints:
        checkpoint_timestamp_ms, _checkpoint_cs = checkpoint
        if checkpoint_timestamp_ms > timestamp_ms:
            continue
        selected = checkpoint
    return selected


def _cs_min_phase_inferred(*, phase_key: str, cs_per_min: float) -> tuple[str, ...]:
    if phase_key == "lane_0_10" and cs_per_min >= 6.5:
        return ("Lane farming baseline was stable enough to use as positive context.",)
    if phase_key != "lane_0_10" and cs_per_min < 3.0:
        return ("Farm retention dropped sharply in this phase.",)
    if cs_per_min < 5.0:
        return ("Farm rate was low enough to keep as reviewed-moment context.",)
    return ("Farm rate stayed measurable as supporting context, not a standalone verdict.",)


def generate_l2_reviewed_moment_context_notes(
    *,
    tenant_id: str,
    user_id: str,
    candidate: DerivedMatchCandidate,
    match_detail_payload: Mapping[str, object],
) -> ReviewedMomentContextNotesResult:
    _assert_candidate_scope(tenant_id=tenant_id, user_id=user_id, candidate=candidate)
    selected_windows = select_candidate_review_windows(candidate.derived_result.review_windows)
    if not selected_windows:
        return ReviewedMomentContextNotesResult(
            status="no_reviewed_moment",
            context_level="reviewed_moment_only",
            reviewed_moment_id=None,
            notes=(),
        )

    primary_window = selected_windows[0]
    evidence_by_id = {evidence.id: evidence for evidence in candidate.derived_result.evidence_items}
    primary_evidence = (
        evidence_by_id.get(primary_window.primary_evidence_item_id)
        if primary_window.primary_evidence_item_id is not None
        else None
    )
    if (
        primary_evidence is None
        or not primary_evidence.retrieval_allowed
        or primary_evidence.source_deleted_at is not None
    ):
        return ReviewedMomentContextNotesResult(
            status="evidence_unavailable",
            context_level="reviewed_moment_only",
            reviewed_moment_id=primary_window.id,
            notes=(),
        )

    subject_payload = _participant_payload_by_id(
        match_detail_payload,
        candidate.user_match_subject.participant_id,
    )
    matchup = _opposing_lane_matchup(candidate=candidate)
    notes: list[ReviewedMomentContextNote] = []

    build_note = _reviewed_moment_build_note(
        review_window=primary_window,
        evidence=primary_evidence,
        subject_payload=subject_payload,
    )
    if build_note is not None:
        notes.append(build_note)

    rune_note = _reviewed_moment_rune_note(
        review_window=primary_window,
        evidence=primary_evidence,
        subject_payload=subject_payload,
    )
    if rune_note is not None:
        notes.append(rune_note)

    if matchup is not None:
        notes.append(
            _reviewed_moment_matchup_note(
                review_window=primary_window,
                evidence=primary_evidence,
                matchup=matchup,
            )
        )

    return ReviewedMomentContextNotesResult(
        status="notes_scoped",
        context_level="reviewed_moment_only",
        reviewed_moment_id=primary_window.id,
        notes=tuple(notes),
    )


def _participant_payload_by_id(
    match_detail_payload: Mapping[str, object],
    participant_id: int,
) -> Mapping[str, object]:
    info = _required_mapping(match_detail_payload, "info")
    raw_participants = _required_list(info, "participants")
    for raw_participant in raw_participants:
        if not isinstance(raw_participant, Mapping):
            raise RiotApiError("Riot match detail participant must be an object")
        participant = cast(Mapping[str, object], raw_participant)
        if _required_int(participant, "participantId") == participant_id:
            return participant
    raise RiotApiError("Riot match detail payload missing selected participant")


def _participant_item_ids(participant: Mapping[str, object]) -> tuple[int, ...]:
    item_ids: list[int] = []
    for item_key in ("item0", "item1", "item2", "item3", "item4", "item5", "item6"):
        value = participant.get(item_key)
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            continue
        item_ids.append(value)
    return tuple(item_ids)


def _participant_rune_summary(participant: Mapping[str, object]) -> Mapping[str, object] | None:
    raw_perks = participant.get("perks")
    if not isinstance(raw_perks, Mapping):
        return None
    perks = cast(Mapping[str, object], raw_perks)
    raw_styles = perks.get("styles")
    if not isinstance(raw_styles, list):
        return None
    styles = cast(list[object], raw_styles)
    if not styles or not isinstance(styles[0], Mapping):
        return None
    primary_style = cast(Mapping[str, object], styles[0])
    style_id = primary_style.get("style")
    raw_selections = primary_style.get("selections")
    if not isinstance(style_id, int) or isinstance(style_id, bool):
        return None
    if not isinstance(raw_selections, list) or not raw_selections:
        return None
    selections = cast(list[object], raw_selections)
    first_selection = selections[0]
    if not isinstance(first_selection, Mapping):
        return None
    selection = cast(Mapping[str, object], first_selection)
    keystone_id = selection.get("perk")
    if not isinstance(keystone_id, int) or isinstance(keystone_id, bool):
        return None
    return {"primary_style_id": style_id, "keystone_id": keystone_id}


def _opposing_lane_matchup(
    *,
    candidate: DerivedMatchCandidate,
) -> Mapping[str, object] | None:
    subject = next(
        (
            participant
            for participant in candidate.participants
            if participant.participant_id == candidate.user_match_subject.participant_id
        ),
        None,
    )
    if subject is None:
        return None
    opposing_bottom = next(
        (
            participant
            for participant in candidate.participants
            if participant.team_id != subject.team_id
            and participant.team_position == "BOTTOM"
            and participant.champion_name
        ),
        None,
    )
    if opposing_bottom is None:
        return None
    return {
        "subject_champion_name": subject.champion_name,
        "opposing_champion_name": opposing_bottom.champion_name,
        "subject_team_position": subject.team_position,
        "opposing_team_position": opposing_bottom.team_position,
    }


def _reviewed_moment_build_note(
    *,
    review_window: ReviewWindowRow,
    evidence: EvidenceItemRow,
    subject_payload: Mapping[str, object],
) -> ReviewedMomentContextNote | None:
    item_ids = _participant_item_ids(subject_payload)
    if not item_ids:
        return None
    known = (
        f"Reviewed window type={review_window.window_type}.",
        f"Subject item ids at match end={','.join(str(item_id) for item_id in item_ids)}.",
    )
    inferred = (
        "Build context is included only as supporting context for the selected reviewed moment.",
    )
    unknown = (
        "Match detail item ids do not prove purchase timing, "
        "item availability at this exact moment, "
        "shop intent, lane plan, or whether an alternate build was correct.",
    )
    return ReviewedMomentContextNote(
        id=normalized_row_id("reviewed-moment-context-note", review_window.id, "build", item_ids),
        tenant_id=evidence.tenant_id,
        user_id=evidence.user_id,
        riot_match_id=evidence.riot_match_id,
        user_match_subject_id=evidence.user_match_subject_id,
        review_window_id=review_window.id,
        review_window_type=review_window.window_type,
        note_type="build",
        title="Build context for reviewed moment",
        summary="Item ids are available as context for the selected reviewed moment only.",
        support_label="stat_inferred",
        evidence_item_id=evidence.id,
        known=known,
        inferred=inferred,
        unknown=unknown,
    )


def _reviewed_moment_rune_note(
    *,
    review_window: ReviewWindowRow,
    evidence: EvidenceItemRow,
    subject_payload: Mapping[str, object],
) -> ReviewedMomentContextNote | None:
    rune_summary = _participant_rune_summary(subject_payload)
    if rune_summary is None:
        return None
    known = (
        f"Reviewed window type={review_window.window_type}.",
        f"primary_style_id={rune_summary['primary_style_id']}",
        f"keystone_id={rune_summary['keystone_id']}",
    )
    inferred = ("Rune context is available only as scoped setup context for the reviewed moment.",)
    unknown = (
        "Rune ids alone do not prove lane plan, teamfight role, player intent, matchup theory, "
        "or whether another rune page would have changed the moment.",
    )
    return ReviewedMomentContextNote(
        id=normalized_row_id(
            "reviewed-moment-context-note", review_window.id, "rune", rune_summary
        ),
        tenant_id=evidence.tenant_id,
        user_id=evidence.user_id,
        riot_match_id=evidence.riot_match_id,
        user_match_subject_id=evidence.user_match_subject_id,
        review_window_id=review_window.id,
        review_window_type=review_window.window_type,
        note_type="rune",
        title="Rune context for reviewed moment",
        summary="Rune ids are available as setup context for the selected reviewed moment only.",
        support_label="stat_inferred",
        evidence_item_id=evidence.id,
        known=known,
        inferred=inferred,
        unknown=unknown,
    )


def _reviewed_moment_matchup_note(
    *,
    review_window: ReviewWindowRow,
    evidence: EvidenceItemRow,
    matchup: Mapping[str, object],
) -> ReviewedMomentContextNote:
    subject_champion_name = str(matchup["subject_champion_name"])
    opposing_champion_name = str(matchup["opposing_champion_name"])
    known = (
        f"Reviewed window type={review_window.window_type}.",
        f"Subject ADC champion={subject_champion_name}.",
        f"Opposing ADC champion={opposing_champion_name}.",
    )
    inferred = (
        "Matchup context is present only to frame the selected reviewed moment, "
        "not to score the lane.",
    )
    unknown = (
        "Champion matchup names do not prove wave state, spacing, cooldown trading, "
        "target selection, "
        "mechanics, intent, or a complete matchup plan.",
    )
    return ReviewedMomentContextNote(
        id=normalized_row_id(
            "reviewed-moment-context-note",
            review_window.id,
            "matchup",
            subject_champion_name,
            opposing_champion_name,
        ),
        tenant_id=evidence.tenant_id,
        user_id=evidence.user_id,
        riot_match_id=evidence.riot_match_id,
        user_match_subject_id=evidence.user_match_subject_id,
        review_window_id=review_window.id,
        review_window_type=review_window.window_type,
        note_type="matchup",
        title="Matchup context for reviewed moment",
        summary=(
            f"{subject_champion_name} vs {opposing_champion_name} is available as scoped context."
        ),
        support_label="stat_inferred",
        evidence_item_id=evidence.id,
        known=known,
        inferred=inferred,
        unknown=unknown,
    )


def generate_l2_adc_win_condition_note(
    *,
    tenant_id: str,
    user_id: str,
    candidate: DerivedMatchCandidate,
) -> AdcWinConditionNoteResult:
    _assert_candidate_scope(tenant_id=tenant_id, user_id=user_id, candidate=candidate)
    compatibility_decisions = l2_timeline_source_claim_compatibility_matrix()
    if candidate.user_match_subject.role != "adc":
        return AdcWinConditionNoteResult(
            status="non_adc_not_applicable",
            note_level="reviewed_moment_only",
            note=None,
            compatibility_decisions=compatibility_decisions,
        )
    selected_windows = select_candidate_review_windows(candidate.derived_result.review_windows)
    if not selected_windows:
        return AdcWinConditionNoteResult(
            status="no_reviewed_moment",
            note_level="reviewed_moment_only",
            note=None,
            compatibility_decisions=compatibility_decisions,
        )

    primary_window = selected_windows[0]
    evidence_by_id = {evidence.id: evidence for evidence in candidate.derived_result.evidence_items}
    primary_evidence = (
        evidence_by_id.get(primary_window.primary_evidence_item_id)
        if primary_window.primary_evidence_item_id is not None
        else None
    )
    if (
        primary_evidence is None
        or not primary_evidence.retrieval_allowed
        or primary_evidence.source_deleted_at is not None
    ):
        return AdcWinConditionNoteResult(
            status="evidence_unavailable",
            note_level="reviewed_moment_only",
            note=None,
            compatibility_decisions=compatibility_decisions,
        )

    note = _adc_win_condition_note_from_window(
        candidate=candidate,
        review_window=primary_window,
        evidence=primary_evidence,
    )
    return AdcWinConditionNoteResult(
        status="note_scoped",
        note_level="reviewed_moment_only",
        note=note,
        compatibility_decisions=compatibility_decisions,
    )


def l2_timeline_source_claim_compatibility_matrix() -> tuple[
    TimelineSourceClaimCompatibilityDecision, ...
]:
    return (
        TimelineSourceClaimCompatibilityDecision(
            id=normalized_row_id("l2-compatibility", "objective_timing", "riot_timeline"),
            claim_family="objective_timing",
            source_scope=L1EvidenceScope.RIOT_TIMELINE.value,
            requested_support_label="timeline_supported",
            compatible=True,
            reason_code="timeline_event_supported",
            reason="Riot timeline events can support objective and death timing claims.",
        ),
        TimelineSourceClaimCompatibilityDecision(
            id=normalized_row_id("l2-compatibility", "adc_win_condition", "knowledge"),
            claim_family="adc_win_condition",
            source_scope=L1EvidenceScope.RIOT_TIMELINE.value,
            requested_support_label="knowledge_based",
            compatible=True,
            reason_code="role_knowledge_with_timeline_context",
            reason=(
                "A short ADC job/win-condition note can use role knowledge when scoped to "
                "post-game timeline evidence."
            ),
        ),
        TimelineSourceClaimCompatibilityDecision(
            id=normalized_row_id("l2-compatibility", "wave_state", "riot_timeline"),
            claim_family="wave_state",
            source_scope=L1EvidenceScope.RIOT_TIMELINE.value,
            requested_support_label="timeline_supported",
            compatible=False,
            reason_code="requires_vod_for_wave_state",
            reason="Timeline-only analysis cannot prove wave state.",
            downgraded_support_label="limited_data",
            requires_vod=True,
        ),
        TimelineSourceClaimCompatibilityDecision(
            id=normalized_row_id("l2-compatibility", "camera_awareness", "riot_timeline"),
            claim_family="camera_awareness",
            source_scope=L1EvidenceScope.RIOT_TIMELINE.value,
            requested_support_label="timeline_supported",
            compatible=False,
            reason_code="requires_player_pov",
            reason="Camera or screen-attention claims require uploaded player-POV evidence.",
            downgraded_support_label="limited_data",
            requires_player_pov=True,
        ),
        TimelineSourceClaimCompatibilityDecision(
            id=normalized_row_id("l2-compatibility", "vod_confirmed", "riot_timeline"),
            claim_family="vod_confirmed_claim",
            source_scope=L1EvidenceScope.RIOT_TIMELINE.value,
            requested_support_label="vod_confirmed",
            compatible=False,
            reason_code="timeline_cannot_be_vod_confirmed",
            reason="Timeline-only sources cannot produce vod_confirmed claims.",
            downgraded_support_label="timeline_supported",
            requires_vod=True,
        ),
    )


def _adc_win_condition_note_from_window(
    *,
    candidate: DerivedMatchCandidate,
    review_window: ReviewWindowRow,
    evidence: EvidenceItemRow,
) -> AdcWinConditionConfidenceNote:
    subject = _subject_participant(
        candidate.participants,
        candidate.user_match_subject.participant_id,
    )
    adc_job, win_condition_read = _adc_job_and_win_condition_for_window(
        review_window_type=review_window.window_type,
    )
    confidence_label, confidence_score, confidence_reason = _win_condition_confidence(
        evidence=evidence,
        review_window=review_window,
    )
    champion_fragment = f"{subject.champion_name} as ADC"
    note_text = (
        f"{champion_fragment}: {adc_job}. "
        f"Win-condition read: {win_condition_read} ({confidence_label} confidence)."
    )
    known = (
        f"Reviewed window type={review_window.window_type}.",
        f"Evidence support={evidence.support_label}.",
        f"Window spans {review_window.start_ms}ms to {review_window.end_ms}ms.",
    )
    inferred = (
        "ADC job-to-be-done is framed from role knowledge and the selected "
        "post-game timeline window.",
    )
    unknown = (
        "Timeline-only data cannot prove wave state, spacing, mechanics, target selection, "
        "camera awareness, comms, intent, or whether the player recognized the win condition.",
    )
    return AdcWinConditionConfidenceNote(
        id=normalized_row_id("adc-win-condition-note", review_window.id, evidence.id),
        tenant_id=evidence.tenant_id,
        user_id=evidence.user_id,
        riot_match_id=evidence.riot_match_id,
        user_match_subject_id=evidence.user_match_subject_id,
        review_window_id=review_window.id,
        review_window_type=review_window.window_type,
        note_text=note_text,
        adc_job_to_be_done=adc_job,
        win_condition_read=win_condition_read,
        confidence_label=confidence_label,
        confidence_score=confidence_score,
        confidence_reason=confidence_reason,
        support_label="knowledge_based",
        evidence_item_id=evidence.id,
        known=known,
        inferred=inferred,
        unknown=unknown,
    )


def _adc_job_and_win_condition_for_window(
    *,
    review_window_type: str,
) -> tuple[str, str]:
    if review_window_type == "death_before_objective":
        return (
            "stay alive with damage uptime before the objective setup",
            "arrive alive for the next objective fight before chasing extra damage",
        )
    if review_window_type == "objective_setup":
        return (
            "join setup early enough to hit safely when the fight starts",
            "convert grouped objective setup into safe sustained DPS",
        )
    if review_window_type == "farm_drop":
        return (
            "recover farm without missing the next useful fight window",
            "stabilize income while staying ready for the next objective",
        )
    if review_window_type == "bad_reset":
        return (
            "reset on time so the next fight starts with spendable power",
            "show up to the next fight with items converted, not gold trapped",
        )
    return (
        "protect safe damage uptime around the reviewed swing",
        "turn the reviewed moment into a fight where the ADC can hit safely",
    )


def _win_condition_confidence(
    *,
    evidence: EvidenceItemRow,
    review_window: ReviewWindowRow,
) -> tuple[str, float, str]:
    if evidence.support_label == "timeline_supported" and review_window.window_type in {
        "death_before_objective",
        "objective_setup",
    }:
        return (
            "medium",
            0.62,
            "Timeline objective/death timing supports the moment, but VOD is needed "
            "for wave, spacing, and intent.",
        )
    return (
        "low",
        0.42,
        "The note is role-context only because this source is not enough to confirm "
        "the full win condition.",
    )


def _basic_stat_timeline_signal_from_metric(
    *,
    candidate: DerivedMatchCandidate,
    metric: DerivedMetricRow,
    evidence: EvidenceItemRow,
    review_window: ReviewWindowRow | None,
) -> BasicStatTimelineAnalysisSignal | None:
    signal_specs = {
        "death_before_objective": (
            95,
            "Death before objective",
            "A death happened shortly before a major objective timer.",
            True,
        ),
        "objective_setup": (
            82,
            "Objective setup window",
            "A major objective timeline event is available for setup review.",
            True,
        ),
        "unspent_gold_before_fight": (
            78,
            "Large gold swing",
            "Timeline frames show a large negative team-gold swing.",
            True,
        ),
        "reset_timing": (
            70,
            "Reset timing candidate",
            "Item purchase timing marks a conservative reset review candidate.",
            True,
        ),
        "cs_phase": (
            58,
            "CS phase baseline",
            "CS checkpoints provide a baseline farming read.",
            False,
        ),
        "objective_participation": (
            48,
            "Objective participation baseline",
            "Timeline objective events summarize subject participation.",
            False,
        ),
        "item_timing": (
            42,
            "Item timing baseline",
            "Timeline purchase events provide basic item timing context.",
            False,
        ),
    }
    spec = signal_specs.get(metric.metric_type)
    if spec is None:
        return None

    priority_score, title, fallback_summary, needs_vod_for_upgrade = spec
    support_label = (
        "timeline_supported" if evidence.support_label == "timeline_supported" else "stat_inferred"
    )
    known = _basic_stat_timeline_known(metric=metric, evidence=evidence)
    inferred = _basic_stat_timeline_inferred(metric=metric, fallback_summary=fallback_summary)
    unknown = (
        "Timeline/stat analysis cannot prove wave state, spacing, mechanics, target selection, "
        "camera awareness, comms, or intent.",
    )
    if support_label == "stat_inferred":
        priority_score = min(priority_score, 80)

    return BasicStatTimelineAnalysisSignal(
        id=normalized_row_id("basic-stat-timeline-signal", metric.id, evidence.id),
        tenant_id=metric.tenant_id,
        user_id=metric.user_id,
        riot_match_id=metric.riot_match_id,
        user_match_subject_id=metric.user_match_subject_id,
        signal_type=metric.metric_type,
        support_label=support_label,
        priority_score=priority_score,
        title=title,
        summary=evidence.summary or fallback_summary,
        evidence_item_id=evidence.id,
        review_window_id=None if review_window is None else review_window.id,
        metric_ids=(metric.id,),
        known=known,
        inferred=inferred,
        unknown=unknown,
        needs_vod_for_upgrade=needs_vod_for_upgrade,
    )


def _evidence_by_metric_id(
    evidence_items: tuple[EvidenceItemRow, ...],
) -> dict[str, EvidenceItemRow]:
    evidence_by_metric: dict[str, EvidenceItemRow] = {}
    for evidence in evidence_items:
        metric_id = evidence.payload.get("metric_id")
        if isinstance(metric_id, str):
            evidence_by_metric[metric_id] = evidence
    return evidence_by_metric


def _basic_stat_timeline_known(
    *,
    metric: DerivedMetricRow,
    evidence: EvidenceItemRow,
) -> tuple[str, ...]:
    known = [evidence.summary]
    if metric.window_start_ms is not None and metric.window_end_ms is not None:
        known.append(f"Metric window spans {metric.window_start_ms}ms to {metric.window_end_ms}ms.")

    for key in (
        "cs_at_0",
        "cs_at_10",
        "cs_at_15",
        "cs_at_20",
        "cs_at_end",
        "cs_per_min_10",
        "cs_delta_10_to_15",
        "objective_type",
        "delta_ms",
        "objective_participation_count",
        "tracked_objective_count",
        "first_item_purchase_timestamp_ms",
        "gold_swing",
    ):
        value = metric.value_json.get(key)
        if value is not None:
            known.append(f"{key}={value}")
    return tuple(known)


def _basic_stat_timeline_inferred(
    *,
    metric: DerivedMetricRow,
    fallback_summary: str,
) -> tuple[str, ...]:
    if metric.metric_type == "death_before_objective":
        return ("The timing is high priority because deaths near objectives often shape setup.",)
    if metric.metric_type == "cs_phase":
        cs_delta = metric.value_json.get("cs_delta_10_to_15")
        if isinstance(cs_delta, int) and cs_delta < 10:
            return ("Farm slowed sharply between 10 and 15 minutes.",)
        return ("Farming stayed measurable enough to use as baseline context.",)
    if metric.metric_type == "objective_participation":
        count = metric.value_json.get("objective_participation_count")
        if isinstance(count, int) and count > 0:
            return ("The subject has at least one timeline-supported objective participation.",)
    return (fallback_summary,)


def generate_timeline_candidate_claims(
    *,
    tenant_id: str,
    user_id: str,
    candidate: DerivedMatchCandidate,
) -> TimelineCandidateClaimGenerationResult:
    _assert_candidate_scope(tenant_id=tenant_id, user_id=user_id, candidate=candidate)
    selected_windows = select_candidate_review_windows(candidate.derived_result.review_windows)
    evidence_by_id = {evidence.id: evidence for evidence in candidate.derived_result.evidence_items}
    claims: list[TimelineCandidateClaim] = []

    if selected_windows:
        primary_window = selected_windows[0]
        primary_evidence = (
            evidence_by_id.get(primary_window.primary_evidence_item_id)
            if primary_window.primary_evidence_item_id is not None
            else None
        )
        if primary_evidence is not None:
            claims.append(
                _timeline_primary_improvement_claim(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    candidate=candidate,
                    review_window=primary_window,
                    evidence=primary_evidence,
                    claim_order=1,
                )
            )

    positive_claim = _timeline_positive_behavior_claim(
        tenant_id=tenant_id,
        user_id=user_id,
        candidate=candidate,
        evidence_items=candidate.derived_result.evidence_items,
        selected_windows=selected_windows,
        claim_order=len(claims) + 1,
    )
    if positive_claim is not None:
        claims.append(positive_claim)

    validation = validate_timeline_candidate_claims(
        tenant_id=tenant_id,
        user_id=user_id,
        claims=tuple(claims),
        expected_role_rank_context=_role_rank_context_payload(candidate.user_match_subject),
    )
    return TimelineCandidateClaimGenerationResult(
        status="candidate_claims_validated" if validation.ok else "candidate_claims_blocked",
        candidate_claims=tuple(claims),
        quality_checks=validation.quality_checks,
    )


def synthesize_timeline_coach_card_report(
    *,
    tenant_id: str,
    user_id: str,
    candidate: DerivedMatchCandidate,
    candidate_claims: tuple[TimelineCandidateClaim, ...] | None = None,
    model_report_payload: Mapping[str, object] | None = None,
    context_notes: tuple[ReviewedMomentContextNote, ...] = (),
    model_output_exempt_sections: tuple[str, ...] = (),
    model_synthesis_section: Mapping[str, object] | None = None,
    minute_notebook: Mapping[str, object] | None = None,
) -> TimelineCoachCardSynthesisResult:
    started_at = perf_counter()
    _assert_candidate_scope(tenant_id=tenant_id, user_id=user_id, candidate=candidate)
    if candidate.match.game_duration_seconds < MIN_REVIEWABLE_GAME_DURATION_SECONDS:
        return _blocked_timeline_coach_card_result(
            tenant_id=tenant_id,
            user_id=user_id,
            checks=(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    check_id="T-L2-CC-032",
                    gate_class="timeline_evidence",
                    error_code="match_too_short_to_review",
                    reason=(
                        "This match ended in under five minutes (remake or early "
                        "surrender), so there is not enough play to review honestly."
                    ),
                ),
            ),
            positive_behavior_status="not_evaluated",
            retry_actions=("pick_a_different_match",),
            started_at=started_at,
        )
    retry_actions: list[str] = []
    claims = candidate_claims
    if claims is None:
        generated_result = generate_timeline_candidate_claims(
            tenant_id=tenant_id,
            user_id=user_id,
            candidate=candidate,
        )
        claims = generated_result.candidate_claims
        if generated_result.quality_checks:
            return _blocked_timeline_coach_card_result(
                tenant_id=tenant_id,
                user_id=user_id,
                checks=generated_result.quality_checks,
                positive_behavior_status="not_evaluated",
                retry_actions=tuple(retry_actions),
                started_at=started_at,
            )
    else:
        retry_claims, retry_action = _timeline_claims_with_positive_retry(
            tenant_id=tenant_id,
            user_id=user_id,
            candidate=candidate,
            candidate_claims=claims,
        )
        claims = retry_claims
        if retry_action is not None:
            retry_actions.append(retry_action)

    validation = validate_timeline_candidate_claims(
        tenant_id=tenant_id,
        user_id=user_id,
        claims=claims,
        expected_role_rank_context=_role_rank_context_payload(candidate.user_match_subject),
    )
    if not validation.ok:
        retry_actions.append(_quality_retry_action(validation.quality_checks))
        return _blocked_timeline_coach_card_result(
            tenant_id=tenant_id,
            user_id=user_id,
            checks=validation.quality_checks,
            positive_behavior_status="not_evaluated",
            retry_actions=tuple(retry_actions),
            started_at=started_at,
        )

    primary_claims = tuple(claim for claim in claims if claim.claim_role == "primary_improvement")
    positive_claims = tuple(claim for claim in claims if claim.claim_role == "positive_behavior")
    low_impact_claims = tuple(
        claim
        for claim in claims
        if claim.claim_role not in {"primary_improvement", "positive_behavior"}
    )
    publication_checks: list[TimelineCandidateClaimQualityCheck] = []
    if len(primary_claims) != 1:
        publication_checks.append(
            _timeline_claim_quality_check(
                tenant_id=tenant_id,
                user_id=user_id,
                check_id="T-L2-IT-905",
                gate_class="publication_constraints",
                error_code="coach_card_requires_one_major_improvement",
                reason="Timeline Coach Cards must publish exactly one major improvement.",
            )
        )
    if not positive_claims:
        publication_checks.append(
            _timeline_claim_quality_check(
                tenant_id=tenant_id,
                user_id=user_id,
                check_id="T-L2-IT-901",
                gate_class="positive_evidence",
                error_code="positive_behavior_limited_data",
                reason=(
                    "No evidenced same-match positive behavior was available; the card stays "
                    "limited_data rather than inventing praise."
                ),
            )
        )
    elif any(claim.support_label == "limited_data" for claim in positive_claims):
        publication_checks.append(
            _timeline_claim_quality_check(
                tenant_id=tenant_id,
                user_id=user_id,
                check_id="T-L2-CC-021",
                gate_class="positive_evidence",
                error_code="positive_behavior_limited_data",
                reason=(
                    "Positive behavior must be evidenced by the same match; limited_data cannot "
                    "publish as positive feedback."
                ),
            )
        )
    if publication_checks:
        if not positive_claims or any(
            check.error_code == "positive_behavior_limited_data" for check in publication_checks
        ):
            retry_actions.append("search_same_match_positive")
        return _blocked_timeline_coach_card_result(
            tenant_id=tenant_id,
            user_id=user_id,
            checks=tuple(publication_checks),
            positive_behavior_status="limited_data" if not positive_claims else "blocked",
            retry_actions=tuple(dict.fromkeys(retry_actions)),
            started_at=started_at,
        )
    if low_impact_claims:
        retry_actions.append("rerank_and_collapse_low_impact_findings")

    if model_report_payload is not None:
        # The minute notebook is deterministic reviewed evidence: its facts
        # authorize the coaching vocabulary (wards, roams, waves, plates …)
        # that model prose grounded in it legitimately uses.
        notebook_text = (
            _flatten_model_output_text(minute_notebook) if minute_notebook is not None else ""
        )
        model_fact_validation = validate_timeline_model_output_facts(
            tenant_id=tenant_id,
            user_id=user_id,
            candidate=candidate,
            claims=claims,
            model_output=model_report_payload,
            exempt_section_keys=model_output_exempt_sections,
            additional_authorized_text=(
                f"{_context_notes_authorized_text(context_notes)} {notebook_text}"
            ),
        )
        if not model_fact_validation.ok:
            retry_actions.append(_quality_retry_action(model_fact_validation.quality_checks))
            return _blocked_timeline_coach_card_result(
                tenant_id=tenant_id,
                user_id=user_id,
                checks=model_fact_validation.quality_checks,
                positive_behavior_status="not_evaluated",
                retry_actions=tuple(retry_actions),
                started_at=started_at,
            )

    primary_claim = primary_claims[0]
    positive_claim = positive_claims[0]
    finding_id = normalized_row_id(
        "coaching-finding",
        candidate.user_match_subject.id,
        primary_claim.id,
        positive_claim.id,
    )
    coaching_claims: list[CoachingClaimRow] = []
    claim_evidence_refs: list[ClaimEvidenceRefRow] = []
    for claim in (primary_claim, positive_claim):
        claim_row_id = normalized_row_id("coaching-claim", finding_id, claim.id)
        evidence_ref_rows = tuple(
            _claim_evidence_ref_row(
                finding_id=finding_id,
                claim_id=claim_row_id,
                evidence_ref=evidence_ref,
            )
            for evidence_ref in claim.evidence_refs
        )
        claim_evidence_refs.extend(evidence_ref_rows)
        coaching_claims.append(
            CoachingClaimRow(
                id=claim_row_id,
                tenant_id=claim.tenant_id,
                user_id=claim.user_id,
                finding_id=finding_id,
                source_candidate_claim_id=claim.id,
                riot_match_id=claim.riot_match_id,
                user_match_subject_id=claim.user_match_subject_id,
                review_window_id=claim.review_window_id,
                claim_role=claim.claim_role,
                claim_type=claim.claim_type,
                claim_text=claim.claim_text,
                support_label=claim.support_label,
                confidence=claim.confidence,
                confidence_reason=claim.confidence_reason,
                known=claim.known,
                inferred=claim.inferred,
                unknown=claim.unknown,
                evidence_ref_ids=tuple(ref.id for ref in evidence_ref_rows),
                data_limitations=claim.data_limitations,
                role=claim.role,
                rank_band=claim.rank_band,
                rank_context_source=claim.rank_context_source,
                rank_tier=claim.rank_tier,
                coaching_depth=claim.coaching_depth,
                coaching_depth_profile=claim.coaching_depth_profile,
                role_taxonomy_key=claim.role_taxonomy_key,
                habit_pattern_key=claim.habit_pattern_key,
                visible_limits=claim.visible_limits,
            )
        )

    primary_claim_row = coaching_claims[0]
    positive_claim_row = coaching_claims[1]
    finding = CoachingFindingRow(
        id=finding_id,
        tenant_id=tenant_id,
        user_id=user_id,
        riot_match_id=primary_claim.riot_match_id,
        user_match_subject_id=primary_claim.user_match_subject_id,
        review_window_id=primary_claim.review_window_id,
        finding_type="timeline_coach_card",
        title="Reviewed Moment Coach Card",
        summary=primary_claim.claim_text,
        primary_claim_id=primary_claim_row.id,
        positive_claim_id=positive_claim_row.id,
        claim_ids=tuple(claim.id for claim in coaching_claims),
        claim_evidence_ref_ids=tuple(ref.id for ref in claim_evidence_refs),
        support_label=primary_claim.support_label,
        confidence=min(primary_claim.confidence, positive_claim.confidence),
        known=primary_claim.known + positive_claim.known,
        inferred=primary_claim.inferred + positive_claim.inferred,
        unknown=tuple(dict.fromkeys(primary_claim.unknown + positive_claim.unknown)),
        role=primary_claim.role,
        rank_band=primary_claim.rank_band,
        rank_context_source=primary_claim.rank_context_source,
        rank_tier=primary_claim.rank_tier,
        coaching_depth=primary_claim.coaching_depth,
        coaching_depth_profile=primary_claim.coaching_depth_profile,
        role_taxonomy_key=primary_claim.role_taxonomy_key,
        habit_pattern_key=primary_claim.habit_pattern_key,
        visible_limits=primary_claim.visible_limits,
    )
    review_window = _timeline_review_window_for_claim(
        candidate=candidate,
        review_window_id=primary_claim.review_window_id,
    )
    report = _timeline_player_match_report(
        candidate=candidate,
        finding=finding,
        primary_claim=primary_claim_row,
        positive_claim=positive_claim_row,
        claim_evidence_refs=tuple(claim_evidence_refs),
        review_window=review_window,
        context_notes=context_notes,
        model_synthesis_section=model_synthesis_section,
        minute_notebook=minute_notebook,
    )
    return TimelineCoachCardSynthesisResult(
        status="coach_card_published",
        reviewed_moments=(
            _timeline_reviewed_moment(
                candidate=candidate,
                finding=finding,
                primary_claim=primary_claim_row,
                positive_claim=positive_claim_row,
                habit_id=normalized_row_id(
                    "primary-next-game-habit", finding.id, primary_claim_row.id
                ),
            ),
        ),
        review_windows=(review_window,),
        coaching_findings=(finding,),
        coaching_claims=tuple(coaching_claims),
        claim_evidence_refs=tuple(claim_evidence_refs),
        player_match_report=report,
        quality_checks=(),
        quality_attempts=(),
        positive_behavior_status="evidenced",
        retry_actions=tuple(dict.fromkeys(retry_actions)),
        generation_latency_ms=_elapsed_ms(started_at),
        coach_card_published=True,
    )


def write_vod_confirmed_claims_under_canonical_finding(
    *,
    tenant_id: str,
    user_id: str,
    claims: tuple[TimelineCandidateClaim, ...],
) -> VodConfirmedCanonicalFindingWriteResult:
    if not claims:
        raise RiotApiError("vod_confirmed canonical finding requires at least one claim")
    primary_claim = next(
        (claim for claim in claims if claim.claim_role == "primary_improvement"),
        None,
    )
    positive_claim = next(
        (claim for claim in claims if claim.claim_role == "positive_behavior"),
        None,
    )
    if primary_claim is None or positive_claim is None:
        raise RiotApiError(
            "vod_confirmed canonical finding requires primary and positive claims",
            status_code=422,
        )
    _assert_vod_confirmed_claim_rows_scope(
        tenant_id=tenant_id,
        user_id=user_id,
        claims=claims,
    )

    finding_id = normalized_row_id(
        "vod-confirmed-coaching-finding",
        primary_claim.user_match_subject_id,
        primary_claim.review_window_id,
        tuple(claim.id for claim in claims),
    )
    coaching_claims: list[CoachingClaimRow] = []
    claim_evidence_refs: list[ClaimEvidenceRefRow] = []
    for claim in sorted(claims, key=lambda claim: claim.claim_order):
        claim_row_id = normalized_row_id("vod-confirmed-coaching-claim", finding_id, claim.id)
        evidence_ref_rows = tuple(
            _claim_evidence_ref_row(
                finding_id=finding_id,
                claim_id=claim_row_id,
                evidence_ref=evidence_ref,
            )
            for evidence_ref in claim.evidence_refs
        )
        claim_evidence_refs.extend(evidence_ref_rows)
        coaching_claims.append(
            CoachingClaimRow(
                id=claim_row_id,
                tenant_id=claim.tenant_id,
                user_id=claim.user_id,
                finding_id=finding_id,
                source_candidate_claim_id=claim.id,
                riot_match_id=claim.riot_match_id,
                user_match_subject_id=claim.user_match_subject_id,
                review_window_id=claim.review_window_id,
                claim_role=claim.claim_role,
                claim_type=claim.claim_type,
                claim_text=claim.claim_text,
                support_label=claim.support_label,
                confidence=claim.confidence,
                confidence_reason=claim.confidence_reason,
                known=claim.known,
                inferred=claim.inferred,
                unknown=claim.unknown,
                evidence_ref_ids=tuple(ref.id for ref in evidence_ref_rows),
                data_limitations=claim.data_limitations,
                role=claim.role,
                rank_band=claim.rank_band,
                rank_context_source=claim.rank_context_source,
                rank_tier=claim.rank_tier,
                coaching_depth=claim.coaching_depth,
                coaching_depth_profile=claim.coaching_depth_profile,
                role_taxonomy_key=claim.role_taxonomy_key,
                habit_pattern_key=claim.habit_pattern_key,
                visible_limits=claim.visible_limits,
                memory_eligible=True,
            )
        )

    primary_claim_row = next(
        claim for claim in coaching_claims if claim.claim_role == "primary_improvement"
    )
    positive_claim_row = next(
        claim for claim in coaching_claims if claim.claim_role == "positive_behavior"
    )
    finding = CoachingFindingRow(
        id=finding_id,
        tenant_id=tenant_id,
        user_id=user_id,
        riot_match_id=primary_claim.riot_match_id,
        user_match_subject_id=primary_claim.user_match_subject_id,
        review_window_id=primary_claim.review_window_id,
        finding_type="vod_confirmed_coach_card",
        title="VOD-confirmed Reviewed Moment",
        summary=primary_claim.claim_text,
        primary_claim_id=primary_claim_row.id,
        positive_claim_id=positive_claim_row.id,
        claim_ids=tuple(claim.id for claim in coaching_claims),
        claim_evidence_ref_ids=tuple(ref.id for ref in claim_evidence_refs),
        support_label="vod_confirmed",
        confidence=min(claim.confidence for claim in claims),
        known=tuple(item for claim in claims for item in claim.known),
        inferred=tuple(item for claim in claims for item in claim.inferred),
        unknown=tuple(dict.fromkeys(item for claim in claims for item in claim.unknown)),
        role=primary_claim.role,
        rank_band=primary_claim.rank_band,
        rank_context_source=primary_claim.rank_context_source,
        rank_tier=primary_claim.rank_tier,
        coaching_depth=primary_claim.coaching_depth,
        coaching_depth_profile=primary_claim.coaching_depth_profile,
        role_taxonomy_key=primary_claim.role_taxonomy_key,
        habit_pattern_key=primary_claim.habit_pattern_key,
        visible_limits=primary_claim.visible_limits,
        memory_eligible=True,
    )
    return VodConfirmedCanonicalFindingWriteResult(
        status="vod_confirmed_claims_written",
        coaching_findings=(finding,),
        coaching_claims=tuple(coaching_claims),
        claim_evidence_refs=tuple(claim_evidence_refs),
    )


def validate_vod_claim_evidence_compatibility(
    claim: TimelineCandidateClaim,
) -> tuple[VodClaimEvidenceCompatibilityDecision, ...]:
    decisions: list[VodClaimEvidenceCompatibilityDecision] = []
    claim_requires_player_pov = _vod_claim_requires_player_pov(claim)
    for evidence_ref in claim.evidence_refs:
        if claim_requires_player_pov and evidence_ref.evidence_scope == "replay_world_vod":
            decisions.append(
                VodClaimEvidenceCompatibilityDecision(
                    claim_id=claim.id,
                    evidence_item_id=evidence_ref.evidence_item_id,
                    evidence_scope=evidence_ref.evidence_scope,
                    claim_requires_player_pov=True,
                    allowed=False,
                    reason_code="replay_world_vod_not_player_pov",
                    reason=(
                        "Replay-world VOD can support visible world state and actions, but "
                        "camera awareness, screen attention, cursor-visible mechanics, "
                        "original player POV UI, comms, and intent require uploaded player-POV "
                        "evidence or a future camera-state source."
                    ),
                    required_evidence_scope="uploaded_player_pov_vod",
                    support_label_downgrade="limited_data",
                )
            )
            continue
        if evidence_ref.evidence_scope not in {"replay_world_vod", "uploaded_player_pov_vod"}:
            decisions.append(
                VodClaimEvidenceCompatibilityDecision(
                    claim_id=claim.id,
                    evidence_item_id=evidence_ref.evidence_item_id,
                    evidence_scope=evidence_ref.evidence_scope,
                    claim_requires_player_pov=claim_requires_player_pov,
                    allowed=False,
                    reason_code="vod_claim_requires_vod_evidence_scope",
                    reason="VOD-confirmed claims require replay-world or uploaded player-POV VOD.",
                    required_evidence_scope="replay_world_vod_or_uploaded_player_pov_vod",
                    support_label_downgrade="limited_data",
                )
            )
            continue
        if evidence_ref.compatibility.get("clip_visibly_supports_claim") is not True:
            decisions.append(
                VodClaimEvidenceCompatibilityDecision(
                    claim_id=claim.id,
                    evidence_item_id=evidence_ref.evidence_item_id,
                    evidence_scope=evidence_ref.evidence_scope,
                    claim_requires_player_pov=claim_requires_player_pov,
                    allowed=False,
                    reason_code="vod_claim_evidence_not_visibly_supported",
                    reason="VOD-confirmed claims require visible support in the selected clip.",
                    required_evidence_scope=evidence_ref.evidence_scope,
                    support_label_downgrade="limited_data",
                )
            )
            continue
        if evidence_ref.compatibility.get("alignment_confidence_sufficient") is not True:
            decisions.append(
                VodClaimEvidenceCompatibilityDecision(
                    claim_id=claim.id,
                    evidence_item_id=evidence_ref.evidence_item_id,
                    evidence_scope=evidence_ref.evidence_scope,
                    claim_requires_player_pov=claim_requires_player_pov,
                    allowed=False,
                    reason_code="vod_claim_alignment_confidence_low",
                    reason=(
                        "Low-alignment rendered output may be cited as limited-data or "
                        "video-time-only evidence, but cannot create vod_confirmed claims."
                    ),
                    required_evidence_scope=evidence_ref.evidence_scope,
                    support_label_downgrade="limited_data",
                )
            )
            continue
        decisions.append(
            VodClaimEvidenceCompatibilityDecision(
                claim_id=claim.id,
                evidence_item_id=evidence_ref.evidence_item_id,
                evidence_scope=evidence_ref.evidence_scope,
                claim_requires_player_pov=claim_requires_player_pov,
                allowed=True,
                reason_code="vod_claim_evidence_compatible",
                reason="The VOD evidence scope is compatible with the claim requirements.",
                required_evidence_scope=None,
                support_label_downgrade=None,
            )
        )
    return tuple(decisions)


def _structured_role_rank_mismatch_reasons(
    claim: TimelineCandidateClaim,
    *,
    expected_role_rank_context: Mapping[str, object] | None,
) -> tuple[str, ...]:
    reasons: list[str] = []
    supported_roles = frozenset(ROLE_BY_RIOT_POSITION.values())
    if claim.role not in supported_roles:
        reasons.append("Structured role metadata must use a supported ranked role.")

    expected_role = _role_rank_context_value(expected_role_rank_context, "role")
    if expected_role is not None and claim.role != expected_role:
        reasons.append("Structured role metadata must match the selected ranked subject context.")

    if claim.rank_band not in COACHING_DEPTH_PROFILES:
        reasons.append("Structured rank-band metadata must use a supported rank band.")
    else:
        expected_depth = str(COACHING_DEPTH_PROFILES[claim.rank_band]["profile_key"])
        if claim.coaching_depth != expected_depth:
            reasons.append("Structured coaching depth must match the claim rank-band profile.")

    expected_rank_band = _role_rank_context_value(expected_role_rank_context, "rank_band")
    if expected_rank_band is not None and claim.rank_band != expected_rank_band:
        reasons.append(
            "Structured rank-band metadata must match the selected ranked subject context."
        )

    if claim.rank_context_source not in SUPPORTED_RANK_CONTEXT_SOURCES:
        reasons.append("Structured rank context source is not supported.")

    expected_rank_context_source = _role_rank_context_value(
        expected_role_rank_context,
        "rank_context_source",
    )
    if (
        expected_rank_context_source is not None
        and claim.rank_context_source != expected_rank_context_source
    ):
        reasons.append(
            "Structured rank context source must match the selected ranked subject context."
        )

    expected_rank_tier = _role_rank_context_value(expected_role_rank_context, "rank_tier")
    if expected_rank_tier is not None and claim.rank_tier != expected_rank_tier:
        reasons.append(
            "Structured rank tier metadata must match the selected ranked subject context."
        )

    if claim.rank_tier is not None:
        try:
            rank_tier_band = _rank_band_for_rank_tier(claim.rank_tier)
        except RiotApiError:
            reasons.append("Structured rank tier metadata must use a supported Riot tier.")
        else:
            if rank_tier_band != claim.rank_band:
                reasons.append("Structured rank-band metadata must match the claim rank tier.")
    elif claim.rank_context_source == "verified_riot_ranked_tier":
        reasons.append("Verified rank context requires structured rank tier metadata.")

    if claim.rank_context_source == "unknown" and claim.rank_tier is not None:
        reasons.append("Unknown rank context cannot carry structured rank tier metadata.")

    profile_rank_band = claim.coaching_depth_profile.get("rank_band")
    profile_key = claim.coaching_depth_profile.get("profile_key")
    if profile_rank_band is not None and profile_rank_band != claim.rank_band:
        reasons.append("Structured coaching depth profile rank-band must match the claim.")
    if profile_key is not None and profile_key != claim.coaching_depth:
        reasons.append("Structured coaching depth profile key must match the claim depth.")

    if not claim.role_taxonomy_key.startswith(f"{claim.role}_"):
        reasons.append("Structured role taxonomy key must match the claim role.")
    if not claim.habit_pattern_key.startswith(f"{claim.role}_"):
        reasons.append("Structured habit pattern key must match the claim role.")

    expected_coaching_depth = _role_rank_context_value(
        expected_role_rank_context,
        "coaching_depth",
    )
    if expected_coaching_depth is not None and claim.coaching_depth != expected_coaching_depth:
        reasons.append("Structured coaching depth must match the selected ranked subject context.")

    expected_role_taxonomy_key = _role_rank_context_value(
        expected_role_rank_context,
        "role_taxonomy_key",
    )
    if (
        expected_role_taxonomy_key is not None
        and claim.role_taxonomy_key != expected_role_taxonomy_key
    ):
        reasons.append(
            "Structured role taxonomy key must match the selected reviewed-window context."
        )

    expected_habit_pattern_key = _role_rank_context_value(
        expected_role_rank_context,
        "habit_pattern_key",
    )
    if (
        expected_habit_pattern_key is not None
        and claim.habit_pattern_key != expected_habit_pattern_key
    ):
        reasons.append(
            "Structured habit pattern key must match the selected reviewed-window context."
        )

    for evidence_ref in claim.evidence_refs:
        compatibility = evidence_ref.compatibility
        for key, claim_value in (
            ("role", claim.role),
            ("rank_band", claim.rank_band),
            ("coaching_depth", claim.coaching_depth),
        ):
            compatibility_value = compatibility.get(key)
            if compatibility_value is not None and compatibility_value != claim_value:
                reasons.append(
                    f"Structured evidence compatibility {key} must match the claim metadata."
                )

    return tuple(dict.fromkeys(reasons))


def validate_timeline_candidate_claims(
    *,
    tenant_id: str,
    user_id: str,
    claims: tuple[TimelineCandidateClaim, ...],
    expected_role_rank_context: Mapping[str, object] | None = None,
) -> TimelineCandidateClaimValidationResult:
    checks: list[TimelineCandidateClaimQualityCheck] = []
    for claim in claims:
        if claim.tenant_id != tenant_id or claim.user_id != user_id:
            checks.append(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    claim_id=claim.id,
                    check_id="T-L2-CC-024",
                    error_code="candidate_claim_scope_mismatch",
                    reason="Candidate claims must stay inside the requested tenant/user scope.",
                )
            )

        if claim.support_label not in CANONICAL_SUPPORT_LABELS:
            checks.append(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    claim_id=claim.id,
                    check_id="T-L2-CC-029",
                    gate_class="evidence_normalization",
                    error_code="invalid_support_label",
                    reason="Candidate claims must use canonical support labels.",
                )
            )

        if claim.support_label == "vod_confirmed":
            checks.append(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    claim_id=claim.id,
                    check_id="T-L2-CC-031",
                    gate_class="evidence_normalization",
                    error_code="timeline_claim_cannot_be_vod_confirmed",
                    reason="Timeline-only candidate claims cannot be labeled vod_confirmed.",
                )
            )

        if claim.requires_vod:
            checks.append(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    claim_id=claim.id,
                    check_id="T-L2-CC-031",
                    gate_class="evidence_normalization",
                    error_code="timeline_candidate_requires_vod",
                    reason="VOD-required claims must wait for compatible VOD evidence.",
                )
            )

        if claim.hidden_information_risk:
            checks.append(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    claim_id=claim.id,
                    check_id="T-L2-CC-022",
                    error_code="timeline_candidate_hidden_information_risk",
                    reason=(
                        "Candidate claims cannot rely on hidden information or live tactical reads."
                    ),
                )
            )

        for unsupported_claim in _timeline_only_unsupported_claim_categories(claim.claim_text):
            checks.append(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    claim_id=claim.id,
                    check_id=unsupported_claim[0],
                    gate_class="evidence_normalization",
                    error_code=unsupported_claim[1],
                    reason=unsupported_claim[2],
                )
            )

        if claim.source_deleted_at is not None:
            checks.append(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    claim_id=claim.id,
                    check_id="T-L2-CC-025",
                    gate_class="source_eligibility",
                    error_code="candidate_claim_source_deleted",
                    reason="Deleted-source candidate claims are blocked synchronously.",
                    source_deleted_at=claim.source_deleted_at,
                )
            )

        if claim.support_label != "limited_data" and not claim.evidence_refs:
            checks.append(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    claim_id=claim.id,
                    check_id="T-L2-CC-028",
                    error_code="candidate_claim_without_primary_evidence",
                    reason="Every non-limited candidate claim needs primary evidence.",
                )
            )

        if _contains_live_advice_language(claim.claim_text):
            checks.append(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    claim_id=claim.id,
                    check_id="T-L2-CC-022",
                    error_code="candidate_claim_live_advice_language",
                    reason="Candidate claims must be written as post-game review, not live calls.",
                )
            )

        if _contains_alternate_mmr_language(claim.claim_text):
            checks.append(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    claim_id=claim.id,
                    check_id="T-L2-CC-022",
                    error_code="candidate_claim_alternate_mmr_language",
                    reason="Coach Cards cannot create alternate MMR or ELO replacement claims.",
                )
            )

        if _contains_generic_coaching_prose(claim.claim_text):
            checks.append(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    claim_id=claim.id,
                    check_id="T-L2-CC-021",
                    gate_class="model_structured_output",
                    error_code="candidate_claim_generic_prose",
                    reason="Candidate claims must be match-specific, not generic coaching prose.",
                )
            )

        if _contains_role_or_rank_mismatch(claim.claim_text):
            checks.append(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    claim_id=claim.id,
                    check_id="T-L2-CC-021",
                    gate_class="model_structured_output",
                    error_code="candidate_claim_role_rank_mismatch",
                    reason=(
                        "Candidate claims for the ranked reviewed-moment wedge cannot assert an "
                        "unsupported role or rank context."
                    ),
                )
            )

        for mismatch_reason in _structured_role_rank_mismatch_reasons(
            claim,
            expected_role_rank_context=expected_role_rank_context,
        ):
            checks.append(
                _timeline_claim_quality_check(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    claim_id=claim.id,
                    check_id="T-L2-CC-021",
                    gate_class="model_structured_output",
                    error_code="candidate_claim_role_rank_mismatch",
                    reason=mismatch_reason,
                )
            )

        for evidence_ref in claim.evidence_refs:
            if evidence_ref.tenant_id != tenant_id or evidence_ref.user_id != user_id:
                checks.append(
                    _timeline_claim_quality_check(
                        tenant_id=tenant_id,
                        user_id=user_id,
                        claim_id=claim.id,
                        evidence_item_id=evidence_ref.evidence_item_id,
                        check_id="T-L2-CC-024",
                        error_code="candidate_claim_evidence_scope_mismatch",
                        reason="Candidate claim evidence refs must stay in tenant/user scope.",
                    )
                )
            if not evidence_ref.retrieval_allowed or evidence_ref.source_deleted_at is not None:
                checks.append(
                    _timeline_claim_quality_check(
                        tenant_id=tenant_id,
                        user_id=user_id,
                        claim_id=claim.id,
                        evidence_item_id=evidence_ref.evidence_item_id,
                        check_id="T-L2-CC-025",
                        gate_class="source_eligibility",
                        error_code="candidate_claim_evidence_disabled",
                        reason="Deleted or retrieval-disabled evidence cannot support claims.",
                        source_deleted_at=evidence_ref.source_deleted_at,
                    )
                )

    return TimelineCandidateClaimValidationResult(ok=not checks, quality_checks=tuple(checks))


def validate_timeline_model_output_facts(
    *,
    tenant_id: str,
    user_id: str,
    candidate: DerivedMatchCandidate,
    claims: tuple[TimelineCandidateClaim, ...],
    model_output: Mapping[str, object],
    exempt_section_keys: tuple[str, ...] = (),
    additional_authorized_text: str = "",
) -> TimelineCandidateClaimValidationResult:
    _assert_candidate_scope(tenant_id=tenant_id, user_id=user_id, candidate=candidate)
    authorized_text = _timeline_authorized_fact_text(candidate=candidate, claims=claims)
    if additional_authorized_text:
        authorized_text = f"{authorized_text} {additional_authorized_text}"
    authorized_terms = _timeline_fact_terms(authorized_text)
    gated_output = {
        section_key: section_value
        for section_key, section_value in model_output.items()
        if section_key not in exempt_section_keys
    }
    output_terms = _timeline_fact_terms(_flatten_model_output_text(gated_output))
    uncited_terms = tuple(sorted(term for term in output_terms if term not in authorized_terms))
    checks: list[TimelineCandidateClaimQualityCheck] = []
    if uncited_terms:
        checks.append(
            _timeline_claim_quality_check(
                tenant_id=tenant_id,
                user_id=user_id,
                check_id="T-L2-UT-350",
                gate_class="model_structured_output",
                error_code="model_output_uncited_fact",
                reason=(
                    "Model output introduced uncited facts not present in candidate claims "
                    f"or evidence items: {', '.join(uncited_terms)}."
                ),
            )
        )
    live_fragments = _model_output_live_coaching_fragments(_flatten_model_output_text(model_output))
    if live_fragments:
        checks.append(
            _timeline_claim_quality_check(
                tenant_id=tenant_id,
                user_id=user_id,
                check_id="T-L2-UT-350",
                gate_class="model_structured_output",
                error_code="model_output_live_coaching_language",
                reason=(
                    "Model output used live tactical call language forbidden for post-game "
                    f"coaching: {', '.join(live_fragments)}."
                ),
            )
        )
    if not checks:
        return TimelineCandidateClaimValidationResult(ok=True, quality_checks=())
    return TimelineCandidateClaimValidationResult(ok=False, quality_checks=tuple(checks))


LIVE_COACHING_CALL_FRAGMENTS: Final[tuple[str, ...]] = (
    "go dragon now",
    "go baron now",
    "fight now",
    "ward here now",
    "enemy jungler is here",
    "enemy is coming",
    "back off now",
    "engage now",
    "recall now",
)


def _model_output_live_coaching_fragments(text: str) -> tuple[str, ...]:
    lowered = text.lower()
    return tuple(fragment for fragment in LIVE_COACHING_CALL_FRAGMENTS if fragment in lowered)


def _timeline_authorized_fact_text(
    *,
    candidate: DerivedMatchCandidate,
    claims: tuple[TimelineCandidateClaim, ...],
) -> str:
    text_parts: list[str] = []
    for claim in claims:
        text_parts.extend(
            (
                claim.claim_text,
                claim.confidence_reason,
                *claim.known,
                *claim.inferred,
                *claim.unknown,
                *claim.data_limitations,
            )
        )
    for evidence_item in candidate.derived_result.evidence_items:
        text_parts.append(evidence_item.summary)
        text_parts.append(_flatten_model_output_text(evidence_item.payload))
    for participant in candidate.participants:
        text_parts.extend((participant.champion_name, participant.team_position))
    return " ".join(text_parts)


def _context_notes_authorized_text(
    context_notes: tuple[ReviewedMomentContextNote, ...],
) -> str:
    text_parts: list[str] = []
    for note in context_notes:
        text_parts.extend((note.title, note.summary, *note.known, *note.inferred, *note.unknown))
    return " ".join(text_parts)


def _flatten_model_output_text(value: object) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, Mapping):
        mapping = cast(Mapping[object, object], value)
        return " ".join(_flatten_model_output_text(item) for item in mapping.values())
    if isinstance(value, Sequence):
        sequence = cast(Sequence[object], value)
        return " ".join(_flatten_model_output_text(item) for item in sequence)
    if isinstance(value, (int, float, bool)):
        return str(value)
    return ""


def _timeline_fact_terms(text: str) -> set[str]:
    lowered = f" {text.lower()} "
    for punctuation in (".", ",", "!", "?", ";", ":", "(", ")", "[", "]", "{", "}", "'", '"'):
        lowered = lowered.replace(punctuation, " ")
    fact_terms = (
        "baron",
        "dragon",
        "elder",
        "herald",
        "rift herald",
        "turret",
        "tower",
        "inhibitor",
        "flash",
        "heal",
        "cleanse",
        "exhaust",
        "ghost",
        "teleport",
        "ward",
        "vision",
        "wave",
        "freeze",
        "slow push",
        "crash",
        "mechanics",
        "spacing",
        "camera",
        "cursor",
        "jungler",
        "gank",
        "roam",
        "flank",
    )
    return {term for term in fact_terms if f" {term} " in lowered}


def _timeline_claims_with_positive_retry(
    *,
    tenant_id: str,
    user_id: str,
    candidate: DerivedMatchCandidate,
    candidate_claims: tuple[TimelineCandidateClaim, ...],
) -> tuple[tuple[TimelineCandidateClaim, ...], str | None]:
    if any(claim.claim_role == "positive_behavior" for claim in candidate_claims):
        return candidate_claims, None
    generated_result = generate_timeline_candidate_claims(
        tenant_id=tenant_id,
        user_id=user_id,
        candidate=candidate,
    )
    positive_claim = next(
        (
            claim
            for claim in generated_result.candidate_claims
            if claim.claim_role == "positive_behavior"
        ),
        None,
    )
    if positive_claim is None:
        return candidate_claims, "search_same_match_positive"
    return candidate_claims + (positive_claim,), "search_same_match_positive"


def _blocked_timeline_coach_card_result(
    *,
    tenant_id: str,
    user_id: str,
    checks: tuple[TimelineCandidateClaimQualityCheck, ...],
    positive_behavior_status: str,
    retry_actions: tuple[str, ...],
    started_at: float,
) -> TimelineCoachCardSynthesisResult:
    return TimelineCoachCardSynthesisResult(
        status="coach_card_blocked",
        reviewed_moments=(),
        review_windows=(),
        coaching_findings=(),
        coaching_claims=(),
        claim_evidence_refs=(),
        player_match_report=None,
        quality_checks=checks,
        quality_attempts=_timeline_quality_attempts(
            tenant_id=tenant_id,
            user_id=user_id,
            checks=checks,
            retry_actions=retry_actions,
        ),
        positive_behavior_status=positive_behavior_status,
        retry_actions=tuple(dict.fromkeys(retry_actions)),
        generation_latency_ms=_elapsed_ms(started_at),
        coach_card_published=False,
    )


def _timeline_quality_attempts(
    *,
    tenant_id: str,
    user_id: str,
    checks: tuple[TimelineCandidateClaimQualityCheck, ...],
    retry_actions: tuple[str, ...],
) -> tuple[TimelineCoachCardQualityAttempt, ...]:
    quality_check_ids = tuple(check.id for check in checks)
    first_gate = checks[0].gate_class if checks else "unknown"
    first_action = retry_actions[0] if retry_actions else "none"
    attempts = [
        TimelineCoachCardQualityAttempt(
            id=normalized_row_id("timeline-coach-card-quality-attempt", tenant_id, user_id, 1),
            tenant_id=tenant_id,
            user_id=user_id,
            attempt_number=1,
            gate_class=first_gate,
            status="blocked",
            quality_check_ids=quality_check_ids,
            retry_action=first_action,
        )
    ]
    if first_action not in {"none", "prompt_schema_correction_required"}:
        attempts.append(
            TimelineCoachCardQualityAttempt(
                id=normalized_row_id("timeline-coach-card-quality-attempt", tenant_id, user_id, 2),
                tenant_id=tenant_id,
                user_id=user_id,
                attempt_number=2,
                gate_class=first_gate,
                status="blocked_after_retry",
                quality_check_ids=quality_check_ids,
                retry_action=first_action,
            )
        )
    return tuple(attempts)


def _quality_retry_action(checks: tuple[TimelineCandidateClaimQualityCheck, ...]) -> str:
    if any(
        check.source_deleted_at is not None
        or check.error_code
        in {
            "candidate_claim_live_advice_language",
            "timeline_candidate_hidden_information_risk",
            "timeline_claim_hidden_information_text",
            "candidate_claim_scope_mismatch",
            "candidate_claim_evidence_scope_mismatch",
            "candidate_claim_source_deleted",
            "candidate_claim_alternate_mmr_language",
        }
        for check in checks
    ):
        return "prompt_schema_correction_required"
    if any(
        check.error_code
        in {"candidate_claim_without_primary_evidence", "candidate_claim_evidence_disabled"}
        for check in checks
    ):
        return "attach_missing_evidence_refs"
    if any(check.error_code == "positive_behavior_limited_data" for check in checks):
        return "search_same_match_positive"
    if any(check.error_code == "candidate_claim_role_rank_mismatch" for check in checks):
        return "regenerate_affected_module_with_role_rank_context"
    if any(check.error_code == "model_output_uncited_fact" for check in checks):
        return "revise_uncited_model_facts"
    if any(check.error_code == "model_output_live_coaching_language" for check in checks):
        return "prompt_schema_correction_required"
    return "none"


def _claim_evidence_ref_row(
    *,
    finding_id: str,
    claim_id: str,
    evidence_ref: TimelineCandidateClaimEvidenceRef,
) -> ClaimEvidenceRefRow:
    return ClaimEvidenceRefRow(
        id=normalized_row_id(
            "claim-evidence-ref", finding_id, claim_id, evidence_ref.evidence_item_id
        ),
        tenant_id=evidence_ref.tenant_id,
        user_id=evidence_ref.user_id,
        finding_id=finding_id,
        claim_id=claim_id,
        evidence_item_id=evidence_ref.evidence_item_id,
        evidence_item_source_object_id=evidence_ref.evidence_item_source_object_id,
        ref_role=evidence_ref.ref_role,
        evidence_scope=evidence_ref.evidence_scope,
        support_label=evidence_ref.support_label,
        retrieval_allowed=evidence_ref.retrieval_allowed,
        source_deleted_at=evidence_ref.source_deleted_at,
    )


def _assert_vod_confirmed_claim_rows_scope(
    *,
    tenant_id: str,
    user_id: str,
    claims: tuple[TimelineCandidateClaim, ...],
) -> None:
    allowed_vod_scopes = {"replay_world_vod", "uploaded_player_pov_vod"}
    expected_match_id = claims[0].riot_match_id
    expected_subject_id = claims[0].user_match_subject_id
    expected_review_window_id = claims[0].review_window_id
    for claim in claims:
        if claim.tenant_id != tenant_id or claim.user_id != user_id:
            raise RiotApiError("vod_confirmed claim crossed tenant scope", status_code=403)
        if claim.riot_match_id != expected_match_id:
            raise RiotApiError("vod_confirmed claims must stay on one match", status_code=422)
        if claim.user_match_subject_id != expected_subject_id:
            raise RiotApiError("vod_confirmed claims must stay on one subject", status_code=422)
        if claim.review_window_id != expected_review_window_id:
            raise RiotApiError(
                "vod_confirmed claims must stay on one review window", status_code=422
            )
        if claim.support_label != "vod_confirmed":
            raise RiotApiError(
                "VOD canonical claim rows require vod_confirmed support", status_code=422
            )
        if not claim.evidence_refs:
            raise RiotApiError("vod_confirmed claims require primary VOD evidence", status_code=422)
        if claim.source_deleted_at is not None:
            raise RiotApiError("deleted sources cannot write vod_confirmed claims", status_code=409)
        for evidence_ref in claim.evidence_refs:
            if evidence_ref.tenant_id != tenant_id or evidence_ref.user_id != user_id:
                raise RiotApiError("vod_confirmed evidence crossed tenant scope", status_code=403)
            if evidence_ref.support_label != "vod_confirmed":
                raise RiotApiError(
                    "VOD canonical claim evidence requires vod_confirmed support",
                    status_code=422,
                )
            if evidence_ref.evidence_scope not in allowed_vod_scopes:
                raise RiotApiError(
                    "vod_confirmed claim evidence must come from VOD evidence scope",
                    status_code=422,
                )
            compatibility_decisions = validate_vod_claim_evidence_compatibility(claim)
            blocked_decision = next(
                (
                    decision
                    for decision in compatibility_decisions
                    if (
                        decision.evidence_item_id == evidence_ref.evidence_item_id
                        and not decision.allowed
                    )
                ),
                None,
            )
            if blocked_decision is not None:
                raise RiotApiError(blocked_decision.reason_code, status_code=422)
            if not evidence_ref.retrieval_allowed or evidence_ref.source_deleted_at is not None:
                raise RiotApiError(
                    "deleted or retrieval-disabled VOD evidence cannot write claims",
                    status_code=409,
                )


def _vod_claim_requires_player_pov(claim: TimelineCandidateClaim) -> bool:
    if any(
        bool(evidence_ref.compatibility.get("player_pov_required"))
        for evidence_ref in claim.evidence_refs
    ):
        return True
    return any(
        error_code == "timeline_claim_requires_player_pov"
        for _, error_code, _ in _timeline_only_unsupported_claim_categories(
            claim_text=claim.claim_text,
        )
    )


def _timeline_review_window_for_claim(
    *,
    candidate: DerivedMatchCandidate,
    review_window_id: str | None,
) -> ReviewWindowRow:
    if review_window_id is None:
        raise RiotApiError("timeline Coach Card primary claim is missing a review window")
    review_window = next(
        (
            window
            for window in candidate.derived_result.review_windows
            if window.id == review_window_id
        ),
        None,
    )
    if review_window is None:
        raise RiotApiError("timeline Coach Card primary claim references an unknown review window")
    return review_window


def _timeline_reviewed_moment(
    *,
    candidate: DerivedMatchCandidate,
    finding: CoachingFindingRow,
    primary_claim: CoachingClaimRow,
    positive_claim: CoachingClaimRow,
    habit_id: str | None,
) -> ReviewedMomentRow:
    return ReviewedMomentRow(
        id=normalized_row_id("reviewed-moment", candidate.user_match_subject.id, finding.id),
        tenant_id=finding.tenant_id,
        user_id=finding.user_id,
        riot_match_id=finding.riot_match_id,
        match_id=finding.riot_match_id,
        user_match_subject_id=finding.user_match_subject_id,
        review_window_id=finding.review_window_id,
        source_mode="timeline_supported_coach_card",
        title="Reviewed Moment Coach Card",
        coach_verdict=primary_claim.claim_text,
        primary_finding_id=finding.id,
        positive_finding_id=positive_claim.finding_id,
        primary_habit_id=habit_id,
        quality_status="passed",
        role=finding.role,
        rank_band=finding.rank_band,
        rank_context_source=finding.rank_context_source,
        rank_tier=finding.rank_tier,
        coaching_depth=finding.coaching_depth,
        coaching_depth_profile=finding.coaching_depth_profile,
        role_taxonomy_key=finding.role_taxonomy_key,
        habit_pattern_key=finding.habit_pattern_key,
        visible_limits=finding.visible_limits,
    )


def review_window_timestamp_label(window: ReviewWindowRow) -> str:
    def _format_ms(milliseconds: int) -> str:
        total_seconds = max(0, milliseconds // 1000)
        minutes, seconds = divmod(total_seconds, 60)
        return f"{minutes:02d}:{seconds:02d}"

    return f"{_format_ms(window.start_ms)}-{_format_ms(window.end_ms)}"


def build_mistake_timeline(
    *,
    candidate: DerivedMatchCandidate,
    selected_review_window_id: str | None,
) -> tuple[dict[str, object], ...]:
    """Chronological detected mistake/decision windows for the report timeline.

    Every entry is timestamped and ordered from game start to game end. This is
    deterministic timeline evidence (no model text): the presentation layer can
    enrich entries with gated model coaching notes keyed by ``entry_id``.
    """

    evidence_by_id = {evidence.id: evidence for evidence in candidate.derived_result.evidence_items}
    entries: list[dict[str, object]] = []
    for window in sorted(
        candidate.derived_result.review_windows,
        key=lambda row: (row.start_ms, row.end_ms, row.id),
    ):
        if window.status != "candidate" or window.primary_evidence_item_id is None:
            continue
        evidence = evidence_by_id.get(window.primary_evidence_item_id)
        if (
            evidence is None
            or not evidence.retrieval_allowed
            or evidence.source_deleted_at is not None
        ):
            continue
        entries.append(
            {
                "entry_id": window.id,
                "timestamp": review_window_timestamp_label(window),
                "start_ms": window.start_ms,
                "end_ms": window.end_ms,
                "window_type": window.window_type,
                "selection_reason": window.selection_reason,
                "evidence_summary": evidence.summary,
                "support_label": window.support_label,
                "selected_reviewed_moment": window.id == selected_review_window_id,
            }
        )
    return tuple(entries)


def _timeline_player_match_report(
    *,
    candidate: DerivedMatchCandidate,
    finding: CoachingFindingRow,
    primary_claim: CoachingClaimRow,
    positive_claim: CoachingClaimRow,
    claim_evidence_refs: tuple[ClaimEvidenceRefRow, ...],
    review_window: ReviewWindowRow,
    context_notes: tuple[ReviewedMomentContextNote, ...] = (),
    model_synthesis_section: Mapping[str, object] | None = None,
    minute_notebook: Mapping[str, object] | None = None,
) -> PlayerMatchReportRow:
    input_digest = (
        candidate.derived_result.derived_metrics[0].input_digest
        if candidate.derived_result.derived_metrics
        else ""
    )
    habit = {
        "id": normalized_row_id("primary-next-game-habit", finding.id, primary_claim.id),
        "source_claim_id": primary_claim.id,
        "role": finding.role,
        "rank_band": finding.rank_band,
        "rank_context_source": finding.rank_context_source,
        "rank_tier": finding.rank_tier,
        "coaching_depth": finding.coaching_depth,
        "role_taxonomy_key": finding.role_taxonomy_key,
        "habit_pattern_key": finding.habit_pattern_key,
        "habit_text": (
            "Before the next comparable objective timer, choose reset/fight timing that "
            "keeps you available."
        ),
        "attempt_window_count": 3,
        "memory_written": False,
    }
    reviewed_moment = _timeline_reviewed_moment(
        candidate=candidate,
        finding=finding,
        primary_claim=primary_claim,
        positive_claim=positive_claim,
        habit_id=str(habit["id"]),
    )
    payload: dict[str, object] = {
        "report_schema_version": L2_TIMELINE_REPORT_SCHEMA_VERSION,
        "finding_schema_version": L2_TIMELINE_FINDING_SCHEMA_VERSION,
        "evidence_schema_version": L2_TIMELINE_EVIDENCE_SCHEMA_VERSION,
        "quality_check_schema_version": L2_TIMELINE_QUALITY_CHECK_SCHEMA_VERSION,
        "generator_version": L2_TIMELINE_REPORT_GENERATOR_VERSION,
        "input_digest": input_digest,
        "supersedes_report_id": None,
        "analysis_level": "timeline_supported_coach_card",
        "role": finding.role,
        "rank_band": finding.rank_band,
        "rank_context_source": finding.rank_context_source,
        "rank_tier": finding.rank_tier,
        "coaching_depth": finding.coaching_depth,
        "coaching_depth_profile": dict(finding.coaching_depth_profile),
        "role_taxonomy_key": finding.role_taxonomy_key,
        "habit_pattern_key": finding.habit_pattern_key,
        "visible_limits": list(finding.visible_limits),
        "role_rank_context": _role_rank_context_payload(finding),
        "reviewed_moment_id": reviewed_moment.id,
        "review_window_id": review_window.id,
        "review_window": review_window.as_dict(),
        "primary_finding_id": finding.id,
        "finding_ids": [finding.id],
        "claim_ids": list(finding.claim_ids),
        "claim_evidence_ref_ids": list(finding.claim_evidence_ref_ids),
        "reviewed_moment": reviewed_moment.as_dict(),
        "mistake_timeline": [
            dict(entry)
            for entry in build_mistake_timeline(
                candidate=candidate,
                selected_review_window_id=review_window.id,
            )
        ],
        "coach_card": {
            "coach_verdict": primary_claim.claim_text,
            "primary_improvement": {
                "finding_id": finding.id,
                "claim_id": primary_claim.id,
                "support_label": primary_claim.support_label,
                "confidence": primary_claim.confidence,
                "evidence_ref_ids": list(primary_claim.evidence_ref_ids),
            },
            "positive_behavior": {
                "finding_id": finding.id,
                "claim_id": positive_claim.id,
                "support_label": positive_claim.support_label,
                "confidence": positive_claim.confidence,
                "evidence_ref_ids": list(positive_claim.evidence_ref_ids),
            },
            "primary_next_game_habit": habit,
            "role_rank_context": _role_rank_context_payload(finding),
            "role_taxonomy_key": finding.role_taxonomy_key,
            "habit_pattern_key": finding.habit_pattern_key,
            "known": list(finding.known),
            "inferred": list(finding.inferred),
            "unknown": list(finding.unknown),
        },
        "data_receipt": {
            "evidence_used": [ref.evidence_item_id for ref in claim_evidence_refs],
            "evidence_missing": ["uploaded_player_pov_vod"],
            "limitations": list(finding.unknown),
            "visible_limits": list(finding.visible_limits),
            "rank_context_source": finding.rank_context_source,
            "source_object_ids": sorted(
                {
                    ref.evidence_item_source_object_id
                    for ref in claim_evidence_refs
                    if ref.evidence_item_source_object_id is not None
                }
            ),
            "input_digest": input_digest,
        },
        "primary_next_game_habit": habit,
        "positive_behavior_status": "evidenced",
        "quality_status": "passed",
        "publication_status": "published",
        "future_surfaces_enabled": [],
    }
    if context_notes:
        payload["reviewed_moment_context_notes"] = [note.as_dict() for note in context_notes]
    if model_synthesis_section is not None:
        payload["model_synthesis"] = dict(model_synthesis_section)
    if minute_notebook is not None:
        payload["minute_notebook"] = dict(minute_notebook)
    return PlayerMatchReportRow(
        id=normalized_row_id("player-match-report", candidate.user_match_subject.id, finding.id),
        tenant_id=finding.tenant_id,
        user_id=finding.user_id,
        riot_match_id=finding.riot_match_id,
        user_match_subject_id=finding.user_match_subject_id,
        report_schema_version=L2_TIMELINE_REPORT_SCHEMA_VERSION,
        finding_schema_version=L2_TIMELINE_FINDING_SCHEMA_VERSION,
        evidence_schema_version=L2_TIMELINE_EVIDENCE_SCHEMA_VERSION,
        quality_check_schema_version=L2_TIMELINE_QUALITY_CHECK_SCHEMA_VERSION,
        input_digest=input_digest,
        supersedes_report_id=None,
        reviewed_moment_id=reviewed_moment.id,
        review_window_id=review_window.id,
        primary_finding_id=finding.id,
        finding_ids=(finding.id,),
        claim_ids=finding.claim_ids,
        claim_evidence_ref_ids=finding.claim_evidence_ref_ids,
        quality_check_ids=(),
        report_payload=payload,
        publication_status="published",
        quality_status="passed",
        generator_version=L2_TIMELINE_REPORT_GENERATOR_VERSION,
        role=finding.role,
        rank_band=finding.rank_band,
        rank_context_source=finding.rank_context_source,
        rank_tier=finding.rank_tier,
        coaching_depth=finding.coaching_depth,
        coaching_depth_profile=finding.coaching_depth_profile,
        role_taxonomy_key=finding.role_taxonomy_key,
        habit_pattern_key=finding.habit_pattern_key,
        visible_limits=finding.visible_limits,
    )


def validate_timeline_report_schema(
    report: PlayerMatchReportRow,
) -> TimelineReportSchemaValidationResult:
    payload = report.report_payload
    errors: list[str] = []
    version_value = payload.get("report_schema_version")
    report_schema_version = version_value if isinstance(version_value, str) else None

    expected_pairs: tuple[tuple[str, object], ...] = (
        ("report_schema_version", report.report_schema_version),
        ("finding_schema_version", report.finding_schema_version),
        ("evidence_schema_version", report.evidence_schema_version),
        ("quality_check_schema_version", report.quality_check_schema_version),
        ("generator_version", report.generator_version),
        ("input_digest", report.input_digest),
        ("supersedes_report_id", report.supersedes_report_id),
        ("reviewed_moment_id", report.reviewed_moment_id),
        ("review_window_id", report.review_window_id),
        ("primary_finding_id", report.primary_finding_id),
        ("finding_ids", list(report.finding_ids)),
        ("claim_ids", list(report.claim_ids)),
        ("claim_evidence_ref_ids", list(report.claim_evidence_ref_ids)),
        ("publication_status", report.publication_status),
        ("quality_status", report.quality_status),
        ("role", report.role),
        ("rank_band", report.rank_band),
        ("rank_context_source", report.rank_context_source),
        ("rank_tier", report.rank_tier),
        ("coaching_depth", report.coaching_depth),
        ("role_taxonomy_key", report.role_taxonomy_key),
        ("habit_pattern_key", report.habit_pattern_key),
        ("visible_limits", list(report.visible_limits)),
        ("role_rank_context", _role_rank_context_payload(report)),
        ("future_surfaces_enabled", list(report.future_surfaces_enabled)),
    )
    for key, expected in expected_pairs:
        if payload.get(key) != expected:
            errors.append(f"{key}_mismatch")

    if report.report_schema_version != L2_TIMELINE_REPORT_SCHEMA_VERSION:
        errors.append("unsupported_report_schema_version")
    if report.finding_schema_version != L2_TIMELINE_FINDING_SCHEMA_VERSION:
        errors.append("unsupported_finding_schema_version")
    if report.evidence_schema_version != L2_TIMELINE_EVIDENCE_SCHEMA_VERSION:
        errors.append("unsupported_evidence_schema_version")
    if report.quality_check_schema_version != L2_TIMELINE_QUALITY_CHECK_SCHEMA_VERSION:
        errors.append("unsupported_quality_check_schema_version")
    if not report.input_digest:
        errors.append("missing_input_digest")
    if report.supersedes_report_id is not None:
        errors.append("l2_timeline_report_must_not_mutate_prior_revision")
    if payload.get("coaching_depth_profile") != dict(report.coaching_depth_profile):
        errors.append("coaching_depth_profile_mismatch")

    data_receipt = payload.get("data_receipt")
    if not isinstance(data_receipt, Mapping):
        errors.append("missing_data_receipt")
    else:
        data_receipt_mapping = cast(Mapping[str, object], data_receipt)
        receipt_digest = data_receipt_mapping.get("input_digest")
        if not isinstance(receipt_digest, str) or not compare_digest(
            receipt_digest, report.input_digest
        ):
            errors.append("data_receipt_input_digest_mismatch")

    coach_card = payload.get("coach_card")
    coach_card_primary_habit: Mapping[str, object] | None = None
    coach_card_primary_improvement: Mapping[str, object] | None = None
    if not isinstance(coach_card, Mapping):
        errors.append("missing_coach_card")
    else:
        coach_card_mapping = cast(Mapping[str, object], coach_card)
        for section in ("coach_verdict", "primary_improvement", "positive_behavior"):
            if section not in coach_card_mapping:
                errors.append(f"missing_{section}")
        primary_improvement = coach_card_mapping.get("primary_improvement")
        if isinstance(primary_improvement, Mapping):
            coach_card_primary_improvement = cast(Mapping[str, object], primary_improvement)
        primary_next_game_habit = coach_card_mapping.get("primary_next_game_habit")
        if not isinstance(primary_next_game_habit, Mapping):
            errors.append("missing_primary_next_game_habit")
        else:
            coach_card_primary_habit = cast(Mapping[str, object], primary_next_game_habit)

    report_primary_habit = payload.get("primary_next_game_habit")
    if not isinstance(report_primary_habit, Mapping):
        errors.append("missing_report_primary_next_game_habit")
    else:
        report_primary_habit_mapping = cast(Mapping[str, object], report_primary_habit)
        errors.extend(
            _validate_primary_next_game_habit_mapping(
                report=report,
                habit=report_primary_habit_mapping,
                coach_card_primary_habit=coach_card_primary_habit,
                coach_card_primary_improvement=coach_card_primary_improvement,
            )
        )
    if payload.get("primary_next_game_habits") not in (None, (), []):
        errors.append("multiple_primary_next_game_habits")

    reviewed_moment = payload.get("reviewed_moment")
    reviewed_moment_schema_valid = False
    if not isinstance(reviewed_moment, Mapping):
        errors.append("missing_reviewed_moment")
    else:
        reviewed_moment_mapping = cast(Mapping[str, object], reviewed_moment)
        reviewed_moment_errors = _validate_reviewed_moment_mapping(
            report=report,
            reviewed_moment=reviewed_moment_mapping,
        )
        reviewed_moment_schema_valid = not reviewed_moment_errors
        errors.extend(reviewed_moment_errors)

    review_window = payload.get("review_window")
    review_window_schema_valid = False
    if not isinstance(review_window, Mapping):
        errors.append("missing_review_window")
    else:
        review_window_mapping = cast(Mapping[str, object], review_window)
        review_window_errors = _validate_review_window_mapping(
            report=report,
            review_window=review_window_mapping,
        )
        review_window_schema_valid = not review_window_errors
        errors.extend(review_window_errors)

    if len(report.finding_ids) != 1:
        errors.append("l2_report_requires_one_primary_finding")
    if report.primary_finding_id not in report.finding_ids:
        errors.append("primary_finding_id_not_in_finding_ids")
    if report.publication_status == "published" and report.quality_check_ids:
        errors.append("published_report_has_blocking_quality_checks")
    if report.memory_written or report.chat_enabled or report.future_surfaces_enabled:
        errors.append("future_surface_enabled")

    return TimelineReportSchemaValidationResult(
        ok=not errors,
        errors=tuple(errors),
        report_schema_version=report_schema_version,
        reviewed_moment_schema_valid=reviewed_moment_schema_valid,
        review_window_schema_valid=review_window_schema_valid,
    )


def validate_timeline_reviewed_moment_schema(
    reviewed_moment: ReviewedMomentRow,
    *,
    report: PlayerMatchReportRow,
) -> TimelineReportSchemaValidationResult:
    errors = _validate_reviewed_moment_mapping(
        report=report,
        reviewed_moment=reviewed_moment.as_dict(),
    )
    return TimelineReportSchemaValidationResult(
        ok=not errors,
        errors=tuple(errors),
        report_schema_version=report.report_schema_version,
        reviewed_moment_schema_valid=not errors,
        review_window_schema_valid=True,
    )


def validate_timeline_review_window_schema(
    review_window: ReviewWindowRow,
    *,
    report: PlayerMatchReportRow,
) -> TimelineReviewWindowSchemaValidationResult:
    errors = _validate_review_window_mapping(
        report=report,
        review_window=review_window.as_dict(),
    )
    return TimelineReviewWindowSchemaValidationResult(
        ok=not errors,
        errors=tuple(errors),
        review_window_schema_version=review_window.schema_version,
    )


def _validate_primary_next_game_habit_mapping(
    *,
    report: PlayerMatchReportRow,
    habit: Mapping[str, object],
    coach_card_primary_habit: Mapping[str, object] | None,
    coach_card_primary_improvement: Mapping[str, object] | None,
) -> tuple[str, ...]:
    errors: list[str] = []
    habit_id = habit.get("id")
    if not isinstance(habit_id, str) or not habit_id.strip():
        errors.append("primary_habit_missing_id")
    source_claim_id = habit.get("source_claim_id")
    if source_claim_id not in report.claim_ids:
        errors.append("primary_habit_claim_mismatch")
    primary_claim_id = (
        coach_card_primary_improvement.get("claim_id")
        if coach_card_primary_improvement is not None
        else None
    )
    if source_claim_id != primary_claim_id:
        errors.append("primary_habit_not_tied_to_primary_improvement")
    habit_text = habit.get("habit_text")
    if not isinstance(habit_text, str) or not habit_text.strip():
        errors.append("primary_habit_missing_text")
    if habit.get("attempt_window_count") != 3:
        errors.append("primary_habit_attempt_window_mismatch")
    if habit.get("memory_written") is not False:
        errors.append("primary_habit_memory_written")
    for key, expected in (
        ("role", report.role),
        ("rank_band", report.rank_band),
        ("rank_context_source", report.rank_context_source),
        ("rank_tier", report.rank_tier),
        ("coaching_depth", report.coaching_depth),
        ("role_taxonomy_key", report.role_taxonomy_key),
        ("habit_pattern_key", report.habit_pattern_key),
    ):
        if habit.get(key) != expected:
            errors.append(f"primary_habit_{key}_mismatch")
    if coach_card_primary_habit is None:
        errors.append("coach_card_primary_habit_missing")
    elif dict(coach_card_primary_habit) != dict(habit):
        errors.append("primary_habit_payload_mismatch")
    return tuple(errors)


def _validate_reviewed_moment_mapping(
    *,
    report: PlayerMatchReportRow,
    reviewed_moment: Mapping[str, object],
) -> tuple[str, ...]:
    errors: list[str] = []
    expected_values: tuple[tuple[str, object], ...] = (
        ("id", report.reviewed_moment_id),
        ("tenant_id", report.tenant_id),
        ("user_id", report.user_id),
        ("riot_match_id", report.riot_match_id),
        ("match_id", report.riot_match_id),
        ("user_match_subject_id", report.user_match_subject_id),
        ("source_mode", "timeline_supported_coach_card"),
        ("primary_finding_id", report.primary_finding_id),
        ("quality_status", report.quality_status),
        ("role", report.role),
        ("rank_band", report.rank_band),
        ("rank_context_source", report.rank_context_source),
        ("rank_tier", report.rank_tier),
        ("coaching_depth", report.coaching_depth),
        ("role_taxonomy_key", report.role_taxonomy_key),
        ("habit_pattern_key", report.habit_pattern_key),
        ("visible_limits", report.visible_limits),
    )
    for key, expected in expected_values:
        if reviewed_moment.get(key) != expected:
            errors.append(f"reviewed_moment_{key}_mismatch")
    if not isinstance(reviewed_moment.get("review_window_id"), str):
        errors.append("reviewed_moment_missing_review_window_id")
    title = reviewed_moment.get("title")
    if not isinstance(title, str) or not title.strip():
        errors.append("reviewed_moment_missing_title")
    coach_verdict = reviewed_moment.get("coach_verdict")
    if not isinstance(coach_verdict, str) or not coach_verdict.strip():
        errors.append("reviewed_moment_missing_coach_verdict")
    primary_habit_id = reviewed_moment.get("primary_habit_id")
    if primary_habit_id is not None and not isinstance(primary_habit_id, str):
        errors.append("reviewed_moment_invalid_primary_habit_id")
    if reviewed_moment.get("post_game_only") is not True:
        errors.append("reviewed_moment_not_post_game_only")
    if reviewed_moment.get("future_surfaces_enabled") not in ((), []):
        errors.append("reviewed_moment_future_surface_enabled")
    return tuple(errors)


def _validate_review_window_mapping(
    *,
    report: PlayerMatchReportRow,
    review_window: Mapping[str, object],
) -> tuple[str, ...]:
    errors: list[str] = []
    expected_values: tuple[tuple[str, object], ...] = (
        ("id", report.review_window_id),
        ("tenant_id", report.tenant_id),
        ("user_id", report.user_id),
        ("riot_match_id", report.riot_match_id),
        ("match_id", report.riot_match_id),
        ("user_match_subject_id", report.user_match_subject_id),
        ("schema_version", L2_TIMELINE_REVIEW_WINDOW_SCHEMA_VERSION),
        ("source_mode", "riot_timeline"),
        ("evidence_scope", L1EvidenceScope.RIOT_TIMELINE.value),
        ("status", "candidate"),
        ("role", report.role),
        ("rank_band", report.rank_band),
        ("rank_context_source", report.rank_context_source),
        ("rank_tier", report.rank_tier),
        ("coaching_depth", report.coaching_depth),
        ("role_taxonomy_key", report.role_taxonomy_key),
        ("habit_pattern_key", report.habit_pattern_key),
        ("visible_limits", report.visible_limits),
    )
    for key, expected in expected_values:
        if review_window.get(key) != expected:
            errors.append(f"review_window_{key}_mismatch")

    window_type = review_window.get("window_type")
    if not isinstance(window_type, str) or window_type not in REVIEW_WINDOW_SELECTION_WEIGHTS:
        errors.append("review_window_invalid_window_type")
    start_ms = review_window.get("start_ms")
    end_ms = review_window.get("end_ms")
    if not isinstance(start_ms, int) or start_ms < 0:
        errors.append("review_window_invalid_start_ms")
    if not isinstance(end_ms, int) or end_ms < 0:
        errors.append("review_window_invalid_end_ms")
    if isinstance(start_ms, int) and isinstance(end_ms, int) and end_ms <= start_ms:
        errors.append("review_window_invalid_duration")
    primary_evidence_item_id = review_window.get("primary_evidence_item_id")
    if not isinstance(primary_evidence_item_id, str) or not primary_evidence_item_id.strip():
        errors.append("review_window_missing_primary_evidence_item_id")
    selection_reason = review_window.get("selection_reason")
    if not isinstance(selection_reason, str) or not selection_reason.strip():
        errors.append("review_window_missing_selection_reason")
    support_label = review_window.get("support_label")
    if support_label not in CANONICAL_SUPPORT_LABELS:
        errors.append("review_window_invalid_support_label")
    if review_window.get("post_game_only") is not True:
        errors.append("review_window_not_post_game_only")
    if review_window.get("future_surfaces_enabled") not in ((), []):
        errors.append("review_window_future_surface_enabled")
    return tuple(errors)


def _elapsed_ms(started_at: float) -> float:
    return round((perf_counter() - started_at) * 1000, 3)


def _timeline_primary_improvement_claim(
    *,
    tenant_id: str,
    user_id: str,
    candidate: DerivedMatchCandidate,
    review_window: ReviewWindowRow,
    evidence: EvidenceItemRow,
    claim_order: int,
) -> TimelineCandidateClaim:
    text_by_window_type = {
        "death_before_objective": (
            "The reviewed moment is a death shortly before a major objective, which likely "
            "reduced your team's setup options for that objective."
        ),
        "objective_setup": (
            "The reviewed moment is an objective setup window that should be checked before "
            "model synthesis for timing, participation, and evidence limits."
        ),
        "major_swing": (
            "The reviewed moment is a large negative team-gold swing from timeline frames; "
            "treat the exact cause as unknown until stronger evidence exists."
        ),
        "bad_reset": (
            "The reviewed moment is a conservative reset-timing candidate based on late first "
            "item purchase timing."
        ),
        "farm_drop": (
            "The reviewed moment is a farming drop from the timeline CS phases, suitable for "
            "a simple next-game review cue."
        ),
    }
    claim_text = text_by_window_type.get(
        review_window.window_type,
        "The reviewed moment is a timeline-supported candidate for post-game coaching review.",
    )
    support_label = (
        "timeline_supported" if evidence.support_label == "timeline_supported" else "stat_inferred"
    )
    confidence = 0.74 if support_label == "timeline_supported" else 0.61
    confidence_reason = (
        "Riot timeline events directly support the timing of the reviewed window."
        if support_label == "timeline_supported"
        else (
            "Derived timeline metrics support the candidate, but exact game-state cause is limited."
        )
    )
    claim_id = normalized_row_id(
        "timeline-candidate-claim",
        candidate.user_match_subject.id,
        review_window.id,
        "primary_improvement",
        evidence.id,
    )
    return TimelineCandidateClaim(
        id=claim_id,
        tenant_id=tenant_id,
        user_id=user_id,
        riot_match_id=candidate.match.riot_match_id,
        user_match_subject_id=candidate.user_match_subject.id,
        review_window_id=review_window.id,
        claim_order=claim_order,
        claim_role="primary_improvement",
        claim_type=review_window.window_type,
        claim_text=claim_text,
        support_label=support_label,
        confidence=confidence,
        confidence_reason=confidence_reason,
        known=(
            evidence.summary,
            f"Review window spans {review_window.start_ms}ms to {review_window.end_ms}ms.",
        ),
        inferred=(
            "This is a candidate coaching moment because the timeline event is close "
            "to a high-impact game phase.",
        ),
        unknown=(
            "Timeline data cannot prove wave state, spacing, target selection, mechanics, "
            "camera awareness, player intent, teammate intent, or enemy intent.",
        ),
        repeatable_cue=(
            "Before the next comparable objective timer, review whether your reset/fight "
            "timing keeps you available."
        ),
        data_limitations=(
            "No VOD or player-POV evidence is attached to this timeline-only claim.",
        ),
        evidence_refs=(
            _timeline_candidate_claim_evidence_ref(
                claim_id=claim_id,
                tenant_id=tenant_id,
                user_id=user_id,
                evidence=evidence,
                ref_role="primary",
            ),
        ),
        role=review_window.role,
        rank_band=review_window.rank_band,
        rank_context_source=review_window.rank_context_source,
        rank_tier=review_window.rank_tier,
        coaching_depth=review_window.coaching_depth,
        coaching_depth_profile=review_window.coaching_depth_profile,
        role_taxonomy_key=review_window.role_taxonomy_key,
        habit_pattern_key=review_window.habit_pattern_key,
        visible_limits=review_window.visible_limits,
    )


def _timeline_positive_behavior_claim(
    *,
    tenant_id: str,
    user_id: str,
    candidate: DerivedMatchCandidate,
    evidence_items: tuple[EvidenceItemRow, ...],
    selected_windows: tuple[ReviewWindowRow, ...],
    claim_order: int,
) -> TimelineCandidateClaim | None:
    cs_evidence = next(
        (
            evidence
            for evidence in evidence_items
            if evidence.payload.get("metric_type") == "cs_phase"
            and isinstance(evidence.payload.get("cs_at_10"), int)
            and cast(int, evidence.payload["cs_at_10"]) >= 70
        ),
        None,
    )
    if cs_evidence is None:
        participation_evidence = next(
            (
                evidence
                for evidence in evidence_items
                if evidence.payload.get("metric_type") == "objective_participation"
                and isinstance(evidence.payload.get("objective_participation_count"), int)
                and cast(int, evidence.payload["objective_participation_count"]) > 0
            ),
            None,
        )
        cs_evidence = participation_evidence
    if cs_evidence is None:
        return None

    review_window_id = selected_windows[0].id if selected_windows else "match_summary"
    role_context_source = selected_windows[0] if selected_windows else candidate.user_match_subject
    claim_id = normalized_row_id(
        "timeline-candidate-claim",
        candidate.user_match_subject.id,
        review_window_id,
        "positive_behavior",
        cs_evidence.id,
    )
    metric_type = str(cs_evidence.payload.get("metric_type"))
    return TimelineCandidateClaim(
        id=claim_id,
        tenant_id=tenant_id,
        user_id=user_id,
        riot_match_id=candidate.match.riot_match_id,
        user_match_subject_id=candidate.user_match_subject.id,
        review_window_id=review_window_id,
        claim_order=claim_order,
        claim_role="positive_behavior",
        claim_type=metric_type,
        claim_text=(
            "A conservative positive candidate is available from the Riot timeline: "
            f"{cs_evidence.summary}"
        ),
        support_label=cs_evidence.support_label,
        confidence=0.62,
        confidence_reason=(
            "The positive is limited to a measurable timeline/stat signal and avoids "
            "VOD-only interpretation."
        ),
        known=(cs_evidence.summary,),
        inferred=(
            "This is a repeatable baseline behavior worth preserving while fixing "
            "the primary issue.",
        ),
        unknown=(
            "The timeline does not show execution quality, lane state, spacing, "
            "camera attention, or intent.",
        ),
        repeatable_cue=(
            "Keep the measurable baseline steady while focusing on the primary "
            "reviewed-moment habit."
        ),
        data_limitations=(
            "This positive is conservative because no VOD is attached in Layer 2 P2a.",
        ),
        evidence_refs=(
            _timeline_candidate_claim_evidence_ref(
                claim_id=claim_id,
                tenant_id=tenant_id,
                user_id=user_id,
                evidence=cs_evidence,
                ref_role="primary",
            ),
        ),
        role=role_context_source.role,
        rank_band=role_context_source.rank_band,
        rank_context_source=role_context_source.rank_context_source,
        rank_tier=role_context_source.rank_tier,
        coaching_depth=role_context_source.coaching_depth,
        coaching_depth_profile=role_context_source.coaching_depth_profile,
        role_taxonomy_key=role_context_source.role_taxonomy_key,
        habit_pattern_key=role_context_source.habit_pattern_key,
        visible_limits=role_context_source.visible_limits,
    )


def _timeline_candidate_claim_evidence_ref(
    *,
    claim_id: str,
    tenant_id: str,
    user_id: str,
    evidence: EvidenceItemRow,
    ref_role: str,
) -> TimelineCandidateClaimEvidenceRef:
    return TimelineCandidateClaimEvidenceRef(
        id=normalized_row_id("timeline-candidate-claim-evidence-ref", claim_id, evidence.id),
        claim_id=claim_id,
        tenant_id=tenant_id,
        user_id=user_id,
        evidence_item_id=evidence.id,
        evidence_item_source_object_id=evidence.source_object_id,
        ref_role=ref_role,
        evidence_scope="riot_timeline",
        support_label=evidence.support_label,
        retrieval_allowed=evidence.retrieval_allowed,
        source_deleted_at=evidence.source_deleted_at,
        compatibility={
            "compatible": True,
            "support_label": evidence.support_label,
            "evidence_scope": "riot_timeline",
            "role": evidence.role,
            "rank_band": evidence.rank_band,
            "rank_context_source": evidence.rank_context_source,
            "rank_tier": evidence.rank_tier,
            "coaching_depth": evidence.coaching_depth,
            "role_taxonomy_key": evidence.role_taxonomy_key,
            "habit_pattern_key": evidence.habit_pattern_key,
            "visible_limits": list(evidence.visible_limits),
            "player_pov_required": False,
            "player_pov_available": False,
            "reason": "Riot timeline evidence can support timeline/stat candidate claims only.",
            "limitations": [
                "No VOD, player POV, camera, cursor, comms, wave-state, exact positioning, "
                "mechanics, or intent evidence is attached."
            ],
        },
    )


def _timeline_claim_quality_check(
    *,
    tenant_id: str,
    user_id: str,
    check_id: str,
    error_code: str,
    reason: str,
    gate_class: str = "claim_schema",
    claim_id: str | None = None,
    evidence_item_id: str | None = None,
    source_deleted_at: str | None = None,
) -> TimelineCandidateClaimQualityCheck:
    return TimelineCandidateClaimQualityCheck(
        id=normalized_row_id(
            "timeline-candidate-claim-quality-check",
            tenant_id,
            user_id,
            check_id,
            error_code,
            claim_id,
            evidence_item_id,
        ),
        tenant_id=tenant_id,
        user_id=user_id,
        check_id=check_id,
        gate_class=gate_class,
        status="blocked",
        error_code=error_code,
        reason=reason,
        blocking=True,
        downstream_publication_allowed=False,
        downstream_memory_allowed=False,
        downstream_chat_allowed=False,
        claim_id=claim_id,
        evidence_item_id=evidence_item_id,
        source_deleted_at=source_deleted_at,
    )


def _contains_live_advice_language(claim_text: str) -> bool:
    lowered = _normalized_claim_text(claim_text)
    forbidden_fragments = (
        " go dragon now ",
        " fight now ",
        " ward here now ",
        " enemy jungler is here ",
        " rotate now ",
    )
    return any(fragment in lowered for fragment in forbidden_fragments)


def _contains_alternate_mmr_language(claim_text: str) -> bool:
    lowered = _normalized_claim_text(claim_text)
    forbidden_fragments = (
        " your true mmr ",
        " hidden mmr ",
        " elo replacement ",
        " replacement elo ",
        " deserved rank ",
    )
    return any(fragment in lowered for fragment in forbidden_fragments)


def _contains_generic_coaching_prose(claim_text: str) -> bool:
    lowered = _normalized_claim_text(claim_text)
    generic_fragments = (
        " play better ",
        " improve your positioning ",
        " focus on fundamentals ",
        " just farm more ",
        " be more aggressive ",
    )
    return any(fragment in lowered for fragment in generic_fragments)


def _contains_role_or_rank_mismatch(claim_text: str) -> bool:
    lowered = _normalized_claim_text(claim_text)
    mismatched_fragments = (
        " top laner ",
        " jungler ",
        " jungle path ",
        " mid laner ",
        " support player ",
        " challenger lobby ",
        " bronze player ",
    )
    return any(fragment in lowered for fragment in mismatched_fragments)


def _timeline_only_unsupported_claim_categories(
    claim_text: str,
) -> tuple[tuple[str, str, str], ...]:
    lowered = _normalized_claim_text(claim_text)
    categories: list[tuple[str, str, str]] = []
    if any(
        fragment in lowered
        for fragment in (
            " wave state ",
            " wave was ",
            " minion wave ",
            " lane state ",
            " spacing ",
            " exact position ",
            " exact positioning ",
            " mechanics ",
            " mechanical execution ",
            " target selection ",
            " target choice ",
            " cooldown trading ",
            " cooldown trade ",
        )
    ):
        categories.append(
            (
                "T-L2-IT-006",
                "timeline_claim_requires_visual_evidence",
                (
                    "Timeline-only Coach Cards cannot assert wave state, spacing, exact "
                    "positioning, mechanics, target selection, or cooldown trading."
                ),
            )
        )
    if any(
        fragment in lowered
        for fragment in (
            " camera awareness ",
            " map awareness ",
            " screen attention ",
            " cursor ",
            " original ui ",
            " comms ",
            " voice comms ",
            " player intent ",
            " teammate intent ",
            " enemy intent ",
            " you intended ",
            " you were looking ",
            " you saw ",
            " did not see ",
            " didn't see ",
        )
    ):
        categories.append(
            (
                "T-L2-UX-031",
                "timeline_claim_requires_player_pov",
                (
                    "Camera, cursor, screen-attention, original UI, comms, and intent claims "
                    "require uploaded player-POV evidence or a future camera-state source."
                ),
            )
        )
    if any(
        fragment in lowered
        for fragment in (
            " hidden jungle pathing ",
            " enemy jungle pathing ",
            " enemy jungler pathing ",
            " jungler was pathing ",
            " fog of war ",
            " unseen enemy ",
            " hidden enemy ",
            " enemy was hiding ",
        )
    ):
        categories.append(
            (
                "T-L2-UX-082",
                "timeline_claim_hidden_information_text",
                "Timeline-only Coach Cards cannot assert hidden enemy information.",
            )
        )
    return tuple(categories)


def _normalized_claim_text(claim_text: str) -> str:
    lowered = f" {claim_text.lower()} "
    for punctuation in (".", ",", "!", "?", ";", ":", "(", ")", "[", "]", "{", "}", "'", '"'):
        lowered = lowered.replace(punctuation, " ")
    return lowered


def pick_compact_eligible_matches(
    *,
    tenant_id: str,
    user_id: str,
    candidates: tuple[DerivedMatchCandidate, ...],
    limit: int = 3,
) -> CompactEligibleMatchPickerResult:
    if limit < 1:
        raise RiotApiError("eligible match picker limit must be positive", status_code=422)

    picks: list[CompactEligibleMatchPick] = []
    rejected_match_ids: list[str] = []
    filter_decisions: list[RankedRoleMatchFilterDecision] = []

    for candidate in candidates:
        filter_decision = filter_ranked_role_match_candidate(
            tenant_id=tenant_id,
            user_id=user_id,
            candidate=candidate,
        )
        filter_decisions.append(filter_decision)
        if not filter_decision.eligible:
            rejected_match_ids.append(candidate.match.riot_match_id)
            continue

        candidate_windows = select_candidate_review_windows(candidate.derived_result.review_windows)
        if not candidate_windows:
            rejected_match_ids.append(candidate.match.riot_match_id)
            continue

        primary_window = sorted(
            candidate_windows,
            key=lambda window: (
                -REVIEW_WINDOW_SELECTION_WEIGHTS.get(window.window_type, 10),
                window.start_ms,
                window.id,
            ),
        )[0]
        subject_participant = _subject_participant(
            candidate.participants,
            candidate.user_match_subject.participant_id,
        )
        selection_score = REVIEW_WINDOW_SELECTION_WEIGHTS.get(primary_window.window_type, 10) + min(
            len(candidate_windows), 3
        )
        picks.append(
            CompactEligibleMatchPick(
                id=normalized_row_id(
                    "eligible-match-pick",
                    candidate.user_match_subject.id,
                    primary_window.id,
                    selection_score,
                ),
                tenant_id=tenant_id,
                user_id=user_id,
                riot_match_id=candidate.match.riot_match_id,
                user_match_subject_id=candidate.user_match_subject.id,
                champion_name=subject_participant.champion_name,
                queue_scope=candidate.match.queue_scope,
                ended_at=candidate.match.ended_at,
                primary_window_type=primary_window.window_type,
                primary_window_start_ms=primary_window.start_ms,
                primary_window_end_ms=primary_window.end_ms,
                primary_evidence_item_id=primary_window.primary_evidence_item_id,
                candidate_window_count=len(candidate_windows),
                selection_score=selection_score,
                selection_reason=(
                    f"{primary_window.window_type} is the highest-signal L1 review window "
                    f"for this ranked {filter_decision.subject_position.lower()} match."
                ),
                role=primary_window.role,
                rank_band=primary_window.rank_band,
                rank_context_source=primary_window.rank_context_source,
                rank_tier=primary_window.rank_tier,
                coaching_depth=primary_window.coaching_depth,
                role_taxonomy_key=primary_window.role_taxonomy_key,
                habit_pattern_key=primary_window.habit_pattern_key,
                visible_limits=primary_window.visible_limits,
            )
        )

    sorted_picks = tuple(
        sorted(
            picks,
            key=lambda pick: (
                -pick.selection_score,
                -(pick.primary_window_start_ms),
                pick.riot_match_id,
            ),
        )[:limit]
    )
    return CompactEligibleMatchPickerResult(
        status="picked",
        eligible_matches=sorted_picks,
        rejected_match_ids=tuple(rejected_match_ids),
        filter_decisions=tuple(filter_decisions),
    )


SUPPORTED_RANKED_ROLE_POSITIONS: Final[frozenset[str]] = frozenset(
    {"TOP", "JUNGLE", "MIDDLE", "BOTTOM", "UTILITY"}
)


def filter_ranked_role_match_candidate(
    *,
    tenant_id: str,
    user_id: str,
    candidate: DerivedMatchCandidate,
) -> RankedRoleMatchFilterDecision:
    _assert_candidate_scope(tenant_id=tenant_id, user_id=user_id, candidate=candidate)

    subject_participant = _subject_participant(
        candidate.participants,
        candidate.user_match_subject.participant_id,
    )
    subject_position = _ranked_subject_position(subject_participant)
    subject = candidate.user_match_subject
    if candidate.match.queue_scope not in {
        MatchQueueScope.RANKED_SOLO_DUO.value,
        MatchQueueScope.RANKED_FLEX.value,
    }:
        return RankedRoleMatchFilterDecision(
            riot_match_id=candidate.match.riot_match_id,
            tenant_id=tenant_id,
            user_id=user_id,
            eligible=False,
            reason_code="unsupported_queue",
            reason="Only ranked solo/duo and ranked flex matches enter the L1 role picker.",
            queue_scope=candidate.match.queue_scope,
            subject_position=subject_position,
            champion_name=subject_participant.champion_name,
            role=subject.role,
            rank_band=subject.rank_band,
            rank_context_source=subject.rank_context_source,
            rank_tier=subject.rank_tier,
            coaching_depth=subject.coaching_depth,
            role_taxonomy_key=subject.role_taxonomy_key,
            habit_pattern_key=subject.habit_pattern_key,
            visible_limits=subject.visible_limits,
        )

    if subject_position not in SUPPORTED_RANKED_ROLE_POSITIONS:
        return RankedRoleMatchFilterDecision(
            riot_match_id=candidate.match.riot_match_id,
            tenant_id=tenant_id,
            user_id=user_id,
            eligible=False,
            reason_code="unsupported_role_position",
            reason="The selected participant is not mapped to a supported ranked role.",
            queue_scope=candidate.match.queue_scope,
            subject_position=subject_position,
            champion_name=subject_participant.champion_name,
            role=subject.role,
            rank_band=subject.rank_band,
            rank_context_source=subject.rank_context_source,
            rank_tier=subject.rank_tier,
            coaching_depth=subject.coaching_depth,
            role_taxonomy_key=subject.role_taxonomy_key,
            habit_pattern_key=subject.habit_pattern_key,
            visible_limits=subject.visible_limits,
        )

    return RankedRoleMatchFilterDecision(
        riot_match_id=candidate.match.riot_match_id,
        tenant_id=tenant_id,
        user_id=user_id,
        eligible=True,
        reason_code="eligible_ranked_role",
        reason="Ranked subject role is eligible for the L1 reviewed-moment picker.",
        queue_scope=candidate.match.queue_scope,
        subject_position=subject_position,
        champion_name=subject_participant.champion_name,
        role=subject.role,
        rank_band=subject.rank_band,
        rank_context_source=subject.rank_context_source,
        rank_tier=subject.rank_tier,
        coaching_depth=subject.coaching_depth,
        role_taxonomy_key=subject.role_taxonomy_key,
        habit_pattern_key=subject.habit_pattern_key,
        visible_limits=subject.visible_limits,
    )


def _assert_candidate_scope(
    *,
    tenant_id: str,
    user_id: str,
    candidate: DerivedMatchCandidate,
) -> None:
    subject = candidate.user_match_subject
    if subject.tenant_id != tenant_id or subject.user_id != user_id:
        raise RiotApiError("eligible match candidate crossed tenant scope", status_code=403)

    scoped_rows = (
        *candidate.derived_result.derived_metrics,
        *candidate.derived_result.evidence_items,
        *candidate.derived_result.review_windows,
    )
    if any(row.tenant_id != tenant_id or row.user_id != user_id for row in scoped_rows):
        raise RiotApiError("eligible match candidate crossed tenant scope", status_code=403)


def _subject_participant(
    participants: tuple[NormalizedMatchParticipantRow, ...],
    participant_id: int,
) -> NormalizedMatchParticipantRow:
    subject_participant = next(
        (
            participant
            for participant in participants
            if participant.participant_id == participant_id
        ),
        None,
    )
    if subject_participant is None:
        raise RiotApiError("eligible match candidate is missing the subject participant")
    return subject_participant


def _ranked_subject_position(participant: NormalizedMatchParticipantRow) -> str:
    for position in (participant.team_position, participant.individual_position):
        normalized = position.strip().upper()
        if normalized in SUPPORTED_RANKED_ROLE_POSITIONS:
            return normalized
    return participant.team_position or participant.individual_position or "UNKNOWN"


def parse_retry_after_seconds(value: str | None) -> int:
    if value is None:
        return 1
    try:
        parsed_value = int(value.strip())
    except ValueError:
        return 1
    return max(parsed_value, 1)


def _riot_response_header(headers: Mapping[str, str], key: str) -> str | None:
    normalized_key = key.lower()
    for header_name, value in headers.items():
        if header_name.lower() == normalized_key:
            return value
    return None


def _riot_rate_limit_retry_plan(
    *,
    response: RiotJsonResponse,
    endpoint_family: str,
    platform_route: RiotPlatformRoute | None,
    regional_route: RiotRegionalRoute,
    request_url_family: str,
    idempotency_key: str,
) -> RiotRateLimitRetryPlan:
    return RiotRateLimitRetryPlan(
        endpoint_family=endpoint_family,
        platform_route=platform_route.value if platform_route is not None else None,
        regional_route=regional_route.value,
        request_url_family=request_url_family,
        retry_after_seconds=parse_retry_after_seconds(
            _riot_response_header(response.headers, "retry-after")
        ),
        rate_limit_type=_riot_response_header(response.headers, "x-rate-limit-type"),
        idempotency_key=idempotency_key,
    )


def import_match_list(
    *,
    tenant_id: str,
    user_id: str,
    puuid: str,
    platform_route: RiotPlatformRoute,
    settings: ApiSettings | None = None,
    transport: RiotAccountTransport | None = None,
    start: int = 0,
    count: int = 20,
    queue: int | None = 420,
    queue_type: str | None = None,
    timeout_seconds: float = 5.0,
) -> MatchListImportResult:
    if start < 0:
        raise RiotApiError("match list start must be non-negative", status_code=422)
    if count < 1 or count > 100:
        raise RiotApiError("match list count must be between 1 and 100", status_code=422)

    resolved_settings = settings if settings is not None else ApiSettings()
    riot_api_key = resolved_settings.riot_api_key
    if riot_api_key is None or not riot_api_key.strip():
        raise RiotApiError("Riot API key is not configured", status_code=503)

    regional_route = REGIONAL_ROUTE_BY_PLATFORM[platform_route]
    url = build_match_v5_match_ids_url(
        regional_route=regional_route,
        puuid=puuid,
        start=start,
        count=count,
        queue=queue,
        queue_type=queue_type,
    )
    idempotency_key = match_list_idempotency_key(
        tenant_id=tenant_id,
        user_id=user_id,
        puuid=puuid,
        regional_route=regional_route,
        start=start,
        count=count,
        queue=queue,
        queue_type=queue_type,
    )
    resolved_transport = transport if transport is not None else UrllibRiotAccountTransport()
    response = resolved_transport.get_json_response(
        url=url,
        headers={"X-Riot-Token": riot_api_key.strip()},
        timeout_seconds=timeout_seconds,
    )

    if response.status_code == 429:
        retry_plan = _riot_rate_limit_retry_plan(
            response=response,
            endpoint_family="match_list",
            platform_route=platform_route,
            regional_route=regional_route,
            request_url_family="match-v5:match-ids-by-puuid",
            idempotency_key=idempotency_key,
        )
        return MatchListImportResult(
            status="rate_limited",
            puuid=puuid,
            platform_route=platform_route.value,
            regional_route=regional_route.value,
            match_v5_url=url,
            idempotency_key=idempotency_key,
            imported_match_ids=(),
            duplicate_match_ids_suppressed=(),
            requested_count=count,
            start=start,
            retry_after_seconds=retry_plan.retry_after_seconds,
            rate_limit_type=retry_plan.rate_limit_type,
            rate_limit_retry_plan=retry_plan,
        )
    if response.status_code >= 400:
        raise RiotApiError("Riot match list import failed", status_code=response.status_code)
    raw_payload: object = response.payload
    if not isinstance(raw_payload, list):
        raise RiotApiError("Riot match list import returned an invalid payload")

    payload_items = cast(list[object], raw_payload)
    imported_match_ids: list[str] = []
    duplicate_match_ids: list[str] = []
    seen_match_ids: set[str] = set()
    for match_id in payload_items:
        if not isinstance(match_id, str) or not match_id.strip():
            raise RiotApiError("Riot match list import returned an invalid match id")
        normalized_match_id = match_id.strip()
        if normalized_match_id in seen_match_ids:
            duplicate_match_ids.append(normalized_match_id)
            continue
        seen_match_ids.add(normalized_match_id)
        imported_match_ids.append(normalized_match_id)

    return MatchListImportResult(
        status="imported",
        puuid=puuid,
        platform_route=platform_route.value,
        regional_route=regional_route.value,
        match_v5_url=url,
        idempotency_key=idempotency_key,
        imported_match_ids=tuple(imported_match_ids),
        duplicate_match_ids_suppressed=tuple(duplicate_match_ids),
        requested_count=count,
        start=start,
        retry_after_seconds=None,
        rate_limit_type=None,
    )


def import_match_detail_and_timeline(
    *,
    tenant_id: str,
    user_id: str,
    source_session_id: str,
    riot_match_id: str,
    platform_route: RiotPlatformRoute,
    settings: ApiSettings | None = None,
    transport: RiotAccountTransport | None = None,
    timeout_seconds: float = 5.0,
    fetched_at: datetime | None = None,
) -> MatchDetailTimelineImportResult:
    if not source_session_id.strip():
        raise RiotApiError("source session id is required", status_code=422)
    if not riot_match_id.strip():
        raise RiotApiError("Riot match id is required", status_code=422)

    resolved_settings = settings if settings is not None else ApiSettings()
    riot_api_key = resolved_settings.riot_api_key
    if riot_api_key is None or not riot_api_key.strip():
        raise RiotApiError("Riot API key is not configured", status_code=503)

    regional_route = REGIONAL_ROUTE_BY_PLATFORM[platform_route]
    match_detail_url = build_match_v5_match_detail_url(
        regional_route=regional_route,
        riot_match_id=riot_match_id,
    )
    match_timeline_url = build_match_v5_match_timeline_url(
        regional_route=regional_route,
        riot_match_id=riot_match_id,
    )
    resolved_transport = transport if transport is not None else UrllibRiotAccountTransport()
    headers = {"X-Riot-Token": riot_api_key.strip()}
    detail_response = resolved_transport.get_json_response(
        url=match_detail_url,
        headers=headers,
        timeout_seconds=timeout_seconds,
    )
    if detail_response.status_code == 429:
        raise RiotRateLimitedError(
            _riot_rate_limit_retry_plan(
                response=detail_response,
                endpoint_family="match_detail",
                platform_route=platform_route,
                regional_route=regional_route,
                request_url_family="match-v5:match-detail",
                idempotency_key=raw_snapshot_idempotency_key(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    source_session_id=source_session_id,
                    riot_match_id=riot_match_id,
                    snapshot_type=RiotRawSnapshotType.MATCH_DETAIL,
                ),
            )
        )
    if detail_response.status_code >= 400:
        raise RiotApiError(
            "Riot match detail import failed",
            status_code=detail_response.status_code,
        )
    detail_payload_object: object = detail_response.payload
    if not isinstance(detail_payload_object, Mapping):
        raise RiotApiError("Riot match detail import returned an invalid payload")

    timeline_response = resolved_transport.get_json_response(
        url=match_timeline_url,
        headers=headers,
        timeout_seconds=timeout_seconds,
    )
    if timeline_response.status_code == 429:
        raise RiotRateLimitedError(
            _riot_rate_limit_retry_plan(
                response=timeline_response,
                endpoint_family="match_timeline",
                platform_route=platform_route,
                regional_route=regional_route,
                request_url_family="match-v5:match-timeline",
                idempotency_key=raw_snapshot_idempotency_key(
                    tenant_id=tenant_id,
                    user_id=user_id,
                    source_session_id=source_session_id,
                    riot_match_id=riot_match_id,
                    snapshot_type=RiotRawSnapshotType.MATCH_TIMELINE,
                ),
            )
        )
    if timeline_response.status_code >= 400:
        raise RiotApiError(
            "Riot match timeline import failed",
            status_code=timeline_response.status_code,
        )
    timeline_payload_object: object = timeline_response.payload
    if not isinstance(timeline_payload_object, Mapping):
        raise RiotApiError("Riot match timeline import returned an invalid payload")

    detail_payload = cast(Mapping[str, object], detail_payload_object)
    timeline_payload = cast(Mapping[str, object], timeline_payload_object)
    resolved_fetched_at = fetched_at if fetched_at is not None else datetime.now(UTC)
    detail_snapshot = build_riot_raw_snapshot(
        tenant_id=tenant_id,
        user_id=user_id,
        source_session_id=source_session_id,
        riot_match_id=riot_match_id,
        platform_route=platform_route,
        regional_route=regional_route,
        snapshot_type=RiotRawSnapshotType.MATCH_DETAIL,
        payload=detail_payload,
        fetched_at=resolved_fetched_at,
    )
    timeline_snapshot = build_riot_raw_snapshot(
        tenant_id=tenant_id,
        user_id=user_id,
        source_session_id=source_session_id,
        riot_match_id=riot_match_id,
        platform_route=platform_route,
        regional_route=regional_route,
        snapshot_type=RiotRawSnapshotType.MATCH_TIMELINE,
        payload=timeline_payload,
        fetched_at=resolved_fetched_at,
    )

    return MatchDetailTimelineImportResult(
        status="snapshots_stored",
        riot_match_id=riot_match_id,
        platform_route=platform_route.value,
        regional_route=regional_route.value,
        source_session_id=source_session_id,
        match_detail_url=match_detail_url,
        match_timeline_url=match_timeline_url,
        match_detail_snapshot=detail_snapshot,
        match_timeline_snapshot=timeline_snapshot,
    )


@dataclass(frozen=True, slots=True)
class RankedMatchSummary:
    """Picker-grade summary of one ranked match for one subject: enough to
    choose a game to review, without importing the (heavy) timeline."""

    riot_match_id: str
    queue_id: int | None
    champion: str
    team_position: str
    win: bool | None
    duration_seconds: int | None
    game_creation_ms: int | None
    kills: int | None
    deaths: int | None
    assists: int | None
    cs: int | None

    def as_dict(self) -> dict[str, object]:
        return {
            "riot_match_id": self.riot_match_id,
            "queue_id": self.queue_id,
            "champion": self.champion,
            "team_position": self.team_position,
            "win": self.win,
            "duration_seconds": self.duration_seconds,
            "game_creation_ms": self.game_creation_ms,
            "kills": self.kills,
            "deaths": self.deaths,
            "assists": self.assists,
            "cs": self.cs,
        }


@dataclass(frozen=True, slots=True)
class RankedMatchSummariesResult:
    status: str
    puuid: str
    platform_route: str
    regional_route: str
    requested_count: int
    matches: tuple[RankedMatchSummary, ...]
    retry_after_seconds: int | None = None

    def as_dict(self) -> dict[str, object]:
        return {
            "status": self.status,
            "puuid": self.puuid,
            "platform_route": self.platform_route,
            "regional_route": self.regional_route,
            "requested_count": self.requested_count,
            "matches": [summary.as_dict() for summary in self.matches],
            "retry_after_seconds": self.retry_after_seconds,
        }


# Finished match details are immutable, so summaries cache indefinitely per
# (match, subject); the cap only bounds memory for long-lived processes.
_RANKED_MATCH_SUMMARY_CACHE_MAX_ENTRIES: Final[int] = 512
_ranked_match_summary_cache: dict[tuple[str, str], RankedMatchSummary] = {}


def clear_ranked_match_summary_cache() -> None:
    _ranked_match_summary_cache.clear()


def _ranked_match_summary_from_detail(
    *,
    riot_match_id: str,
    detail_payload: Mapping[str, object],
    puuid: str,
) -> RankedMatchSummary:
    info_object = detail_payload.get("info")
    info: Mapping[str, object] = info_object if isinstance(info_object, Mapping) else {}
    participants_object = info.get("participants")
    participants = participants_object if isinstance(participants_object, list) else []
    subject: Mapping[str, object] = {}
    for raw_participant in participants:
        if isinstance(raw_participant, Mapping) and raw_participant.get("puuid") == puuid:
            subject = raw_participant
            break
    queue_id = info.get("queueId")
    duration = info.get("gameDuration")
    game_creation = info.get("gameCreation")
    win = subject.get("win")
    kills = subject.get("kills")
    deaths = subject.get("deaths")
    assists = subject.get("assists")
    lane_cs = subject.get("totalMinionsKilled")
    jungle_cs = subject.get("neutralMinionsKilled")
    cs: int | None = None
    if isinstance(lane_cs, int) or isinstance(jungle_cs, int):
        cs = (lane_cs if isinstance(lane_cs, int) else 0) + (
            jungle_cs if isinstance(jungle_cs, int) else 0
        )
    return RankedMatchSummary(
        riot_match_id=riot_match_id,
        queue_id=queue_id if isinstance(queue_id, int) else None,
        champion=str(subject.get("championName") or "Unknown"),
        team_position=str(subject.get("teamPosition") or ""),
        win=win if isinstance(win, bool) else None,
        duration_seconds=duration if isinstance(duration, int) else None,
        game_creation_ms=game_creation if isinstance(game_creation, int) else None,
        kills=kills if isinstance(kills, int) else None,
        deaths=deaths if isinstance(deaths, int) else None,
        assists=assists if isinstance(assists, int) else None,
        cs=cs,
    )


def import_ranked_match_summaries(
    *,
    tenant_id: str,
    user_id: str,
    puuid: str,
    platform_route: RiotPlatformRoute,
    settings: ApiSettings | None = None,
    transport: RiotAccountTransport | None = None,
    count: int = 20,
    timeout_seconds: float = 5.0,
) -> RankedMatchSummariesResult:
    """List the subject's recent ranked matches (Solo/Duo + Flex) and return
    picker summaries from match details only — no timeline imports.

    On a mid-run rate limit the summaries collected so far are returned with
    status "rate_limited" so the picker can degrade to a shorter list instead
    of failing outright.
    """

    list_result = import_match_list(
        tenant_id=tenant_id,
        user_id=user_id,
        puuid=puuid,
        platform_route=platform_route,
        settings=settings,
        transport=transport,
        start=0,
        count=count,
        queue=None,
        queue_type="ranked",
        timeout_seconds=timeout_seconds,
    )
    regional_route = REGIONAL_ROUTE_BY_PLATFORM[platform_route]
    if list_result.status == "rate_limited":
        return RankedMatchSummariesResult(
            status="rate_limited",
            puuid=puuid,
            platform_route=platform_route.value,
            regional_route=regional_route.value,
            requested_count=count,
            matches=(),
            retry_after_seconds=list_result.retry_after_seconds,
        )

    resolved_settings = settings if settings is not None else ApiSettings()
    riot_api_key = resolved_settings.riot_api_key
    if riot_api_key is None or not riot_api_key.strip():
        raise RiotApiError("Riot API key is not configured", status_code=503)
    resolved_transport = transport if transport is not None else UrllibRiotAccountTransport()
    headers = {"X-Riot-Token": riot_api_key.strip()}

    summaries: list[RankedMatchSummary] = []
    for riot_match_id in list_result.imported_match_ids:
        cache_key = (riot_match_id, puuid)
        cached = _ranked_match_summary_cache.get(cache_key)
        if cached is not None:
            summaries.append(cached)
            continue
        detail_url = build_match_v5_match_detail_url(
            regional_route=regional_route,
            riot_match_id=riot_match_id,
        )
        response = resolved_transport.get_json_response(
            url=detail_url,
            headers=headers,
            timeout_seconds=timeout_seconds,
        )
        if response.status_code == 429:
            retry_plan = _riot_rate_limit_retry_plan(
                response=response,
                endpoint_family="match_detail",
                platform_route=platform_route,
                regional_route=regional_route,
                request_url_family="match-v5:match-detail",
                idempotency_key=sha256(
                    f"ranked-summaries|{tenant_id}|{user_id}|{riot_match_id}".encode()
                ).hexdigest(),
            )
            return RankedMatchSummariesResult(
                status="rate_limited",
                puuid=puuid,
                platform_route=platform_route.value,
                regional_route=regional_route.value,
                requested_count=count,
                matches=tuple(summaries),
                retry_after_seconds=retry_plan.retry_after_seconds,
            )
        if response.status_code >= 400:
            raise RiotApiError(
                "Riot ranked match summary import failed",
                status_code=response.status_code,
            )
        payload_object: object = response.payload
        if not isinstance(payload_object, Mapping):
            raise RiotApiError("Riot ranked match summary import returned an invalid payload")
        summary = _ranked_match_summary_from_detail(
            riot_match_id=riot_match_id,
            detail_payload=cast(Mapping[str, object], payload_object),
            puuid=puuid,
        )
        if len(_ranked_match_summary_cache) >= _RANKED_MATCH_SUMMARY_CACHE_MAX_ENTRIES:
            _ranked_match_summary_cache.clear()
        _ranked_match_summary_cache[cache_key] = summary
        summaries.append(summary)

    return RankedMatchSummariesResult(
        status="summaries_imported",
        puuid=puuid,
        platform_route=platform_route.value,
        regional_route=regional_route.value,
        requested_count=count,
        matches=tuple(summaries),
    )


def build_account_v1_riot_id_url(
    *,
    regional_route: RiotRegionalRoute,
    game_name: str,
    tag_line: str,
) -> str:
    encoded_game_name = quote(game_name.strip(), safe="")
    encoded_tag_line = quote(tag_line.strip(), safe="")
    return (
        f"https://{regional_route.value}.api.riotgames.com"
        f"/riot/account/v1/accounts/by-riot-id/{encoded_game_name}/{encoded_tag_line}"
    )


def resolve_riot_id_to_puuid(
    *,
    game_name: str,
    tag_line: str,
    platform_route: RiotPlatformRoute,
    settings: ApiSettings | None = None,
    transport: RiotAccountTransport | None = None,
    timeout_seconds: float = 5.0,
) -> PuuidResolution:
    resolved_settings = settings if settings is not None else ApiSettings()
    riot_api_key = resolved_settings.riot_api_key
    if riot_api_key is None or not riot_api_key.strip():
        raise RiotApiError("Riot API key is not configured", status_code=503)

    regional_route = REGIONAL_ROUTE_BY_PLATFORM[platform_route]
    url = build_account_v1_riot_id_url(
        regional_route=regional_route,
        game_name=game_name,
        tag_line=tag_line,
    )
    resolved_transport = transport if transport is not None else UrllibRiotAccountTransport()
    account_response = resolved_transport.get_json_response(
        url=url,
        headers={"X-Riot-Token": riot_api_key.strip()},
        timeout_seconds=timeout_seconds,
    )
    if account_response.status_code == 429:
        raise RiotRateLimitedError(
            _riot_rate_limit_retry_plan(
                response=account_response,
                endpoint_family="account_lookup",
                platform_route=platform_route,
                regional_route=regional_route,
                request_url_family="account-v1:accounts-by-riot-id",
                idempotency_key=account_lookup_idempotency_key(
                    game_name=game_name,
                    tag_line=tag_line,
                    regional_route=regional_route,
                ),
            )
        )
    if account_response.status_code >= 400:
        raise RiotApiError("Riot account lookup failed", status_code=account_response.status_code)
    payload_object: object = account_response.payload
    if not isinstance(payload_object, Mapping):
        raise RiotApiError("Riot account lookup returned an invalid payload")
    payload = cast(Mapping[str, object], payload_object)
    puuid = payload.get("puuid")
    resolved_game_name = payload.get("gameName", game_name.strip())
    resolved_tag_line = payload.get("tagLine", tag_line.strip())
    if not isinstance(puuid, str) or not puuid.strip():
        raise RiotApiError("Riot account lookup did not return a PUUID")
    if not isinstance(resolved_game_name, str) or not resolved_game_name.strip():
        raise RiotApiError("Riot account lookup returned an invalid gameName")
    if not isinstance(resolved_tag_line, str) or not resolved_tag_line.strip():
        raise RiotApiError("Riot account lookup returned an invalid tagLine")

    policy = ManualPreviewPolicy()
    tables = RiotAccountOwnershipTables()
    return PuuidResolution(
        requested_riot_id=f"{game_name.strip()}#{tag_line.strip()}",
        puuid=puuid,
        game_name=resolved_game_name,
        tag_line=resolved_tag_line,
        platform_route=platform_route.value,
        regional_route=regional_route.value,
        account_v1_url=url,
        verification_level=policy.verification_level,
        subject_label=policy.subject_label,
        profile_table=tables.profile_table,
        account_link_table=tables.account_link_table,
        ownership_claim_allowed=False,
        durable_features_allowed=policy.durable_features_allowed,
        memory_promotion_allowed=policy.memory_promotion_allowed,
        private_chat_allowed=policy.private_chat_allowed,
        paid_history_allowed=policy.paid_history_allowed,
        shareable_profile_allowed=policy.shareable_profile_allowed,
        vod_account_link_allowed=policy.vod_account_link_allowed,
    )


RANKED_SOLO_QUEUE_TYPE: Final[str] = "RANKED_SOLO_5x5"
RANKED_FLEX_QUEUE_TYPE: Final[str] = "RANKED_FLEX_SR"
UNRANKED_RANK_VISIBLE_LIMIT: Final[str] = (
    "No current ranked solo/duo or flex entry was found for this account; coaching uses "
    "conservative Gold-Platinum-Emerald depth and must not infer exact rank."
)
FLEX_ONLY_RANK_VISIBLE_LIMIT: Final[str] = (
    "Rank tier comes from the ranked flex queue because no solo/duo entry was found; "
    "solo-queue depth may differ."
)


@dataclass(frozen=True, slots=True)
class VerifiedRankContext:
    puuid: str
    platform_route: str
    league_v4_url_family: str
    queue_type: str | None
    rank_tier: str | None
    rank_division: str | None
    league_points: int | None
    wins: int | None
    losses: int | None
    rank_band: str
    rank_context_source: str
    coaching_depth: str
    visible_limits: tuple[str, ...]

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def build_league_v4_entries_by_puuid_url(
    *,
    platform_route: RiotPlatformRoute,
    puuid: str,
) -> str:
    encoded_puuid = quote(puuid.strip(), safe="")
    return (
        f"https://{platform_route.value}.api.riotgames.com"
        f"/lol/league/v4/entries/by-puuid/{encoded_puuid}"
    )


def _ranked_entry_by_queue_type(
    entries: Sequence[Mapping[str, object]],
    queue_type: str,
) -> Mapping[str, object] | None:
    for entry in entries:
        if entry.get("queueType") == queue_type:
            return entry
    return None


def _unknown_verified_rank_context(
    *,
    puuid: str,
    platform_route: RiotPlatformRoute,
    extra_limits: tuple[str, ...] = (),
) -> VerifiedRankContext:
    return VerifiedRankContext(
        puuid=puuid,
        platform_route=platform_route.value,
        league_v4_url_family="league-v4:entries-by-puuid",
        queue_type=None,
        rank_tier=None,
        rank_division=None,
        league_points=None,
        wins=None,
        losses=None,
        rank_band=DEFAULT_RANK_BAND,
        rank_context_source="unknown",
        coaching_depth=DEFAULT_COACHING_DEPTH,
        visible_limits=tuple(
            dict.fromkeys((UNRANKED_RANK_VISIBLE_LIMIT, UNKNOWN_RANK_VISIBLE_LIMIT, *extra_limits))
        ),
    )


def fetch_verified_rank_context(
    *,
    puuid: str,
    platform_route: RiotPlatformRoute,
    settings: ApiSettings | None = None,
    transport: RiotAccountTransport | None = None,
    timeout_seconds: float = 5.0,
) -> VerifiedRankContext:
    if not puuid.strip():
        raise RiotApiError("verified rank context requires a puuid", status_code=422)
    resolved_settings = settings if settings is not None else ApiSettings()
    riot_api_key = resolved_settings.riot_api_key
    if riot_api_key is None or not riot_api_key.strip():
        raise RiotApiError("Riot API key is not configured", status_code=503)

    regional_route = REGIONAL_ROUTE_BY_PLATFORM[platform_route]
    url = build_league_v4_entries_by_puuid_url(platform_route=platform_route, puuid=puuid)
    resolved_transport = transport if transport is not None else UrllibRiotAccountTransport()
    response = resolved_transport.get_json_response(
        url=url,
        headers={"X-Riot-Token": riot_api_key.strip()},
        timeout_seconds=timeout_seconds,
    )
    if response.status_code == 429:
        raise RiotRateLimitedError(
            _riot_rate_limit_retry_plan(
                response=response,
                endpoint_family="league_entries",
                platform_route=platform_route,
                regional_route=regional_route,
                request_url_family="league-v4:entries-by-puuid",
                idempotency_key=league_entries_idempotency_key(
                    puuid=puuid,
                    platform_route=platform_route,
                ),
            )
        )
    if response.status_code == 404:
        return _unknown_verified_rank_context(puuid=puuid, platform_route=platform_route)
    if response.status_code >= 400:
        raise RiotApiError("Riot league entries lookup failed", status_code=response.status_code)
    payload_object: object = response.payload
    if payload_object is None:
        return _unknown_verified_rank_context(puuid=puuid, platform_route=platform_route)
    if not isinstance(payload_object, Sequence) or isinstance(payload_object, (str, bytes)):
        raise RiotApiError("Riot league entries lookup returned an invalid payload")
    entries = tuple(
        cast(Mapping[str, object], entry)
        for entry in cast(Sequence[object], payload_object)
        if isinstance(entry, Mapping)
    )
    selected_queue_type = RANKED_SOLO_QUEUE_TYPE
    entry = _ranked_entry_by_queue_type(entries, RANKED_SOLO_QUEUE_TYPE)
    flex_fallback = False
    if entry is None:
        entry = _ranked_entry_by_queue_type(entries, RANKED_FLEX_QUEUE_TYPE)
        selected_queue_type = RANKED_FLEX_QUEUE_TYPE
        flex_fallback = entry is not None
    if entry is None:
        return _unknown_verified_rank_context(puuid=puuid, platform_route=platform_route)

    tier_value = entry.get("tier")
    if not isinstance(tier_value, str) or not tier_value.strip():
        return _unknown_verified_rank_context(puuid=puuid, platform_route=platform_route)
    try:
        normalized_tier = _normalized_rank_tier(tier_value)
    except RiotApiError:
        normalized_tier = None
    if normalized_tier is None:
        return _unknown_verified_rank_context(puuid=puuid, platform_route=platform_route)
    rank_band = _rank_band_for_rank_tier(normalized_tier)
    depth_profile = COACHING_DEPTH_PROFILES[rank_band]
    division_value = entry.get("rank")
    league_points_value = entry.get("leaguePoints")
    wins_value = entry.get("wins")
    losses_value = entry.get("losses")
    visible_limits: tuple[str, ...] = (FLEX_ONLY_RANK_VISIBLE_LIMIT,) if flex_fallback else ()
    return VerifiedRankContext(
        puuid=puuid,
        platform_route=platform_route.value,
        league_v4_url_family="league-v4:entries-by-puuid",
        queue_type=selected_queue_type,
        rank_tier=normalized_tier,
        rank_division=division_value if isinstance(division_value, str) else None,
        league_points=league_points_value if isinstance(league_points_value, int) else None,
        wins=wins_value if isinstance(wins_value, int) else None,
        losses=losses_value if isinstance(losses_value, int) else None,
        rank_band=rank_band,
        rank_context_source="verified_riot_ranked_tier",
        coaching_depth=str(depth_profile["profile_key"]),
        visible_limits=visible_limits,
    )


def build_manual_lookup_preview(
    *,
    manual_lookup_session_id: str,
    game_name: str,
    tag_line: str,
    platform_route: RiotPlatformRoute,
    requested_at: datetime | None = None,
) -> ManualLookupPreview:
    timestamp = requested_at if requested_at is not None else datetime.now(UTC)
    regional_route = REGIONAL_ROUTE_BY_PLATFORM[platform_route]
    policy = ManualPreviewPolicy()
    return ManualLookupPreview(
        manual_lookup_session_id=manual_lookup_session_id,
        flow_label="Manual Riot ID lookup preview",
        preview_label="Unverified preview",
        requested_riot_id=f"{game_name.strip()}#{tag_line.strip()}",
        platform_route=platform_route.value,
        regional_route=regional_route.value,
        verification_level=policy.verification_level,
        subject_label=policy.subject_label,
        retention_expires_at=(timestamp + timedelta(hours=24)).isoformat(),
        durable_features_allowed=policy.durable_features_allowed,
        ownership_claim_allowed=False,
        public_custom_match_history_visible=False,
        custom_match_history_opt_in_required=True,
        memory_promotion_allowed=policy.memory_promotion_allowed,
        private_chat_allowed=policy.private_chat_allowed,
        paid_history_allowed=policy.paid_history_allowed,
        shareable_profile_allowed=policy.shareable_profile_allowed,
        vod_account_link_allowed=policy.vod_account_link_allowed,
    )


def riot_api_key_configured(settings: ApiSettings | None = None) -> bool:
    resolved_settings = settings if settings is not None else ApiSettings()
    return bool(resolved_settings.riot_api_key and resolved_settings.riot_api_key.strip())


def riot_route_contract() -> dict[str, object]:
    return {
        "platform_routes": tuple(route.value for route in RiotPlatformRoute),
        "regional_routes": tuple(route.value for route in RiotRegionalRoute),
        "regional_route_by_platform": {
            platform.value: regional.value
            for platform, regional in REGIONAL_ROUTE_BY_PLATFORM.items()
        },
    }


def l1_riot_readiness(settings: ApiSettings | None = None) -> dict[str, object]:
    return {
        "layer": "L1",
        "post_game_only": True,
        "riot_api_key_configured": riot_api_key_configured(settings),
        "riot_api_key_exposed": False,
        "routes": riot_route_contract(),
        "manual_preview_policy": ManualPreviewPolicy().as_dict(),
        "account_ownership_tables": RiotAccountOwnershipTables().as_dict(),
        "user_match_subject_policies": {
            verification_level.value: build_user_match_subject_policy(verification_level).as_dict()
            for verification_level in RiotVerificationLevel
        },
        "forbidden_manual_preview_surfaces": (
            "durable_mistake_memory",
            "private_coach_chat",
            "paid_account_history",
            "vod_to_account_ownership",
            "shareable_long_term_profile",
        ),
        "manual_preview_durable_feature_gate": {
            "blocked_surfaces": tuple(
                surface.value for surface in ManualPreviewDurableFeatureSurface
            ),
            "l4_blocked_surfaces": tuple(
                surface.value for surface in L4_MANUAL_PREVIEW_DURABLE_FEATURE_SURFACES
            ),
            "reason_code": "manual_preview_not_durable",
            "no_durable_row_written": True,
        },
        "saved_profile_account_link_gate": {
            "required_verification_levels": (
                RiotVerificationLevel.RSO_VERIFIED.value,
                RiotVerificationLevel.APPROVED_VERIFIED.value,
            ),
            "requires_riot_account_profile_id": True,
            "requires_user_riot_account_link_id": True,
            "manual_preview_reason_code": "manual_preview_not_saved_profile_eligible",
            "missing_link_reason_code": "missing_verified_account_link",
        },
        "l1_evidence_scope_boundary": {
            "allowed_scopes": (
                L1EvidenceScope.RIOT_MATCH_DETAIL.value,
                L1EvidenceScope.RIOT_TIMELINE.value,
            ),
            "blocked_scopes": (
                L1EvidenceScope.REPLAY_WORLD_VOD.value,
                L1EvidenceScope.UPLOADED_PLAYER_POV_VOD.value,
            ),
            "replay_world_player_pov_reason_code": "replay_world_vod_not_player_pov",
        },
        "import_qa_gate": l1_import_qa_gate(),
        "future_surfaces_enabled": (),
    }


def l1_import_qa_gate() -> dict[str, object]:
    return {
        "layer": "L1",
        "status": "ready_for_import_qa",
        "post_game_only": True,
        "vertical_goal": "import ranked matches and identify role-specific review windows",
        "required_gate_ids": (
            "T-L1-UX-016",
            "T-L1-E2E-001",
            *L1_COMPLIANCE_GATE_IDS,
            *L1_PERFORMANCE_GATE_IDS,
        ),
        "compliance_gate_ids": L1_COMPLIANCE_GATE_IDS,
        "performance_gate_ids": L1_PERFORMANCE_GATE_IDS,
        "hard_blocks": {
            "live_coaching": "blocked_before_model_or_report_generation",
            "client_side_riot_keys": "backend_settings_only",
            "cross_tenant_candidates": "service_layer_403",
            "deleted_source_retrieval": "source_lifecycle_synchronous_disablement",
            "manual_preview_durable_features": "manual_preview_not_durable",
            "active_match_generation": "active_match_lockout",
            "unsupported_evidence_spine": "no_l1_claim_publication",
            "legacy_support_labels": "canonical_labels_only",
            "quality_gate_publication": "no_l1_publication_surface",
            "replay_world_player_pov": "replay_world_vod_not_player_pov",
        },
        "performance_contract": {
            "match_list_count_min": 1,
            "match_list_count_max": 100,
            "retry_after_header_respected": True,
            "rate_limit_types_preserved": True,
            "idempotency_scope": "tenant_user_puuid_route_start_count_queue",
            "ranked_role_filter_before_selection": True,
            "candidate_selector_order": "deterministic_weighted",
        },
        "claims_generated": False,
        "report_generation_started": False,
        "future_surfaces_enabled": (),
    }
