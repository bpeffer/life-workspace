# Claude instructions

@AGENTS.md

@USER.md

`AGENTS.md` (imported above) is the tool-neutral rulebook. Edit workspace rules there, not here, so every agent stays in sync. `USER.md` (imported above) is who {{NAME}} is and how they work. This file holds only what Claude Code needs on top of them.

## Sessions

- Start sessions in this repo, or in `projects/<slug>/` to load that project's memory automatically.
- Read by hand when the task calls for it: `.agents/project-index.md` (cross-project or filing work), `projects/<slug>/memory.md` (the project in scope), `.agents/standards/file-conventions.md` (before filing, renaming or moving anything).
- Each project folder's rules are in its `AGENTS.md`, so every agent sees them; its `CLAUDE.md` only imports `AGENTS.md` and `memory.md`. For a new project, copy `.agents/templates/project-agents.md` and `.agents/templates/project-claude.md` into `projects/<slug>/` (as `AGENTS.md` and `CLAUDE.md`) and start `memory.md` from `.agents/templates/project-memory.md`.

## Git

- A pre-push hook (`.githooks/pre-push`) checks that rules sit where every agent reads them, then checks wiki front matter against the site's schema. In a new clone, turn it on with `git config core.hooksPath .githooks`. If it blocks a push, fix the page rather than skipping the check.

## Skills

The life-workspace plugin supplies the upkeep skills: `wiki`, `filing`, `wrap-up` and `handoff`. This workspace's own skills live in `.claude/skills/<name>/SKILL.md`; the list is in `AGENTS.md` › Skills, so every agent sees it. When you add a skill, add its row there.
<!-- setup:if claude-ai -->

`orientation` points agents that load skills from claude.ai (Claude chat, Cowork) at this repo, where they read the rules and skills live. Upload it to claude.ai (Settings › Capabilities › Skills) after packaging it with `.agents/tools/package-skill.sh orientation`; re-upload only when it changes.
<!-- setup:end -->

## Safety

- Moves, deletes and bulk reorganizations follow the approval rules in `AGENTS.md`. Propose a disposition map first.
- Never put credentials, tokens or `.env` contents into any `CLAUDE.md`, `USER.md`, memory file, commit or page.
