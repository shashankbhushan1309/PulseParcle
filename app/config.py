"""
Application configuration loaded from environment variables.
Uses pydantic-settings for type-safe config management.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Global application settings, loaded from .env file."""

    DATABASE_URL: str = "sqlite:///./parcelpulse.db"
    CACHE_TTL: int = 300          # Cache time-to-live in seconds
    CACHE_MAXSIZE: int = 256      # Max entries in the TTL cache

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Return a cached singleton of the application settings."""
    return Settings()
