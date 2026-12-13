# life-workspace

**A personal workspace your AI agents keep up.** A Markdown notebook for your life, a rulebook every agent follows, and a private website you read from your phone. It's a Claude Code plugin, with add-ons that plan your meals, sort the links you save, and keep an honest household budget.

<p>
<img src="docs/desktop.jpg" alt="A notebook page on desktop: spending bars against targets and a savings donut" width="560">
<img src="docs/phone.jpg" alt="A trip page on a phone: status tiles, next steps and a dated timeline" width="190">
</p>

<sub>Every screenshot here is a sample notebook for a made-up household. Charts, tiles and timelines are drawn from small CSV files next to each page.</sub>

## Talk to it. It files things.

You tell an agent what's going on, and it puts each thing where it belongs:

| You say | It does |
|---|---|
| "The plumber was great, her name's Dana." | Notes her on your Home pages, with what she fixed and when |
| "Here's my new insurance card." | Files the scan in your records folder and updates the insurance fact sheet, keeping the policy number out of the repo |
| "We're planning a trip to Lisbon in May." | Starts a trip page with dates, next steps and a timeline, and adds it to your projects |
| "Remind me to renew the car registration." | Adds it to your task list, apart from the agents' own work |
| "Plan next week's dinners." | Drafts the week around your calendar and pantry, with a shopping list *(meal-planning add-on)* |

Next week a different agent (Claude Code on your laptop, Claude on your phone, something else entirely) picks up where the last one left off, because they all read the same rules from the same repo.

## What you get

- **A private git repo** that's the single home for your notes and your agents' instructions.
- **A notebook wiki** (`wiki/`): plain Markdown pages, one topic each, in sections that match how you live. Tasks, a project dashboard, fact sheets, recipes, trips, whatever you keep.
- **A rulebook** (`AGENTS.md`) any agent can follow: where things go, how pages are written, what needs your OK. It isn't tied to one tool, so you can switch agents without starting over.
- **A private website** built from the wiki on every push. Charts, timelines and sortable tables from plain CSV files, search, dark mode, and it installs on your phone's home screen like an app.
- **Skills** that keep it running: capturing and editing notes, filing documents, wrapping up work, handing off between agents, and managing add-ons.

## Add-ons

Optional systems that plug into your workspace. Each is its own plugin in this marketplace, with a short setup interview so it's built around your household: your stores, your banks, your devices. Every outside connection is optional, and there's always a manual path that works.

<table>
<tr>
<td width="33%" valign="top"><img src="docs/addon-meal.jpg" alt="The meal plan on a phone: tiles for dinners, shopping, store total and what to cook first"></td>
<td width="33%" valign="top"><img src="docs/addon-later.jpg" alt="The Later board on a phone: saved links sorted into cards with a short take on each"></td>
<td width="33%" valign="top"><img src="docs/addon-budget.jpg" alt="The Budget section on a phone: spent and left tiles, and spending bars against each budget line"></td>
</tr>
<tr>
<td valign="top"><b>meal-planning</b><br>Plans each week's dinners around your calendar, pantry, season and budget, from dinner formulas you can swap and tune. Builds a Need / Check first / Have shopping list, and can fill your store's online cart in your own browser. It always stops before checkout.</td>
<td valign="top"><b>later-board</b><br>Links you save on the go (a phone share sheet, your task Inbox, an email label, or a pasted batch) get sorted each week into cards: what you could do with each one, and an honest take. Mark a card Pursue and it becomes a task or a job for an agent.</td>
<td valign="top"><b>household-ledger</b><br>Turns your bank's statement downloads (CSV, OFX, PDF) or a bank feed into a monthly picture against your own budget lines. It ties statements to their balances, asks about charges it can't place, and learns from your answers.</td>
</tr>
</table>

The ledger writes a whole Budget section into your wiki and rebuilds it on every run: this month against its targets, a page per month, and the open questions. The page below is its real output from the test statements in [`packages/ledger`](packages/ledger/README.md).

<img src="docs/budget.jpg" alt="The Budget page on desktop: tiles for spent, left, open questions and data date, then a bar per budget line with a pace marker" width="760">

