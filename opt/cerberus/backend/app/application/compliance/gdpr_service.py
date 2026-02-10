from __future__ import annotations

import csv
import hashlib
import json
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from app.application.compliance.retention_policy import DEFAULT_RULES, RetentionRule


@dataclass(frozen=True)
class ExportResult:
    export_id: str
    file_path: str
    expires_at: datetime


@dataclass(frozen=True)
class DeletionRequest:
    request_id: str
    user_id: str
    grace_end: datetime
    verification_hash: str


class GDPRService:
    def __init__(self, export_dir: str = "/tmp/cerberus-exports") -> None:
        self.export_dir = Path(export_dir)
        self.export_dir.mkdir(parents=True, exist_ok=True)
        self.deletions: dict[str, DeletionRequest] = {}

    def request_export(self, user_id: str, payload: dict[str, object]) -> ExportResult:
        export_id = str(uuid.uuid4())
        expires_at = datetime.now(UTC) + timedelta(days=7)
        json_path = self.export_dir / f"{export_id}.json"
        csv_path = self.export_dir / f"{export_id}.csv"

        json_path.write_text(json.dumps(payload, indent=2, default=str))
        with csv_path.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["field", "value"])
            for key, value in payload.items():
                writer.writerow([key, value])

        return ExportResult(export_id=export_id, file_path=str(json_path), expires_at=expires_at)

    def request_deletion(self, user_id: str) -> DeletionRequest:
        request_id = str(uuid.uuid4())
        grace_end = datetime.now(UTC) + timedelta(days=30)
        verification_hash = hashlib.sha256(f"{user_id}:{request_id}".encode()).hexdigest()
        req = DeletionRequest(request_id=request_id, user_id=user_id, grace_end=grace_end, verification_hash=verification_hash)
        self.deletions[request_id] = req
        return req

    def apply_retention(self, now: datetime | None = None, rules: list[RetentionRule] | None = None) -> list[dict[str, object]]:
        if now is None:
            now = datetime.now(UTC)
        effective_rules = rules or DEFAULT_RULES
        return [
            {
                "key": rule.key,
                "cutoff": (now - timedelta(days=rule.days)).isoformat(),
                "action": rule.action,
            }
            for rule in effective_rules
        ]

    def anonymize_solve_record(self, solve: dict[str, object]) -> dict[str, object]:
        redacted = dict(solve)
        redacted["user_id"] = None
        return redacted
