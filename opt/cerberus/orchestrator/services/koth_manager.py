from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime


@dataclass
class KOTHOwnership:
    id: str
    challenge_id: str
    team_id: str
    owned_since: datetime
    last_checked: datetime
    proof_token: str


class KOTHManager:
    def __init__(self) -> None:
        self.ownership: dict[str, KOTHOwnership] = {}
        self.minute_points: dict[tuple[str, str], int] = {}

    def update_owner(self, challenge_id: str, team_id: str, proof_token: str) -> dict[str, object]:
        now = datetime.now(UTC)
        current = self.ownership.get(challenge_id)
        if current and current.team_id == team_id:
            current.last_checked = now
            self.minute_points[(challenge_id, team_id)] = self.minute_points.get((challenge_id, team_id), 0) + 1
            return {"event": "koth.ownership_change", "changed": False, "team_id": team_id}

        record = KOTHOwnership(
            id=str(uuid.uuid4()),
            challenge_id=challenge_id,
            team_id=team_id,
            owned_since=now,
            last_checked=now,
            proof_token=proof_token,
        )
        self.ownership[challenge_id] = record
        self.minute_points[(challenge_id, team_id)] = self.minute_points.get((challenge_id, team_id), 0) + 1
        return {"event": "koth.ownership_change", "changed": True, "team_id": team_id}

    def get_king(self, challenge_id: str) -> dict[str, object]:
        record = self.ownership.get(challenge_id)
        if record is None:
            return {"challenge_id": challenge_id, "king": None, "owned_since": None, "points": 0}
        points = self.minute_points.get((challenge_id, record.team_id), 0)
        return {
            "challenge_id": challenge_id,
            "king": record.team_id,
            "owned_since": record.owned_since.isoformat(),
            "proof_token": record.proof_token,
            "points": points,
        }
