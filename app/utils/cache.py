"""
In-memory TTL cache utility.

Uses cachetools.TTLCache for lightweight, zero-infrastructure caching.
Configurable via environment variables (CACHE_TTL, CACHE_MAXSIZE).
"""

from cachetools import TTLCache
from app.config import get_settings

settings = get_settings()

# Global cache instance shared across the application
_cache = TTLCache(maxsize=settings.CACHE_MAXSIZE, ttl=settings.CACHE_TTL)


def get_cache() -> TTLCache:
    """Return the global TTL cache instance."""
    return _cache


def cache_get(key: str):
    """
    Retrieve a value from the cache.

    Args:
        key: Cache key string.

    Returns:
        Cached value or None if not found / expired.
    """
    return _cache.get(key)


def cache_set(key: str, value) -> None:
    """
    Store a value in the cache.

    Args:
        key: Cache key string.
        value: Value to cache.
    """
    _cache[key] = value


def cache_clear() -> None:
    """Flush all entries from the cache."""
    _cache.clear()


def build_cache_key(*args) -> str:
    """
    Build a deterministic cache key from positional arguments.

    Example:
        build_cache_key("shipping", 1, 2, "express") → "shipping:1:2:express"
    """
    return ":".join(str(a) for a in args)
