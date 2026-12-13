---
name: wiki
description: "Use when reading, adding or editing pages in someone's notebook wiki in a life workspace (a repo with AGENTS.md, wiki/ and site/): capturing a note, updating a fact, adding a recipe or trip, ticking a task, filing the Inbox, or changing how the site builds."
---

# The notebook wiki

`wiki/` in the workspace repo is the person's notebook: settled, structured reference they read on their phone or desktop. Every push to `main` rebuilds their private site. Any agent edits it the same way: change Markdown files, commit, push.

## Before you write

Read `AGENTS.md` and `wiki/_style.md` in the workspace. They're the rules, and they win over anything here. In short:

- One topic per page, in its section folder, with lowercase kebab-case filenames. The sections and their order are in `site/site.config.mjs`.
- Front matter: `title`, `description`, `lastUpdated`; optional `tags` (a list), `status` (`current`, `draft` or `archived` only; anything else fails the build), `pinned`, `date`/`endDate` (time-bound pages only), `type`, `source`.
- Shape: open with where it stands; one home per fact; rewrite, don't append; tables and timelines for facts, prose for reasoning; analysis in collapsed blocks. Never restructure the person's own words.
- Their voice (`USER.md`): no filler, no agent narration, no changelog sections.
- Relative Markdown links between pages; full URLs for records and anything external.
- Never account, policy, license, passport or ID numbers, passwords or keys.

## Finding things

Search first: `grep -ril "<term>" wiki/` (or the GitHub connector's code search). Then read the section's `index.md` to see what's around it.

## Capturing a note

When the person says "add to my notebook ..." or dictates something to keep:

1. Find the fact's home: an existing page that owns the topic, or the section where a new page belongs. Prefer updating a page to creating one.
2. Write it in the page's shape. A dated fact gets its date ("Decided Mar 2"), and a decision says who decided.
3. If nothing fits and it's quick, add it as a bullet under Inbox at the bottom of `wiki/tasks.md` and say so.
4. Commit (`wiki: <what changed>`) and push. Tell them in one line where it went.

## Editing

1. `git pull` first.
2. Read the whole page before changing it. Find each fact's home and change it there; keep everything you weren't asked to touch. Restructuring a whole page needs the person's OK.
3. Update `lastUpdated` when facts change.
4. Commit with `wiki: <what changed>` and push. If the push is rejected, pull, re-read the page and redo the edit.
5. After a structural change, build locally (below) to catch broken front matter or embeds.

## Embeds and charts

Image syntax pointing at a file renders it inline (details in `_style.md`): `![Caption](./data/x.csv)` gives a sortable table, `![](../section/page.md)` pulls in another page, `![Caption](./files/x.pdf)` a PDF viewer, `![Caption](./views/x.html "640")` a sandboxed HTML view. A CSV embed titled `"bars"`, `"bars large"`, `"columns"`, `"donut"`, `"pairs"`, `"tiles"`, `"timeline"`, `"timeline story"` (a life or history, nothing folded), `"spans"` (overlapping periods on lanes) or `"line"` is drawn as a chart at build time; the columns each reads are in `_style.md` › Charts. The same charts can sit inline in a fenced ```` ```chart <name> title="…" ```` block holding the CSV.

- A ```` ```mermaid ```` block is drawn as a diagram (flowchart, mind map, sankey, gantt, quadrant chart and more) in the site's colors.
- An image alone in its paragraph with a title (`![Alt](./images/x.jpg "Caption")`) becomes a captioned figure; several images alone in one paragraph become a gallery.
- `![Project](./ "pages Status, Focus; where Status is Active")` builds a table of a folder's pages from facts on each page, so an index never keeps a second copy.

When to use which visual is in `_style.md` › Visuals; `wiki/reference/visual-components.md` shows each one live with its source.

Pages marked `generated:` in front matter are written by a script. Never hand-edit them; change the script.

## Fact sheets and archives

- Fact sheets summarize the main sets of records (insurance, vehicles, taxes, housing, identity documents). To answer a question about a record, read the fact sheet first and open the file only for detail. When a record is added, update its fact sheet. Fact sheets link the records and never hold account, policy, license, passport or ID numbers.
- Pages that are no longer current move to `wiki/archive/<section>/`, linked last from their old section's index, so a section's current pages stand on their own. Archiving keeps a page's wording.

## Folders that work like databases

Projects and any collections (recipes, trips, reading lists) have an `index.md` with a table of every entry, plus one page per entry. An index built with a `pages` embed reads each entry's facts from the entry's own page, so you only change the page; where an index holds a hand-kept table, keep its row in step. Project pages open with a Status section (status, focus, next step), and `wiki/projects/index.md` mirrors it.

## Tasks and the Inbox

`wiki/tasks.md` (when the workspace uses it): open tasks are `- [ ]` lines under a project or area heading, soonest due first, in the format the page's intro gives. When one's done, change it to `- [x]`, add the date, and move it under Done. Never delete a task.

To file the Inbox: move each bullet into the page that owns its topic (or the task list, if it's a to-do), then remove just that bullet. It's the only text agents remove without asking.

## The site

- Code: `site/` (Astro and Starlight). Personal settings are only in `site/site.config.mjs`; the rest is shared code from the life-workspace plugin, so change it only to fix something, and mention the fix to the person.
- Build: `cd site && npm install && npm run build` (Node 22 or newer). `npm run dev` serves it at localhost:4321, and `npm run check` validates front matter in about two seconds.
- Don't commit `node_modules/`, `dist/`, `.astro/` or `public/files/`.
- New section: a folder with an `index.md`, plus a row in `sections` in `site.config.mjs`. Ask first.
