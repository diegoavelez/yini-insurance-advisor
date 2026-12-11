"""Typed application settings and startup validation for Yini."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


class Settings(BaseSettings):
    """Centralized environment-driven application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    groq_api_key: SecretStr | None = None
    groq_model: str = "openai/gpt-oss-120b"
    qdrant_url: str | None = None
    qdrant_api_key: SecretStr | None = None
    qdrant_collection: str = "yini-policies"
    autos_verified_retrieval: Literal["local", "qdrant"] = "local"
    salud_s1_verified_retrieval: Literal["local", "qdrant"] = "local"
    salud_s2_verified_retrieval: Literal["local", "qdrant"] = "local"
    embedding_provider: str = "sentence-transformers"
    embedding_model: str = DEFAULT_EMBEDDING_MODEL
    phoenix_project_name: str = "yini-local"
    phoenix_endpoint: str | None = None
    deployment_mode: Literal["public_mvp_demo", "internal_production"] = "public_mvp_demo"
    app_env: Literal["development", "test", "staging", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    max_input_chars: int = Field(default=4000, ge=1, le=20000)
    top_k: int = Field(default=5, ge=1, le=20)

    @field_validator("deployment_mode", "app_env", "log_level", mode="before")
    @classmethod
    def strip_enum_strings(cls, value: str | None) -> str | None:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator(
        "groq_api_key",
        "qdrant_api_key",
        "qdrant_url",
        "phoenix_endpoint",
        mode="before",
    )
    @classmethod
    def normalize_blank_optional_strings(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped_value = value.strip()
        return stripped_value or None

    @field_validator(
        "groq_model",
        "qdrant_collection",
        "embedding_provider",
        "embedding_model",
        "phoenix_project_name",
        mode="before",
    )
    @classmethod
    def validate_non_empty_strings(cls, value: str) -> str:
        stripped_value = value.strip()
        if not stripped_value:
            raise ValueError("must not be blank")
        return stripped_value

    def validate_startup(
        self,
        *,
        require_groq: bool = False,
        require_qdrant: bool = False,
        require_phoenix: bool = False,
    ) -> "Settings":
        """Validate boot-time requirements for the currently enabled features."""

        if self.deployment_mode == "internal_production" and self.app_env == "development":
            raise ValueError(
                "APP_ENV must be test, staging, or production when DEPLOYMENT_MODE "
                "is internal_production."
            )
        if require_groq and self.groq_api_key is None:
            raise ValueError("GROQ_API_KEY is required when Groq usage is enabled.")
        if require_qdrant:
            if self.qdrant_url is None:
                raise ValueError("QDRANT_URL is required when Qdrant usage is enabled.")
            if self.qdrant_api_key is None:
                raise ValueError("QDRANT_API_KEY is required when Qdrant usage is enabled.")
        if require_phoenix and self.phoenix_endpoint is None:
            raise ValueError("PHOENIX_ENDPOINT is required when Phoenix usage is enabled.")
        return self


def validate_startup_settings(
    settings: Settings,
    *,
    require_groq: bool = False,
    require_qdrant: bool = False,
    require_phoenix: bool = False,
) -> Settings:
    """Validate startup requirements through the centralized configuration seam."""

    return settings.validate_startup(
        require_groq=require_groq,
        require_qdrant=require_qdrant,
        require_phoenix=require_phoenix,
    )


def clear_settings_cache() -> None:
    """Clear the cached settings instance for tests and process resets."""

    get_settings.cache_clear()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings."""

    return Settings()
