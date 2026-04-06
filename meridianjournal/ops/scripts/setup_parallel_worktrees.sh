#!/usr/bin/env bash
set -euo pipefail

# Usage:
#   ./ops/scripts/setup_parallel_worktrees.sh
#
# Creates parallel worktrees for MeridianJournal streams.

ROOT_DIR="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT_DIR"

echo "ROOT_DIR=$ROOT_DIR"

BRANCHES=(
  "codex/mj-ui-demo"
  "codex/mj-replay-hardening"
  "claude/mj-strategy"
)

for b in "${BRANCHES[@]}"; do
  if ! git show-ref --verify --quiet "refs/heads/$b"; then
    git branch "$b"
    echo "Created branch: $b"
  else
    echo "Branch exists: $b"
  fi
done

WT_BASE="$(dirname "$ROOT_DIR")"

declare -A TARGETS
TARGETS["codex/mj-ui-demo"]="$WT_BASE/cf-mj-ui-demo"
TARGETS["codex/mj-replay-hardening"]="$WT_BASE/cf-mj-replay"
TARGETS["claude/mj-strategy"]="$WT_BASE/cf-mj-strategy"

for b in "${BRANCHES[@]}"; do
  t="${TARGETS[$b]}"
  if [ -d "$t/.git" ] || [ -f "$t/.git" ]; then
    echo "Worktree exists: $t"
  else
    git worktree add "$t" "$b"
    echo "Added worktree: $t -> $b"
  fi
done

echo
echo "Current worktrees:"
git worktree list

