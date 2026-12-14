#!/usr/bin/env bash
# Commits the published JSON (public/) and the job database (state/) back to the repository.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -f public state/gulfphysio.db
if git diff --cached --quiet; then echo "No changes"; exit 0; fi
git commit -q -m "$1"
for i in 1 2 3; do
  git pull -q --rebase origin "${GITHUB_REF_NAME:-main}" && git push -q origin "HEAD:${GITHUB_REF_NAME:-main}" && exit 0
  sleep 5
done
exit 1
