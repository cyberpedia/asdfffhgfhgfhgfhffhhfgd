from __future__ import annotations

import asyncio
import hashlib
import hmac
import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Protocol


class BaseChecker(Protocol):
    async def check_service(self, team_id: str) -> bool: ...
    async def put_flag(self, team_id: str, flag: str, tick: int) -> bool: ...
    async def get_flag(self, team_id: str, flag: str, tick: int) -> bool: ...


@dataclass
class ADGame:
    id: str
    challenge_id: str
    tick_duration: int = 300
    current_tick: int = 0
    status: str = "running"
    teams: list[str] = field(default_factory=list)
    services: list[str] = field(default_factory=list)


@dataclass
class ADScore:
    team_id: str
    game_id: str
    tick: int
    sla_points: int = 0
    offense_points: int = 0
    defense_points: int = 0

    @property
    def total_score(self) -> int:
        return self.sla_points + self.offense_points + self.defense_points


@dataclass
class ADSubmission:
    id: str
    game_id: str
    attacker_team_id: str
    victim_team_id: str
    service_id: str
    flag_hash: str
    tick: int
    is_valid: bool
    points_awarded: int
    submitted_at: datetime


class ADManager:
    def __init__(self, secret: str = "cerberus-ad-secret") -> None:
        self.secret = secret.encode()
        self.games: dict[str, ADGame] = {}
        self.flags: dict[tuple[str, int, str, str], str] = {}
        self.scores: dict[tuple[str, str, int], ADScore] = {}
        self.submissions: list[ADSubmission] = []
        self._rate_limit: dict[tuple[str, int, str], int] = {}
        self._runner_tasks: dict[str, asyncio.Task[None]] = {}

    def create_game(self, challenge_id: str, teams: list[str], services: list[str], tick_duration: int = 300) -> ADGame:
        game_id = str(uuid.uuid4())
        game = ADGame(id=game_id, challenge_id=challenge_id, tick_duration=tick_duration, teams=teams, services=services)
        self.games[game_id] = game
        return game

    def generate_flag(self, game_id: str, tick: int, service_id: str, team_id: str) -> str:
        raw = f"{game_id}:{tick}:{service_id}:{team_id}".encode()
        digest = hmac.new(self.secret, raw, hashlib.sha256).hexdigest()
        flag = f"FLAG{{{digest[:32]}}}"
        self.flags[(game_id, tick, service_id, team_id)] = hashlib.sha256(flag.encode()).hexdigest()
        return flag

    async def run_tick(self, game_id: str, checker: BaseChecker | None = None) -> dict[str, object]:
        game = self.games[game_id]
        game.current_tick += 1
        tick = game.current_tick

        for team in game.teams:
            sla = 0
            defense = 0
            for service in game.services:
                flag = self.generate_flag(game.id, tick, service, team)
                if checker is not None:
                    await checker.put_flag(team, flag, tick)
                    alive = await checker.check_service(team)
                    defend_ok = await checker.get_flag(team, flag, tick)
                    if alive:
                        sla += 10
                    if defend_ok:
                        defense += 5
                else:
                    sla += 10
                    defense += 5
            score = ADScore(team_id=team, game_id=game.id, tick=tick, sla_points=sla, defense_points=defense)
            self.scores[(team, game.id, tick)] = score

        return {
            "event": "ad.new_tick",
            "game_id": game.id,
            "tick": tick,
            "status": game.status,
        }

    def submit_flag(self, game_id: str, attacker_team_id: str, victim_team_id: str, service_id: str, flag: str) -> ADSubmission:
        game = self.games[game_id]
        tick = game.current_tick
        limiter_key = (attacker_team_id, tick, service_id)
        current = self._rate_limit.get(limiter_key, 0)
        if current >= 25:
            raise PermissionError("RATE_LIMIT_PER_TICK_EXCEEDED")
        self._rate_limit[limiter_key] = current + 1

        flag_hash = hashlib.sha256(flag.encode()).hexdigest()
        expected = self.flags.get((game_id, tick, service_id, victim_team_id))
        valid = expected == flag_hash
        points = 20 if valid else 0

        sub = ADSubmission(
            id=str(uuid.uuid4()),
            game_id=game_id,
            attacker_team_id=attacker_team_id,
            victim_team_id=victim_team_id,
            service_id=service_id,
            flag_hash=flag_hash,
            tick=tick,
            is_valid=valid,
            points_awarded=points,
            submitted_at=datetime.now(UTC),
        )
        self.submissions.append(sub)

        score = self.scores.get((attacker_team_id, game_id, tick))
        if score is None:
            score = ADScore(team_id=attacker_team_id, game_id=game_id, tick=tick)
            self.scores[(attacker_team_id, game_id, tick)] = score
        score.offense_points += points
        return sub

    def scoreboard(self, game_id: str) -> list[dict[str, object]]:
        game = self.games[game_id]
        rows: list[dict[str, object]] = []
        for team in game.teams:
            total_sla = total_off = total_def = 0
            for tick in range(1, game.current_tick + 1):
                score = self.scores.get((team, game_id, tick))
                if score is None:
                    continue
                total_sla += score.sla_points
                total_off += score.offense_points
                total_def += score.defense_points
            rows.append(
                {
                    "team_id": team,
                    "sla_points": total_sla,
                    "offense_points": total_off,
                    "defense_points": total_def,
                    "total_score": total_sla + total_off + total_def,
                }
            )
        rows.sort(key=lambda x: int(x["total_score"]), reverse=True)
        return rows
