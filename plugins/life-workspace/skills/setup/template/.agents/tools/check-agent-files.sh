#!/bin/sh
# Checks that rules sit where every agent reads them (run by .githooks/pre-push):
#   - each projects/<slug>/CLAUDE.md holds only a title and @imports, and imports
#     the AGENTS.md beside it, so project rules live in that AGENTS.md;
#   - every skill folder in .claude/skills/ has a row in AGENTS.md › Skills;
#   - each projects/<slug>/memory.md keeps its Log to about 10 entries (fails over 12; warns over 25 KB);
#   - each wiki/projects/ page's **Status:** starts with Active, Review, Deferred or Archived, which the
#     Projects dashboard (wiki/projects/index.md) groups by.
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
for f in projects/*/memory.md; do
	[ -f "$f" ] || continue
	n=$(awk '/^## Log/{f=1;next} /^## /{f=0} f && /^- [0-9]/' "$f" | wc -l | tr -d ' ')
	if [ "$n" -gt 12 ]; then
		echo "  $f has $n log entries; keep about 10 (git log has the rest; move anything still true into the body first)" >&2
		fail=1
	fi
	size=$(wc -c < "$f" | tr -d ' ')
	if [ "$size" -gt 25600 ]; then
		echo "  warning: $f is $((size / 1024)) KB; memory holds pointers and working state, so trim or point to a runbook" >&2
	fi
done
for f in wiki/projects/*.md; do
	[ -f "$f" ] || continue
	case "$(basename "$f")" in index.md|_*) continue ;; esac
	if ! grep -qE '^- \*\*Status:\*\* (Active|Review|Deferred|Archived)([^A-Za-z]|$)' "$f"; then
		echo "  $f: its **Status:** line must start with Active, Review, Deferred or Archived, or it drops off the Projects dashboard" >&2
		fail=1
	fi
done
if [ "$fail" -ne 0 ]; then
	echo "agent files: fix the above (see AGENTS.md › Conventions)." >&2
fi
exit $fail
