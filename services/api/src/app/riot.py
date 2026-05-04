from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum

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
