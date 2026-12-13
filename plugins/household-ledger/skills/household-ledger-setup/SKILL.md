---
name: household-ledger-setup
description: "Use when someone with a life workspace wants a household budget or spending tracker: \"set up the household ledger\", \"add the household-ledger add-on\", \"help me see where our money goes each month\". Interviews them, installs the lw-ledger program, connects their statements or bank feed, then installs the rules page, settings, skill and project into their workspace."
---

# Set up the household ledger

The household-ledger add-on turns a bank feed or statement downloads into an honest monthly picture of household spending: it categorizes against their budget lines, pairs transfers between their own accounts, ties statements to their balances, asks about what it can't tell, and writes a generated Budget section into the wiki. Agents read and summarize; they never move money or sign in to a bank. This skill installs it into an existing life workspace. The files to write are in `template/` next to this file, the interview is in `references/interview.md`, and the workspace's own `.agents/standards/addons.md` says what every add-on puts where. Read that standard before step 3.

## 0. Check the workspace

The workspace is a folder with `AGENTS.md`, `wiki/` and `.agents/`. If there isn't one, stop and tell them to run the life-workspace plugin's setup first. If `.agents/standards/addons.md` is missing, run the life-workspace `addons` skill to add it, then come back. If `.agents/addons.json` already lists `household-ledger`, this is a re-run: offer the `household-ledger-update` skill instead. The program runs on their own computer, so this setup needs Claude Code (or another agent with a shell) there.

## 1. Interview

Follow `references/interview.md`. Ask one topic at a time, in plain words, and say why you're asking when it isn't obvious. Nothing is written before step 2. Never ask for, or accept, an account number, a balance or a password; if one is offered, don't write it down, and say so.

## 2. Show the plan

One screen: the wiki section, the rules page and the Budget folder; the accounts by nickname and how each one's data comes in; the upload folder; whether the bank feed is on (and that SimpleFIN Bridge is a paid service); wiki detail; the check-in day and any schedule. Ask for an OK.

## 3. Install the files

1. Copy `template/` into the workspace root, filling every `{{PLACEHOLDER}}` from the interview and the workspace's own values (`{{NAME}}`, `{{TODAY}}`, `{{SECTION}}`, which is a folder in `wiki/`). `{{ACCOUNTS_JSON}}` is the settings `accounts` list as JSON; `{{PEOPLE_JSON}}` is the names as JSON strings. Folder names can hold placeholders too. Resolve `<!-- setup:if NAME -->` blocks as the core setup does, then remove every remaining `<!-- setup ... -->` comment.
2. Add the skill's row to `AGENTS.md` › Skills, the project's row to `.agents/project-index.md` (and to `wiki/projects/index.md` only if that dashboard is a hand-kept table; one built from project pages lists the new page by itself), and links to the rules page and the Budget page from its section's `index.md`.
3. Write the manifest entry in `.agents/addons.json` (create the file as `{}` if it's missing): version from this plugin's `plugin.json`, `installed` and `updated` today, and the SHA-256 fingerprint of each managed file (the skill).
4. Check nothing is left: `grep -rn "{{\|setup:" <the files you wrote>` prints nothing, and `settings.json` parses as JSON.

## 4. Install the program

1. It needs Python 3.10 or newer and [uv](https://docs.astral.sh/uv/) (or pipx). Install uv if it's missing, with their OK.
2. Install `lw-ledger` from the life-workspace repo at this add-on's release, where `<version>` is this plugin's `version`:

   ```bash
   uv tool install "lw-ledger[pdf] @ git+https://github.com/bpeffer/life-workspace@household-ledger-v<version>#subdirectory=packages/ledger"
   ```

   Leave out `[pdf]` if no account uses PDF statements.
3. In the workspace, run `lw-ledger init`. It checks the settings and the rules page's Budget lines table, creates the database in this computer's app-data folder, and prints where. If they want it elsewhere, put the path in settings `database`; the program refuses a git repo or a cloud-synced folder.

## 5. Sources

Set up only what they chose, one account at a time, and record each choice in settings. Never a secret in settings.

- **Upload folder:** create the `upload_inbox` folder with a subfolder per statement account, named for its nickname.
- **CSV accounts:** ask them to download one recent month and drop it in. Run `lw-ledger guess-mapping <file>`, confirm the columns and the sign with them (does a purchase show as negative or positive?), and write the mapping to the account's `csv` in settings.
- **PDF accounts:** try one statement with each parser (`lw-ledger parsers`) as the installed skill describes, and record the one that ties as the account's `pdf.parser`. If none reads it, keep the account on CSV or OFX if the bank offers one, and say a parser for their layout would be a change to the package.
- **Bank feed (SimpleFIN):** they create a setup token on the SimpleFIN Bridge site themselves (their sign-in and payment). The token is a credential: they run `lw-ledger feed connect` in their own terminal and paste it into its hidden prompt, never into the chat. Then `lw-ledger feed accounts` lists what the feed sees (on screen only) and `lw-ledger feed map <number> "<nickname>"` ties each one to a nickname. Set settings `bank_feed` to `simplefin`.
- **Manual:** show them `projects/household-ledger/manual.csv` and add one row together.

## 6. The view and schedule

The Budget pages are always written. If the view is `artifact`, build a phone-friendly Claude artifact that reads the CSVs in `wiki/<section>/budget/data/` (this month's lines, the summary tiles, the months) and shows them; files stay the source of truth, and its URL goes in the project's `memory.md`. If they want the daily run on a schedule, show the command (`lw-ledger daily --commit`, plus `--push` if the workspace pushes), offer to schedule it with what they use, and record it in settings `schedule`.

## 7. Commit and first run

Run `lw-ledger daily --no-pull` (or `lw-ledger daily` with the feed) so the first statements land, then the workspace's pre-push check (`.agents/tools/check-agent-files.sh`), commit (`household-ledger: set up`), and push. Walk the Budget page and the first questions together, answering one so they see the loop: answer, run, result.

## Rules for this skill

- Their specifics go on the rules page and in settings. The skill stays the add-on's method, so updates can replace it.
- Nothing personal goes into the skill or the plugin. Account numbers, balances, IDs, passwords and keys go nowhere in the workspace.
- Every integration is optional; statements and the manual file always work.
- Updates: the `household-ledger-update` skill also reinstalls `lw-ledger` at the new release tag.
