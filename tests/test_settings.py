"""Tests for application configuration."""

from config.settings import Settings


def test_default_settings() -> None:
    """Verify application settings have sensible defaults."""
    settings = Settings()
    assert settings.app_name == "Smart Emergency Rental"
    assert settings.app_env == "development"
    assert settings.log_level == "INFO"


def test_default_database_url() -> None:
    """Verify the default database uses PostgreSQL."""
    settings = Settings()
    assert settings.database_url.startswith("postgresql+psycopg://")