That's [`lw-ledger`](packages/ledger/README.md), a small Python program setup installs for you. Its database stays on your computer, outside the repo and any synced folder, and it refuses to write a page that could identify an account. Agents read and summarize; they never move money or sign in to a bank.

Install an add-on with `/plugin install <name>@life-workspace`, then say "set up &lt;name&gt;". The `addons` skill lists, updates and removes them. To build your own, start with [docs/writing-an-addon.md](docs/writing-an-addon.md).

## How it works

A few ideas carry the whole system:

- **Every kind of thing has one owner.** Notes and decisions live in the wiki. Your to-dos live in your task list. Work for agents lives in an agent backlog. Files live in your records folder. Everything else links to the owner instead of keeping a copy, so nothing drifts out of date.
- **The wiki is your notebook, not agent output.** Pages open with where things stand, facts get updated in place instead of piling up as dated paragraphs, and agents never reword what you wrote yourself. Pages an add-on writes say so at the top; you change them by telling an agent.
- **Your to-dos and agent work stay apart.** If you can do it without an agent open (a call, an errand, a form), it's your task. If it happens with an agent, it goes in the backlog.
- **Agents keep pointers, not copies.** Each project's agent memory says where its facts live. It never restates them.
- **What one agent learns, every agent learns.** Correct an agent once and the lesson goes into the shared rules, not that agent's private memory.

## Install

In Claude Code:

```
/plugin marketplace add bpeffer/life-workspace
/plugin install life-workspace@life-workspace
```

Then say **"set up my life workspace"**. The setup skill interviews you (who you are, which areas of life to cover, where your files live, what you're comfortable sharing, how you like agents to work), shows you the plan, builds the repo, and walks you through publishing the site. Plan on 20–40 minutes, most of it the conversation. Add-ons come after, whenever you want them.

You'll need git, the [GitHub CLI](https://cli.github.com) signed in to your account, and Node 22 or newer. Setup checks for all three and helps with anything missing. The household ledger also needs Python 3.10 or newer.

## Hosting the site

| Option | Good for | Cost |
|---|---|---|
| **Cloudflare** (recommended) | Private behind an email sign-in, readable anywhere, rebuilds on every push | Free for personal use |
| **Local only** | Trying it out; no accounts | Free |
| **Self-hosted** | Home servers and NAS boxes, reached privately over Tailscale | Your hardware |

The `publish-site` skill walks you through whichever you pick, and you can switch later.

## Skills

| Skill | What it's for |
|---|---|
| `setup` | The interview, and building the workspace |
| `publish-site` | Putting the site online privately, or fixing a broken deploy |
| `wiki` | Capturing notes, editing pages, filing the Inbox, ticking tasks |
| `filing` | Where something belongs, filing documents, importing notes from other apps |
| `wrap-up` | Bringing the wiki, project memory and dashboard up to date after real work |
| `handoff` | Passing work to another agent or a later session, and picking it up |
| `addons` | Listing, adding, updating and removing add-ons |

## Privacy

Everything the setup builds lives in a private GitHub repo you own, plus a cloud folder for documents if you choose one. The plugin is instructions, templates and one small local program, and it sends nothing anywhere. Finances, health and documents are each opt-in, and the rules keep passwords, keys and account or ID numbers out of the repo entirely, even when they're on a document you file.

Your notebook is only as private as where you host it. The setup won't publish the site without access control unless you insist.

## Updating

`/plugin marketplace update life-workspace` pulls new versions of the skills, templates and add-ons; [CHANGELOG.md](CHANGELOG.md) says what changed. Your workspace's own rules are yours to edit, and updates never overwrite them. An add-on update replaces only the skill it manages, never your rules page or settings.

## Why I built this

I wanted one place for the stuff of life (plans, decisions, documents, the things you look up twice a year) that AI agents could keep organized without turning it into a mess of generated reports. This is the system I landed on after running my own life through it: a notebook I actually read, a set of rules my agents actually follow, and a site I check from my phone. The add-ons are the routines that earned their keep: dinner every week, the links I'd otherwise lose, and knowing where the money went. It works best when you dictate freely and let the agents do the filing.

## License

MIT. Use it, change it, make it yours.
