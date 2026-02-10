from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class DockerSandboxConfig:
    image: str
    cpu_quota: int = 50_000
    memory_limit: str = "512m"
    pids_limit: int = 256
    readonly_rootfs: bool = True
    idle_timeout_seconds: int = 7200
    expose_port: int = 8080


class DockerSandboxService:
    """Builds secure rootless Docker specs for challenge instances.

    Notes:
    - Uses Kata runtime for stronger isolation.
    - Drops all capabilities by default.
    - Uses read-only filesystem with tmpfs for /tmp.
    - Enforces no-new-privileges.
    """

    def build_create_spec(self, instance_id: str, cfg: DockerSandboxConfig, allow_bind_service: bool = False) -> dict[str, Any]:
        capabilities: list[str] = []
        if allow_bind_service:
            capabilities.append("NET_BIND_SERVICE")

        return {
            "name": f"cerberus-{instance_id}",
            "image": cfg.image,
            "runtime": "io.containerd.kata.v2",
            "host_config": {
                "network_mode": "cerberus-bridge",
                "cpu_quota": cfg.cpu_quota,
                "memory": cfg.memory_limit,
                "pids_limit": cfg.pids_limit,
                "readonly_rootfs": cfg.readonly_rootfs,
                "tmpfs": {"/tmp": "rw,nosuid,nodev,noexec,size=64m"},
                "security_opt": [
                    "no-new-privileges:true",
                    "seccomp=/opt/cerberus/orchestrator/configs/seccomp_profiles/default-deny.json",
                    "apparmor=cerberus-challenge",
                ],
                "cap_drop": ["ALL"],
                "cap_add": capabilities,
                "storage_opt": ["size=1G"],
            },
            "labels": {
                "cerberus.instance_id": instance_id,
                "cerberus.idle_timeout_seconds": str(cfg.idle_timeout_seconds),
            },
            "healthcheck": {
                "test": ["CMD", "curl", "-fsS", f"http://127.0.0.1:{cfg.expose_port}/health"],
                "interval": 30000000000,
                "timeout": 5000000000,
                "retries": 3,
            },
        }

    def status(self, instance_id: str) -> dict[str, str]:
        return {
            "instance_id": instance_id,
            "backend": "docker",
            "state": "running",
            "runtime": "kata",
        }

    def destroy(self, instance_id: str) -> bool:
        return True
