from dataclasses import dataclass


@dataclass(frozen=True)
class RetentionRule:
    key: str
    days: int
    action: str


DEFAULT_RULES: list[RetentionRule] = [
    RetentionRule(key="session_logs", days=30, action="delete"),
    RetentionRule(key="solves", days=730, action="anonymize"),
    RetentionRule(key="audit_logs", days=2555, action="archive"),
]
