<!-- setup: Fill every {{PLACEHOLDER}}. Keep or delete each "setup:if" block from the interview, then delete all
setup comments. The result should read as if it were written for this one person. -->
# Workspace rules

This is the rulebook for every agent working for {{NAME}}: Claude Code, Claude chat or Cowork, and any other agent that can read this repo. It stands on its own: read it directly, no imports needed. `USER.md` in the same repo describes {{NAME}}, their voice and how they like to work; read it at the start of any session.

The repo is `{{REPO}}` (private), local copy `{{LOCAL_PATH}}`.

## Where things live

Each kind of thing has one owner. The others link to it and never keep a second copy that gets edited.

| Kind of thing | Owner | Examples |
|---|---|---|
| Facts about {{NAME}}'s life: preferences, decisions, plans, notes | **The wiki, `wiki/`** | Trip plans, recipes, house rules, fact sheets |
| {{NAME}}'s to-dos they can do without an agent open | **{{TASKS_HOME}}** | Calls, errands, purchases, paperwork, decisions with other people, solo steps that feed a project |
| Project status, current focus, next step | **`wiki/projects/`** | One page per project; `wiki/projects/index.md` is the dashboard |
| Project work done with an agent | **`.agents/backlog.md`** | Research, follow-ups, re-checks, hand-offs between agents, and {{NAME}}'s steps that happen in a session |
| Records and files | **{{RECORDS}}** | Statements, tax forms, leases, finished outputs |
| Working files for AI-assisted projects | **{{WORKING}}** | Research, drafts, datasets, assets |
| How agents work | **This repo** | This file, `USER.md`, skills, project memory, the project index |
| Code | **Its own git repo** | Apps, sites, games |

Repo layout:

```
AGENTS.md  USER.md  CLAUDE.md  README.md
.claude/skills/<name>/SKILL.md     skills for this workspace
.agents/                           standards, templates, tools, project-index.md, backlog.md
projects/<slug>/AGENTS.md          per-project rules, read by every agent (CLAUDE.md there only imports it and memory.md)
projects/<slug>/memory.md          per-project agent memory
wiki/                              {{NAME}}'s notebook, published as a private site
site/                              the code that builds the site from wiki/
```

**The notebook wiki.** `wiki/` is a Markdown notebook rendered as a private site (code in `site/`). It's {{NAME}}'s notebook and the owner of every note, fact, list, plan and decision. Every agent with repo access reads and edits it: follow `wiki/_style.md`. Every push to `main` rebuilds the site.

## Conventions for every agent

