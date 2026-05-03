from fastapi import FastAPI

from app.settings import ApiSettings

app = FastAPI(
    title="AI LoL Coach API",
    summary="Post-game reviewed moment coaching API shell.",
    version="0.1.0",
)


@app.get("/health", tags=["ops"])
def health() -> dict[str, object]:
    settings = ApiSettings()
    return {
        "status": "ok",
        "service": "api",
        "layer": "L0",
        "dependencies": {
            "database_url_configured": bool(settings.database_url),
            "supabase_url_configured": bool(settings.supabase_url),
            "redis_url_configured": bool(settings.redis_url),
        },
        "secrets_exposed": False,
    }


@app.get("/privacy/surfaces", tags=["privacy"])
def privacy_surfaces() -> dict[str, object]:
    return {
        "layer": "L0",
        "post_game_only": True,
        "controls": [
            {
                "id": "delete_reviewed_sources",
                "label": "Delete reviewed sources",
                "status": "available",
                "retrieval_disablement": "synchronous",
                "polished_sharing_export": False,
            },
            {
                "id": "request_report_export",
                "label": "Request report export",
                "status": "queued_shell",
                "retrieval_disablement": "synchronous",
                "polished_sharing_export": False,
            },
            {
                "id": "privacy_settings",
                "label": "Privacy settings",
                "status": "available",
                "retrieval_disablement": "synchronous",
                "polished_sharing_export": False,
            },
        ],
        "riot_disclaimer": (
            "AI LoL Coach is not endorsed by Riot Games and does not reflect Riot Games "
            "or anyone officially involved in League of Legends."
        ),
        "forbidden_surfaces_enabled": [],
        "secrets_exposed": False,
    }
