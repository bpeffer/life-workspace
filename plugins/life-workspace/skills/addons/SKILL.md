---
name: addons
description: "Use when someone with a life workspace asks what add-ons exist, wants to add, update or remove one (a meal planner, a save-for-later board, a household ledger), asks which add-ons they have, or when an add-on's setup says the workspace needs the add-on standard."
---

# Add-ons

Add-ons are optional systems that plug into a life workspace. Each one is its own plugin in the life-workspace marketplace, with a `<name>-setup` skill that interviews the person and installs it, and a `<name>-update` skill. The rules every add-on follows are in the workspace's `.agents/standards/addons.md`.

## Make sure the workspace has the standard

Workspaces built before version 0.3.0 don't have `.agents/standards/addons.md`. If it's missing, copy it from `../setup/template/.agents/standards/addons.md` next to this skill, filling `{{NAME}}` with the name in the workspace's `USER.md`. Then add this line to `AGENTS.md` › Skills, under the table's intro, if it isn't there: "Skills marked as managed by an add-on hold only its method; change how they work through the add-on's rules page and settings (`.agents/standards/addons.md`)." Commit both (`addons: add the add-on standard`).

## What's available

The marketplace's `marketplace.json` lists every plugin; everything but `life-workspace` itself is an add-on. Read it with `/plugin` (the life-workspace marketplace), or from the repo's README under Add-ons. Describe each one in a line, and say which are already installed (below).

## What's installed

`.agents/addons.json` lists each installed add-on with its version and the files it manages. Compare versions with the marketplace to say which have updates.

## Add one

1. Install the plugin: `/plugin install <name>@life-workspace` (they run it, or approve it).
2. Start its setup: "set up <name>", which runs `<name>-setup`.

## Update one

Run `/plugin marketplace update life-workspace`, then the add-on's `<name>-update` skill. Updating several: one at a time, each committed on its own.

## Remove one

Follow "Removing an add-on" in the standard. Ask first, and keep the person's rules page, settings and data unless they ask to delete them.
