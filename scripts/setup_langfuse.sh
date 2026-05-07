#!/usr/bin/env bash
set -euo pipefail

# Fetch and run the official Langfuse self-hosting resources from GitHub.
# This intentionally keeps the cloned repository under .external/langfuse, which
# is ignored by Git, instead of vendoring upstream code into this POC repo.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LANGFUSE_DIR="${LANGFUSE_DIR:-$ROOT_DIR/.external/langfuse}"
LANGFUSE_REPO="${LANGFUSE_REPO:-https://github.com/langfuse/langfuse.git}"

usage() {
  cat <<'USAGE'
Usage: bash scripts/setup_langfuse.sh [--clone-only|--up|--down|--pull]

Options:
  --clone-only  Clone or update .external/langfuse and print next steps.
  --up          Clone/update, then run docker compose up -d.
  --down        Stop the local Langfuse docker compose stack.
  --pull        Clone/update, then docker compose pull.

Environment:
  LANGFUSE_DIR   Override clone directory. Default: .external/langfuse
  LANGFUSE_REPO  Override repo URL. Default: https://github.com/langfuse/langfuse.git
USAGE
}

ensure_repo() {
  mkdir -p "$(dirname "$LANGFUSE_DIR")"
  if [[ -d "$LANGFUSE_DIR/.git" ]]; then
    git -C "$LANGFUSE_DIR" fetch --tags --prune
    git -C "$LANGFUSE_DIR" pull --ff-only || true
  else
    git clone "$LANGFUSE_REPO" "$LANGFUSE_DIR"
  fi
}

compose() {
  docker compose -f "$LANGFUSE_DIR/docker-compose.yml" "$@"
}

COMMAND="${1:---clone-only}"
case "$COMMAND" in
  --clone-only)
    ensure_repo
    cat <<MSG
Langfuse resources are available at: $LANGFUSE_DIR

Next steps:
1. Review upstream compose settings in $LANGFUSE_DIR/docker-compose.yml.
2. Start locally: bash scripts/setup_langfuse.sh --up
3. Open http://localhost:3000, create a project, then put keys in .env.local:
   LANGFUSE_BASE_URL=http://localhost:3000
   LANGFUSE_PUBLIC_KEY=pk-lf-...
   LANGFUSE_SECRET_KEY=sk-lf-...
MSG
    ;;
  --up)
    ensure_repo
    compose up -d
    echo "Langfuse should be starting at http://localhost:3000"
    ;;
  --down)
    compose down
    ;;
  --pull)
    ensure_repo
    compose pull
    ;;
  -h|--help)
    usage
    ;;
  *)
    usage >&2
    exit 2
    ;;
esac
