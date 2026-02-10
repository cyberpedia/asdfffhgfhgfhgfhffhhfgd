from __future__ import annotations

import asyncio
import uuid
from collections import deque
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Literal

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from services.health_checker import HealthChecker
from services.ad_manager import ADManager
from services.hardware_lab import HardwareLabManager
from services.koth_manager import KOTHManager
from services.programming_judge import ProgrammingJudge
from services.sandbox_docker import DockerSandboxConfig, DockerSandboxService
from services.sandbox_firecracker import FirecrackerSandboxConfig, FirecrackerSandboxService
from services.sandbox_terraform import TerraformSandboxConfig, TerraformSandboxService

ChallengeType = Literal[
    "web-php",
    "web-node",
    "web-python",
    "pwn-ubuntu",
    "crypto-static",
    "windows-rev",
    "ad-service",
    "cloud-sandbox",
    "hardware-lab",
]


class SpawnRequest(BaseModel):
    challenge_id: str
    user_id: str
    type: ChallengeType


class SpawnResponse(BaseModel):
    instance_id: str
    status: str


class ADFlagSubmissionRequest(BaseModel):
    attacker_team_id: str
    victim_team_id: str
    service_id: str
    flag: str


class ProgrammingSubmitRequest(BaseModel):
    challenge_id: str
    user_id: str
    language: str
    source_code: str


class HardwareReserveRequest(BaseModel):
    equipment_id: str
    user_id: str


@dataclass
class ChallengeInstance:
    instance_id: str
    challenge_id: str
    user_id: str
    challenge_type: ChallengeType
    backend: Literal["docker", "firecracker", "terraform", "static", "hardware"]
    created_at: datetime
    last_active_at: datetime
    status: Literal["queued", "spawning", "running", "destroyed", "error"] = "queued"
    retries: int = 0
    logs: deque[str] = field(default_factory=lambda: deque(maxlen=300))

    def touch(self) -> None:
        self.last_active_at = datetime.now(UTC)


