#!/usr/bin/env bash
# Zip a workspace skill for upload to claude.ai (Settings > Capabilities > Skills), for agents that can't read
# this repo. The repo is the source: re-run and re-upload after the skill changes; never edit the uploaded copy.
# Usage: .agents/tools/package-skill.sh [skill-name ...]   (default: orientation)
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
out="$root/dist/skills"
mkdir -p "$out"
cd "$root/.claude/skills"
names=("$@"); [ ${#names[@]} -eq 0 ] && names=(orientation)
for n in "${names[@]}"; do
  n="${n%/}"
  [ -f "$n/SKILL.md" ] || { echo "skip $n (no SKILL.md)"; continue; }
  rm -f "$out/$n.zip"
  zip -qr "$out/$n.zip" "$n" -x '*.DS_Store'
  echo "$out/$n.zip"
done
