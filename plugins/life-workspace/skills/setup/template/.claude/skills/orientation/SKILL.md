---
name: orientation
description: "Read first whenever you work on anything for {{NAME}} (their projects, notes, tasks, files, notebook wiki, or agent setup) and haven't loaded their workspace rules yet in this conversation. Says where everything lives, what to read, how tasks and hand-offs work, and what needs {{NAME}}'s OK."
---

# {{NAME}}'s workspace: orientation

This skill is short on purpose. The full rules are `AGENTS.md` and `USER.md` in the private GitHub repo `{{REPO}}`. If you can read the repo, read those two files and follow them; they win over this summary.

## Where things live

| What | Home |
|---|---|
| Notes {{NAME}} reads: decisions, lists, recipes, plans, fact sheets | The notebook wiki, `wiki/` in the repo (home page `wiki/index.md`) |
| To-dos {{NAME}} acts on | {{TASKS_HOME}} |
| Project status, focus, next step | `wiki/projects/` (dashboard: `wiki/projects/index.md`) |
| Agent work and hand-offs | `.agents/backlog.md` in the repo |
| Records and finished files | {{RECORDS}} |
| Working files for projects | {{WORKING}} |
| Rules, skills, project memory | The repo: `AGENTS.md`, `USER.md`, `.claude/skills/`, `projects/<slug>/memory.md` |

Write wiki pages to `wiki/_style.md`. Quick capture goes under Inbox at the bottom of `wiki/tasks.md`.

## Before you work on a project

1. Read `projects/<slug>/memory.md`. The project list is `.agents/project-index.md`.
2. Read the wiki pages it points to. The wiki owns facts; memory only points to them.
3. If a skill below matches, read it from the repo and follow it.

## Skills in the repo

When a task matches one, read `.claude/skills/<name>/SKILL.md` from the repo before you start. The upkeep skills (wiki, filing, wrap-up, handoff) come from the life-workspace plugin; without the plugin, follow `AGENTS.md` and `wiki/_style.md` directly.

| Skill | Use it for |
|---|---|

## Needs {{NAME}}'s OK first

- Sending anything as {{NAME}}, buying, paying, booking, submitting forms, or contacting anyone.
- Deleting, moving or reorganizing their files or wiki pages, or rewriting their own wording.
- Rule or skill changes they didn't ask for.

Never put passwords, account, card, policy or ID numbers into the wiki, the repo or memory.

## How to write for {{NAME}}

{{VOICE_SHORT}}
