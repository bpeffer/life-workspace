# Claude instructions

@AGENTS.md

@USER.md

`AGENTS.md` (imported above) is the tool-neutral rulebook. Edit workspace rules there, not here, so every agent stays in sync. `USER.md` (imported above) is who {{NAME}} is and how they work. This file holds only what Claude Code needs on top of them.

## Sessions

- Start sessions in this repo, or in `projects/<slug>/` to load that project's memory automatically.
- Read by hand when the task calls for it: `.agents/project-index.md` (cross-project or filing work), `projects/<slug>/memory.md` (the project in scope), `.agents/standards/file-conventions.md` (before filing, renaming or moving anything).
- Each project folder has a `CLAUDE.md` that imports its `memory.md`. For a new project, copy `.agents/templates/project-claude.md` to `projects/<slug>/CLAUDE.md` and start `memory.md` from `.agents/templates/project-memory.md`.

## Git

- A pre-push hook (`.githooks/pre-push`) checks wiki front matter against the site's schema. In a new clone, turn it on with `git config core.hooksPath .githooks`. If it blocks a push, fix the page rather than skipping the check.
- Never run `npm install` or builds inside a cloud-synced folder (Google Drive, iCloud, Dropbox, OneDrive).

## Skills

The life-workspace plugin supplies the upkeep skills: `wiki`, `filing`, `wrap-up` and `handoff`. This workspace's own skills live in `.claude/skills/<name>/SKILL.md`; when you add one, add a row to the table in `.claude/skills/orientation/SKILL.md`.
<!-- setup:if claude-ai -->

`orientation` is the short version of these rules for agents that can't load the repo (Claude chat, Cowork). Upload it to claude.ai (Settings › Capabilities › Skills) after packaging it with `.agents/tools/package-skill.sh orientation`; re-upload only when it changes.
<!-- setup:end -->

## Safety

- Moves, deletes and bulk reorganizations follow the approval rules in `AGENTS.md`. Propose a disposition map first.
- Never put credentials, tokens or `.env` contents into any `CLAUDE.md`, `USER.md`, memory file, commit or page.
