---
name: orientation
description: "Read first whenever you work on anything for {{NAME}} (their projects, notes, tasks, files, notebook wiki, or agent setup) and haven't loaded their workspace rules yet in this conversation. Says where everything lives, what to read, how tasks and hand-offs work, and what needs {{NAME}}'s OK."
---

# {{NAME}}'s workspace: orientation

This skill only points the way. {{NAME}}'s rules, skills and notes live in the private GitHub repo `{{REPO}}`, and the repo is always the current version.

## Start here

1. Read `AGENTS.md` and `USER.md` from the repo's `main` branch. `AGENTS.md` is the rulebook: where everything lives, how tasks and hand-offs work, what needs {{NAME}}'s OK, and the list of skills. `USER.md` is who {{NAME}} is and how they write.
2. For a project, read `projects/<slug>/AGENTS.md` (its rules) and `projects/<slug>/memory.md` (pointers and state), then the wiki pages that memory points to. The project list is `.agents/project-index.md`.
3. When a task matches a skill in `AGENTS.md` › Skills, read `.claude/skills/<name>/SKILL.md` from the repo and follow it, skipping steps that need tools you don't have and saying so.

Write by committing to `main`; `AGENTS.md` › Agents without a local checkout says how.

## If you can't reach the repo

Say so, and don't guess at facts or procedures. Until you can read the rules, hold to these:

- Ask {{NAME}} before sending anything as them, buying, paying, booking, submitting forms or contacting anyone; before deleting, moving or reorganizing their files or pages; and before rewriting their own wording.
- Never put passwords, account, card, policy or ID numbers anywhere you write.
- {{VOICE_SHORT}}
