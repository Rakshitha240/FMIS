"""Configuration for the FMIS Flask application.

Sensitive values (secret key and database credentials) are read from
environment variables. Copy ``.env.example`` to ``.env`` and edit that local
file; never commit real credentials.
"""

from __future__ import annotations

import os
import secrets
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

# Loading here means both `flask` CLI commands and `python run.py` see the values.
load_dotenv(BASE_DIR / ".env")


def _database_uri_from_environment() -> str | None:
    """Build a SQLAlchemy URI from the environment, or return None."""
    database_url = os.getenv("DATABASE_URL", "").strip()
    if database_url:
        # Hosting platforms often provide postgres:// URLs; SQLAlchemy 2.x
        # needs the driver name spelled out explicitly.
        if database_url.startswith("postgres://"):
            database_url = database_url.replace(
                "postgres://", "postgresql+psycopg://", 1
            )
        return database_url

    user = os.getenv("POSTGRES_USER", "").strip()
    password = os.getenv("POSTGRES_PASSWORD", "").strip()
    database = os.getenv("POSTGRES_DB", "").strip()
    if not (user and password and database):
        return None

    host = os.getenv("POSTGRES_HOST", "localhost").strip()
    port = os.getenv("POSTGRES_PORT", "5432").strip()
    return (
        f"postgresql+psycopg://{quote_plus(user)}:{quote_plus(password)}"
        f"@{host}:{port}/{quote_plus(database)}"
    )


class Config:
    """Base configuration shared by every environment."""

    SECRET_KEY = os.getenv("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = _database_uri_from_environment()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    @classmethod
    def validate(cls) -> None:
        """Fail early with a clear message if required values are missing."""
        problems = []

        if not cls.SECRET_KEY or len(cls.SECRET_KEY) < 16:
            problems.append(
                "SECRET_KEY must be set and be at least 16 characters long."
            )
        if not cls.SQLALCHEMY_DATABASE_URI:
            problems.append(
                "Set DATABASE_URL, or set POSTGRES_USER, POSTGRES_PASSWORD "
                "and POSTGRES_DB."
            )

        if problems:
            raise RuntimeError(
                "Invalid FMIS configuration:\n  - " + "\n  - ".join(problems)
            )


class DevelopmentConfig(Config):
    """Local development settings."""

    DEBUG = True


class TestingConfig(Config):
    """Settings for automated tests: no real database or secrets required."""

    TESTING = True
    DEBUG = False
    # Ephemeral random key for tests only; never read from or written to .env.
    SECRET_KEY = secrets.token_hex(32)
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(Config):
    """Settings for deployment (HTTPS assumed)."""

    DEBUG = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = True


CONFIG_BY_NAME = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config() -> type[Config]:
    """Choose a config class using the FLASK_CONFIG environment variable."""
    name = os.getenv("FLASK_CONFIG", "development").strip().lower()
    try:
        return CONFIG_BY_NAME[name]
    except KeyError as exc:
        raise RuntimeError(
            f"Unknown FLASK_CONFIG={name!r}. "
            f"Choose one of: {', '.join(CONFIG_BY_NAME)}."
        ) from exc
