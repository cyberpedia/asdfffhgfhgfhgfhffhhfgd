from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from statistics import median


@dataclass(frozen=True)
class SolveEvent:
    challenge_id: str
    user_id: str
    category: str
    solve_time_seconds: int


class ChallengeAnalyticsService:
    def average_solve_time(self, events: list[SolveEvent], challenge_id: str) -> float:
        values = [e.solve_time_seconds for e in events if e.challenge_id == challenge_id]
        if not values:
            return 0.0
        return float(median(values))

    def drop_off_rate(self, attempted_users: set[str], solved_users: set[str]) -> float:
        if not attempted_users:
            return 0.0
        dropped = len(attempted_users - solved_users)
        return (dropped / len(attempted_users)) * 100

    def time_distribution(self, events: list[SolveEvent], challenge_id: str) -> dict[str, int]:
        buckets = Counter({"0-5m": 0, "5-15m": 0, "15-30m": 0, "30m+": 0})
        for event in events:
            if event.challenge_id != challenge_id:
                continue
            t = event.solve_time_seconds
            if t <= 300:
                buckets["0-5m"] += 1
            elif t <= 900:
                buckets["5-15m"] += 1
            elif t <= 1800:
                buckets["15-30m"] += 1
            else:
                buckets["30m+"] += 1
        return dict(buckets)


class UserSkillRadar:
    def derive_metrics(self, events: list[SolveEvent]) -> dict[str, float]:
        by_category: dict[str, list[int]] = {}
        for event in events:
            by_category.setdefault(event.category, []).append(event.solve_time_seconds)

        metrics: dict[str, float] = {}
        for category, times in by_category.items():
            metrics[category] = round(1000.0 / (1 + median(times)), 4)
        return metrics
