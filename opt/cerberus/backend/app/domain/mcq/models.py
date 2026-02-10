from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum


class QuestionType(StrEnum):
    SINGLE = "single"
    MULTIPLE = "multiple"
    TRUE_FALSE = "true_false"


class HintUnlockMode(StrEnum):
    MANUAL = "manual"
    TIMED = "timed"
    PROGRESSIVE = "progressive"
    ATTEMPT_BASED = "attempt_based"
    PURCHASE = "purchase"


@dataclass(frozen=True)
class MCQOption:
    id: str
    option_text: str
    is_correct: bool = False
    explanation: str | None = None


@dataclass(frozen=True)
class MCQQuestion:
    id: str
    question_text: str
    question_type: QuestionType
    options: tuple[MCQOption, ...]
    difficulty_weight: Decimal = Decimal("1.00")


@dataclass(frozen=True)
class MCQChallenge:
    id: str
    tenant_id: str
    allow_multiple_answers: bool = False
    shuffle_options: bool = True
    max_attempts: int = 3
    points_per_question: Decimal = Decimal("0")
    penalty_per_wrong: Decimal = Decimal("0")
    partial_credit: bool = False
    passing_percentage: Decimal = Decimal("70.00")


@dataclass(frozen=True)
class HintConfig:
    challenge_id: str
    enabled: bool = True
    unlock_mode: HintUnlockMode = HintUnlockMode.MANUAL
    auto_unlock_minutes: int | None = None
    progressive_chain: bool = False
    deduction_value: Decimal = Decimal("10.00")


@dataclass(frozen=True)
class Hint:
    id: str
    challenge_id: str
    content: str
    sequence_order: int = 0
    unlock_after_minutes: int | None = None
    unlock_after_attempts: int | None = None
    unlock_after_hint_id: str | None = None
    custom_cost: Decimal | None = None


@dataclass(frozen=True)
class MCQSubmission:
    challenge_id: str
    question_id: str
    selected_option_ids: tuple[str, ...]
    time_spent_seconds: int
    ip_address: str
    user_agent: str


@dataclass(frozen=True)
class AntiCheatSignals:
    suspicious: bool
    reasons: tuple[str, ...] = field(default_factory=tuple)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True)
class PartialCreditResult:
    points_awarded: Decimal
    is_correct: bool


def calculate_partial_credit(selected_ids: set[str], correct_ids: set[str], max_points: Decimal, penalty_per_wrong: Decimal) -> PartialCreditResult:
    if not correct_ids:
        return PartialCreditResult(points_awarded=Decimal("0"), is_correct=False)

    if selected_ids == correct_ids:
        return PartialCreditResult(points_awarded=max_points, is_correct=True)

    correct_selected = len(selected_ids & correct_ids)
    wrong_selected = len(selected_ids - correct_ids)
    raw = (Decimal(correct_selected) / Decimal(len(correct_ids))) * max_points
    penalty = Decimal(wrong_selected) * penalty_per_wrong
    points = max(Decimal("0"), raw - penalty)
    return PartialCreditResult(points_awarded=points, is_correct=False)
