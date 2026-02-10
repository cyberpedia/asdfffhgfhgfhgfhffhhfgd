from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class PrivacyMode(StrEnum):
    FULL = "full"
    ANONYMOUS = "anonymous"
    STEALTH = "stealth"
    DELAYED = "delayed"


@dataclass(frozen=True)
class SolveData:
    team_id: str
    team_name: str
    user_id: str | None
    challenge_id: str
    solved_at: datetime
    score: int


class AnonymizationService:
    def get_display_name(self, team_id: str, mode: PrivacyMode) -> str:
        if mode != PrivacyMode.ANONYMOUS:
            return team_id
        hashed = int(hashlib.sha256(team_id.encode()).hexdigest()[:8], 16)
        return f"Team #{hashed % 10000:04d}"

    def get_anonymous_avatar(self, team_id: str) -> str:
        seed = hashlib.sha256(team_id.encode()).hexdigest()[:12]
        return f"identicon:{seed}"


class VisibilityFilter:
    def __init__(self, anonymizer: AnonymizationService | None = None) -> None:
        self.anonymizer = anonymizer or AnonymizationService()

    def filter_solve(self, solve: SolveData, user_role: str, mode: PrivacyMode) -> dict[str, object]:
        if user_role in {"admin", "super_admin"}:
            mode = PrivacyMode.FULL

        if mode == PrivacyMode.FULL:
            return {
                "team_id": solve.team_id,
                "team_name": solve.team_name,
                "challenge_id": solve.challenge_id,
                "solved_at": solve.solved_at.isoformat(),
                "score": solve.score,
            }

        if mode == PrivacyMode.ANONYMOUS:
            return {
                "team_id": solve.team_id,
                "team_name": self.anonymizer.get_display_name(solve.team_id, mode),
                "avatar": self.anonymizer.get_anonymous_avatar(solve.team_id),
                "challenge_id": solve.challenge_id,
                "solved_at": solve.solved_at.isoformat(),
                "score": solve.score,
            }

        if mode == PrivacyMode.STEALTH:
            return {
                "challenge_id": solve.challenge_id,
                "status": "solved",
            }

        # delayed mode returns solve payload but caller should apply release queue.
        return {
            "team_id": solve.team_id,
            "team_name": self.anonymizer.get_display_name(solve.team_id, PrivacyMode.ANONYMOUS),
            "challenge_id": solve.challenge_id,
            "solved_at": solve.solved_at.isoformat(),
            "score": solve.score,
            "visibility": "delayed",
        }
