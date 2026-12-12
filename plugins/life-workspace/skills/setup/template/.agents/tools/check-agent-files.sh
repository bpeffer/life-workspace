#!/bin/sh
# Checks that rules sit where every agent reads them (run by .githooks/pre-push):
#   - each projects/<slug>/CLAUDE.md holds only a title and @imports, and imports
#     the AGENTS.md beside it, so project rules live in that AGENTS.md;
#   - every skill folder in .claude/skills/ has a row in AGENTS.md › Skills.
root="$(git rev-parse --show-toplevel)"
cd "$root" || exit 1
fail=0
for f in projects/*/CLAUDE.md; do
	[ -f "$f" ] || continue
	dir=$(dirname "$f")
	if [ ! -f "$dir/AGENTS.md" ]; then
		echo "  $dir has CLAUDE.md but no AGENTS.md (start one from .agents/templates/project-agents.md)" >&2
		fail=1
	elif ! grep -qx '@AGENTS.md' "$f"; then
		echo "  $f doesn't import @AGENTS.md" >&2
		fail=1
	fi
	extra=$(grep -vE '^(#.*|@.*|[[:space:]]*)$' "$f")
	if [ -n "$extra" ]; then
		echo "  $f holds rules; move them to $dir/AGENTS.md so every agent sees them" >&2
		fail=1
	fi
done
for d in .claude/skills/*/; do
	name=$(basename "$d")
	if ! grep -q "^| \`$name\` |" AGENTS.md; then
		echo "  skill '$name' has no row in AGENTS.md › Skills" >&2
		fail=1
	fi
done
if [ "$fail" -ne 0 ]; then
	echo "agent files: rules must sit where every agent reads them (see AGENTS.md › Conventions)." >&2
fi
exit $fail
