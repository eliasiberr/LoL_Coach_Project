from pydantic_settings import BaseSettings, SettingsConfigDict


class ApiSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file="../../.env", extra="ignore")

    database_url: str | None = None
    supabase_url: str | None = None
    redis_url: str | None = None
    riot_api_key: str | None = None
    openai_api_key: str | None = None
    openai_coach_model: str | None = None
    # Optional stronger model for the in-depth (full VOD review) tier; falls
    # back to openai_coach_model when unset.
    openai_coach_model_deep: str | None = None
    openai_cassette_dir: str | None = None
    coach_model_synthesis_enabled: bool = True
