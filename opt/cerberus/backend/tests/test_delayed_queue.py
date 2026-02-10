class FakeRedis:
    def __init__(self) -> None:
        self.zset: dict[str, dict[str, float]] = {}

    async def zadd(self, key: str, mapping: dict[str, float]) -> int:
        self.zset.setdefault(key, {}).update(mapping)
        return len(mapping)


def test_delayed_disclosure_queue_zset() -> None:
    redis = FakeRedis()

    import asyncio

    async def run() -> None:
        await redis.zadd("privacy:delayed:solves", {"solve-1": 100.0})
        await redis.zadd("privacy:delayed:solves", {"solve-2": 200.0})

    asyncio.run(run())

    assert "privacy:delayed:solves" in redis.zset
    assert len(redis.zset["privacy:delayed:solves"]) == 2
