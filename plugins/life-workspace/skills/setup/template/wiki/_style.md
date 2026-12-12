---
title: Wiki style guide
---

How to write pages in `wiki/`. Every agent follows this. Files and folders starting with `_` are never published; this guide is shown on the site through an embed in Reference › How this wiki works.

## What belongs here

The wiki is {{NAME}}'s notebook: settled, structured information they read for reference. Decisions, plans, rules, fact sheets, how-tos, lists, and summaries of where things stand.

It is not an agent scratchpad. Working notes, progress logs and agent procedures go in `projects/<slug>/memory.md`, `.agents/backlog.md`, or skills. If only an agent would read it, it doesn't go here.

A section that a script writes (a generated budget, say) says so in its front matter (`generated: true`, or a sentence to show instead of the default), and the site prints a "don't edit" note under its title. Agents never hand-edit generated pages; changes go in the script.

## Where pages go

- One topic per page, in the section folder it belongs to. The sections are the top-level folders, listed in order in `site/site.config.mjs`.
- A page that grows its own files (CSV, PDF, HTML view) becomes a folder: `home/12-elm-st/index.md` with `data/`, `files/`, `views/` beside it.
- Filenames are lowercase kebab-case: `packing-list.md`, not `Packing List.md`.
- Don't nest deeper than three folders. Each section folder has an `index.md` that says what lives there.
- New section? Add the folder with an `index.md`, then add it to `sections` in `site/site.config.mjs`. Ask {{NAME}} first.

## Every page starts like this

```markdown
---
title: Packing List
description: One line on what this page is. Shown in search results.
lastUpdated: 2026-01-15
tags: [travel]
status: current        # current | draft | archived
pinned: true           # optional: lists the page under Pinned at the top of the sidebar
date: 2026-05-31       # optional, time-bound pages only: start (YYYY, YYYY-MM or YYYY-MM-DD)
endDate: 2026-06-07    # optional: end, when it spans time
source: https://...    # only if copied from somewhere
generated: true        # only on pages a script writes; shows a "don't edit" note
type: case             # the page's shape: case, reference, rules, log, list or how-to (see Page types)
---

Where it stands, or what the answer is, in a few lines. The rest of the page is detail.
```

- `date` and `endDate` are for pages about something that happened or ran at a time: trips, events, projects, snapshots, dated plans. They show under the title and as a sidebar badge, and dated pages sort newest first. Use the precision you actually know (`2026-06`, `2026`). General references (recipes, fact sheets) stay undated.
- `pinned: true` puts a page in the sidebar's Pinned group. {{NAME}} decides what's pinned.
- `lastUpdated` is the date the content last changed in substance. Update it whenever you change facts.
- `type` says which shape the page keeps (Page types, below).

## Shape

Two tests for every page: {{NAME}} finds what they came for in the first screen on a phone, and the next agent can update it without adding a paragraph.

- **Open with where it stands.** The first lines answer the page's main question on their own: where it stands, what the rule is, what the answer is. Everything below is detail.
- **One home per fact.** Each date, number, person and decision lives in one place on the page, and on one page in the wiki. Everywhere else links to it. Before you add a fact, find its home and change it there. Two copies drift, and agents act on the stale one.
- **Rewrite, don't append.** After an edit, the section reads as if it were written today. Replace what changed instead of adding "Jan 10: ..." beneath it. Delete what's been superseded (git keeps it), except {{NAME}}'s own writing, or reasoning worth keeping, which goes in a collapsed block at the bottom.
- **Structure for facts, prose for reasoning.**
  - Things with the same fields: a table, one row each.
  - Dated things: in date order, always. More than a handful: a timeline embed.
  - Steps and to-dos: a numbered list or a checklist.
  - The few numbers that matter most: tiles at the top.
  - Prose for the why, for stories, and for {{NAME}}'s own writing.
- **Conclusions on the page, arguments folded.** Keep the decision or recommendation visible. Supporting analysis, estimates and earlier versions go in a collapsed block, a sub-page, or the working-files folder.
- **Say whose it is.** An agent's estimates and recommendations say so, and say "not decided" until {{NAME}} decides.
- **Split a page that has two jobs.** If you'd scroll past about two phone screens to reach what you came for, or the page has picked up a second topic, make the folder a hub (`index.md`: where it stands and links) with a sub-page per topic.
- **Where a page came from** goes in `source:` or one line at the bottom, never at the top.
- **{{NAME}}'s own words are never restructured.** Their notes, letters and write-ups move as a block, untouched; the shape applies to what's around them.

Restructuring a whole page needs {{NAME}}'s OK first. When you edit an older page, bring the part you touch in line.

### Page types

`type:` names the shape a page keeps. Its headings stay put, so the next edit knows where things go. Use judgment inside a shape, and leave out a section that would be empty.

| Type | For | Shape |
|---|---|---|
| `case` | Something in progress that will end: a purchase, a dispute, a trip being planned, a move | Where it stands (with tiles) → Next up → Waiting on → Dates (a timeline) → Open questions → Reference (terms, money, people) → Related. When it's over, collapse it into a `log` or `reference` page |
| `reference` | Fact sheets, accounts, how something is set up | The answer in a few lines → tables → notes |
| `rules` | Policies and preferences: meal rules, money rules, house criteria | The rules as a short list first, each with who decided and when; reasoning folded or below |
| `log` | Things that happened: trips, places visited, a reading log | At-a-glance facts (a table or tiles) → {{NAME}}'s own write-up, untouched |
| `list` | Collections: gift ideas, books, a recipes index | Grouped tables or lists |
| `how-to` | Processes | When to use it, then numbered steps |

