"""The SQLite database: one file on this machine, outside any repo or synced folder, in WAL mode."""
import datetime as dt
import pathlib
import sqlite3

from . import config

SCHEMA = pathlib.Path(__file__).with_name('schema.sql')


def now():
    return dt.datetime.now().replace(microsecond=0).isoformat()


def connect(path, check=True):
    path = pathlib.Path(path).expanduser()
    if check:
        config.check_private(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(path))
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA journal_mode = WAL')
    con.executescript(SCHEMA.read_text())
    return con


def sync_accounts(con, settings):
    """Keep the account table in step with settings (nicknames can be renamed; the slug is the key)."""
    for a in settings.accounts:
        row = con.execute('SELECT id FROM account WHERE slug = ?', (a['slug'],)).fetchone()
        if row:
            con.execute('UPDATE account SET nickname = ?, type = ?, owner = ? WHERE id = ?',
                        (a['nickname'], a['type'], a['owner'], row['id']))
        else:
            con.execute('INSERT INTO account (slug, nickname, type, owner) VALUES (?, ?, ?, ?)',
                        (a['slug'], a['nickname'], a['type'], a['owner']))
    con.commit()


def account_id(con, slug):
    row = con.execute('SELECT id FROM account WHERE slug = ?', (slug,)).fetchone()
    if not row:
        raise config.ConfigError(f'unknown account {slug!r}')
    return row['id']


def backup(con, dest):
    dest = pathlib.Path(dest).expanduser()
    config.check_private(dest, 'a database copy')
    dest.parent.mkdir(parents=True, exist_ok=True)
    out = sqlite3.connect(str(dest))
    con.backup(out)
    out.close()
    return dest


def snapshot(con, db_path, keep=14):
    """A dated copy beside the database; the newest `keep` stay."""
    folder = pathlib.Path(db_path).expanduser().parent / 'snapshots'
    dest = backup(con, folder / f'ledger-{dt.date.today().isoformat()}.sqlite3')
    for old in sorted(folder.glob('ledger-*.sqlite3'))[:-keep]:
        old.unlink()
    return dest
