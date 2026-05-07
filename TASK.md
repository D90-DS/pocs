# Task

## Current objective
Ship the smallest end-to-end prior authorization demo for `D90-DS/pocs`.

## Acceptance criteria
- One happy-path sample returns `approved` or `meets_policy` style output.
- One uncertain sample returns `insufficient_evidence` with missing documentation.
- Output validates against the `DecisionPacket` schema.
- Evidence chunk IDs are attached to every substantive decision.
- JSONL runtime logs are written under `runs/`.
- Optional Langfuse setup is documented and can be checked by script.

## Current step
Run the scaffold, inspect the generated control files, then run the prior authorization demo.

## Out of scope
- Enterprise auth.
- Real EMR/payer integration.
- Full FHIR implementation.
- Polished frontend.
- Autonomous recursive agent swarms.
