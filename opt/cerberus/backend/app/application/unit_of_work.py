from typing import Protocol

from app.application.ports import AuditRepository, ChallengeRepository, FeatureFlagRepository, SolveRepository, UserRepository


class UnitOfWork(Protocol):
    users: UserRepository
    challenges: ChallengeRepository
    solves: SolveRepository
    feature_flags: FeatureFlagRepository
    audits: AuditRepository

    async def __aenter__(self) -> "UnitOfWork": ...
    async def __aexit__(self, exc_type: object, exc: object, tb: object) -> None: ...
    async def commit(self) -> None: ...
    async def rollback(self) -> None: ...
