"""Centralized application settings."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def get_setting(name: str, default: str = "") -> str:
    """Read a setting from environment variables or Streamlit secrets."""
    environment_value = os.getenv(name)
    if environment_value:
        return environment_value

    try:
        import streamlit as st

        secret_value = st.secrets.get(name, default)
        return str(secret_value) if secret_value else default
    except Exception:
        return default


@dataclass(frozen=True)
class Settings:
    """Immutable application configuration."""

    app_name: str = "Smart Emergency Rental"
    app_env: str = "development"
    database_url: str = (
        "postgresql+psycopg://postgres:postgres"
        "@localhost:5432/smart_emergency_rental"
    )
    google_maps_api_key: str = ""
    log_level: str = "INFO"

    @classmethod
    def from_environment(cls) -> "Settings":
        """Create settings from environment variables."""
        defaults = cls()
        return cls(
            app_name=get_setting("APP_NAME", defaults.app_name),
            app_env=get_setting("APP_ENV", defaults.app_env),
            database_url=get_setting("DATABASE_URL", defaults.database_url),
            google_maps_api_key=get_setting(
                "GOOGLE_MAPS_API_KEY",
                defaults.google_maps_api_key,
            ),
            log_level=get_setting("LOG_LEVEL", defaults.log_level),
        )


settings = Settings.from_environment()