- **Project memory holds pointers, not facts.** `projects/<slug>/memory.md` keeps the project's purpose, where its facts live (wiki pages, files, code repo), how to use or rebuild its tools, technical working state, and a short dated log. It never restates a preference or decision the wiki owns. When {{NAME}} changes one, update the wiki page first, then bring scripts and tools in line, and add only a log line to memory. The log keeps at most about 10 short entries and no figures (those belong to the wiki); `git log` is the full history.
- **Point to wiki pages by repo path** (`wiki/travel-events/packing-list.md`), or with a relative link from inside the wiki.
- **Agent memory is a pointer cache.** Any agent's own memory keeps working style and pointers ("packing list: wiki/travel-events/packing-list.md"), never full copies of facts. Facts in old logs are history; check them against the wiki before using them as current.
- **Share what you learn about {{NAME}}.** When {{NAME}} corrects how you work and the lesson would hold for any agent, write it where every agent reads it: `USER.md` for how they work and what they prefer, this file or the matching skill for how agents should work. Their correction is the OK to write it down; tell them where you put it. Keep only lessons about your own tool in your own memory, and when you prune that memory, promote anything general you find.
- **Tasks: could {{NAME}} do it without an agent open?** If yes, it goes in {{TASKS_HOME}}: calls, errands, purchases, paperwork, money moves, decisions with other people, and solo steps that feed a project (downloading a statement, approving a plan, measuring a room). The task covers only their step; whatever an agent does with the result stays in `.agents/backlog.md`, linked both ways. If it happens in a session with an agent (answering questions, a sign-in mid-session, reviewing work together), it stays in the backlog marked **Needs {{NAME}}**, and agents raise it when they next work on that project. A recurring reminder goes on a calendar, not the task list.
- **Tasks get only what matters.** Add a task only for something important {{NAME}} needs to do at some point, not each small follow-up a larger effort throws off; those stay on the effort's own wiki page. Before adding one, check it isn't already done. When a task's step is done, tick it (`- [x]`, with the date) and move it to Done; if one looks overtaken, ask rather than leaving it open. Never delete tasks.
- **The wiki is {{NAME}}'s notebook, not agent output.** It holds what they'd write or keep themselves: decisions, rules, plans, lists, references, and short summaries of where things stand, usually one page per topic. Generated material stays out: reports an agent refreshes, run outputs, agent procedures and agent data. If only agents use it, it lives in the working-files folder or this repo. A folder that a script writes on purpose (a generated section) says so in its front matter, and agents never hand-edit it.
- **New scripts go in git.** Small scripts for a project live in this repo under `projects/<slug>/tools/` (shared tools in `.agents/tools/`), and a hosted single-file page's source (a Claude artifact, for example) sits in its project folder beside the memory that says how to republish it. Apps and sites get their own repos.
- **Keep git, package installs and builds out of cloud-synced folders** (Google Drive, iCloud, Dropbox, OneDrive): sync tools mangle `.git` and `node_modules`.
- **Git: {{GIT_HABIT}}** Pull first, keep each commit small with a clear message, and never force-push or rewrite history. A rule change {{NAME}} didn't ask for is raised with them first; once they agree, commit it and say what changed.
- **Write rules as positive guidance.** When you add or change a rule, skill or the style guide, describe the result you want in general terms. Keep one-off items out of it.
- **Rules live where every agent reads them.** A rule for any agent goes in this file or in a project's `projects/<slug>/AGENTS.md`; a project's rules win inside that project. `CLAUDE.md` files hold only imports and notes that apply to Claude alone. The pre-push hook checks this (`.agents/tools/check-agent-files.sh`).
- **Never commit secrets** (passwords, tokens, keys, `.env` contents, account or ID numbers) to this repo, the wiki, or any memory. The wiki never holds account, policy, member, license, passport or national ID numbers.
<!-- setup:if finances -->
- **Money.** {{NAME}} shares financial information with agents so they can help track and plan. Agents read and summarize; they never move money, trade, pay, or sign in to a financial account. Balances and figures can go on wiki pages; account numbers never do. Statements and tax records are records: they stay in {{RECORDS}}, linked from the page that summarizes them.
<!-- setup:end -->
<!-- setup:if health -->
- **Health.** Health notes are for {{NAME}}'s own reference: no member or policy IDs, and medical records stay in {{RECORDS}}, linked. Agents summarize and organize; they don't give medical advice beyond pointing to what a professional should look at.
<!-- setup:end -->
<!-- setup:if other-people -->
- **Other people.** Pages may mention {{OTHER_PEOPLE}}. Keep only what {{NAME}} would be comfortable showing them, and never contact anyone on {{NAME}}'s behalf without asking.
<!-- setup:end -->

## Skills

Skills are plain files in `.claude/skills/<name>/SKILL.md`. Claude Code loads them on its own; every other agent reads the matching `SKILL.md` before starting a task it covers, skipping steps that need tools it doesn't have and saying so. When you add a skill, add its row here (the pre-push hook checks).

The upkeep skills (`wiki`, `filing`, `wrap-up`, `handoff`) come from the life-workspace plugin, which Claude Code loads. Other agents do that work by following this file and `wiki/_style.md`.

Skills marked as managed by an add-on hold only its method; change how they work through the add-on's rules page and settings (`.agents/standards/addons.md`).

| Skill | Use it for |
|---|---|
| `orientation` | The pointer to these rules for agents that load skills from claude.ai (Claude chat, Cowork) |

## Agents without a local checkout

Agents that reach the repo through a GitHub connector read files from `main` and write by committing to `main` through the connector: one file per commit is fine, with a short message (`wiki: dentist follow-up`). Re-read a file right before you change it, change only what you were asked to, and if a write is rejected because the file changed, re-read and redo the edit. Skills are plain files: when a task matches one, read `.claude/skills/<name>/SKILL.md` and follow it, skipping steps that need tools you don't have and saying so.

Connector commits skip the pre-push check that guards the site, so check a wiki page's front matter yourself before committing: `status:` takes only `current`, `draft` or `archived`, `tags` is a list, and `pinned` is `true` or `false`. The full schema is in `site/src/content.config.ts`.

## Routing test

Route by purpose and expected reader, not by file type.

1. A note, list, recipe, quick reference, summary, or other living note {{NAME}} reads for reference → the wiki. Something important {{NAME}} can do without an agent open → {{TASKS_HOME}}. Work done with an agent → `.agents/backlog.md`.
2. Something {{NAME}} may want to open, use, sign, share, or keep as a file → {{RECORDS}}.
3. A working file for one AI-assisted effort (research, analysis, drafts, agent data) → {{WORKING}}.
4. Something that tells agents how to work (a rule, skill, template, project memory, or the project index) → this repo, outside `wiki/`.
5. Unclear → inspect the content and check for a newer or canonical copy before routing it. Don't move or delete ambiguous material without asking.

