import hashlib
import hmac
import random
from collections import defaultdict, deque
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from app.domain.mcq.models import (
    AntiCheatSignals,
    Hint,
    HintConfig,
    HintUnlockMode,
    MCQChallenge,
    MCQQuestion,
    MCQSubmission,
    calculate_partial_credit,
)


class MCQService:
    def __init__(self) -> None:
        self._attempt_counts: dict[tuple[str, str], int] = defaultdict(int)
        self._rate_window: dict[tuple[str, str], deque[datetime]] = defaultdict(deque)
        self._recent_answers: dict[tuple[str, str], deque[tuple[str, ...]]] = defaultdict(lambda: deque(maxlen=10))

    async def get_questions_for_user(self, challenge: MCQChallenge, questions: list[MCQQuestion], user_id: str) -> list[MCQQuestion]:
        if not challenge.shuffle_options:
            return questions
        seed_input = f"{challenge.id}:{user_id}".encode()
        seed = int(hashlib.sha256(seed_input).hexdigest(), 16)
        rng = random.Random(seed)
        shuffled: list[MCQQuestion] = []
        for q in questions:
            opts = list(q.options)
            rng.shuffle(opts)
            shuffled.append(MCQQuestion(id=q.id, question_text=q.question_text, question_type=q.question_type, options=tuple(opts), difficulty_weight=q.difficulty_weight))
        return shuffled

    async def submit_answer(
        self,
        challenge: MCQChallenge,
        submission: MCQSubmission,
        user_id: str,
        correct_option_ids: set[str],
    ) -> tuple[Decimal, AntiCheatSignals]:
        key = (user_id, submission.challenge_id)
        now = datetime.now(UTC)
        window = self._rate_window[key]
        while window and (now - window[0]) > timedelta(minutes=1):
            window.popleft()
        if len(window) >= 5:
            raise ValueError("RATE_LIMIT_EXCEEDED")
        window.append(now)

        qkey = (user_id, submission.question_id)
        self._attempt_counts[qkey] += 1
        if self._attempt_counts[qkey] > challenge.max_attempts:
            raise PermissionError("ATTEMPT_LIMIT_EXCEEDED")

        signals = self._detect_anti_cheat(user_id, submission)
        selected = set(submission.selected_option_ids)
        if challenge.partial_credit:
            result = calculate_partial_credit(selected, correct_option_ids, challenge.points_per_question, challenge.penalty_per_wrong)
            return result.points_awarded, signals

        is_correct = selected == correct_option_ids
        return (challenge.points_per_question if is_correct else Decimal("0")), signals

    def _detect_anti_cheat(self, user_id: str, submission: MCQSubmission) -> AntiCheatSignals:
        reasons: list[str] = []
        if submission.time_spent_seconds < 10:
            reasons.append("rapid_submission")

        history_key = (user_id, submission.challenge_id)
        patterns = self._recent_answers[history_key]
        patterns.append(submission.selected_option_ids)
        if len(patterns) >= 5 and all(len(p) > 0 and p[0] == patterns[0][0] for p in patterns):
            reasons.append("first_option_bias")

        fingerprint = f"{submission.ip_address}:{submission.user_agent.strip().lower()}"
        if fingerprint.endswith(":"):
            reasons.append("fingerprint_incomplete")

        return AntiCheatSignals(suspicious=bool(reasons), reasons=tuple(reasons))


class HintService:
    def __init__(self) -> None:
        self._unlocked: set[tuple[str, str]] = set()
        self._deductions: dict[tuple[str, str], Decimal] = {}
        self._challenge_solved: set[tuple[str, str]] = set()

    async def get_available_hints(
        self,
        challenge_id: str,
        user_id: str,
        hints: list[Hint],
        config: HintConfig,
        challenge_started_at: datetime,
        attempt_count: int,
    ) -> list[Hint]:
        if (user_id, challenge_id) in self._challenge_solved:
            return []
        now = datetime.now(UTC)
        available: list[Hint] = []
        for hint in sorted(hints, key=lambda h: h.sequence_order):
            if self._is_unlocked(user_id, hint.id):
                available.append(hint)
                continue
            if not config.enabled:
                continue
            if config.progressive_chain and not self.check_progressive_chain(user_id, hint, hints):
                continue
            if hint.unlock_after_minutes is not None:
                elapsed = now - challenge_started_at
                if elapsed < timedelta(minutes=hint.unlock_after_minutes):
                    continue
            if hint.unlock_after_attempts is not None and attempt_count < hint.unlock_after_attempts:
                continue
            available.append(hint)
        return available

    async def unlock_hint(self, user_id: str, hint: Hint, challenge_id: str, config: HintConfig) -> Decimal:
        if (user_id, challenge_id) in self._challenge_solved:
            raise PermissionError("CHALLENGE_ALREADY_SOLVED")
        key = (user_id, hint.id)
        if key in self._unlocked:
            return self._deductions.get(key, Decimal("0"))
        deduction = hint.custom_cost if hint.custom_cost is not None else config.deduction_value
        self._unlocked.add(key)
        self._deductions[key] = deduction
        return deduction

    async def get_hint_preview(self, hint: Hint, max_length: int = 80) -> str:
        teaser = hint.content[:max_length]
        if len(hint.content) > max_length:
            teaser = f"{teaser}..."
        return teaser

    def check_progressive_chain(self, user_id: str, hint: Hint, hints: list[Hint]) -> bool:
        if hint.unlock_after_hint_id is not None:
            return self._is_unlocked(user_id, hint.unlock_after_hint_id)
        if hint.sequence_order <= 0:
            return True
        prior = [h for h in hints if h.sequence_order == (hint.sequence_order - 1)]
        if not prior:
            return True
        return self._is_unlocked(user_id, prior[0].id)

    def mark_challenge_solved(self, user_id: str, challenge_id: str) -> None:
        self._challenge_solved.add((user_id, challenge_id))

    def _is_unlocked(self, user_id: str, hint_id: str) -> bool:
        return (user_id, hint_id) in self._unlocked


def deterministic_hmac_seed(secret: str, challenge_id: str, user_id: str) -> int:
    digest = hmac.new(secret.encode(), f"{challenge_id}:{user_id}".encode(), hashlib.sha256).hexdigest()
    return int(digest[:16], 16)
