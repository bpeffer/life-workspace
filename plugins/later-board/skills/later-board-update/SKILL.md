---
name: later-board-update
description: "Use when someone asks to update their Later board add-on, or after a life-workspace marketplace update brings a new later-board version. Replaces the add-on's managed files with the new version, asking first about any local edits."
---

# Update the Later board

Follow "Updating an add-on" in the workspace's `.agents/standards/addons.md`. This add-on's new template is `../later-board-setup/template/` next to this skill, and its version is in this plugin's `plugin.json`. Fill the template with the values recorded in `projects/later-board/settings.json` and the workspace's own values.

Changes in this version that need more than a file swap are listed at the top of the marketplace repo's `CHANGELOG.md` under this add-on's name; do those steps too, and say what changed.
