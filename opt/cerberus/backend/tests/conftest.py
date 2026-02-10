from decimal import Decimal

import pytest

from app.domain.mcq.models import MCQChallenge, MCQOption, MCQQuestion, QuestionType


@pytest.fixture
def mcq_challenge_fixture() -> tuple[MCQChallenge, list[MCQQuestion]]:
    challenge = MCQChallenge(
        id="fixture-challenge",
        tenant_id="fixture-tenant",
        partial_credit=True,
        points_per_question=Decimal("100"),
        penalty_per_wrong=Decimal("10"),
    )
    questions = [
        MCQQuestion(
            id="q1",
            question_text="Network protocol?",
            question_type=QuestionType.SINGLE,
            options=(
                MCQOption(id="q1o1", option_text="HTTP", is_correct=True),
                MCQOption(id="q1o2", option_text="JPEG", is_correct=False),
            ),
        ),
        MCQQuestion(
            id="q2",
            question_text="Pick true statements",
            question_type=QuestionType.MULTIPLE,
            options=(
                MCQOption(id="q2o1", option_text="DNS resolves names", is_correct=True),
                MCQOption(id="q2o2", option_text="PNG is transport", is_correct=False),
                MCQOption(id="q2o3", option_text="TLS encrypts", is_correct=True),
            ),
        ),
        MCQQuestion(
            id="q3",
            question_text="2+2 == 4",
            question_type=QuestionType.TRUE_FALSE,
            options=(
                MCQOption(id="q3o1", option_text="True", is_correct=True),
                MCQOption(id="q3o2", option_text="False", is_correct=False),
            ),
        ),
    ]
    return challenge, questions
