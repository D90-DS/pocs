# Project

## Goal
Build a local-first healthcare agentic interview prototype for `D90-DS/pocs` that can be quickly adapted to prior authorization, intake routing, or claims/benefits resolution.

## Primary build target
Start with an electronic prior authorization reviewer: compare a service request and patient evidence against payer policy, then return a structured decision packet with evidence IDs, missing documentation, and a safe next action.

## User
Primary user: payer reviewer, provider operations analyst, or healthcare consultant demoing a controlled agentic workflow.

## Business value
Reduce time to first review while making the output auditable: typed outputs, evidence-backed reasoning, JSONL logs, optional Langfuse traces, and a tiny eval harness.

## Constraints
- 120-minute interview prototype.
- Local/free-first stack.
- No Azure dependency unless credentials are provided.
- No unsupported clinical advice or invented coverage decisions.
- One orchestrator with narrow workers; no autonomous swarm.

## Architecture
Input packet → normalizer/extractor → evidence retriever → decision writer → schema validator → JSON/markdown output → logs/traces/evals.

## Guardrails
If evidence is weak, say `insufficient_evidence`. Never invent policy language, appointment availability, claim rights, medical necessity, or clinical conclusions.
