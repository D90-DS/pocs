# Healthcare Agentic Interview Skill

Use this skill when building or rehearsing a two-hour healthcare agentic coding interview prototype in this repository.

## Startup

1. Read `PROJECT.md` and `TASK.md` only.
2. Restate acceptance criteria in five bullets.
3. Do not scan the full repo until a specific file is needed.
4. Check secrets with `python scripts/check_env.py`; do not print raw key values.

## Build sequence

1. Create or inspect fixtures.
2. Define typed schemas.
3. Implement extractor.
4. Implement retriever.
5. Implement decision writer.
6. Validate schema and evidence IDs.
7. Add JSONL logs and optional Langfuse trace hooks.
8. Add happy-path and uncertainty evals.
9. Update `STATUS.md`.

## Orchestration rule

Use one orchestrator with narrow workers. Do not create recursive autonomous swarms. Only add LangGraph when branching, retries, or checkpoint recovery are required.

## Safety rules

- Treat fixtures as synthetic.
- Do not provide unsupported clinical advice.
- Do not invent payer policy, appointment availability, appeal rights, or coverage outcomes.
- Use `insufficient_evidence` when required evidence is missing.

## Demo commands

```bash
python scripts/run_prior_auth_demo.py --fixture happy
python scripts/run_prior_auth_demo.py --fixture missing
python -m unittest discover -s tests
```