## Writing

Follow the voice in `USER.md`. Specifically:

- No filler, no mood-setting, no restating the title, no "this page provides an overview of".
- No agent narration ("I updated...", "As requested...") and no changelog sections. Git is the history. A dated line is fine when the date matters to the fact ("Decided Mar 2: ...").
- Headings are plain nouns or short phrases. Use `##` and `###`; the page title is the only `#`.
- On a phone, a table with three or more columns and long text turns into one card per row on its own. Put a table with more than about eight rows, or one that changes often, in a CSV and embed it.
- Say who decided and when for anything that's a decision.
- Never write account, policy, license, passport or national ID numbers, passwords or keys. Records stay in their folder; link to them.

## Links

- Link other wiki pages with relative Markdown links to the file: `[Packing List](../travel/packing-list.md)`. They work on GitHub and on the site. No wikilinks (`[[...]]`).
- Link records and anything external by full URL. A page that owns a matter (a property, a trip, a vehicle) links that matter's records folder near the top, and its key records inline. Never copy a record into the wiki.

## Embeds

Use image syntax pointing at a file; the site renders it. On GitHub it shows as a plain link.

| Write | Renders as |
|---|---|
| `![Caption](./data/costs.csv)` | Sortable table with a download link |
| `![](../reference/other-page.md)` | That page's content, inline |
| `![Caption](./files/report.pdf)` | Inline PDF viewer with an open link |
| `![Caption](./views/tool.html "700")` | Live HTML view, sandboxed; the number is its height in pixels |
| `![Alt text](./images/photo.jpg)` | Image |

- CSV: first row is the header. Keep it clean (one value per cell, no merged headers).
- HTML views must be self-contained single files: inline CSS and JS, no external requests, no secrets. They can't save data.
- Keep files small (under a few MB). Large files, Office files and records stay in their folder and get linked.

### Charts

A CSV embed with a chart name as its title is drawn as a chart when the site builds (inline SVG, no scripts), in light and dark mode. The caption is the chart's eyebrow: start it with whose it is and the period (`Household · groceries · Mar 1–7`). A first word that matches one of the chart scopes in `site/site.config.mjs` takes that scope's color and adds its dot. Numbers are plain (`217.69`, not `$217.69`).

| Write | Draws | Columns it reads |
|---|---|---|
| `![Household · groceries · Mar 1–7](./data/lines.csv "bars")` | A bar per row against its target, a pace marker, and the state in words ("On pace · $68 left", "▲ Over by $46") | `label, spent, target`; optional `pace` (share of the period gone, 0–1), `state` (your own words), `note` (small text on the right) |
| `![…](./data/total.csv "bars large")` | One headline bar with a big number | the same, first row only |
| `![Household · spending by month](./data/months.csv "columns")` | Monthly columns with target ticks; shaded months; a lighter column for one in progress | `label, value`; optional `target`, `shade` (text: shades the row and names the band in the legend), `partial` (`1`). `"columns count"` shows counts instead of dollars |
| `![Household · savings by goal](./data/savings.csv "donut")` | A donut with a legend of values and shares | `label, value`; optional `color`: a category (`groceries`, `dining`, `gas`, `pets`, `home`, `subs`, `other`) or a scope name (named more than once, it's drawn in shades) |
| `![Household · vs similar households](./data/pairs.csv "pairs")` | Two bars per row, ours in the scope's color and a comparison muted | `label`, then two value columns whose header names become the legend; optional `note`. `"pairs count"` for counts |
| `![](./data/stats.csv "tiles")` | Stat tiles, two across on a phone | `label`, `value` (shown as written), optional `note`, `state` (`over`, `muted`, `wide`) |
| `![Move · key dates](./data/timeline.csv "timeline")` | Dated events in order with a Today line that follows the reader's date. The first item from today on that isn't done is marked next, an earlier one that isn't done shows as overdue, and done items before today except the last two fold into "N earlier" | `date` (`YYYY-MM-DD`), `label`; optional `note`, `state` (`done`), `when` (shown instead of the date, `~Jan 15`) |

Color carries meaning: scope colors belong to their scopes only, orange means over and nothing else, and categories use their own muted colors (matched by label when `color` is left out).

## Callouts

```markdown
:::note
Plain note.
:::

:::caution[Before you rely on this]
Warning with a custom title.
:::
```

Types: `note`, `tip`, `caution`, `danger`. Use them sparingly.

## Collapsed blocks

For history, superseded versions and supporting analysis: things worth keeping that nobody needs on the way in. Never for anything current.

```markdown
<details>
<summary>Earlier: the first quote (Mar 8)</summary>

Markdown as usual. Keep the blank lines after the summary and before the closing tag.

</details>
```

Put them at the bottom of the page (or the section they belong to), with a summary that says what's inside and when it's from.

## Editing rules

- Pull first. Commit wiki edits with a short message (`wiki: dentist follow-up`). If a push conflicts, re-read the page and redo the edit.
- Read the page before you change it, and keep the rest of it intact.
- Find the fact's home before you write it. An edit that doesn't fit the page's type probably belongs on another page.
- When a fact changes, change it in place. Don't append a contradicting note at the bottom.
