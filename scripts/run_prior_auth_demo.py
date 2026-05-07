#!/usr/bin/env python3
"""Executable D90-DS/pocs prior authorization interview demo.

The default path is deterministic and offline: it demonstrates the orchestrator,
retriever, validator, JSONL logging, and safety behavior without spending model
tokens. Model calls can be added behind the same DecisionPacket contract later.
"""

from __future__ import annotations

import argparse
import json
import re
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class EvidenceNote:
    chunk_id: str
    source: str
    text: str
    score: float


@dataclass(frozen=True)
class DecisionPacket:
    request_id: str
    recommendation: str
    rationale: str
    evidence_ids: list[str]
    missing_documentation: list[str]
    next_action: str
    confidence: float


class SchemaError(ValueError):
    """Raised when a decision packet violates the interview contract."""


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def make_missing_fixture(patient: dict[str, Any]) -> dict[str, Any]:
    edited = dict(patient)
    edited.pop("conservative_therapy_weeks", None)
    edited["conservative_therapy"] = []
    return edited


def chunk_policy(policy_text: str, source: str) -> list[EvidenceNote]:
    pattern = re.compile(r"## chunk: (?P<id>\S+)\n(?P<text>.*?)(?=\n## chunk:|\Z)", re.S)
    chunks: list[EvidenceNote] = []
    for match in pattern.finditer(policy_text):
        chunks.append(
            EvidenceNote(
                chunk_id=match.group("id"),
                source=source,
                text=" ".join(match.group("text").strip().split()),
                score=0.0,
            )
        )
    return chunks


def retrieve_policy(chunks: list[EvidenceNote], query_terms: set[str], limit: int = 3) -> list[EvidenceNote]:
    scored: list[EvidenceNote] = []
    for chunk in chunks:
        text_terms = set(re.findall(r"[a-zA-Z]+", chunk.text.lower()))
        overlap = len(query_terms & text_terms)
        score = overlap / max(len(query_terms), 1)
        scored.append(EvidenceNote(chunk.chunk_id, chunk.source, chunk.text, round(score, 3)))
    return sorted(scored, key=lambda item: item.score, reverse=True)[:limit]


def extract_request_facts(patient: dict[str, Any], service_request: dict[str, Any]) -> dict[str, Any]:
    return {
        "request_id": service_request["request_id"],
        "service": service_request["service"],
        "diagnosis": service_request.get("diagnosis") or patient.get("diagnosis"),
        "symptom_duration_weeks": patient.get("symptom_duration_weeks"),
        "conservative_therapy_weeks": patient.get("conservative_therapy_weeks"),
        "neurologic_deficit_documented": patient.get("neurologic_deficit_documented", False),
        "red_flags": patient.get("red_flags", []),
    }


def write_decision(facts: dict[str, Any], evidence: list[EvidenceNote]) -> DecisionPacket:
    evidence_ids = [note.chunk_id for note in evidence if note.score > 0]
    missing: list[str] = []

    if facts.get("symptom_duration_weeks") is None:
        missing.append("symptom_duration_weeks")
    if facts.get("conservative_therapy_weeks") is None:
        missing.append("conservative_therapy_weeks")
    if not facts.get("neurologic_deficit_documented"):
        missing.append("neurologic_deficit_documentation")

    has_duration = (facts.get("symptom_duration_weeks") or 0) >= 6
    has_conservative = (facts.get("conservative_therapy_weeks") or 0) >= 6
    has_neuro = bool(facts.get("neurologic_deficit_documented"))
    has_policy_evidence = any(note.chunk_id == "policy_lumbar_mri_001" for note in evidence)

    if not has_policy_evidence or not evidence_ids:
        return DecisionPacket(
            request_id=facts["request_id"],
            recommendation="insufficient_evidence",
            rationale="No relevant policy evidence was retrieved, so the assistant cannot support a policy comparison.",
            evidence_ids=evidence_ids,
            missing_documentation=["relevant_policy_criteria"],
            next_action="Retrieve the applicable payer policy and rerun the review.",
            confidence=0.25,
        )

    if missing or not (has_duration and has_conservative and has_neuro):
        return DecisionPacket(
            request_id=facts["request_id"],
            recommendation="insufficient_evidence",
            rationale="The request may relate to lumbar radiculopathy policy criteria, but the packet lacks required documentation to conclude criteria are met.",
            evidence_ids=evidence_ids,
            missing_documentation=missing or ["clear_policy_match_documentation"],
            next_action="Request missing documentation before making an approval recommendation.",
            confidence=0.63,
        )

    return DecisionPacket(
        request_id=facts["request_id"],
        recommendation="meets_policy_criteria",
        rationale="The synthetic packet documents radiculopathy, symptoms lasting at least six weeks, conservative therapy for at least six weeks, and a neurologic deficit.",
        evidence_ids=evidence_ids,
        missing_documentation=[],
        next_action="Prepare reviewer summary; final authorization remains a payer decision.",
        confidence=0.86,
    )


def validate_decision(packet: DecisionPacket) -> None:
    if packet.recommendation not in {"meets_policy_criteria", "insufficient_evidence"}:
        raise SchemaError("recommendation is outside the allowed enum")
    if not packet.request_id:
        raise SchemaError("request_id is required")
    if not packet.rationale:
        raise SchemaError("rationale is required")
    if not packet.evidence_ids and packet.recommendation != "insufficient_evidence":
        raise SchemaError("positive recommendations require evidence IDs")
    if not 0 <= packet.confidence <= 1:
        raise SchemaError("confidence must be between 0 and 1")


def log_run(packet: DecisionPacket, evidence: list[EvidenceNote], fixture: str, started: float, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    trace_id = f"trace_priorauth_{int(started)}_{fixture}"
    line = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "session_id": "local_rehearsal",
        "trace_id": trace_id,
        "request_id": packet.request_id,
        "niche": "prior_auth",
        "worker": "orchestrator",
        "retrieval": {"doc_ids": [note.chunk_id for note in evidence], "scores": [note.score for note in evidence]},
        "output_schema": "DecisionPacket",
        "schema_valid": True,
        "latency_ms": round((time.time() - started) * 1000),
        "result_label": packet.recommendation,
    }
    path = out_dir / "prior_auth_runs.jsonl"
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(line, sort_keys=True) + "\n")
    return path


def run(fixture: str, data_dir: Path, runs_dir: Path) -> dict[str, Any]:
    started = time.time()
    patient = load_json(data_dir / "patient_summary.json")
    if fixture == "missing":
        patient = make_missing_fixture(patient)
    service_request = load_json(data_dir / "service_request.json")
    policy_text = (data_dir / "payer_policy.md").read_text(encoding="utf-8")

    facts = extract_request_facts(patient, service_request)
    query_terms = set(re.findall(r"[a-zA-Z]+", f"{facts['service']} {facts['diagnosis']} conservative therapy neurologic deficit".lower()))
    evidence = retrieve_policy(chunk_policy(policy_text, "payer_policy.md"), query_terms)
    packet = write_decision(facts, evidence)
    validate_decision(packet)
    log_path = log_run(packet, evidence, fixture, started, runs_dir)
    return {"decision": asdict(packet), "evidence": [asdict(note) for note in evidence], "log_path": str(log_path)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", choices=("happy", "missing"), default="happy")
    parser.add_argument("--data-dir", type=Path, default=Path("data/prior_auth"))
    parser.add_argument("--runs-dir", type=Path, default=Path("runs"))
    args = parser.parse_args()
    print(json.dumps(run(args.fixture, args.data_dir, args.runs_dir), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
