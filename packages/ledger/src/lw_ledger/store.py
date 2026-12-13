"""Putting rows into the database: identity, duplicates across sources, and statement ties."""
import collections
import datetime as dt
import hashlib
import json

from . import db, merchants

DUP_DAYS = 3


def _sid(r, n):
    return hashlib.sha256(f'{r.posted}|{r.amount}|{r.text}|{n}'.encode()).hexdigest()[:20]


def _days(a, b):
    return abs((dt.date.fromisoformat(a) - dt.date.fromisoformat(b)).days)


def add_rows(con, slug, rows, source, file=None):
    """-> (new txn ids, skipped). A row already stored (same account, source and id) is skipped, never changed.

    A statement row whose twin (same account, same amount, within three days) already came from another source is
    stored but marked as a duplicate of it, so a feed and a statement can overlap safely.
    """
    acc = db.account_id(con, slug)
    seen = collections.Counter()
    new, skipped = [], 0
    for r in rows:
        if r.source_id:
            sid = r.source_id
        else:
            k = (r.posted, r.amount, r.text)
            seen[k] += 1
            sid = _sid(r, seen[k])
        cur = con.execute('INSERT OR IGNORE INTO txn (account_id, source, source_id, file, posted, amount, text, merchant_key, merchant, hint, arrived_at) '
                          'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                          (acc, source, sid, file, r.posted, r.amount, r.text, merchants.key(r.text), merchants.clean(r.text), r.hint or None, db.now()))
        if not cur.rowcount:
            skipped += 1
            continue
        tid = cur.lastrowid
        twin = _twin(con, acc, source, r, tid)
        if twin:
            con.execute('UPDATE txn SET duplicate_of = ? WHERE id = ?', (twin, tid))
        new.append(tid)
    con.commit()
    return new, skipped


def _twin(con, acc, source, r, tid):
    if source == 'manual':
        return None
    lo = (dt.date.fromisoformat(r.posted) - dt.timedelta(days=DUP_DAYS)).isoformat()
    hi = (dt.date.fromisoformat(r.posted) + dt.timedelta(days=DUP_DAYS)).isoformat()
    cands = con.execute('SELECT t.id, t.posted FROM txn t WHERE t.account_id = ? AND t.source != ? AND t.source != "manual" AND t.amount = ? '
                        'AND t.posted BETWEEN ? AND ? AND t.duplicate_of IS NULL AND t.id != ? '
                        'AND NOT EXISTS (SELECT 1 FROM txn d WHERE d.duplicate_of = t.id)',
                        (acc, source, r.amount, lo, hi, tid)).fetchall()
    if not cands:
        return None
    return min(cands, key=lambda c: (_days(c['posted'], r.posted), c['id']))['id']


def record_statement(con, slug, st, file, sha):
    acc = db.account_id(con, slug)
    con.execute('INSERT OR REPLACE INTO statement (account_id, file, sha, format, period_start, period_end, opening, closing, rows, status, gap, imported_at) '
                'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (acc, file, sha, st.format, st.period_start, st.period_end, st.opening, st.closing, len(st.rows), 'no balance', None, db.now()))
    con.commit()
    check_statements(con)
    return con.execute('SELECT * FROM statement WHERE account_id = ? AND sha = ?', (acc, sha)).fetchone()


def check_statements(con):
    """Tie every statement that states a closing balance: opening (its own, or the previous statement's closing) plus
    the account's rows in the period must equal the closing balance. Run again whenever rows change."""
    liab = {r['id']: r['type'] in ('card', 'loan', 'line_of_credit') for r in con.execute('SELECT id, type FROM account')}
    for s in con.execute('SELECT * FROM statement ORDER BY account_id, period_end').fetchall():
        opening = s['opening']
        if opening is None:
            prev = con.execute('SELECT closing FROM statement WHERE account_id = ? AND period_end < ? AND closing IS NOT NULL '
                               'ORDER BY period_end DESC LIMIT 1', (s['account_id'], s['period_start'])).fetchone()
            opening = prev['closing'] if prev else None
        if opening is None or s['closing'] is None or not s['period_start']:
            status, gap = 'no balance', None
        else:
            net = con.execute('SELECT COALESCE(SUM(amount), 0) FROM txn WHERE account_id = ? AND duplicate_of IS NULL AND posted BETWEEN ? AND ?',
                              (s['account_id'], s['period_start'], s['period_end'])).fetchone()[0]
            expected = opening + (net if liab.get(s['account_id']) else -net)
            gap = s['closing'] - expected
            status = 'tied' if gap == 0 else 'off'
        con.execute('UPDATE statement SET status = ?, gap = ? WHERE id = ?', (status, gap, s['id']))
    con.commit()


def log(con, source, file, read, imported, skipped, detail=None):
    con.execute('INSERT INTO import_log (at, source, file, read, imported, skipped, detail) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (db.now(), source, file, read, imported, skipped, json.dumps(detail or [])))
    con.commit()


def sync_manual(con, settings, by_account):
    """Make the manual rows match manual.csv exactly: new rows in, rows no longer in the file out (with their fixes)."""
    notes = []
    keep = set()
    for nick, rows in by_account.items():
        try:
            a = settings.account(nick)
        except Exception:
            notes.append(f'manual.csv names an account not in settings: {nick!r}')
            continue
        new, _ = add_rows(con, a['slug'], rows, 'manual', 'manual.csv')
        seen = collections.Counter()
        acc = db.account_id(con, a['slug'])
        for r in rows:
            k = (r.posted, r.amount, r.text)
            seen[k] += 1
            keep.add((acc, _sid(r, seen[k])))
            con.execute('UPDATE txn SET hint = ? WHERE account_id = ? AND source = "manual" AND source_id = ?', (r.hint or None, acc, _sid(r, seen[k])))
    gone = [r['id'] for r in con.execute('SELECT id, account_id, source_id FROM txn WHERE source = "manual"') if (r['account_id'], r['source_id']) not in keep]
    for tid in gone:
        con.execute('DELETE FROM fix WHERE txn_id = ?', (tid,))
        con.execute('DELETE FROM question WHERE txn_id = ?', (tid,))
        con.execute('DELETE FROM allocation WHERE txn_id = ?', (tid,))
        con.execute('DELETE FROM txn WHERE id = ?', (tid,))
    con.commit()
    return notes
