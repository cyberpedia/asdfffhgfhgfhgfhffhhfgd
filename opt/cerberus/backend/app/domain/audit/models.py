from dataclasses import dataclass
from datetime import UTC, datetime


@dataclass(frozen=True)
class AuditEvent:
    tenant_id: str
    actor_user_id: str | None
    action: str
    target_type: str
    target_id: str
    detail: dict[str, str]
    created_at: datetime = datetime.now(UTC)
