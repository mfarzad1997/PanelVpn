"""Application settings loaded from environment variables.

All configuration values are read from ``.env`` (or environment variables) via
``pydantic-settings``. Defaults are safe for local development only.
"""

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_ENV: str = "development"
    SECRET_KEY: str = "dev-only-secret-key-change-me"
    DATABASE_URL: str = "postgresql+psycopg2://panelvpn:panelvpn@localhost:5432/panelvpn"
    REDIS_URL: str = "redis://localhost:6379/0"
    FRONTEND_ORIGINS: str = "http://localhost:3000"
    ADMIN_SEED_EMAIL: str = "admin@panelvpn.local"
    ADMIN_SEED_PASSWORD: str = "ChangeMe12345!"
    PROVIDER_MODE: str = "fake"

    @model_validator(mode="after")
    def validate_production_secrets(self):
        if self.APP_ENV.lower() == "production":
            if self.SECRET_KEY == "dev-only-secret-key-change-me" or len(self.SECRET_KEY) < 32:
                raise ValueError("SECRET_KEY must be a random value of at least 32 characters in production")
            if self.ADMIN_SEED_PASSWORD == "ChangeMe12345!" or len(self.ADMIN_SEED_PASSWORD) < 12:
                raise ValueError("ADMIN_SEED_PASSWORD must be changed and at least 12 characters in production")
        return self


settings = Settings()
