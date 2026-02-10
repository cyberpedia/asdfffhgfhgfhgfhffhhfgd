from dataclasses import dataclass
from enum import StrEnum


class Role(StrEnum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    PLAYER = "player"


@dataclass(frozen=True)
class User:
    id: str
    tenant_id: str
    username: str
    email: str
    password_hash: str
    role: Role

    def can_manage_platform(self) -> bool:
        return self.role in {Role.SUPER_ADMIN, Role.ADMIN}
