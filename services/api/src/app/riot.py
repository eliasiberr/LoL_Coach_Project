from dataclasses import asdict, dataclass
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
        "forbidden_manual_preview_surfaces": (
            "durable_mistake_memory",
            "private_coach_chat",
            "paid_account_history",
            "vod_to_account_ownership",
            "shareable_long_term_profile",
        ),
        "future_surfaces_enabled": (),
    }
