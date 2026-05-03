"""
Redis Cache Utilities
======================
Simple caching wrapper for expensive operations.
"""

import json
import structlog
from typing import Optional, Any
from app.core.config import settings

logger = structlog.get_logger()

# Try to import redis, fallback to dummy cache if unavailable
try:
    import redis.asyncio as redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    redis = None


class CacheManager:
    """Simple cache manager with Redis fallback."""

    def __init__(self):
        self._redis: Optional[Any] = None
        self._local_cache: dict = {}

        if REDIS_AVAILABLE and settings.REDIS_URL:
            try:
                self._redis = redis.from_url(settings.REDIS_URL)
                logger.info("Redis cache initialized")
            except Exception as e:
                logger.warning("Redis connection failed", error=str(e))

    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if self._redis:
            try:
                value = await self._redis.get(key)
                if value:
                    return json.loads(value)
            except Exception:
                pass

        return self._local_cache.get(key)

    async def set(self, key: str, value: Any, ttl: int = None):
        """Set value in cache."""
        ttl = ttl or settings.CACHE_TTL
        serialized = json.dumps(value)

        if self._redis:
            try:
                await self._redis.setex(key, ttl, serialized)
                return
            except Exception:
                pass

        self._local_cache[key] = value

    async def delete(self, key: str):
        """Delete value from cache."""
        if self._redis:
            try:
                await self._redis.delete(key)
            except Exception:
                pass

        self._local_cache.pop(key, None)


# Singleton
cache = CacheManager()
