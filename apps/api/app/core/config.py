"""App settings loaded from environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the Vaani API."""

    model_config = SettingsConfigDict(
        # Prefer repo-root .env when API is started from apps/api.
        env_file=("../../.env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Vaani API"
    # Legacy single-model setting (still used as primary if COACH_PRIMARY_MODEL unset).
    coach_model: str = "claude-sonnet-5-5"
    coach_primary_model: str = ""
    # Comma-separated LiteLLM model ids, e.g. openai/gpt-4o-mini,anthropic/claude-haiku-5-5
    coach_fallback_models: str = ""
    coach_num_retries: int = 2
    coach_timeout_seconds: float = 30.0
    coach_cooldown_seconds: float = 60.0
    coach_allowed_fails: int = 1

    anthropic_api_key: str = ""
    openai_api_key: str = ""
    azure_api_key: str = ""
    gemini_api_key: str = ""

    database_url: str = "sqlite:///./vaani.db"
    jwt_secret: str = "change-me"
    jwt_expire_minutes: int = 60 * 24 * 7
    web_origin: str = "http://localhost:3000"
    daily_turn_limit: int = 200
    max_tokens_per_call: int = 1024
    api_port: int = 8000
    turns_rate_limit_per_minute: int = 20


@lru_cache
def get_settings() -> Settings:
    return Settings()
