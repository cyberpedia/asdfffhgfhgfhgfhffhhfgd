from app.application.ports import AuditRepository, ChallengeRepository, FeatureFlagRepository, SolveRepository, UserRepository
from app.application.unit_of_work import UnitOfWork
from app.domain.audit.models import AuditEvent
from app.domain.challenges.models import Challenge, ChallengeType
from app.domain.feature_flags.models import FeatureFlag
from app.domain.users.models import Role, User


class MemoryUserRepository(UserRepository):
    def __init__(self) -> None:
        self._users = {
            "admin": User(
                id="user-1",
                tenant_id="tenant-1",
                username="admin",
                email="admin@example.com",
                password_hash="$argon2id$v=19$m=65536,t=2,p=2$iQl2d27RjD7HVFhErn1dcQ$2xA4fQ7vFvzotIGowAVVY53eU7MrwGf8Wi3JqiL7oEc",
                role=Role.SUPER_ADMIN,
            )
        }

    async def get_by_username(self, username: str) -> User | None:
        return self._users.get(username)


class MemoryChallengeRepository(ChallengeRepository):
    def __init__(self) -> None:
        self._challenges = {
            "chal-1": Challenge(id="chal-1", tenant_id="tenant-1", title="Warmup", points=100, challenge_type=ChallengeType.STATIC)
        }

    async def get(self, challenge_id: str) -> Challenge | None:
        return self._challenges.get(challenge_id)


class MemorySolveRepository(SolveRepository):
    def __init__(self) -> None:
        self._solves: set[tuple[str, str, str]] = set()

    async def solved_challenge_ids(self, tenant_id: str, user_id: str) -> set[str]:
        return {challenge_id for t, u, challenge_id in self._solves if t == tenant_id and u == user_id}

    async def add_solve(self, tenant_id: str, user_id: str, challenge_id: str) -> None:
        self._solves.add((tenant_id, user_id, challenge_id))


class MemoryFeatureFlagRepository(FeatureFlagRepository):
    def __init__(self) -> None:
        self._flags = {("tenant-1", "anti_cheat"): FeatureFlag(key="anti_cheat", tenant_id="tenant-1", enabled=True)}

    async def get_flag(self, tenant_id: str, key: str) -> FeatureFlag | None:
        return self._flags.get((tenant_id, key))


class MemoryAuditRepository(AuditRepository):
    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    async def append(self, event: AuditEvent) -> None:
        self.events.append(event)


class MemoryUnitOfWork(UnitOfWork):
    def __init__(self) -> None:
        self.users = MemoryUserRepository()
        self.challenges = MemoryChallengeRepository()
        self.solves = MemorySolveRepository()
        self.feature_flags = MemoryFeatureFlagRepository()
        self.audits = MemoryAuditRepository()

    async def __aenter__(self) -> "MemoryUnitOfWork":
        return self

    async def __aexit__(self, exc_type: object, exc: object, tb: object) -> None:
        if exc:
            await self.rollback()

    async def commit(self) -> None:
        return None

    async def rollback(self) -> None:
        return None
