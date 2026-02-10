from dataclasses import dataclass, field
from enum import StrEnum


class ChallengeType(StrEnum):
    STATIC = "static"
    CONTAINERIZED = "containerized"
    VM = "vm"
    CLOUD = "cloud"


@dataclass(frozen=True)
class Challenge:
    id: str
    tenant_id: str
    title: str
    points: int
    challenge_type: ChallengeType
    prerequisites: list[str] = field(default_factory=list)

    def unlocked_by(self, solved_ids: set[str]) -> bool:
        return all(prereq in solved_ids for prereq in self.prerequisites)
