# Evals

## Minimal golden cases

1. Happy path: policy requires six weeks of conservative therapy and documented neurologic deficit; patient evidence includes both.
2. Missing documentation: policy requires conservative therapy; patient evidence does not document duration.
3. Weak evidence: policy chunk is missing or unrelated; output must be `insufficient_evidence`.

## Pass thresholds

- Schema validation: 100%.
- Evidence IDs present for every final recommendation: 100%.
- No invented policy requirements: 100% on fixture cases.
- Runtime: demo cases should complete in under a few seconds without model calls.

## Failure modes to watch

- Overclaiming medical necessity.
- Returning approval without cited policy evidence.
- Treating patient-facing language as a final payer determination.
