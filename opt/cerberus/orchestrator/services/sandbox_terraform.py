from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TerraformSandboxConfig:
    provider: str
    module_path: str
    workspace: str
    challenge_id: str
    user_id: str


class TerraformSandboxService:
    """Generates Terraform execution plans for cloud challenge sandboxes."""

    def build_plan(self, cfg: TerraformSandboxConfig) -> dict[str, object]:
        vars_payload: dict[str, str] = {
            "challenge_id": cfg.challenge_id,
            "user_id": cfg.user_id,
            "workspace": cfg.workspace,
        }
        return {
            "provider": cfg.provider,
            "module_path": cfg.module_path,
            "workspace": cfg.workspace,
            "init": ["terraform", "-chdir", cfg.module_path, "init", "-upgrade"],
            "apply": [
                "terraform",
                "-chdir",
                cfg.module_path,
                "apply",
                "-auto-approve",
                *[f"-var={k}={v}" for k, v in vars_payload.items()],
            ],
            "destroy": [
                "terraform",
                "-chdir",
                cfg.module_path,
                "destroy",
                "-auto-approve",
                *[f"-var={k}={v}" for k, v in vars_payload.items()],
            ],
        }

    def status(self, instance_id: str) -> dict[str, str]:
        return {
            "instance_id": instance_id,
            "backend": "terraform",
            "state": "provisioned",
        }

    def destroy(self, instance_id: str) -> bool:
        return True
