# Changelog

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
