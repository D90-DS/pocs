# Data

## Prior authorization fixture files

- `data/prior_auth/patient_summary.json`: patient facts used by the extractor.
- `data/prior_auth/service_request.json`: requested service/procedure details.
- `data/prior_auth/payer_policy.md`: payer policy text chunked by the retriever.

## Internal schemas

- `RequestFacts`: service, diagnosis, symptom duration, conservative therapy, red flags, prior imaging.
- `EvidenceNote`: chunk ID, source, quote/paraphrase, score.
- `DecisionPacket`: recommendation, rationale, evidence IDs, missing documentation, next action, confidence.

## Assumptions

The prototype is FHIR-aware but not FHIR-complete. Inputs are treated as interview fixtures, not production PHI. Use synthetic data only.