class ChallengeManager:
    def __init__(self) -> None:
        self.instances: dict[str, ChallengeInstance] = {}
        self.queue: deque[SpawnRequest] = deque()
        self.max_running = 50
        self.health_checker = HealthChecker()
        self.docker = DockerSandboxService()
        self.firecracker = FirecrackerSandboxService()
        self.terraform = TerraformSandboxService()
        self.ad = ADManager()
        self.koth = KOTHManager()
        self.programming = ProgrammingJudge()
        self.hardware = HardwareLabManager()

    async def spawn(self, req: SpawnRequest) -> ChallengeInstance:
        if self._running_count() >= self.max_running:
            self.queue.append(req)
            instance_id = str(uuid.uuid4())
            queued = ChallengeInstance(
                instance_id=instance_id,
                challenge_id=req.challenge_id,
                user_id=req.user_id,
                challenge_type=req.type,
                backend=self._backend_for_type(req.type),
                created_at=datetime.now(UTC),
                last_active_at=datetime.now(UTC),
                status="queued",
            )
            queued.logs.append("resource pressure detected; request queued")
            self.instances[instance_id] = queued
            return queued

        return await self._spawn_with_retry(req)

    async def _spawn_with_retry(self, req: SpawnRequest) -> ChallengeInstance:
        instance_id = str(uuid.uuid4())
        instance = ChallengeInstance(
            instance_id=instance_id,
            challenge_id=req.challenge_id,
            user_id=req.user_id,
            challenge_type=req.type,
            backend=self._backend_for_type(req.type),
            created_at=datetime.now(UTC),
            last_active_at=datetime.now(UTC),
            status="spawning",
        )
        self.instances[instance_id] = instance

        for attempt in range(1, 4):
            instance.retries = attempt
            instance.logs.append(f"spawn attempt {attempt}/3")
            try:
                self._materialize(instance)
                instance.status = "running"
                instance.touch()
                instance.logs.append("spawn successful")
                return instance
            except Exception as exc:  # broad by design for retry envelope
                instance.logs.append(f"spawn failed: {exc}")
                await asyncio.sleep(2 ** attempt)

        instance.status = "error"
        instance.logs.append("spawn failed after retries")
        return instance

    def _materialize(self, instance: ChallengeInstance) -> None:
        if instance.backend == "docker":
            _ = self.docker.build_create_spec(
                instance.instance_id,
                DockerSandboxConfig(image=self._docker_image_for_type(instance.challenge_type)),
                allow_bind_service=instance.challenge_type in {"web-php", "web-node", "web-python"},
            )
        elif instance.backend == "firecracker":
            _ = self.firecracker.build_vm_spec(
                instance.instance_id,
                FirecrackerSandboxConfig(
                    kernel_image_path="/opt/cerberus/images/vmlinux.bin",
                    rootfs_image_path="/opt/cerberus/images/ubuntu22.ext4",
                    tap_device=f"tap-{instance.instance_id[:8]}",
                ),
            )
        elif instance.backend == "terraform":
            _ = self.terraform.build_plan(
                TerraformSandboxConfig(
                    provider="aws",
                    module_path="/opt/cerberus/orchestrator/templates/terraform/aws",
                    workspace=f"ch-{instance.instance_id[:8]}",
                    challenge_id=instance.challenge_id,
                    user_id=instance.user_id,
                )
            )
        else:
            # static/hardware types don't require compute spawn here.
            pass

    def status(self, instance_id: str) -> dict[str, object]:
        instance = self.instances.get(instance_id)
        if instance is None:
            raise KeyError(instance_id)
        instance.touch()
        return {
            "instance_id": instance.instance_id,
            "challenge_id": instance.challenge_id,
            "user_id": instance.user_id,
            "type": instance.challenge_type,
            "backend": instance.backend,
            "status": instance.status,
            "created_at": instance.created_at.isoformat(),
            "last_active_at": instance.last_active_at.isoformat(),
            "retries": instance.retries,
        }

    def destroy(self, instance_id: str) -> bool:
        instance = self.instances.get(instance_id)
        if instance is None:
            return False

        if instance.backend == "docker":
            self.docker.destroy(instance_id)
        elif instance.backend == "firecracker":
            self.firecracker.destroy(instance_id)
        elif instance.backend == "terraform":
            self.terraform.destroy(instance_id)

        instance.status = "destroyed"
        instance.logs.append("instance destroyed")
        return True

    def cleanup_idle(self, timeout_seconds: int = 7200) -> int:
        now = datetime.now(UTC)
        threshold = timedelta(seconds=timeout_seconds)
        candidates = [iid for iid, inst in self.instances.items() if inst.status == "running" and (now - inst.last_active_at) > threshold]
        for iid in candidates:
            self.destroy(iid)
        return len(candidates)

    def reap_zombies(self) -> int:
        zombie_ids = [iid for iid, inst in self.instances.items() if inst.status == "error"]
        for iid in zombie_ids:
            self.instances[iid].logs.append("zombie reaper cleaned metadata")
            self.instances[iid].status = "destroyed"
        return len(zombie_ids)

    def _running_count(self) -> int:
        return sum(1 for inst in self.instances.values() if inst.status == "running")

    @staticmethod
    def _backend_for_type(challenge_type: ChallengeType) -> Literal["docker", "firecracker", "terraform", "static", "hardware"]:
        if challenge_type in {"web-php", "web-node", "web-python", "pwn-ubuntu", "ad-service"}:
            return "docker"
        if challenge_type == "windows-rev":
            return "firecracker"
        if challenge_type == "cloud-sandbox":
            return "terraform"
        if challenge_type == "hardware-lab":
            return "hardware"
        return "static"

    @staticmethod
    def _docker_image_for_type(challenge_type: ChallengeType) -> str:
        mapping = {
            "web-php": "cerberus/ch-web-php:latest",
            "web-node": "cerberus/ch-web-node:latest",
            "web-python": "cerberus/ch-web-python:latest",
            "pwn-ubuntu": "cerberus/ch-pwn-ubuntu:glibc-2.37",
            "ad-service": "cerberus/ch-ad-service:latest",
            "crypto-static": "cerberus/ch-crypto-static:latest",
        }
        return mapping.get(challenge_type, "cerberus/ch-generic:latest")


