from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Local Farmer Market Information System API"
    database_url: str = "sqlite:///./fmis.db"
    secret_key: str = "dev-only-change-me"
    access_token_minutes: int = 60 * 24
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    # Disabled by default; enable explicitly for local development only.
    seed_on_start: bool = False

    auth_cookie_name: str = "fmis_session"
    csrf_cookie_name: str = "fmis_csrf"
    csrf_header_name: str = "X-CSRF-Token"
    cookie_path: str = "/"
    cookie_secure: bool = True
    cookie_samesite: Literal["lax", "strict", "none"] = "lax"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
