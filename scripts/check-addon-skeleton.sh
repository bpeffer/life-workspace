#!/bin/sh
# Scaffolds a throwaway add-on in a temporary copy of this repo, installs it into a sample workspace, and checks
# that it validates, passes the agent-file check and builds. Run before a release that touches the add-on frame
# (the skeleton, the standard, scripts/addon_install.py or sample-workspace.py). Needs node for the site build.
set -e
repo="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
rsync -a --exclude .git --exclude node_modules "$repo/" "$tmp/repo/"
cd "$tmp/repo"
python3 scripts/new-addon.py skeleton-check "Skeleton Check" "Checks the add-on skeleton." >/dev/null
claude plugin validate plugins/skeleton-check --strict >/dev/null
claude plugin validate . >/dev/null
python3 scripts/sample-workspace.py "$tmp/ws" --addons skeleton-check >/dev/null
cd "$tmp/ws" && git init -q && .agents/tools/check-agent-files.sh
cd "$tmp/ws/site" && npm install --silent >/dev/null 2>&1 && npm run --silent build >/dev/null 2>&1
test -f "$tmp/ws/site/dist/projects/skeleton-check/index.html"
echo "add-on skeleton: ok"
