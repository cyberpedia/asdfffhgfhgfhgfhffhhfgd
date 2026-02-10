from datetime import UTC, datetime, timedelta
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, EmailStr, Field
from redis.asyncio import Redis

from app.application.analytics.challenge_analytics import ChallengeAnalyticsService, SolveEvent
from app.application.compliance.gdpr_service import GDPRService
from app.application.use_cases import AuthenticateUserUseCase, SubmitFlagUseCase
from app.domain.privacy.models import AnonymizationService, PrivacyMode, SolveData, VisibilityFilter
from app.infrastructure.external.health import HealthService
from app.interfaces.http.dependencies import (
    get_anonymization_service,
    get_auth_use_case,
    get_challenge_analytics_service,
    get_gdpr_service,
    get_health_service,
    get_redis,
    get_submit_use_case,
    get_visibility_filter,
)

router = APIRouter(prefix="/api/v1")


class LoginRequest(BaseModel):
    username: str = Field(min_length=3)
    password: str = Field(min_length=8)


class LoginResponse(BaseModel):
    access_token: str
    token_type: str


class FeatureFlagResponse(BaseModel):
    key: str
    enabled: bool


class SubmissionRequest(BaseModel):
    tenant_id: str
    user_id: str
    challenge_id: str
    submitted_flag: str
    anti_cheat_context: dict[str, str]


class UserCreateRequest(BaseModel):
    username: str
    email: EmailStr


class ExportRequest(BaseModel):
    user_id: str


class DeleteAccountRequest(BaseModel):
    user_id: str


def error_payload(code: str, detail: str, request_id: str) -> dict[str, str]:
    return {"error": code, "detail": detail, "request_id": request_id}


@router.get("/health")
async def health(service: HealthService = Depends(get_health_service)) -> dict[str, bool]:
    return {
        "db": await service.check_db(),
        "redis": await service.check_redis(),
        "disk": service.check_disk(),
    }


@router.post("/auth/login", response_model=LoginResponse)
async def login(payload: LoginRequest, request: Request, use_case: AuthenticateUserUseCase = Depends(get_auth_use_case)) -> LoginResponse:
    auth = await use_case.execute(payload.username, payload.password)
    if auth is None:
        raise HTTPException(status_code=401, detail=error_payload("AUTH_FAILED", "Invalid credentials", str(uuid4())))
    return LoginResponse(access_token=auth.access_token, token_type=auth.token_type)


@router.get("/feature-flags/{key}", response_model=FeatureFlagResponse)
async def get_feature_flag(key: str) -> FeatureFlagResponse:
    return FeatureFlagResponse(key=key, enabled=key == "anti_cheat")


@router.post("/submissions")
async def submit_flag(payload: SubmissionRequest, use_case: SubmitFlagUseCase = Depends(get_submit_use_case)) -> dict[str, bool]:
    from app.domain.submissions.models import Submission

    valid = await use_case.execute(Submission(**payload.model_dump()), expected_hmac="")
    return {"accepted": valid}


@router.get("/challenges")
async def list_challenges(cursor: str | None = None, limit: int = 50) -> dict[str, object]:
    return {"data": [], "next_cursor": cursor, "limit": limit}


@router.get("/privacy/status")
async def privacy_status(
    anonymizer: AnonymizationService = Depends(get_anonymization_service),
    visibility_filter: VisibilityFilter = Depends(get_visibility_filter),
    redis: Redis = Depends(get_redis),
) -> dict[str, object]:
    mode = PrivacyMode.ANONYMOUS
    demo = SolveData(
        team_id="team-alpha",
        team_name="Alpha",
        user_id="user-1",
        challenge_id="warmup",
        solved_at=datetime.now(UTC),
        score=100,
    )

    if mode == PrivacyMode.DELAYED:
        release_at = datetime.now(UTC) + timedelta(minutes=15)
        await redis.zadd("privacy:delayed:solves", {"demo-solve": release_at.timestamp()})

    return {
        "mode": mode.value,
        "delayed_minutes": 15,
        "reveal_time": (datetime.now(UTC) + timedelta(minutes=15)).isoformat(),
        "sample_display_name": anonymizer.get_display_name("team-alpha", mode),
        "sample_filtered": visibility_filter.filter_solve(demo, user_role="player", mode=mode),
    }


@router.post("/user/request-export")
async def request_export(payload: ExportRequest, gdpr: GDPRService = Depends(get_gdpr_service)) -> dict[str, object]:
    result = gdpr.request_export(payload.user_id, {"user_id": payload.user_id, "events": ["login", "solve"]})
    return {
        "export_id": result.export_id,
        "status": "ready",
        "file_path": result.file_path,
        "expires_at": result.expires_at.isoformat(),
    }


@router.delete("/user/account")
async def delete_account(payload: DeleteAccountRequest, gdpr: GDPRService = Depends(get_gdpr_service)) -> dict[str, object]:
    req = gdpr.request_deletion(payload.user_id)
    return {
        "request_id": req.request_id,
        "status": "pending",
        "grace_end": req.grace_end.isoformat(),
        "verification_hash": req.verification_hash,
    }


@router.get("/admin/privacy/metrics")
async def admin_privacy_metrics(
    analytics: ChallengeAnalyticsService = Depends(get_challenge_analytics_service),
    gdpr: GDPRService = Depends(get_gdpr_service),
) -> dict[str, object]:
    events = [
        SolveEvent(challenge_id="warmup", user_id="u1", category="web", solve_time_seconds=300),
        SolveEvent(challenge_id="warmup", user_id="u2", category="web", solve_time_seconds=820),
        SolveEvent(challenge_id="warmup", user_id="u3", category="crypto", solve_time_seconds=1500),
    ]
    attempted = {"u1", "u2", "u3", "u4"}
    solved = {"u1", "u2", "u3"}

    return {
        "privacy_mode": "anonymous",
        "delayed_queue": "privacy:delayed:solves",
        "median_solve_time": analytics.average_solve_time(events, "warmup"),
        "drop_off_rate": analytics.drop_off_rate(attempted, solved),
        "time_distribution": analytics.time_distribution(events, "warmup"),
        "retention": gdpr.apply_retention(),
    }
