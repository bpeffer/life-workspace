# lw-ledger

The engine behind the `household-ledger` add-on for a [life workspace](../../README.md). It turns a bank feed and
statement downloads into an honest monthly picture of household spending, and writes it into the workspace's wiki as
a generated Budget section. It reads and summarizes. It never moves money, never signs in to a bank, and keeps the
database on your own machine.

## Install

The add-on's setup installs it at the add-on's release tag:

```bash
uv tool install "lw-ledger[pdf] @ git+https://github.com/bpeffer/life-workspace@household-ledger-v0.1.0#subdirectory=packages/ledger"
```

The `pdf` extra adds [pdfplumber](https://github.com/jsvine/pdfplumber) for PDF statements; leave it out if you only use
CSV, OFX or a bank feed. Python 3.10 or newer, no other dependencies.

## Where things live

| What | Where |
|---|---|
| Settings: accounts by nickname, sources, where the pages go, how much detail | `projects/household-ledger/settings.json` in the workspace |
| Budget lines, targets and match words | The rules page in the wiki (settings `rules_page`) |
| Answers to questions | `projects/household-ledger/answers.csv` in the workspace (append-only) |
| Cash and accounts with no export | `projects/household-ledger/manual.csv` in the workspace |
| Statement files to import | The upload inbox folder (settings `upload_inbox`) |
| The database | Your platform's app-data folder (`lw-ledger/ledger.sqlite3`), or settings `database`. Refused inside a git repo or a cloud-synced folder |
| The bank feed's access URL | The OS keychain (macOS Keychain, Secret Service on Linux, or the `keyring` package) |
| The Budget pages | The wiki folder settings name (`budget_dir`), owned by this program |

Nothing it writes to the workspace holds an account number, a balance, a feed id or the bank's raw wording; a check
refuses the whole write if a page would.

## Sources

Any combination, per account (`accounts[].source`):

- **`feed`**: a bank feed. SimpleFIN is the first client: an open protocol, with the SimpleFIN Bridge service (a small
  yearly fee, paid to them) connecting most US banks. `lw-ledger feed connect` claims a setup token into the keychain;
  `feed accounts` and `feed map <n> <nickname>` tie the feed's accounts to your nicknames.
- **`statements`**: CSV and OFX/QFX downloads, which nearly every bank offers, and PDF statements. A CSV needs a column
  mapping once per account (`lw-ledger guess-mapping file.csv` starts one). PDFs go through a parser per layout
  (`lw-ledger parsers`): `generic` (one transaction per line), `table` (ruled tables) and `two_column` (withdrawals and
  deposits in separate columns). A bank none of them reads gets its own module in `sources/pdf_parsers/`.
- **`manual`**: rows the household types into `manual.csv`.

A statement that states its balances is tied: opening balance plus the rows equals the closing balance. OFX gives only
a closing balance, so it ties against the previous statement. Month pages say which accounts tied and which couldn't.

## How a transaction gets its line

First match wins: an answer; a transfer between your own accounts (same amount, a few days apart, worded like a
transfer or payment); a rule learned from an earlier answer about that merchant; a manual row's line; a suggested
line for a merchant never seen before (counted, marked unconfirmed); the rules page's match words; money into a bank
account counts as money in; anything else is not categorized yet.

Questions get ids (`q12`) that stay until they're answered: charges nothing categorized (above `question_floor`),
transfer-looking charges with no other side, big charges at mixed merchants, and personal-line charges on a joint
account when the household has more than one person ("Whose was this?").

## Commands

```bash
lw-ledger init                       # check settings and the rules page, create the database
lw-ledger daily [--no-pull] [--commit [--push]]   # the regular run; last line is JSON
lw-ledger import FILE --account "Joint checking"
lw-ledger answers --dry-run          # what each new inbox row would do
lw-ledger suggest                    # merchants an agent may suggest a line for
lw-ledger suggest "Corner Bakery=Dining out"
lw-ledger status
lw-ledger backup DEST
```

`daily` pulls the feed (one request on a normal day), reads `manual.csv`, imports the upload inbox, applies the answers
inbox, rebuilds, writes the Budget section, and keeps 14 dated database snapshots beside the database. With `--commit`
it commits only the Budget section and the answers inbox.

## Develop

```bash
uv venv && uv pip install -e '.[dev]' && .venv/bin/python -m pytest -q
```

Every fixture in `tests/fixtures/` is made up, including the sample month that ties to its balance.
