from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import redis.asyncio as redis

from app.config import Settings


@asynccontextmanager
async def redis_connection_pool(settings: Settings) -> AsyncIterator[redis.Redis]:
    pool: redis.ConnectionPool = redis.ConnectionPool.from_url(
        settings.redis_url,
        max_connections=settings.redis_max_connections,
        decode_responses=True,
    )
    client: redis.Redis = redis.Redis(connection_pool=pool)
    try:
        await client.ping()
        yield client
    finally:
        await client.aclose()
        await pool.disconnect()
