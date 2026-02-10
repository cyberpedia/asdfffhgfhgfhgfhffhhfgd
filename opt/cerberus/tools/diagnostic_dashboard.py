#!/usr/bin/env python3
"""Generate a static diagnostic dashboard HTML snapshot."""

from __future__ import annotations

import html
import subprocess
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "docs" / "admin" / "diagnostic-dashboard.html"


def _run(cmd: list[str]) -> str:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    except FileNotFoundError:
        return f"command not found: {cmd[0]}"
    out = proc.stdout.strip() or proc.stderr.strip()
    return out


def main() -> None:
    docker_ps = _run(["docker", "ps", "--format", "table {{.Names}}\t{{.Status}}\t{{.Image}}"])
    disk = _run(["df", "-h"])
    now = datetime.now(timezone.utc).isoformat()
    content = f"""<!doctype html>
<html>
<head><meta charset='utf-8'><title>Cerberus Diagnostic Dashboard</title></head>
<body>
<h1>Cerberus Diagnostic Dashboard</h1>
<p>Generated: {html.escape(now)}</p>
<h2>Container Status</h2>
<pre>{html.escape(docker_ps)}</pre>
<h2>Disk Usage</h2>
<pre>{html.escape(disk)}</pre>
</body>
</html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(content, encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
