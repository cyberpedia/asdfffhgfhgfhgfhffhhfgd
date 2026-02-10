#!/usr/bin/env python3
"""Cerberus administrative CLI."""

from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import click


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@click.group()
def cli() -> None:
    """Cerberus admin operations."""


@cli.command("user:create")
@click.option("--username", required=True)
@click.option("--email", required=True)
def user_create(username: str, email: str) -> None:
    click.echo(f"[{_utc_now()}] queued create user username={username} email={email}")


@cli.command("challenge:deploy")
@click.option("--challenge-id", required=True)
@click.option("--profile", default="docker", show_default=True)
def challenge_deploy(challenge_id: str, profile: str) -> None:
    click.echo(f"[{_utc_now()}] deploy request challenge={challenge_id} profile={profile}")


@cli.command("backup:create")
@click.option("--target", default="all", show_default=True)
def backup_create(target: str) -> None:
    report_dir = Path("/opt/cerberus/reports")
    report_dir.mkdir(parents=True, exist_ok=True)
    out = report_dir / f"backup-request-{datetime.now().strftime('%Y%m%d%H%M%S')}.json"
    payload = {"requested_at": _utc_now(), "target": target}
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    click.echo(f"backup request written: {out}")


@cli.command("diagnostics")
def diagnostics() -> None:
    cmd = ["/opt/cerberus/scripts/health-check.sh"]
    result = subprocess.run(cmd, text=True, capture_output=True, check=False)
    click.echo(result.stdout)
    if result.returncode != 0:
        raise SystemExit(result.returncode)


if __name__ == "__main__":
    cli()
