"""Application settings loaded from environment / .env, with safe defaults."""
import os

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./teestaguard.db"
    weather_mode: str = "live"  # live | offline
    weather_cache_minutes: int = 30
    weather_timeout_seconds: int = 8
    admin_token: str = "change-me-demo"
    cors_origins: str = "http://localhost:5173"
    upload_dir: str = "./uploads"
    max_upload_mb: int = 5
    sample_data_dir: str = "../sample-data"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @model_validator(mode="after")
    def _vercel_storage_defaults(self) -> "Settings":
        # shortcut: /tmp is per-instance and wiped on cold start, so demo data resets; set DATABASE_URL to Postgres (already supported) for persistence.
        if os.environ.get("VERCEL"):
            if "DATABASE_URL" not in os.environ:
                self.database_url = "sqlite:////tmp/teestaguard.db"
            if "UPLOAD_DIR" not in os.environ:
                self.upload_dir = "/tmp/uploads"
        return self

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def sqlalchemy_database_url(self) -> str:
        """Normalize postgres:// / postgresql:// URLs to the psycopg3 dialect SQLAlchemy needs."""
        url = self.database_url
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://"):]
        if url.startswith("postgresql://") and "+psycopg" not in url:
            url = "postgresql+psycopg://" + url[len("postgresql://"):]
        return url


settings = Settings()
