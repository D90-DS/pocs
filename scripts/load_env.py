#!/usr/bin/env python3
"""Small .env loader for local interview scripts.

Loads `.env.local` first, then `.env`, without overriding existing process
environment variables. This keeps shell-injected secrets highest priority.
"""

from __future__ import annotations

import os
from pathlib import Path


def load_env(root: Path | None = None) -> list[Path]:
    """Load local env files and return the files that were found."""
    base = root or Path.cwd()
    loaded: list[Path] = []
    for name in (".env.local", ".env"):
        path = base / name
        if not path.exists():
            continue
        loaded.append(path)
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value
    return loaded


if __name__ == "__main__":
    found = load_env()
    print("Loaded env files:", ", ".join(str(path) for path in found) or "none")
