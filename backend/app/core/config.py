from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Drishti API"
    env: str = "development"
    api_v1_prefix: str = "/api/v1"

    secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 60 * 24 * 14

    database_url: str = "sqlite:///./drishti.db"
    redis_url: str = "redis://redis:6379/0"
    redis_required_for_readiness: bool = False

    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    use_mock_ai: bool = False

    cors_origins: str = "http://localhost:3000,http://localhost:8081,http://localhost:19006"
    rate_limit_per_minute: int = 60

    expo_push_url: str = "https://exp.host/--/api/v2/push/send"
    default_timezone: str = "UTC"

    log_level: str = "INFO"

    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