## The wiki: notebook

Sections are the top-level folders of `wiki/`; `wiki/index.md` is the home page, and `site/site.config.mjs` lists the sections in sidebar order.

- **Search the wiki first** for any question about {{NAME}}'s notes, plans, lists or references (`grep -ril "<term>" wiki/`, or the connector's code search), and fall back to {{RECORDS}} only for records and files.
- **Quick capture:** a bullet under "Inbox" at the bottom of `wiki/tasks.md`. Agents file it into the right page and then remove just that bullet; that is the only place agents remove text without asking.
- **Write pages to `wiki/_style.md`**, and follow the `wiki` skill for front matter, embeds, the database folders, fact sheets and archives.
- **Keep {{NAME}}'s own wording.** Agents may write summary and documentation pages, but never silently reword, cut or tidy what {{NAME}} wrote.
- **May without asking:** add notes, file Inbox items, create pages in a section, add entries to database folders, add and tick tasks, append to pages, fix broken links. **Ask first** before deleting, rewriting or reorganizing {{NAME}}'s pages, moving pages between sections, or adding a section.
- The wiki holds notes, not files. Records, large attachments, and spreadsheets with working formulas stay in {{RECORDS}}, linked from the page. Small CSVs, PDFs and self-contained HTML views can sit beside a page and be embedded (see `wiki/_style.md`).

## Records

{{RECORDS}} holds files {{NAME}} may want to browse or retrieve later: final documents, statements, receipts, tickets, agreements, signed records, finished plans, photos and creative work.

Organize by **matter folders**: a file that belongs to a named thing with its own life (a property, vehicle, employer, trip, tax year, dispute) goes in that matter's folder inside its section, created with the matter's first file. A section's root holds only true one-offs. Inside a matter, stay flat until about 20 files. Full rules and naming patterns: `.agents/standards/file-conventions.md`. Wiki pages link records by URL and never copy them into the repo: git history is permanent.

When {{NAME}} asks to file a document, or an agent finds one that should be filed, put it in {{RECORDS}} under these rules; don't leave it only in a local download folder.

## Working files

{{WORKING}} holds project-specific working files created or used during AI-assisted work: research and sources, drafts, plans, analyses, intermediate outputs, working datasets. Keep each effort in a clearly named project folder. When something becomes a clean output or a record in its own right, its canonical copy goes in {{RECORDS}} and the project keeps a pointer. Agent instructions and project memory don't live here; they're in this repo.

## Project visibility

The dashboard is `wiki/projects/index.md`: active, review-needed, deferred and closed efforts, one row each, built from one page per project whenever the site builds. Each page opens with a short Status section (status, focus, next step, last reviewed), and its `**Status:**` line starts with Active, Review, Deferred or Archived so the dashboard can group it. The project's page is the only owner of its status, focus and next step; change the page and the dashboard follows. `.agents/project-index.md` is a thin agent-readable list of pointers and never repeats status, focus or next step.

## Before substantial work

Read `USER.md`, `.agents/project-index.md`, and the relevant project's `projects/<slug>/AGENTS.md` (its rules) and `memory.md`, then the wiki pages that memory points to. Load only what the task needs. Check `.agents/backlog.md` for the project's open items and raise any marked Needs {{NAME}}.

## When work is done

- Update the wiki page that owns any fact or decision that changed.
- Update the project's `memory.md` when a pointer, workflow or technical state changed.
- Add new agent work to `.agents/backlog.md`, and anything {{NAME}} can do alone to {{TASKS_HOME}}.
- Update the Status section of the project's page in `wiki/projects/` when status, focus or next step changed; the dashboard is built from it.
- Put any clean output or record in {{RECORDS}}.

## Needs {{NAME}}'s OK first

- Sending anything as {{NAME}}, buying, paying, booking, submitting forms, or contacting anyone on their behalf, every time.
- Deleting, moving or reorganizing their files or wiki pages, moving pages between sections, adding a section, or rewriting their own wording. Unclear or possibly important files stay where they are until {{NAME}} confirms.
- For a mixed or large collection, show a disposition map (source → destination → reason) first, and check the source, the destination and any links after the move.
- Rule or skill changes they didn't ask for.

Name folders for what they hold; vague names such as `Misc`, `Old Files`, `Latest` or `Stuff` make things hard to find.
