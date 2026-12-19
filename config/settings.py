from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def _read_setting(name: str, default: str = "") -> str:
    value = os.getenv(name)
    if value is not None:
        return value
    try:
        import streamlit as st
        return str(st.secrets.get(name, default))
    except Exception:
        return default


@dataclass(frozen=True)
class Settings:
    app_name: str = "Smart Emergency Rental"
    app_env: str = "development"
    log_level: str = "INFO"
    database_url: str = ""
    auto_migrate: bool = False

    @classmethod
    def from_environment(cls) -> "Settings":
        return cls(
            app_name=_read_setting("APP_NAME", "Smart Emergency Rental"),
            app_env=_read_setting("APP_ENV", "development"),
            log_level=_read_setting("LOG_LEVEL", "INFO"),
            database_url=_read_setting("DATABASE_URL", ""),
            auto_migrate=_read_setting("AUTO_MIGRATE", "false").lower() == "true",
        )


settings = Settings.from_environment()
