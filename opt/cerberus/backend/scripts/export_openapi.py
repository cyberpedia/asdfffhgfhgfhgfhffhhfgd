#!/usr/bin/env python3
"""Export FastAPI OpenAPI schema to docs/api/openapi.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.main import app


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "api" / "openapi.json"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    spec = app.openapi()
    OUT.write_text(json.dumps(spec, indent=2, sort_keys=True), encoding="utf-8")
    print(f"OpenAPI written to {OUT}")


if __name__ == "__main__":
    main()
