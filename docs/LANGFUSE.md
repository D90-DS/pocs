# Langfuse Resources from GitHub

This POC does not vendor Langfuse source into the repo. Instead, `scripts/setup_langfuse.sh` fetches the official GitHub repository into `.external/langfuse/`, which is ignored by Git.

The official local self-hosting path is GitHub clone plus Docker Compose. Langfuse's docs point users to `https://github.com/langfuse/langfuse.git`, then local Docker Compose, and the Langfuse GitHub README describes local Docker Compose as a five-minute path for running the platform.

## Commands

```bash
# Fetch/update official Langfuse resources only.
bash scripts/setup_langfuse.sh --clone-only

# Start local Langfuse.
bash scripts/setup_langfuse.sh --up

# Pull updated images/resources later.
bash scripts/setup_langfuse.sh --pull

# Stop local stack.
bash scripts/setup_langfuse.sh --down
```

## After startup

1. Open `http://localhost:3000`.
2. Create an account/project.
3. Copy project keys into `.env.local`:

```bash
LANGFUSE_BASE_URL=http://localhost:3000
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
```

4. Check local readiness:

```bash
python scripts/check_env.py --require-langfuse
```

## Interview posture

Use Langfuse as observability, not as the core demo dependency. The demo should still run without Langfuse so you can recover quickly if Docker, network, or credentials are unavailable.
