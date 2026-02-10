from dataclasses import dataclass

from app.application.unit_of_work import UnitOfWork
from app.domain.audit.models import AuditEvent
from app.domain.security.services import FlagVerifier, PasswordService, TokenService
from app.domain.submissions.models import Submission


@dataclass(frozen=True)
class AuthResult:
    access_token: str
    token_type: str = "bearer"


class AuthenticateUserUseCase:
    def __init__(self, uow: UnitOfWork, password_service: PasswordService, token_service: TokenService) -> None:
        self._uow = uow
        self._password_service = password_service
        self._token_service = token_service

    async def execute(self, username: str, password: str) -> AuthResult | None:
        async with self._uow:
            user = await self._uow.users.get_by_username(username)
            if user is None or not self._password_service.verify_password(password, user.password_hash):
                return None
            token = self._token_service.create_access_token(subject=user.id, role=user.role.value)
            return AuthResult(access_token=token)


class SubmitFlagUseCase:
    def __init__(self, uow: UnitOfWork, flag_secret: str) -> None:
        self._uow = uow
        self._flag_secret = flag_secret

    async def execute(self, submission: Submission, expected_hmac: str) -> bool:
        async with self._uow:
            challenge = await self._uow.challenges.get(submission.challenge_id)
            if challenge is None:
                return False

            solved_ids = await self._uow.solves.solved_challenge_ids(submission.tenant_id, submission.user_id)
            if not challenge.unlocked_by(solved_ids):
                return False

            is_valid = FlagVerifier.verify(submission.submitted_flag, expected_hmac, self._flag_secret)
            if is_valid:
                await self._uow.solves.add_solve(submission.tenant_id, submission.user_id, submission.challenge_id)

            await self._uow.audits.append(
                AuditEvent(
                    tenant_id=submission.tenant_id,
                    actor_user_id=submission.user_id,
                    action="submission",
                    target_type="challenge",
                    target_id=submission.challenge_id,
                    detail={"valid": str(is_valid)},
                )
            )
            await self._uow.commit()
            return is_valid
