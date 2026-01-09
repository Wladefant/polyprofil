import redis.asyncio as redis
from app.core.config import get_settings
from typing import Optional
import json

settings = get_settings()

redis_client: Optional[redis.Redis] = None


async def get_redis() -> Optional[redis.Redis]:
    """Get Redis connection. Returns None if connection fails."""
    global redis_client
    if redis_client is None:
        try:
            redis_client = redis.from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True,
            )
            # Test connection
            await redis_client.ping()
        except Exception:
            redis_client = None
    return redis_client


async def close_redis():
    """Close Redis connection."""
    global redis_client
    if redis_client:
        await redis_client.close()
        redis_client = None


class CacheService:
    """Redis caching service."""

    def __init__(self, redis_conn: redis.Redis):
        self.redis = redis_conn
        self.default_ttl = settings.cache_ttl

    async def get(self, key: str) -> Optional[dict]:
        """Get cached value."""
        value = await self.redis.get(key)
        if value:
            return json.loads(value)
        return None

    async def set(self, key: str, value: dict, ttl: int = None) -> bool:
        """Set cached value with TTL."""
        ttl = ttl or self.default_ttl
        return await self.redis.setex(key, ttl, json.dumps(value, default=str))

    async def delete(self, key: str) -> bool:
        """Delete cached value."""
        return await self.redis.delete(key) > 0

    async def delete_pattern(self, pattern: str) -> int:
        """Delete all keys matching pattern."""
        keys = await self.redis.keys(pattern)
        if keys:
            return await self.redis.delete(*keys)
        return 0

    # Cache key builders
    @staticmethod
    def wallet_key(wallet_address: str) -> str:
        return f"wallet:{wallet_address.lower()}"

    @staticmethod
    def activities_key(wallet_address: str, start_ts: int, end_ts: int) -> str:
        return f"activities:{wallet_address.lower()}:{start_ts}:{end_ts}"

    @staticmethod
    def analytics_key(wallet_address: str, analysis_type: str) -> str:
        return f"analytics:{wallet_address.lower()}:{analysis_type}"

    @staticmethod
    def positions_key(wallet_address: str) -> str:
        return f"positions:{wallet_address.lower()}"
