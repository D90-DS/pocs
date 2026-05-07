# Interview Orchestrator and Agent Process

## Pattern

Use a hub-and-spoke workflow:

```text
Input packet
  -> Orchestrator
    -> Extractor worker
    -> Retriever tool/worker
    -> Decision writer worker
    -> Validator
  -> JSON + markdown output
  -> JSONL logs + optional Langfuse trace
  -> tiny eval harness
```

## Why this shape

- Keeps context small and explainable.
- Gives each worker a narrow contract.
- Makes failure recovery obvious.
- Supports visible traces and quick evals.
- Avoids framework soup and autonomous swarm risk.

## Worker contracts

| Component | Contract | Failure behavior |
| --- | --- | --- |
| Orchestrator | Owns state transitions and calls workers in order. | Stops on schema failure and logs the failed step. |
| Extractor | Converts messy input into typed facts. | Marks unknown fields instead of guessing. |
| Retriever | Returns top evidence snippets with chunk IDs. | Returns empty evidence and triggers insufficient evidence. |
| Writer | Produces the final typed packet from facts + evidence only. | Uses `insufficient_evidence` instead of inventing. |
| Validator | Enforces schema and evidence discipline. | Raises a hard error before demo output is accepted. |
| Eval runner | Replays happy and uncertain fixtures. | Fails fast on regression. |

## Agent-control prompts

Use short prompts that force scoped work:

```text
Read PROJECT.md and TASK.md only.
Do not scan the full repo yet.
Restate acceptance criteria in 5 bullets.
Implement only the next missing worker.
Keep outputs typed and logged.
```

```text
Read DATA.md and EVALS.md.
Add one happy-path and one insufficient-evidence test.
Do not add UI, auth, or external integrations.
```

## Session reset routine

Every 15–20 minutes, update `STATUS.md` with:

- what works,
- what is broken,
- next smallest step,
- commands already run,
- demo command to repeat.
