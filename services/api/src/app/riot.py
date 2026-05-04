import json
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from hashlib import sha256
from http.client import HTTPException as HttpClientException
from http.client import HTTPSConnection
from typing import Protocol, cast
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


class RiotApiError(RuntimeError):
    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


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

        try:
            payload: object = json.loads(raw_payload) if raw_payload else None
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
    post_game_only: bool = True
    durable_snapshots_written: bool = False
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


def build_match_v5_match_ids_url(
    *,
    regional_route: RiotRegionalRoute,
    puuid: str,
    start: int = 0,
    count: int = 20,
    queue: int | None = 420,
) -> str:
    query: dict[str, int] = {"start": start, "count": count}
    if queue is not None:
        query["queue"] = queue
    return (
        f"https://{regional_route.value}.api.riotgames.com"
        f"/lol/match/v5/matches/by-puuid/{quote(puuid.strip(), safe='')}/ids"
        f"?{urlencode(query)}"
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
) -> str:
    queue_value = "all" if queue is None else str(queue)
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
        )
    )
    return sha256(raw_key.encode("utf-8")).hexdigest()


def parse_retry_after_seconds(value: str | None) -> int:
    if value is None:
        return 1
    try:
        parsed_value = int(value.strip())
    except ValueError:
        return 1
    return max(parsed_value, 1)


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
    )
    idempotency_key = match_list_idempotency_key(
        tenant_id=tenant_id,
        user_id=user_id,
        puuid=puuid,
        regional_route=regional_route,
        start=start,
        count=count,
        queue=queue,
    )
    resolved_transport = transport if transport is not None else UrllibRiotAccountTransport()
    response = resolved_transport.get_json_response(
        url=url,
        headers={"X-Riot-Token": riot_api_key.strip()},
        timeout_seconds=timeout_seconds,
    )

    if response.status_code == 429:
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
            retry_after_seconds=parse_retry_after_seconds(response.headers.get("retry-after")),
            rate_limit_type=response.headers.get("x-rate-limit-type"),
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
    payload = resolved_transport.get_json(
        url=url,
        headers={"X-Riot-Token": riot_api_key.strip()},
        timeout_seconds=timeout_seconds,
    )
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
        "future_surfaces_enabled": (),
    }
