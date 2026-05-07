#!/usr/bin/env python3
"""Safely write one secret value into `.env.local` without printing it.

Prefer passing the value on stdin so it does not appear in shell history:

    printf '%s' "$OPENAI_API_KEY" | python scripts/write_env_secret.py OPENAI_API_KEY
"""

from __future__ import annotations

import argparse
import os
import re
import stat
import sys
from pathlib import Path

ENV_NAME_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")
DEFAULT_ENV_FILE = Path(".env.local")


class SecretWriteError(ValueError):
    """Raised when a requested env write would be unsafe or invalid."""


def parse_env_lines(text: str) -> tuple[list[str], dict[str, int]]:
    """Return existing lines and a map of KEY -> line index for assignments."""
    lines = text.splitlines()
    positions: dict[str, int] = {}
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key = stripped.split("=", 1)[0].strip()
        if ENV_NAME_RE.match(key):
            positions[key] = index
    return lines, positions


def shell_quote_env_value(value: str) -> str:
    """Quote an env value for a simple dotenv file."""
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def update_env_text(existing: str, key: str, value: str) -> str:
    """Insert or update one key in dotenv text."""
    if not ENV_NAME_RE.match(key):
        raise SecretWriteError(f"Invalid environment variable name: {key}")
    if not value.strip():
        raise SecretWriteError("Secret value must not be empty")
    if "\n" in value or "\r" in value:
        raise SecretWriteError("Secret value must be a single line")

    assignment = f"{key}={shell_quote_env_value(value.strip())}"
    lines, positions = parse_env_lines(existing)
    if key in positions:
        lines[positions[key]] = assignment
    else:
        if lines and lines[-1].strip():
            lines.append("")
        lines.append(assignment)
    return "\n".join(lines).rstrip() + "\n"


def write_secret(env_file: Path, key: str, value: str) -> None:
    existing = env_file.read_text(encoding="utf-8") if env_file.exists() else ""
    updated = update_env_text(existing, key, value)
    env_file.write_text(updated, encoding="utf-8")
    os.chmod(env_file, stat.S_IRUSR | stat.S_IWUSR)


def read_secret_from_stdin() -> str:
    if sys.stdin.isatty():
        raise SecretWriteError("Pass the secret on stdin; refusing to prompt or echo secrets")
    return sys.stdin.read().strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", help="Environment variable name to write, e.g. OPENAI_API_KEY")
    parser.add_argument("--env-file", type=Path, default=DEFAULT_ENV_FILE, help="dotenv file to update")
    args = parser.parse_args()

    try:
        write_secret(args.env_file, args.key, read_secret_from_stdin())
    except SecretWriteError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(f"Updated {args.env_file} with {args.key}; value was not printed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
