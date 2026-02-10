from typing import Protocol

from app.domain.audit.models import AuditEvent
from app.domain.challenges.models import Challenge
from app.domain.feature_flags.models import FeatureFlag
from app.domain.users.models import User


class UserRepository(Protocol):
    async def get_by_username(self, username: str) -> User | None: ...


class ChallengeRepository(Protocol):
    async def get(self, challenge_id: str) -> Challenge | None: ...


class SolveRepository(Protocol):
    async def solved_challenge_ids(self, tenant_id: str, user_id: str) -> set[str]: ...
    async def add_solve(self, tenant_id: str, user_id: str, challenge_id: str) -> None: ...


class FeatureFlagRepository(Protocol):
    async def get_flag(self, tenant_id: str, key: str) -> FeatureFlag | None: ...


class AuditRepository(Protocol):
    async def append(self, event: AuditEvent) -> None: ...
