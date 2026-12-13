---
name: __ADDON__-setup
description: "Use when someone with a life workspace wants to add __TITLE__: \"set up __TITLE__\", \"add the __ADDON__ add-on\". Interviews them, then installs the add-on's rules page, settings, skill and project into their workspace."
---

# Set up __TITLE__

__DESCRIPTION__ This skill installs it into an existing life workspace. The files to write are in `template/` next to this file, the interview is in `references/interview.md`, and the workspace's own `.agents/standards/addons.md` says what every add-on puts where. Read that standard before step 3.

## 0. Check the workspace

The workspace is a folder with `AGENTS.md`, `wiki/` and `.agents/`. If there isn't one, stop and tell them to run the life-workspace plugin's setup first. If `.agents/standards/addons.md` is missing, run the life-workspace `addons` skill to add it, then come back. If `.agents/addons.json` already lists `__ADDON__`, this is a re-run: offer the `__ADDON__-update` skill instead.

## 1. Interview

Follow `references/interview.md`. Ask one topic at a time, in plain words, and say why you're asking when it isn't obvious. Nothing is written before step 2.

## 2. Show the plan

One screen: the wiki section and rules page, what goes in settings, which integrations they chose (and the manual path for each), the view, and any schedule. Ask for an OK.

## 3. Install

1. Copy `template/` into the workspace root, filling every `{{PLACEHOLDER}}` from the interview and the workspace's own values (`{{NAME}}`, `{{TODAY}}`, `{{SECTION}}`, which is a folder in `wiki/`). Folder names can hold placeholders too. Resolve `<!-- setup:if NAME -->` blocks as the core setup does, then remove every remaining `<!-- setup ... -->` comment.
2. Add the skill's row to `AGENTS.md` › Skills, the project's row to `.agents/project-index.md` (and to `wiki/projects/index.md` only if that dashboard is a hand-kept table; one built from project pages lists the new page by itself), and a link to the rules page from its section's `index.md`.
3. Write the manifest entry in `.agents/addons.json` (create the file as `{}` if it's missing): version from this plugin's `plugin.json`, `installed` and `updated` today, and the SHA-256 fingerprint of each managed file (the skill).
4. Check nothing is left: `grep -rn "{{\|setup:" <the files you wrote>` prints nothing.

## 4. Integrations, view and schedule

Set up only what they chose. Record each choice in `projects/__ADDON__/settings.json`, never a secret. Credentials go in the keychain or the provider's own sign-in. If they want a recurring run, show the command, offer to schedule it with what they use, and record it in settings.

## 5. Commit and first run

Run the workspace's pre-push check (`.agents/tools/check-agent-files.sh`), commit (`__ADDON__: set up`), and push. Then do the first real run together, using the installed skill, so they see the loop work.

## Rules for this skill

- Their specifics go on the rules page and in settings. The skill stays the add-on's method, so updates can replace it.
- Nothing personal goes into the skill or the plugin. Account numbers, IDs, passwords and keys go nowhere in the workspace.
- Every integration is optional; the manual path always works.
