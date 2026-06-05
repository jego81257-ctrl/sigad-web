"""Redis cache service stub for Phase 4 scalability."""

from app.core.config import settings

_redis = None


async def get_redis():
    global _redis
    if not settings.REDIS_URL:
        return None
    if _redis is None:
        try:
            import redis.asyncio as redis
            _redis = redis.from_url(settings.REDIS_URL)
        except ImportError:
            return None
    return _redis


async def cache_get(key: str):
    r = await get_redis()
    if r:
        return await r.get(key)
    return None


async def cache_set(key: str, value: str, ttl: int = 300):
    r = await get_redis()
    if r:
        await r.setex(key, ttl, value)
