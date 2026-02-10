from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from app.application.mcq.services import HintService, MCQService
from app.domain.mcq.models import Hint, HintConfig, HintUnlockMode, MCQChallenge, MCQOption, MCQQuestion, MCQSubmission, QuestionType


@pytest.mark.asyncio
async def test_shuffle_determinism_same_user_same_order(mcq_challenge_fixture: tuple[MCQChallenge, list[MCQQuestion]]) -> None:
    service = MCQService()
    challenge, questions = mcq_challenge_fixture
    a = await service.get_questions_for_user(challenge, questions, "u1")
    b = await service.get_questions_for_user(challenge, questions, "u1")
    assert [o.id for o in a[0].options] == [o.id for o in b[0].options]


@pytest.mark.asyncio
async def test_partial_credit_calculation() -> None:
    service = MCQService()
    challenge = MCQChallenge(
        id="c1",
        tenant_id="t1",
        partial_credit=True,
        points_per_question=Decimal("100"),
        penalty_per_wrong=Decimal("10"),
    )
    submission = MCQSubmission(
        challenge_id="c1",
        question_id="q1",
        selected_option_ids=("a", "x"),
        time_spent_seconds=12,
        ip_address="127.0.0.1",
        user_agent="pytest",
    )
    points, _signals = await service.submit_answer(challenge, submission, "u1", {"a", "b"})
    assert points == Decimal("40")


@pytest.mark.asyncio
async def test_progressive_hint_unlock_sequence() -> None:
    service = HintService()
    challenge_id = "c1"
    user_id = "u1"
    cfg = HintConfig(challenge_id=challenge_id, unlock_mode=HintUnlockMode.PROGRESSIVE, progressive_chain=True)
    hints = [
        Hint(id="h1", challenge_id=challenge_id, content="first", sequence_order=0),
        Hint(id="h2", challenge_id=challenge_id, content="second", sequence_order=1, unlock_after_hint_id="h1"),
    ]

    available = await service.get_available_hints(challenge_id, user_id, hints, cfg, datetime.now(UTC) - timedelta(minutes=30), 0)
    assert [h.id for h in available] == ["h1"]

    deduction = await service.unlock_hint(user_id, hints[0], challenge_id, cfg)
    assert deduction == Decimal("10.00")

    available2 = await service.get_available_hints(challenge_id, user_id, hints, cfg, datetime.now(UTC) - timedelta(minutes=30), 0)
    assert [h.id for h in available2] == ["h1", "h2"]