manager = ChallengeManager()
app = FastAPI(title="Cerberus Orchestrator", version="1.0.0")


@app.post("/orchestrator/spawn", response_model=SpawnResponse)
async def spawn(req: SpawnRequest) -> SpawnResponse:
    inst = await manager.spawn(req)
    return SpawnResponse(instance_id=inst.instance_id, status=inst.status)


@app.get("/orchestrator/status/{instance_id}")
async def status(instance_id: str) -> dict[str, object]:
    try:
        return manager.status(instance_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail={"error": "INSTANCE_NOT_FOUND"}) from exc


@app.delete("/orchestrator/destroy/{instance_id}")
async def destroy(instance_id: str) -> dict[str, bool]:
    return {"destroyed": manager.destroy(instance_id)}


@app.get("/orchestrator/health")
async def health() -> dict[str, object]:
    return manager.health_checker.as_dict()


@app.websocket("/orchestrator/logs/{instance_id}")
async def logs_stream(ws: WebSocket, instance_id: str) -> None:
    await ws.accept()
    try:
        if instance_id not in manager.instances:
            await ws.send_json({"error": "INSTANCE_NOT_FOUND"})
            await ws.close()
            return

        cursor = 0
        while True:
            inst = manager.instances[instance_id]
            while cursor < len(inst.logs):
                await ws.send_text(list(inst.logs)[cursor])
                cursor += 1
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        return


@app.post("/orchestrator/ad/{game_id}/submit_flag")
async def ad_submit_flag(game_id: str, payload: ADFlagSubmissionRequest) -> dict[str, object]:
    if game_id not in manager.ad.games:
        manager.ad.create_game(challenge_id=game_id, teams=[payload.attacker_team_id, payload.victim_team_id], services=[payload.service_id])
        await manager.ad.run_tick(game_id)
    try:
        sub = manager.ad.submit_flag(game_id, payload.attacker_team_id, payload.victim_team_id, payload.service_id, payload.flag)
    except PermissionError as exc:
        raise HTTPException(status_code=429, detail={"error": str(exc)}) from exc
    return {
        "id": sub.id,
        "is_valid": sub.is_valid,
        "points_awarded": sub.points_awarded,
        "tick": sub.tick,
    }


@app.get("/orchestrator/ad/{game_id}/scoreboard")
async def ad_scoreboard(game_id: str) -> dict[str, object]:
    if game_id not in manager.ad.games:
        raise HTTPException(status_code=404, detail={"error": "AD_GAME_NOT_FOUND"})
    return {"game_id": game_id, "rows": manager.ad.scoreboard(game_id)}


@app.get("/orchestrator/koth/{challenge_id}/king")
async def koth_king(challenge_id: str) -> dict[str, object]:
    return manager.koth.get_king(challenge_id)


@app.post("/orchestrator/programming/submit")
async def programming_submit(payload: ProgrammingSubmitRequest) -> dict[str, object]:
    return manager.programming.submit(payload.challenge_id, payload.user_id, payload.language, payload.source_code)


@app.post("/orchestrator/hardware/reserve")
async def hardware_reserve(payload: HardwareReserveRequest) -> dict[str, object]:
    try:
        booking = manager.hardware.reserve(payload.equipment_id, payload.user_id)
    except PermissionError as exc:
        raise HTTPException(status_code=409, detail={"error": str(exc)}) from exc
    return {
        "reservation_id": booking.reservation_id,
        "equipment_id": booking.equipment_id,
        "user_id": booking.user_id,
        "start_at": booking.start_at.isoformat(),
        "end_at": booking.end_at.isoformat(),
        "idle_timeout_minutes": booking.idle_timeout_minutes,
    }
