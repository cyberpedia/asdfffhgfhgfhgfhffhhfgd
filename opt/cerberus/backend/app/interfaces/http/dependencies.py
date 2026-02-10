from collections.abc import AsyncGenerator

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.application.use_cases import AuthenticateUserUseCase, SubmitFlagUseCase
from app.core.config import settings
from app.domain.security.services import PasswordService, TokenService
from app.infrastructure.external.health import HealthService
from app.infrastructure.repositories.memory import MemoryUnitOfWork


_db_engine: AsyncEngine | None = None
_redis: Redis | None = None


def get_db_engine() -> AsyncEngine:
    global _db_engine
    if _db_engine is None:
        _db_engine = create_async_engine(settings.database_url, pool_pre_ping=True)
    return _db_engine


def get_redis() -> Redis:
    global _redis
    if _redis is None:
        _redis = Redis.from_url(settings.redis_url, decode_responses=True)
    return _redis


async def get_uow() -> AsyncGenerator[MemoryUnitOfWork, None]:
    yield MemoryUnitOfWork()


def get_auth_use_case() -> AuthenticateUserUseCase:
    return AuthenticateUserUseCase(MemoryUnitOfWork(), PasswordService(), TokenService(settings.jwt_secret))


def get_submit_use_case() -> SubmitFlagUseCase:
    return SubmitFlagUseCase(MemoryUnitOfWork(), settings.request_signing_secret)


def get_health_service() -> HealthService:
    return HealthService(get_db_engine(), get_redis())


from decimal import Decimal
from datetime import UTC, datetime
from app.application.mcq.services import HintService, MCQService
from app.domain.mcq.models import Hint, HintConfig, HintUnlockMode, MCQChallenge, MCQOption, MCQQuestion, QuestionType

_MCQ_SERVICE = MCQService()
_HINT_SERVICE = HintService()


def get_mcq_service() -> MCQService:
    return _MCQ_SERVICE


def get_hint_service() -> HintService:
    return _HINT_SERVICE


def get_mock_mcq_challenge(challenge_id: str) -> MCQChallenge:
    return MCQChallenge(id=challenge_id, tenant_id="tenant-1", partial_credit=True, points_per_question=Decimal("100"), penalty_per_wrong=Decimal("10"))


def get_mock_questions(challenge_id: str) -> list[MCQQuestion]:
    return [
        MCQQuestion(
            id="q1",
            question_text="Which are protocols?",
            question_type=QuestionType.MULTIPLE,
            options=(
                MCQOption(id="o1", option_text="HTTP", is_correct=True),
                MCQOption(id="o2", option_text="PNG", is_correct=False),
                MCQOption(id="o3", option_text="DNS", is_correct=True),
            ),
        ),
        MCQQuestion(
            id="q2",
            question_text="2+2?",
            question_type=QuestionType.SINGLE,
            options=(
                MCQOption(id="o4", option_text="4", is_correct=True),
                MCQOption(id="o5", option_text="5", is_correct=False),
            ),
        ),
    ]


def get_mock_hint_config(challenge_id: str) -> HintConfig:
    return HintConfig(challenge_id=challenge_id, unlock_mode=HintUnlockMode.PROGRESSIVE, progressive_chain=True)


def get_mock_hints(challenge_id: str) -> list[Hint]:
    return [
        Hint(id="h1", challenge_id=challenge_id, content="Start by reviewing logs.", sequence_order=0),
        Hint(id="h2", challenge_id=challenge_id, content="Check DNS TXT records for hidden payload.", sequence_order=1, unlock_after_hint_id="h1"),
        Hint(id="h3", challenge_id=challenge_id, content="Decode the final value using base85.", sequence_order=2, unlock_after_hint_id="h2", unlock_after_attempts=2),
    ]


def get_challenge_started_at() -> datetime:
    return datetime.now(UTC)


from app.application.analytics.challenge_analytics import ChallengeAnalyticsService
from app.application.compliance.gdpr_service import GDPRService
from app.domain.privacy.models import AnonymizationService, VisibilityFilter

_PRIVACY_SERVICE = AnonymizationService()
_VISIBILITY_FILTER = VisibilityFilter(_PRIVACY_SERVICE)
_GDPR_SERVICE = GDPRService()
_ANALYTICS_SERVICE = ChallengeAnalyticsService()


def get_anonymization_service() -> AnonymizationService:
    return _PRIVACY_SERVICE


def get_visibility_filter() -> VisibilityFilter:
    return _VISIBILITY_FILTER


def get_gdpr_service() -> GDPRService:
    return _GDPR_SERVICE


def get_challenge_analytics_service() -> ChallengeAnalyticsService:
    return _ANALYTICS_SERVICE
