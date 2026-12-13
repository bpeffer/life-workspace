-- lw-ledger database. Money is integer cents; a positive amount is money out of the account, negative is money in.
-- Dates are ISO strings. Nothing here goes into a repo: the wiki pages are written from it, without balances or ids.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);

CREATE TABLE IF NOT EXISTS account (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    nickname TEXT NOT NULL,          -- the person's name for it; never a number
    type TEXT NOT NULL,
    owner TEXT NOT NULL,             -- joint, or a person's name
    feed_id TEXT UNIQUE              -- the bank feed's opaque account id (database only)
);

CREATE TABLE IF NOT EXISTS txn (
    id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES account(id),
    source TEXT NOT NULL,            -- feed, csv, ofx, pdf, manual
    source_id TEXT NOT NULL,         -- the feed's id, or a hash of the statement line and its place among twins
    file TEXT,                       -- the statement or pull it came from
    posted TEXT NOT NULL,
    amount INTEGER NOT NULL,
    text TEXT NOT NULL,              -- the bank's own wording (database only)
    merchant_key TEXT NOT NULL,
    merchant TEXT NOT NULL,          -- cleaned display name, safe for the wiki
    hint TEXT,                       -- a manual row's category
    arrived_at TEXT NOT NULL,
    duplicate_of INTEGER REFERENCES txn(id),
    UNIQUE (account_id, source, source_id)
);
CREATE INDEX IF NOT EXISTS txn_posted ON txn(posted);

CREATE TABLE IF NOT EXISTS statement (
    id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES account(id),
    file TEXT NOT NULL,
    sha TEXT NOT NULL,
    format TEXT NOT NULL,
    period_start TEXT, period_end TEXT,
    opening INTEGER, closing INTEGER,   -- database only
    rows INTEGER NOT NULL,
    status TEXT NOT NULL,               -- tied, off, no balance
    gap INTEGER,
    imported_at TEXT NOT NULL,
    UNIQUE (account_id, sha)
);

CREATE TABLE IF NOT EXISTS pull (
    id INTEGER PRIMARY KEY,
    at TEXT NOT NULL,
    from_date TEXT, to_date TEXT,
    status TEXT NOT NULL,
    errors TEXT,
    rows INTEGER,
    balance_check TEXT                  -- JSON {nickname: "ties" | "off by $x" | "baseline"}
);

CREATE TABLE IF NOT EXISTS feed_balance (
    account_id INTEGER NOT NULL REFERENCES account(id),
    at TEXT NOT NULL,
    balance INTEGER NOT NULL,
    pull_id INTEGER REFERENCES pull(id),
    PRIMARY KEY (account_id, at)
);

CREATE TABLE IF NOT EXISTS fix (
    id INTEGER PRIMARY KEY,
    txn_id INTEGER NOT NULL REFERENCES txn(id),
    kind TEXT NOT NULL,                 -- category, whose, one_time, split, not_spending
    value TEXT NOT NULL,                -- JSON
    by TEXT, note TEXT,
    rule_id INTEGER REFERENCES rule(id),
    created_at TEXT NOT NULL,
    undone_at TEXT
);

CREATE TABLE IF NOT EXISTS rule (
    id INTEGER PRIMARY KEY,
    merchant_key TEXT NOT NULL,
    line TEXT NOT NULL,
    created_at TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS suggestion (
    id INTEGER PRIMARY KEY,
    merchant_key TEXT NOT NULL,
    line TEXT NOT NULL,
    by TEXT,
    at TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS question (
    id INTEGER PRIMARY KEY,             -- shown as q12, kept until answered
    txn_id INTEGER NOT NULL REFERENCES txn(id),
    kind TEXT NOT NULL,                 -- unknown, whose, which_line, transfer
    ask TEXT NOT NULL,
    suggested TEXT,
    posted TEXT, amount INTEGER, merchant TEXT, account TEXT,
    opened_at TEXT NOT NULL,
    closed_at TEXT, closed_reason TEXT
);

CREATE TABLE IF NOT EXISTS answer_row (
    row_key TEXT PRIMARY KEY,           -- hash of the row's own fields and its place among identical rows
    status TEXT NOT NULL,               -- applied, not applied
    result TEXT NOT NULL,
    imported_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS inbox_file (
    sha TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    account TEXT,
    status TEXT NOT NULL,               -- imported, refused
    reason TEXT,
    moved_to TEXT,
    seen_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS month (
    month TEXT PRIMARY KEY,
    state TEXT NOT NULL DEFAULT 'open', -- open, closed
    closed_at TEXT, call TEXT, note TEXT,
    snapshot TEXT                       -- JSON: the month's figures when it closed
);

-- rebuilt every run from the transactions, fixes and rules
CREATE TABLE IF NOT EXISTS allocation (
    txn_id INTEGER NOT NULL REFERENCES txn(id) ON DELETE CASCADE,
    seq INTEGER NOT NULL,
    amount INTEGER NOT NULL,
    line TEXT,                          -- a budget line, or NULL for transfers and uncategorized
    kind TEXT NOT NULL,                 -- spend, income, transfer, not_spending, uncategorized
    whose TEXT,
    one_time INTEGER NOT NULL DEFAULT 0,
    basis TEXT NOT NULL,                -- fix, transfer, rule, suggested, guide, manual, default
    confirmed INTEGER NOT NULL DEFAULT 1,
    link INTEGER REFERENCES txn(id),    -- the other side of a transfer
    PRIMARY KEY (txn_id, seq)
);

CREATE TABLE IF NOT EXISTS import_log (
    id INTEGER PRIMARY KEY,
    at TEXT NOT NULL,
    source TEXT NOT NULL,
    file TEXT,
    read INTEGER NOT NULL, imported INTEGER NOT NULL, skipped INTEGER NOT NULL,
    detail TEXT
);
