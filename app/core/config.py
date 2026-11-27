from typing import Literal
from functools import lru_cache

from pydantic import Field, PostgresDsn, RedisDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    app_name: str = 'talentscan_ai_platform'
    app_version: str = "0.1.0"
    environment: Literal["local", "staging", "production"] = "local"
    api_v1_prefix: str = "/api/v1"
    database_url: PostgresDsn
    redis_url: RedisDsn | None = None
    allowed_origins: list[str] = Field(default_factory=list)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR",] = "INFO"

    @field_validator("allowed_origins")
    @classmethod
    def validate_allowed_origins(cls, origins: list[str]) -> list[str]:
        if "*" in origins:
            raise ValueError("ALLOWED_ORIGINS must list specific origins")
        return origins

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def is_deguging_on(self) -> bool:
        return self.log_level == "DEBUG"

@lru_cache
def get_settings()->Settings:
    return Settings()