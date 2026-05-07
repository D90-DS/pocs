# API Key and Secret Handling

## Where to store keys

Store interview and rehearsal keys in `.env.local` at the repository root (`D90-DS/pocs/.env.local`). The repository includes `.env.local.example`; copy it and fill in values locally:

```bash
cp .env.local.example .env.local
```

`.env.local` is ignored by Git, so Codex and local scripts can read it without committing secrets.

## Required and optional variables

| Variable | Priority | Use |
| --- | --- | --- |
| `OPENAI_API_KEY` | Primary | Default model provider for the prototype. |
| `GEMINI_API_KEY` or `GOOGLE_API_KEY` | Primary/fallback | Gemini fallback provider; set only one if possible. |
| `LANGFUSE_BASE_URL` | Recommended | Local Langfuse URL; default `http://localhost:3000`. |
| `LANGFUSE_PUBLIC_KEY` | Recommended | Langfuse project public key. |
| `LANGFUSE_SECRET_KEY` | Recommended | Langfuse project secret key. |
| `HF_TOKEN` | Optional | Hugging Face Hub or inference access if needed. |
| `GITHUB_TOKEN` | Strongly recommended | GitHub API or repo operations during rehearsal. |
| `LITELLM_MASTER_KEY` | Optional | Only for LiteLLM proxy mode, not needed for the default CLI. |
| `AZURE_API_KEY`, `AZURE_API_BASE`, `AZURE_API_VERSION` | Optional | Only when an interviewer provides Azure credentials. |

## Agentic usage pattern

1. Keep real values only in `.env.local` or process environment.
2. Ask Codex to run `python scripts/check_env.py` before a build.
3. If Langfuse is running, ask Codex to run `python scripts/check_env.py --require-langfuse`.
4. Never paste raw keys into prompts, markdown notes, traces, screenshots, or PR messages.


## Safer local write command

If you have a key in a shell variable and want Codex/local scripts to use it without pasting the value into tracked files, write it into `.env.local` via stdin:

```bash
printf '%s' "$OPENAI_API_KEY" | python scripts/write_env_secret.py OPENAI_API_KEY
```

The helper updates `.env.local`, sets file permissions to owner read/write only, and never prints the secret value. If a key has already been pasted into chat or logs, rotate it before relying on it for interview work.

## Langfuse keys

For local Langfuse, run `scripts/setup_langfuse.sh`, open `http://localhost:3000`, create a project, and copy the generated public/secret keys into `.env.local`.
