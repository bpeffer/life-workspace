---
name: setup
description: "Use when someone wants to set up a life workspace: a private git repo holding a notebook wiki that their AI agents keep up, a rulebook every agent reads, and a private site to read it on their phone. Interviews them about how they live and organize, then builds it and walks them through publishing. Also use to resume a setup that stopped partway."
---

# Set up a life workspace

You're building someone a personal workspace: a private git repo with a Markdown notebook wiki that their agents maintain, a tool-neutral rulebook (`AGENTS.md`) any agent can follow, and a private website that renders the wiki for their phone. The structure is fixed; the details come from an interview about how they actually live.

The files to copy are in `template/` next to this file. The interview is in `references/interview.md` and connecting other agents is in `references/agents.md`; read each when you reach that step.

## What stays fixed

These are what make the system work. Explain them if asked, and don't trade them away in the interview:

- Each kind of thing has one owner, and everything else links to it: the wiki owns facts and decisions, the task list owns the person's to-dos, the agent backlog owns agent work, the records folder owns files.
- The wiki is the person's notebook, not agent output: one topic per page, open with where it stands, rewrite instead of appending, and never reword what they wrote.
- Project memory holds pointers, not copies of facts.
- The repo is private, and it never holds passwords, keys, or account or ID numbers.

## 0. Before you start

Tell them, in a few lines:

- what you'll build (the repo, the wiki, the site) and roughly how long it takes (20–40 minutes, most of it the interview);
- that everything stays in a private GitHub repo they own, plus a cloud folder if they pick one, and that nothing goes anywhere else;
- that they choose what to share: finances, health and documents are each opt-in, and they can skip any question.

If a workspace already exists (a folder with `AGENTS.md`, `wiki/` and `site/`, or `{{` placeholders left in it), this is a resume: find the first step below that isn't done and continue from there.

## 1. Check the tools

Run these and fix what's missing before the interview, so it doesn't stall halfway:

- `git --version`
- `gh auth status`: the GitHub CLI, signed in. If it's missing, help them install it (`brew install gh` on a Mac) and have them run `gh auth login` themselves. Never handle their password or token.
- `node --version`: 22 or newer, for the site.

They also need somewhere to put the repo. Suggest `~/workspace`. Never put it inside a cloud-synced folder (Google Drive, iCloud Drive, Dropbox, OneDrive): sync and git fight, and the site's `node_modules` would sync too.

## 2. Interview

Follow `references/interview.md`. Ask a few questions at a time, offer a recommended default for each, and accept "you pick". Use a multiple-choice question tool if you have one. Keep notes of the answers; nothing is written to disk until step 3 is approved.

## 3. Show the plan

Summarize in one screen: the repo location and GitHub name, the wiki sections and starter collections, where records and working files go, where tasks live, which agents they use, what they opted into, and the hosting choice. Ask for an OK, and change anything they want.

## 4. Build the workspace

1. Copy the template: `cp -R "<this skill's folder>/template/." <workspace>/`. Remove `projects/.gitkeep` once a project exists.
2. Fill every `{{PLACEHOLDER}}` from the interview. For each `<!-- setup:if NAME -->` block, keep the content if they opted in and delete the whole block (markers included) if not. Then delete every remaining `<!-- setup ... -->` comment. Write in plain, direct language that sounds like a person's own notebook, using their name.
3. **Sections:** for each section, create `wiki/<folder>/index.md` with front matter (`title`, `description`, `lastUpdated`) and one or two lines on what lives there. Add the section to `sections` in `site/site.config.mjs` (in their order, with Projects, Reference & How-tos and Archive last) and to the Sections table in `wiki/index.md`.
4. **Collections:** each one they picked is a folder inside its section with an `index.md` holding an empty table (title column first, then the fields from the interview). Link it from its section's index.
5. **Site settings** in `site/site.config.mjs`: `title` (their notebook's name), `description`, `timeZone` (an IANA zone from their location), `chartScopes` (`['household', '<name>', '<partner>']` for a household, or `['<name>']`). Leave `url` until the site is published.
6. **Orientation skill** (`.claude/skills/orientation/SKILL.md`): fill it, and keep it a pointer to the repo. The skill list lives in `AGENTS.md` › Skills; their own skills get rows there as they add them.
7. **Records and working files:** if they chose a cloud folder, offer to create the records folder with its sections and an empty working-files folder. Ask before creating anything outside the workspace.
8. Check that no placeholders are left: `grep -rn "{{\|setup:" --include='*.md' --include='*.mjs' <workspace>` must print nothing (ignore `node_modules`).
9. Build it:
   ```bash
   cd <workspace>/site && npm install && node scripts/make-icons.mjs && npm run build
   ```
   The build must finish without errors. Fix anything it reports. A front-matter error names the page.
10. Make it a repo and push it to a **private** GitHub repo:
    ```bash
    cd <workspace> && git init -b main && git config core.hooksPath .githooks
    git add -A && git commit -m "Workspace setup"
    gh repo create <name> --private --source . --push
    gh repo view <name> --json visibility -q .visibility    # must print PRIVATE
    ```
    If the visibility isn't `PRIVATE`, stop and fix it (`gh repo edit <name> --visibility private --accept-visibility-change-consequences`) before anything personal goes in.

## 5. Publish the site

Hand off to the `publish-site` skill with the hosting choice from the interview. If they chose "later", tell them they can say "publish my notebook" at any time.

## 6. Connect their other agents

Follow `references/agents.md` for each agent they named. At minimum, any agent that can read the repo should be told to read `AGENTS.md` first.

## 7. The first week

Close with three things to try now, done together if they have time:

1. **Capture:** "Add to my notebook: the plumber's name is Dana, and she was great." Show where it went and why.
2. **File:** have them give you a document (a lease, a receipt, an insurance card). File it in the records folder, and add a fact sheet line in the wiki without the ID numbers.
3. **Start a project:** something they're in the middle of (a trip, a purchase, a job search). Create its project page, memory and first backlog item, so they see the dashboard work.

Then tell them how to keep it healthy: capture freely, let agents file, ask for a wrap-up at the end of real work (the `wrap-up` skill), and glance at the dashboard weekly.

Last, mention add-ons in a sentence or two: optional systems (such as a meal planner) that plug into the workspace, each with its own short setup. Say "what add-ons are there?" any time; the `addons` skill lists them. Install none now unless they ask.

## Rules for this skill

- Never put real account numbers, ID numbers, passwords or keys in any file, even when they offer them during the interview. Say why.
- Don't make the GitHub repo public, and don't publish the site without access control unless they explicitly choose that, knowing what's on it.
- Don't copy their existing files into the workspace in bulk. Offer to import notes later, one source at a time, with the `filing` skill.
- If they want to change the fixed structure, explain the trade-off once, then respect their call and write it into their `AGENTS.md`.
