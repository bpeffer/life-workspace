---
name: __ADDON__-update
description: "Use when someone asks to update their __TITLE__ add-on, or after a life-workspace marketplace update brings a new __ADDON__ version. Replaces the add-on's managed files with the new version, asking first about any local edits."
---

# Update __TITLE__

Follow "Updating an add-on" in the workspace's `.agents/standards/addons.md`. This add-on's new template is `../__ADDON__-setup/template/` next to this skill, and its version is in this plugin's `plugin.json`. Fill the template with the values recorded in `projects/__ADDON__/settings.json` and the workspace's own values.

Changes in this version that need more than a file swap are listed at the top of the marketplace repo's `CHANGELOG.md` under this add-on's name; do those steps too, and say what changed.
