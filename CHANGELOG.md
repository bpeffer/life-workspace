# Changelog

## 0.5.0

The Projects dashboard is now built from the project pages. Each project's page keeps its status, focus, next step and last reviewed date in its Status section, and `wiki/projects/index.md` draws its Active, Review, Deferred and Archived tables from those pages with `pages` embeds, so there's no second copy to keep in step. `.agents/project-index.md` drops its Status column and holds only pointers. The pre-push check now also fails when a project page's `**Status:**` line doesn't start with Active, Review, Deferred or Archived (it would drop off the dashboard), or when a project's memory log runs past about 10 entries, and warns when a memory file grows past 25 KB. Two rules join: a hosted single-file page's source (a Claude artifact, for example) lives in its project folder beside the memory that says how to republish it, and `USER.md`'s working style starts with "check rather than assume" when building a list or plan from a source.

Existing workspaces: replace each table in `wiki/projects/index.md` with the matching `pages` embed from the template (your site needs 0.4.0's `site/`), make sure every project page's `**Status:**` line starts with one of the four values, drop the Status column from `.agents/project-index.md`, and copy `.agents/tools/check-agent-files.sh` from the template.

## meal-planning 0.1.2, later-board 0.1.1, household-ledger 0.1.1

Setup adds a dashboard row only when the Projects dashboard is a hand-kept table; one built from project pages lists the add-on's page by itself. Nothing to do on update.

## 0.4.0

Pages can be more visual. The wiki site draws three new charts: a story timeline for a life or a history (era headings, ranges, links, approximate dates shown as approximate), spans for overlapping periods on lanes across the years, and a line chart. Any chart can now be written inline in a ```` ```chart ```` block instead of a CSV file. ```` ```mermaid ```` blocks become diagrams in the site's colors (flowcharts, mind maps, sankeys, gantts, quadrant charts and more), loaded only on pages that have one. A captioned picture becomes a figure, and several pictures in one paragraph become a gallery. A `pages` embed builds an index table from facts on each page, so an index needn't keep a second copy. The style guide has a new Visuals section (when a visual earns its place, phone first, color only where it means something, choosing one), and new workspaces get a live gallery at `wiki/reference/visual-components.md`.

Existing workspaces: copy the template's `site/` over your own (keep your `site.config.mjs`), run `npm install` there, and copy `wiki/reference/visual-components.md` and the Visuals, Embeds and Charts sections of `wiki/_style.md`.

## household-ledger 0.1.0

The third add-on, and the first with a program of its own: `lw-ledger`, a small Python package in `packages/ledger/` that setup installs at the tag `household-ledger-v0.1.0`. Setup asks who shares the money, your accounts by nickname (never numbers) and whose each is, how each one's data comes in, your budget lines and targets, mixed merchants, one-time and reimbursed rules, how much detail the wiki shows, and when you check in. Data comes from statement downloads you drop in an upload folder (CSV through a column mapping set once per account, OFX/QFX, and PDF through `generic`, `table` and `two_column` parsers), an optional bank feed (SimpleFIN; the Bridge service that connects most US banks is paid, and its access URL lives in your OS keychain), and a manual CSV for cash. The program pairs transfers between your own accounts, ties statements to their balances, categorizes against the lines on your rules page, learns rules from your answers, asks about what it can't tell (questions keep ids like `q12` until answered), and writes a generated Budget section into your wiki: this month against its targets, a page per month, and the questions. Answers go in an append-only `answers.csv`; a monthly check-in closes each month with one call on the line furthest over. The database stays on your computer, outside the workspace and any synced folder, and a privacy check refuses to write a page that could identify an account. Agents read and summarize; they never move money or sign in to a bank. Install with `/plugin install household-ledger@life-workspace`, then "set up the household ledger".

## meal-planning 0.1.1

The `ledger` budget option now reads the household-ledger add-on's `data/lines.csv` in its Budget folder, using the grocery line the meal-planning rules page names. Update with the `meal-planning-update` skill; nothing else to do.

## later-board 0.1.0

The second add-on. Setup asks how you'll save links (a phone share-sheet shortcut, the Inbox in your task list, an email label, pasting a batch), your card sections, where reference links like recipes and books should go, how to treat paid products, and how long undecided cards wait. Each sort routes every link to a card, a wiki page or the drop list; cards say what you could do and give an honest take; you mark them Pursue, Someday or Drop, and Pursue turns into a task, an agent backlog item or a short answer. Inbox files stay append-only, and the board shows as a wiki page or a Claude artifact. Install with `/plugin install later-board@life-workspace`, then "set up the Later board".

## meal-planning 0.1.0

The first add-on. Its setup interviews you about who's eating, dietary needs, the week's shape, staples, favorites, budget and how you shop, then installs a rules page, a starter list of dinner formulas, a meal plan page, the week, pantry and history files, and the `meal-planning` skill. Each week it closes out the last one, drafts the next around your calendar, pantry, season and budget, and builds a Need / Check first / Have shopping list. Optional: fill an online grocery cart in your own browser (it stops at the cart), read order emails or receipt photos into the pantry, check your calendar, and take the grocery budget from the household-ledger add-on once it exists. Install with `/plugin install meal-planning@life-workspace`, then "set up meal planning".

## 0.3.0

The frame for add-ons: optional systems, each its own plugin in this marketplace, that plug into a workspace. New workspaces get `.agents/standards/addons.md`, which says what every add-on installs (a rules page, settings, a managed skill, a project, a manifest entry in `.agents/addons.json`) and how updates replace a managed skill without touching anyone's own rules. The new `addons` skill lists, adds, updates and removes add-ons, and adds the standard to workspaces built before this version. Setup now mentions add-ons at the end. For authors: `scripts/new-addon.py` starts one from a skeleton, `scripts/sample-workspace.py --addons` installs add-ons into the test workspace, `scripts/check-addon-skeleton.sh` tests the frame, and `docs/writing-an-addon.md` explains it. No add-ons are released yet; meal planning comes first.

## 0.2.1

A new rule tells agents to share what they learn: when you correct an agent and the lesson would hold for any agent, it goes in `USER.md`, `AGENTS.md` or a skill instead of that agent's private memory. The Safety section is now "Needs your OK first", gathering every ask-first rule in one place. Fact sheet and archive details moved from `AGENTS.md` into the `wiki` skill.

## 0.2.0

Every agent now sees the same rules, not just Claude. Project rules live in `projects/<slug>/AGENTS.md`, and each project's `CLAUDE.md` only imports that file and `memory.md`. The skill list and the rule about cloud-synced folders moved from `CLAUDE.md` into `AGENTS.md`. A new pre-push check (`.agents/tools/check-agent-files.sh`) keeps rules out of `CLAUDE.md` files and makes sure every skill is listed. The orientation skill is now a short pointer to the repo instead of a second copy of the rules.

Existing workspaces: copy `.agents/tools/check-agent-files.sh` and `.agents/templates/project-agents.md` from the template, then move each project's rules out of its `CLAUDE.md` into an `AGENTS.md` beside it.

## 0.1.0

First release: the `setup` interview and workspace template, `publish-site` with Cloudflare, local-only and self-hosted tracks, and the upkeep skills `wiki`, `filing`, `wrap-up` and `handoff`.
