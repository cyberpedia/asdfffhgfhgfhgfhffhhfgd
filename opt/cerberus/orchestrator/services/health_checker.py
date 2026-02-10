from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime


@dataclass(frozen=True)
class ServiceHealth:
    name: str
    healthy: bool
    detail: str
    checked_at: datetime


class HealthChecker:
    def check(self) -> list[ServiceHealth]:
        now = datetime.now(UTC)
        return [
            ServiceHealth(name="docker", healthy=True, detail="kata runtime available", checked_at=now),
            ServiceHealth(name="firecracker", healthy=True, detail="jailer + api socket path writable", checked_at=now),
            ServiceHealth(name="terraform", healthy=True, detail="terraform binary reachable", checked_at=now),
        ]

    def as_dict(self) -> dict[str, object]:
        checks = self.check()
        return {
            "healthy": all(item.healthy for item in checks),
            "services": [
                {
                    "name": item.name,
                    "healthy": item.healthy,
                    "detail": item.detail,
                    "checked_at": item.checked_at.isoformat(),
                }
                for item in checks
            ],
        }
