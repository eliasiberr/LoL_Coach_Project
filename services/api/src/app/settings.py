from pydantic_settings import BaseSettings, SettingsConfigDict


class ApiSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file="../../.env", extra="ignore")

    database_url: str | None = None
    supabase_url: str | None = None
    redis_url: str | None = None
    riot_api_key: str | None = None
