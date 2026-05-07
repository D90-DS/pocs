# D90-DS/pocs Specific Build Guide

## Build choice

Default to the electronic prior authorization reviewer because it demonstrates the strongest healthcare operations pattern in two hours: typed extraction, policy retrieval, evidence-backed recommendation, explicit insufficiency fallback, trace/log visibility, and quick evals.

## Files added for this build

| Path | Role |
| --- | --- |
| `PROJECT.md` | Stable project context for coding agents. |
| `TASK.md` | Current objective, acceptance criteria, and out-of-scope list. |
| `DATA.md` | Fixture map and schema assumptions. |
| `EVALS.md` | Golden cases and failure modes. |
| `RUNBOOK.md` | Commands for setup, demo, and checks. |
| `STATUS.md` | Session recovery summary. |
| `.env.local.example` | Secret template; copy to `.env.local`. |
| `docs/SECRETS.md` | Where keys go and how Codex should check them. |
| `docs/LANGFUSE.md` | How to fetch/start official Langfuse GitHub resources. |
| `docs/ORCHESTRATOR_PROCESS.md` | Agent orchestration process for the interview. |
| `skills/healthcare-agentic-interview/SKILL.md` | Local skill instructions for repeating this workflow. |
| `scripts/check_env.py` | Verifies key readiness without printing secrets. |
| `scripts/setup_langfuse.sh` | Clones/updates Langfuse from GitHub and starts Docker Compose. |
| `scripts/scaffold_interview_build.py` | Recreates markdown control packs for prior-auth/intake/claims. |
| `scripts/run_prior_auth_demo.py` | Executable offline orchestrator demo. |
| `tests/test_prior_auth_demo.py` | Regression tests for happy and insufficient-evidence paths. |

## How you will use it

1. Copy the secret template:

```bash
cp .env.local.example .env.local
```

2. Fill in at least one model key and, if using observability, Langfuse keys. Prefer the stdin helper so the key is not printed:

```bash
printf '%s' "$OPENAI_API_KEY" | python scripts/write_env_secret.py OPENAI_API_KEY
```

3. Check key readiness:

```bash
python scripts/check_env.py
```

4. Fetch Langfuse resources from GitHub when you want tracing UI:

```bash
bash scripts/setup_langfuse.sh --clone-only
bash scripts/setup_langfuse.sh --up
```

5. Run the deterministic offline demo:

```bash
python scripts/run_prior_auth_demo.py --fixture happy
python scripts/run_prior_auth_demo.py --fixture missing
```

6. Re-scaffold for another interview prompt if needed:

```bash
python scripts/scaffold_interview_build.py --niche intake --output-dir /tmp/intake-pack
python scripts/scaffold_interview_build.py --niche claims --output-dir /tmp/claims-pack
```

## What to say in the interview

“I used one orchestrator and narrow workers because the problem needs controlled state, typed outputs, evidence grounding, traces, and evals more than it needs a large autonomous swarm. I can add LangGraph if the workflow needs durable branching/checkpointing, but the smallest prior-auth demo is clearer as an explicit orchestrator.”
