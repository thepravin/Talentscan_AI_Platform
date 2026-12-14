from typing import Literal
from functools import lru_cache

from pydantic import (
    EmailStr,
    Field,
    PostgresDsn,
    RedisDsn,
    SecretStr,
    field_validator,
    model_validator,
)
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
    jwt_secret: SecretStr = Field(min_length=32)
    jwt_algorithm: Literal["HS256", "HS384", "HS512"] = "HS256"
    access_token_expire_minutes: int = Field(default=30, gt=0)
    smtp_host: str = "localhost"
    smtp_port: int = Field(default=1025, gt=0, le=65535)
    smtp_from_email: EmailStr = "no-reply@example.com"
    smtp_username: str | None = None
    smtp_password: SecretStr | None = None
    smtp_use_tls: bool = False
    frontend_base_url: str = "http://localhost:7757"
    invitation_expire_hours: int = Field(default=168, gt=0)  # 7 days

    @field_validator("allowed_origins")
    @classmethod
    def validate_allowed_origins(cls, origins: list[str]) -> list[str]:
        if "*" in origins:
            raise ValueError("ALLOWED_ORIGINS must list specific origins")
        return origins

    @field_validator("jwt_secret")
    @classmethod
    def validate_jwt_secret(cls, secret: SecretStr) -> SecretStr:
        if secret.get_secret_value().startswith("change-me"):
            raise ValueError("JWT_SECRET must be replaced with a generated secret")
        return secret

    @model_validator(mode="after")
    def validate_production_smtp(self) -> "Settings":
        if self.environment != "production":
            return self
        if self.smtp_host in {"localhost", "127.0.0.1", "mailpit"}:
            raise ValueError("SMTP_HOST must point to a real SMTP provider in production")
        if not self.smtp_use_tls:
            raise ValueError("SMTP_USE_TLS must be true in production")
        if not self.smtp_username or not (
            self.smtp_password and self.smtp_password.get_secret_value()
        ):
            raise ValueError("SMTP_USERNAME and SMTP_PASSWORD are required in production")
        return self

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def is_deguging_on(self) -> bool:
        return self.log_level == "DEBUG"

@lru_cache
def get_settings()->Settings:
    return Settings()