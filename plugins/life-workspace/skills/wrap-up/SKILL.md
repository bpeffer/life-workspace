---
name: wrap-up
description: "Use at the end of substantial work on a project in a life workspace (a repo with AGENTS.md, wiki/ and projects/), or when the person says \"wrap up\", to bring the wiki, the project's memory, the project index and the project's status page up to date."
---

# Wrap-up

Facts and decisions live in the wiki; agent context lives in the rest of the repo. Each project keeps pointer-style memory in `projects/<slug>/memory.md`. Status, focus and next step live only on the project's page in `wiki/projects/`; the dashboard, `wiki/projects/index.md`, is built from those pages, and `.agents/project-index.md` holds only pointers.

## 1. Did anything material change?

Continue only if the work changed at least one of: a fact or decision, the project's status (Active, Review, Deferred, Archived), its current focus or next step, where its files or outputs live, or whether it's archived. A read, a small fix or a re-check doesn't count. If nothing material changed, say so in one line and stop. Don't churn dates.

## 2. The wiki first

If a fact, preference or decision changed, update the wiki page that owns it, following `wiki/_style.md`. New agent work goes in `.agents/backlog.md` (in-session steps for the person marked Needs <name>); anything they can do alone goes in the task list.

## 3. Then project memory

Edit `projects/<slug>/memory.md` in place, reading the file first:

- Pointers, not facts: purpose, where the facts live, files and tools, technical state. Never restate a decision the wiki owns.
- One dated line in `## Log` per meaningful change, with no figures. Keep about 10 lines at most and drop the oldest.
- No credentials or tokens, and no raw transcripts.

A new project gets `projects/<slug>/AGENTS.md`, `CLAUDE.md` and `memory.md` from `.agents/templates/`, and a page in `wiki/projects/` (copy `wiki/projects/_project-template.md`), which puts it on the dashboard. If the dashboard is an older hand-kept table, add its row there too.

## 4. The project index

Touch `.agents/project-index.md` only if the project is new or archived, or its pointers changed.

## 5. The project's page

Change only what changed in its Status section (status, focus, next step, last reviewed), and refresh its short "Where it stands" summary. The dashboard follows the page; its `**Status:**` line must start with Active, Review, Deferred or Archived, or the project drops off it. (An older hand-kept dashboard table needs its row brought in line.) Don't touch the person's own text.

## 6. Outputs

A finished, human-facing output goes in the records folder (canonical copy), with a link from the project. A living note goes in the wiki instead. Use the `filing` skill if placement is unclear.

## 7. Commit and report

Commit the wiki, memory and index changes with a clear message, and push, following the git habit in `AGENTS.md`. Then report in one or two sentences what changed, or that nothing material did.
