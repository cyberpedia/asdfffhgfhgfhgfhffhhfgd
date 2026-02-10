from dataclasses import dataclass


@dataclass(frozen=True)
class Submission:
    tenant_id: str
    user_id: str
    challenge_id: str
    submitted_flag: str
    anti_cheat_context: dict[str, str]
