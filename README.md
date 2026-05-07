# D90-DS/pocs

Local-first healthcare agentic interview POC resources. The default executable build is a synthetic electronic prior authorization reviewer with one orchestrator, narrow workers, typed decision output, JSONL logs, and a tiny regression suite.

## Quick start

```bash
cp .env.local.example .env.local
printf '%s' "$OPENAI_API_KEY" | python scripts/write_env_secret.py OPENAI_API_KEY
python scripts/check_env.py
python scripts/run_prior_auth_demo.py --fixture happy
python scripts/run_prior_auth_demo.py --fixture missing
python -m unittest discover -s tests
```

## Langfuse

Fetch official Langfuse GitHub resources into ignored local storage and start Docker Compose:

```bash
bash scripts/setup_langfuse.sh --clone-only
bash scripts/setup_langfuse.sh --up
```

Then open `http://localhost:3000`, create a project, and copy the project keys into `.env.local`.

## Control files

Start agentic coding sessions by reading `PROJECT.md` and `TASK.md` only. Use `DATA.md`, `EVALS.md`, `RUNBOOK.md`, and `STATUS.md` as needed to keep context small and recoverable.
