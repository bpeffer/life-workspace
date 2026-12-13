---
name: household-ledger-update
description: "Use when someone asks to update their household-ledger add-on, or after a life-workspace marketplace update brings a new household-ledger version. Replaces the add-on's managed files with the new version, asking first about any local edits, and reinstalls the lw-ledger program at the new release."
---

# Update the household ledger

Follow "Updating an add-on" in the workspace's `.agents/standards/addons.md`. This add-on's new template is `../household-ledger-setup/template/` next to this skill, and its version is in this plugin's `plugin.json`. Fill the template with the values recorded in `projects/household-ledger/settings.json` and the workspace's own values. The Budget pages, `answers.csv` and `manual.csv` are the household's data: never replace them.

Then reinstall the program at the new release and check it:

```bash
uv tool install --force "lw-ledger[pdf] @ git+https://github.com/bpeffer/life-workspace@household-ledger-v<version>#subdirectory=packages/ledger"
lw-ledger --version && lw-ledger daily --no-pull
```

Update settings `package` to the new version. Before reinstalling, take a copy of the database (`lw-ledger backup <a folder outside the repo and any synced folder>`), and do any database step the changelog lists.

Changes in this version that need more than a file swap are listed at the top of the marketplace repo's `CHANGELOG.md` under this add-on's name; do those steps too, and say what changed.
