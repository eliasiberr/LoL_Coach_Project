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
