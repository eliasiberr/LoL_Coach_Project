import json
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from http.client import HTTPException as HttpClientException
from http.client import HTTPSConnection
from typing import Protocol, cast
from urllib.parse import quote, urlsplit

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
    def get_json(
        self,
        *,
        url: str,
        headers: Mapping[str, str],
        timeout_seconds: float,
    ) -> Mapping[str, object]: ...


class UrllibRiotAccountTransport:
    def get_json(
        self,
        *,
        url: str,
        headers: Mapping[str, str],
        timeout_seconds: float,
    ) -> Mapping[str, object]:
        parsed_url = urlsplit(url)
        if parsed_url.scheme != "https" or parsed_url.hostname is None:
            raise RiotApiError("Riot account lookup URL must use HTTPS")
        if not parsed_url.hostname.endswith(".api.riotgames.com"):
            raise RiotApiError("Riot account lookup URL host is not allowed")

        connection = HTTPSConnection(parsed_url.hostname, timeout=timeout_seconds)
        try:
            connection.request("GET", parsed_url.path, headers=dict(headers))
            response = connection.getresponse()
            raw_payload = response.read().decode("utf-8")
        except (OSError, HttpClientException) as exc:
            raise RiotApiError("Riot account lookup could not be completed") from exc
        finally:
            connection.close()

        if response.status >= 400:
            raise RiotApiError("Riot account lookup failed", status_code=response.status)
        try:
            payload = json.loads(raw_payload)
        except json.JSONDecodeError as exc:
            raise RiotApiError("Riot account lookup returned invalid JSON") from exc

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
