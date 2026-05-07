#!/usr/bin/env python3
"""Check whether local API-key environment is ready for agentic rehearsal."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from load_env import load_env

MODEL_KEYS = ("OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY")
LANGFUSE_KEYS = ("LANGFUSE_BASE_URL", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY")
OPTIONAL_KEYS = ("HF_TOKEN", "GITHUB_TOKEN", "LITELLM_MASTER_KEY")


def present(name: str) -> bool:
    return bool(os.environ.get(name, "").strip())


def mask(name: str) -> str:
    value = os.environ.get(name, "")
    if not value:
        return "missing"
    if len(value) <= 8:
        return "set"
    return f"set ({value[:4]}...{value[-4:]})"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-langfuse", action="store_true", help="fail if Langfuse keys are missing")
    args = parser.parse_args()

    loaded = load_env(Path.cwd())
    print("Env files:", ", ".join(path.name for path in loaded) or "none")

    print("\nModel provider keys:")
    for key in MODEL_KEYS:
        print(f"- {key}: {mask(key)}")

    print("\nLangfuse keys:")
    for key in LANGFUSE_KEYS:
        print(f"- {key}: {mask(key)}")

    print("\nOptional keys:")
    for key in OPTIONAL_KEYS:
        print(f"- {key}: {mask(key)}")

    failures: list[str] = []
    if not any(present(key) for key in MODEL_KEYS):
        failures.append("Set at least one model key: OPENAI_API_KEY, GEMINI_API_KEY, or GOOGLE_API_KEY.")
    if args.require_langfuse and not all(present(key) for key in LANGFUSE_KEYS):
        failures.append("Set LANGFUSE_BASE_URL, LANGFUSE_PUBLIC_KEY, and LANGFUSE_SECRET_KEY.")

    if failures:
        print("\nAction needed:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("\nEnvironment is ready for the requested scope.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
