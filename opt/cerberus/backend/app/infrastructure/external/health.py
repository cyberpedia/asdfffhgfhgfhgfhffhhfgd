from shutil import disk_usage

import pybreaker
from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine


class HealthService:
    def __init__(self, db_engine: AsyncEngine, redis: Redis) -> None:
        self._db_engine = db_engine
        self._redis = redis
        self._breaker = pybreaker.CircuitBreaker(fail_max=5, reset_timeout=30)

    async def check_db(self) -> bool:
        async def _probe() -> bool:
            async with self._db_engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            return True

        return await self._breaker.call_async(_probe)

    async def check_redis(self) -> bool:
        async def _probe() -> bool:
            pong = await self._redis.ping()
            return bool(pong)

        return await self._breaker.call_async(_probe)

    @staticmethod
    def check_disk(max_used_percent: int = 80) -> bool:
        usage = disk_usage("/")
        used = (usage.used / usage.total) * 100
        return used < max_used_percent
