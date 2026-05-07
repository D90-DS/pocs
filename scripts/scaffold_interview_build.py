#!/usr/bin/env python3
"""Create a concise markdown control pack for a healthcare interview niche."""

from __future__ import annotations

import argparse
from pathlib import Path

NICHES = {
    "prior_auth": {
        "goal": "Compare a service request and patient evidence against payer policy.",
        "outputs": "DecisionPacket JSON, reviewer markdown summary, evidence IDs.",
        "guardrail": "Never overclaim medical necessity or invent payer policy.",
    },
    "intake": {
        "goal": "Route a patient message to the right service line and draft a safe next response.",
        "outputs": "IntakeRoute JSON, missing-info checklist, patient-facing response draft.",
        "guardrail": "Never invent appointment availability or provide diagnosis.",
    },
    "claims": {
        "goal": "Explain a denial or benefits issue and draft a grounded next-step note.",
        "outputs": "DenialResolution JSON, policy evidence IDs, appeal or ops note.",
        "guardrail": "Never invent appeal rights or adjudication outcomes.",
    },
}


def write(path: Path, text: str, force: bool) -> bool:
    if path.exists() and not force:
        return False
    path.write_text(text.strip() + "\n", encoding="utf-8")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--niche", choices=sorted(NICHES), default="prior_auth")
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    cfg = NICHES[args.niche]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "PROJECT.md": f"""
# Project

## Goal
{cfg['goal']}

## Outputs
{cfg['outputs']}

## Architecture
One orchestrator + extractor + retriever + writer + validator.

## Guardrails
{cfg['guardrail']}
""",
        "TASK.md": f"""
# Task

## Current objective
Ship the smallest end-to-end `{args.niche}` demo.

## Acceptance criteria
- happy path works
- uncertain/failure path works
- output validates against schema
- evidence IDs are attached
- JSONL log or Langfuse trace is visible

## Out of scope
Full enterprise integration, polished UI, and autonomous swarms.
""",
        "EVALS.md": """
# Evals

- Schema validation must pass.
- Recommendation/route class must match golden fixtures.
- Evidence IDs must support every substantive claim.
- Uncertain inputs must produce an insufficient-evidence or escalation path.
""",
        "STATUS.md": f"""
# Status

Scaffolded `{args.niche}` control pack. Next: add fixtures, implement schema, then run happy and uncertainty cases.
""",
    }

    for name, body in files.items():
        status = "wrote" if write(args.output_dir / name, body, args.force) else "skipped"
        print(f"{status}: {args.output_dir / name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
