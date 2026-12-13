# life-workspace

A Claude Code plugin that builds you a personal workspace your AI agents keep up: a Markdown notebook wiki for your life, a rulebook every agent follows, and a private website for reading it on your phone.

You tell an agent things ("the plumber was great, her name's Dana", "here's my new insurance card", "we're planning a trip to Lisbon in May"), and it files them where they belong: a page in your notebook, a document in your records folder, a task on your list, a project with a status. Next week a different agent (Claude Code on your laptop, Claude on your phone, something else entirely) finds it all, because they all read the same rules from the same repo.

<p>
<img src="docs/desktop.jpg" alt="A notebook page on desktop: spending bars against targets and a savings donut" width="560">
<img src="docs/phone.jpg" alt="A trip page on a phone: status tiles, next steps and a dated timeline" width="190">
</p>

<sub>A sample notebook for a made-up household. Charts, tiles and timelines are drawn from small CSV files next to each page.</sub>

## What you get

- **A private git repo** that's the single home for your notes and your agents' instructions.
- **A notebook wiki** (`wiki/`): plain Markdown pages, one topic each, in sections that match how you live. Tasks, a project dashboard, fact sheets, recipes, trips, whatever you keep.
- **A rulebook** (`AGENTS.md`) any agent can follow: where things go, how pages are written, what needs your OK. It isn't tied to one tool, so you can switch agents without starting over.
- **A private website** built from the wiki on every push. It has charts, timelines and sortable tables, works in dark mode, and installs on your phone's home screen like an app.
- **Skills** that keep it running: capturing and editing notes, filing documents, wrapping up work, and handing off between agents.

## How it works

A few ideas carry the whole system:

- **Every kind of thing has one owner.** Notes and decisions live in the wiki. Your to-dos live in your task list. Work for agents lives in an agent backlog. Files live in your records folder. Everything else links to the owner instead of keeping a copy, so nothing drifts out of date.
- **The wiki is your notebook, not agent output.** Pages open with where things stand, facts get updated in place instead of piling up as dated paragraphs, and agents never reword what you wrote yourself.
- **Your to-dos and agent work stay apart.** If you can do it without an agent open (a call, an errand, a form), it's your task. If it happens with an agent, it goes in the backlog.
- **Agents keep pointers, not copies.** Each project's agent memory says where its facts live. It never restates them.

## Install

In Claude Code:

```
/plugin marketplace add bpeffer/life-workspace
/plugin install life-workspace@life-workspace
```

Then say **"set up my life workspace"**. The setup skill interviews you (who you are, which areas of life to cover, where your files live, what you're comfortable sharing, how you like agents to work), shows you the plan, builds the repo, and walks you through publishing the site. Plan on 20–40 minutes, most of it the conversation.

You'll need git, the [GitHub CLI](https://cli.github.com) signed in to your account, and Node 22 or newer. Setup checks for all three and helps with anything missing.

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

## Add-ons

Add-ons are optional systems that plug into your workspace, each a plugin in this marketplace with its own short setup interview. They're built around your setup, not mine: your stores, your banks, your devices. Every outside connection is optional, with a manual path that always works.

| Add-on | What it does | Status |
|---|---|---|
| `meal-planning` | Plans each week's dinners around your calendar, pantry, season and budget; builds the shopping list; can fill your store's online cart (it always stops before checkout) | Released |
| `later-board` | Links you save on the go (phone share sheet, your task Inbox, an email label, or a pasted batch), sorted each week into cards you pursue, park or drop | Released |
| `household-ledger` | Your bank's statement downloads (CSV, OFX, PDF) or a bank feed, categorized against your own budget lines, tied to statement balances, and written into a Budget section of your wiki; it asks about what it can't tell and learns from your answers. Installs a small Python program; the database stays on your computer | Released |

Install one with `/plugin install <name>@life-workspace`, then say "set up <name>". Writing your own: [docs/writing-an-addon.md](docs/writing-an-addon.md).

## Privacy

Everything the setup builds lives in a private GitHub repo you own, plus a cloud folder for documents if you choose one. The plugin is just instructions and templates: it sends nothing anywhere. Finances, health and documents are each opt-in, and the rules keep passwords, keys and account or ID numbers out of the repo entirely, even when they're on a document you file.

Your notebook is only as private as where you host it. The setup won't publish the site without access control unless you insist.

## Updating

`/plugin marketplace update life-workspace` pulls new versions of the skills and templates. Your workspace's own rules are yours to edit; updates never overwrite them.

## Why I built this

I wanted one place for the stuff of life (plans, decisions, documents, the things you look up twice a year) that AI agents could keep organized without turning it into a mess of generated reports. This is the system I landed on after running my own life through it: a notebook I actually read, a set of rules my agents actually follow, and a site I check from my phone. It works best when you dictate freely and let the agents do the filing.

## License

MIT. Use it, change it, make it yours.
