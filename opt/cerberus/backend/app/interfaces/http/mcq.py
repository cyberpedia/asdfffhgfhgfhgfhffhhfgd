from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from app.application.mcq.services import HintService, MCQService
from app.domain.mcq.models import Hint, MCQSubmission
from app.interfaces.http.dependencies import (
    get_challenge_started_at,
    get_hint_service,
    get_mcq_service,
    get_mock_hint_config,
    get_mock_hints,
    get_mock_mcq_challenge,
    get_mock_questions,
)

router = APIRouter(prefix="/api/v1")


class SubmitAnswerItem(BaseModel):
    question_id: str
    selected_option_ids: list[str] = Field(min_length=1)
    time_spent_seconds: int = Field(ge=0)


class SubmitRequest(BaseModel):
    user_id: str
    answers: list[SubmitAnswerItem]


@router.get("/challenges/{challenge_id}/mcq/questions")
async def get_mcq_questions(challenge_id: str, user_id: str, service: MCQService = Depends(get_mcq_service)) -> dict[str, object]:
    challenge = get_mock_mcq_challenge(challenge_id)
    questions = get_mock_questions(challenge_id)
    shaped = await service.get_questions_for_user(challenge, questions, user_id)
    return {
        "challenge_id": challenge_id,
        "questions": [
            {
                "id": q.id,
                "text": q.question_text,
                "type": q.question_type.value,
                "options": [{"id": o.id, "text": o.option_text} for o in q.options],
            }
            for q in shaped
        ],
    }


@router.post("/challenges/{challenge_id}/mcq/submit")
async def submit_mcq(
    challenge_id: str,
    payload: SubmitRequest,
    request: Request,
    service: MCQService = Depends(get_mcq_service),
) -> dict[str, object]:
    challenge = get_mock_mcq_challenge(challenge_id)
    questions = {q.id: q for q in get_mock_questions(challenge_id)}
    total = Decimal("0")
    suspicious: list[dict[str, object]] = []

    for item in payload.answers:
        q = questions.get(item.question_id)
        if q is None:
            continue
        correct_ids = {o.id for o in q.options if o.is_correct}
        submission = MCQSubmission(
            challenge_id=challenge_id,
            question_id=item.question_id,
            selected_option_ids=tuple(item.selected_option_ids),
            time_spent_seconds=item.time_spent_seconds,
            ip_address=request.client.host if request.client else "0.0.0.0",
            user_agent=request.headers.get("user-agent", ""),
        )
        try:
            points, anti_cheat = await service.submit_answer(challenge, submission, payload.user_id, correct_ids)
        except ValueError as exc:
            raise HTTPException(status_code=429, detail={"error": str(exc)}) from exc
        except PermissionError as exc:
            raise HTTPException(status_code=429, detail={"error": str(exc)}) from exc

        total += points
        if anti_cheat.suspicious:
            suspicious.append({"question_id": item.question_id, "reasons": anti_cheat.reasons})

    return {"accepted": True, "points_awarded": str(total), "suspicious": suspicious}


@router.get("/challenges/{challenge_id}/hints")
async def get_hints(
    challenge_id: str,
    user_id: str,
    attempt_count: int = 0,
    started_at: datetime = Depends(get_challenge_started_at),
    service: HintService = Depends(get_hint_service),
) -> dict[str, object]:
    hints = get_mock_hints(challenge_id)
    config = get_mock_hint_config(challenge_id)
    available = await service.get_available_hints(challenge_id, user_id, hints, config, started_at, attempt_count)
    return {
        "hints": [
            {
                "id": h.id,
                "sequence_order": h.sequence_order,
                "cost": str(h.custom_cost if h.custom_cost is not None else config.deduction_value),
            }
            for h in available
        ]
    }


@router.post("/hints/{hint_id}/unlock")
async def unlock_hint(hint_id: str, challenge_id: str, user_id: str, service: HintService = Depends(get_hint_service)) -> dict[str, object]:
    hints = get_mock_hints(challenge_id)
    config = get_mock_hint_config(challenge_id)
    hint = next((h for h in hints if h.id == hint_id), None)
    if hint is None:
        raise HTTPException(status_code=404, detail={"error": "HINT_NOT_FOUND"})
    if config.progressive_chain and not service.check_progressive_chain(user_id, hint, hints):
        raise HTTPException(status_code=403, detail={"error": "HINT_PREREQUISITE_NOT_MET"})
    try:
        deduction = await service.unlock_hint(user_id, hint, challenge_id, config)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail={"error": str(exc)}) from exc
    return {"hint_id": hint.id, "content": hint.content, "points_deducted": str(deduction)}


@router.get("/hints/{hint_id}/preview")
async def hint_preview(hint_id: str, challenge_id: str, service: HintService = Depends(get_hint_service)) -> dict[str, str]:
    hints = get_mock_hints(challenge_id)
    hint = next((h for h in hints if h.id == hint_id), None)
    if hint is None:
        raise HTTPException(status_code=404, detail={"error": "HINT_NOT_FOUND"})
    return {"hint_id": hint.id, "preview": await service.get_hint_preview(hint)}


class AdminQuestionBulkCreate(BaseModel):
    challenge_id: str
    questions: list[dict[str, object]]


@router.post("/admin/mcq/questions")
async def admin_bulk_create_questions(payload: AdminQuestionBulkCreate) -> dict[str, object]:
    return {"created": len(payload.questions), "challenge_id": payload.challenge_id}


@router.patch("/admin/mcq/{challenge_id}/config")
async def admin_patch_mcq_config(challenge_id: str, passing_percentage: float, penalties: float) -> dict[str, object]:
    return {"challenge_id": challenge_id, "passing_percentage": passing_percentage, "penalties": penalties}


class AdminHintCreate(BaseModel):
    challenge_id: str
    content: str
    sequence_order: int = 0


@router.post("/admin/hints")
async def admin_create_hint(payload: AdminHintCreate) -> dict[str, object]:
    return {"challenge_id": payload.challenge_id, "sequence_order": payload.sequence_order}


class HintOrderUpdate(BaseModel):
    challenge_id: str
    ordered_hint_ids: list[str]


@router.put("/admin/hints/order")
async def admin_order_hints(payload: HintOrderUpdate) -> dict[str, object]:
    return {"challenge_id": payload.challenge_id, "ordered_hint_ids": payload.ordered_hint_ids}
