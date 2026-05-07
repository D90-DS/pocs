# Runbook

## Setup secrets

```bash
cp .env.local.example .env.local
printf '%s' "$OPENAI_API_KEY" | python scripts/write_env_secret.py OPENAI_API_KEY
python scripts/check_env.py
```

## Fetch or start Langfuse resources

```bash
bash scripts/setup_langfuse.sh --clone-only
bash scripts/setup_langfuse.sh --up
```

## Run demo

```bash
python scripts/run_prior_auth_demo.py --fixture happy
python scripts/run_prior_auth_demo.py --fixture missing
```

## Run tests and checks

```bash
python -m unittest discover -s tests
python -m py_compile scripts/*.py
```

## Agent startup prompt

Read `PROJECT.md` and `TASK.md` only. Restate acceptance criteria in five bullets. Propose the smallest implementation plan. Ask for `DATA.md` only if needed.
