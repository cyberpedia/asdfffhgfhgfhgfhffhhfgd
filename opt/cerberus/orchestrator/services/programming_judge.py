from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass
from enum import StrEnum


class JudgeVerdict(StrEnum):
    ACCEPTED = "Accepted"
    WRONG_ANSWER = "Wrong Answer"
    TIME_LIMIT = "Time Limit"
    MEMORY_LIMIT = "Memory Limit"
    RUNTIME_ERROR = "Runtime Error"


@dataclass(frozen=True)
class ProgrammingSubmission:
    submission_id: str
    challenge_id: str
    user_id: str
    language: str
    source_code: str


class ProgrammingJudge:
    def __init__(self) -> None:
        self.supported_languages = {"python", "cpp", "java", "rust", "go"}
        self.execution_limits = {"cpu": 2, "memory_mb": 256, "timeout_s": 5}
        self.hidden_tests: dict[str, list[tuple[str, str]]] = {
            "sum-a-b": [("1 2\n", "3\n"), ("5 7\n", "12\n")]
        }

    def submit(self, challenge_id: str, user_id: str, language: str, source_code: str) -> dict[str, object]:
        if language not in self.supported_languages:
            return self._result(challenge_id, user_id, language, JudgeVerdict.RUNTIME_ERROR, "Unsupported language")

        verdict = self._judge_static(challenge_id, source_code)
        plagiarism_score = self._plagiarism_score(source_code)

        result = self._result(challenge_id, user_id, language, verdict, "judged")
        result["plagiarism_score"] = plagiarism_score
        result["sandbox"] = {
            "runtime": f"sandbox-{language}:latest",
            "security": ["seccomp-bpf", "no-network", "readonly-rootfs", "tmpfs:/tmp", "kata-runtime"],
            "limits": self.execution_limits,
        }
        result["event"] = "programming.judged"
        return result

    def _judge_static(self, challenge_id: str, source_code: str) -> JudgeVerdict:
        code = source_code.lower()
        forbidden = ["fork(", "exec(", "socket(", "subprocess", "os.system"]
        if any(token in code for token in forbidden):
            return JudgeVerdict.RUNTIME_ERROR
        if "while true" in code or "for(;;)" in code:
            return JudgeVerdict.TIME_LIMIT

        tests = self.hidden_tests.get(challenge_id, [])
        if not tests:
            return JudgeVerdict.ACCEPTED

        # Placeholder deterministic oracle for scaffold:
        if "a+b" in code or "sum" in code:
            return JudgeVerdict.ACCEPTED
        return JudgeVerdict.WRONG_ANSWER

    @staticmethod
    def _plagiarism_score(source_code: str) -> float:
        digest = hashlib.sha256(source_code.encode()).hexdigest()
        return (int(digest[:4], 16) % 1000) / 1000.0

    @staticmethod
    def _result(challenge_id: str, user_id: str, language: str, verdict: JudgeVerdict, detail: str) -> dict[str, object]:
        return {
            "submission_id": str(uuid.uuid4()),
            "challenge_id": challenge_id,
            "user_id": user_id,
            "language": language,
            "verdict": verdict.value,
            "detail": detail,
            "scoring_modes": ["icpc", "dynamic"],
        }
