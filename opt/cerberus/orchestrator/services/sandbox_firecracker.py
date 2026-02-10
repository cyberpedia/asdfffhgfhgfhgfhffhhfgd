from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class FirecrackerSandboxConfig:
    kernel_image_path: str
    rootfs_image_path: str
    vcpu_count: int = 2
    mem_mib: int = 512
    tap_device: str = "tap0"
    boot_timeout_seconds: int = 5


class FirecrackerSandboxService:
    """Creates microVM specs using Firecracker + jailer isolation."""

    def build_vm_spec(self, instance_id: str, cfg: FirecrackerSandboxConfig) -> dict[str, Any]:
        return {
            "instance_id": instance_id,
            "api_socket": f"/run/cerberus/firecracker/{instance_id}.sock",
            "jailer": {
                "enabled": True,
                "chroot_base_dir": "/srv/jailer",
                "daemonize": True,
                "no_new_privs": True,
            },
            "machine_config": {
                "vcpu_count": cfg.vcpu_count,
                "mem_size_mib": cfg.mem_mib,
                "smt": False,
            },
            "boot_source": {
                "kernel_image_path": cfg.kernel_image_path,
                "boot_args": "console=ttyS0 reboot=k panic=1 pci=off",
            },
            "drives": [
                {
                    "drive_id": "rootfs",
                    "path_on_host": cfg.rootfs_image_path,
                    "is_root_device": True,
                    "is_read_only": False,
                }
            ],
            "network_interfaces": [
                {
                    "iface_id": "eth0",
                    "guest_mac": "AA:FC:00:00:00:01",
                    "host_dev_name": cfg.tap_device,
                }
            ],
            "boot_timeout_seconds": cfg.boot_timeout_seconds,
        }

    def status(self, instance_id: str) -> dict[str, str]:
        return {
            "instance_id": instance_id,
            "backend": "firecracker",
            "state": "running",
            "boot_target": "5s",
        }

    def destroy(self, instance_id: str) -> bool:
        return True
