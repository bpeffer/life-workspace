"""The answers inbox: `projects/household-ledger/answers.csv` in the workspace. Append-only.

Any agent appends one row per answer and commits it; the run applies rows it hasn't seen, fills in `imported_at` and
`result`, and never changes or deletes anything else. Every row is remembered in the database by a hash of its own
fields and its place among identical rows, so a row is applied once even if the file's marks never get committed.

Columns:
  asked_at   YYYY-MM-DD
  by         whose answer it is (a name from settings `people`)
  agent      which agent wrote the row
  ref        a question id (q12), or a charge as date|amount|merchant (2027-01-05|85.73|Corner Bakery), matched within
             three days, to the cent, on the merchant's name or the bank's wording. For month kinds, the month (2027-01)
  kind       category, always, whose, one_time, split, not_spending, undo, close_month, reopen_month
  answer     category: a line from the rules page (a unique start is enough), or "yes" to take the suggestion
             always: a line; also makes it the merchant's rule when its history says otherwise
             whose: a person's name, or "shared"
             one_time: yes or no
             split: Line=amount;Line=amount (the parts add up to the charge)
             not_spending: blank (a transfer, a reimbursement, money moved for someone else)
             undo: blank (the latest answer on that charge) or a kind (the latest of that kind)
             close_month: the check-in's call: trim, new target or one-off (the line it's about goes in note)
             reopen_month: blank
  note       free text, kept with the answer
  imported_at, result   filled in by the run
"""
import collections
import csv
import datetime as dt
import hashlib
import io
import json
import os
import re

from . import db, ledger
from .money import fmt, to_cents

FIELDS = ['asked_at', 'by', 'agent', 'ref', 'kind', 'answer', 'note', 'imported_at', 'result']
OWN = FIELDS[:7]
TXN_KINDS = ('category', 'always', 'whose', 'one_time', 'split', 'not_spending', 'undo')
MONTH_KINDS = ('close_month', 'reopen_month')
YES, NO = {'yes', 'y', 'true', '1', 'ok'}, {'no', 'n', 'false', '0'}
CALLS = {'trim': 'trim', 'new target': 'new target', 'target': 'new target', 'one-off': 'one-off', 'one off': 'one-off', 'oneoff': 'one-off'}
STRONG_HISTORY = 3


class Problem(Exception):
    pass


def read(path):
    if not os.path.exists(path):
        return []
    return [{k: (r.get(k) or '').strip() for k in FIELDS} for r in csv.DictReader(open(path, newline='', encoding='utf-8-sig'))]


def write(path, rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    text = buf.getvalue()
    if not os.path.exists(path) or open(path, encoding='utf-8').read() != text:
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
        return True
    return False


def keys(rows):
    seen = collections.Counter()
    out = []
    for r in rows:
        own = '\x1f'.join(r[k] for k in OWN)
        seen[own] += 1
        out.append(hashlib.sha256(f'{own}\x1e{seen[own]}'.encode()).hexdigest()[:24])
    return out


# ---------------------------------------------------------------- finding the charge
def find(con, ref):
    ref = ref.strip()
    m = re.fullmatch(r'q(\d+)', ref, re.I)
    if m:
        q = con.execute('SELECT * FROM question WHERE id = ?', (int(m.group(1)),)).fetchone()
        if not q:
            raise Problem(f'no question {ref}')
        return q['txn_id'], q
    parts = [p.strip() for p in ref.split('|')]
    if len(parts) != 3:
        raise Problem('ref is a question id (q12) or date|amount|merchant')
    try:
        day = dt.date.fromisoformat(parts[0])
        cents = abs(to_cents(parts[1]))
    except ValueError:
        raise Problem('ref is a question id (q12) or date|amount|merchant') from None
    who = parts[2].lower()
    lo, hi = (day - dt.timedelta(days=3)).isoformat(), (day + dt.timedelta(days=3)).isoformat()
    cands = [r for r in con.execute('SELECT id, posted, merchant, text FROM txn WHERE duplicate_of IS NULL AND ABS(amount) = ? AND posted BETWEEN ? AND ?',
                                    (cents, lo, hi))
             if who in r['merchant'].lower() or who in r['text'].lower()]
    if not cands:
        raise Problem('matches no charge')
    best = sorted(cands, key=lambda r: abs((dt.date.fromisoformat(r['posted']) - day).days))
    if len(best) > 1 and best[0]['posted'] == best[1]['posted']:
        raise Problem(f'matches {len(best)} charges; use the question id')
    return best[0]['id'], None


def _txn(con, tid):
    return con.execute('SELECT t.*, a.owner FROM txn t JOIN account a ON a.id = t.account_id WHERE t.id = ?', (tid,)).fetchone()


def _closed(con, month):
    r = con.execute('SELECT state FROM month WHERE month = ?', (month,)).fetchone()
    return bool(r and r['state'] == 'closed')


def _fix(con, tid, kind, value, row, rule_id=None):
    cur = con.execute('INSERT INTO fix (txn_id, kind, value, by, note, rule_id, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)',
                      (tid, kind, json.dumps(value), row['by'], row['note'], rule_id, db.now()))
    return cur.lastrowid


# ---------------------------------------------------------------- applying one row
def apply(con, settings, guide, row, today=None):
    """-> the result in words. Raises Problem when the row can't be applied."""
    kind = row['kind'].lower()
    if kind in MONTH_KINDS:
        return _month(con, settings, row, kind, today)
    if kind not in TXN_KINDS:
        raise Problem(f'unknown kind {row["kind"]!r}')
    tid, q = find(con, row['ref'])
    t = _txn(con, tid)
    if _closed(con, t['posted'][:7]):
        raise Problem(f'{t["posted"][:7]} is closed; reopen it first (reopen_month)')
    what = f'{t["merchant"]} {fmt(abs(t["amount"]))} on {t["posted"]}'
    ans = row['answer'].strip()
    if kind in ('category', 'always'):
        if ans.lower() in YES and kind == 'category':
            if not q or not q['suggested']:
                raise Problem('"yes" takes a question\'s suggestion, and this one has none')
            ans = q['suggested']
        line = guide.line(ans)
        if not line:
            raise Problem(f'no line called {ans!r} on the rules page')
        return _category(con, guide, t, line, row, force=kind == 'always', what=what)
    if kind == 'whose':
        people = {p.lower(): p for p in settings.people}
        if ans.lower() in ('shared', 'joint', 'both'):
            who = None
        elif ans.lower() in people:
            who = people[ans.lower()]
        else:
            raise Problem(f'whose is one of {", ".join(settings.people + ["shared"])}')
        _fix(con, tid, 'whose', {'who': who}, row)
        return f'{what}: {who or "shared"}'
    if kind == 'one_time':
        if ans.lower() not in YES | NO:
            raise Problem('one_time is yes or no')
        _fix(con, tid, 'one_time', {'value': ans.lower() in YES}, row)
        return f'{what}: {"one-time" if ans.lower() in YES else "not one-time"}'
    if kind == 'split':
        parts = []
        for chunk in filter(None, (c.strip() for c in ans.split(';'))):
            name, _, amt = chunk.rpartition('=')
            line = guide.line(name)
            if not line:
                raise Problem(f'no line called {name.strip()!r}')
            parts.append((line.name, abs(to_cents(amt))))
        if sum(c for _, c in parts) != abs(t['amount']):
            raise Problem(f'the parts add up to {fmt(sum(c for _, c in parts))}, not {fmt(abs(t["amount"]))}')
        _fix(con, tid, 'split', {'parts': parts}, row)
        return f'{what}: split ' + ', '.join(f'{n} {fmt(c)}' for n, c in parts)
    if kind == 'not_spending':
        _fix(con, tid, 'not_spending', {}, row)
        return f'{what}: not spending (left out of every line)'
    if kind == 'undo':
        q2 = 'SELECT * FROM fix WHERE txn_id = ? AND undone_at IS NULL' + (' AND kind = ?' if ans else '') + ' ORDER BY id DESC LIMIT 1'
        f = con.execute(q2, (tid, ans.lower()) if ans else (tid,)).fetchone()
        if not f:
            raise Problem('nothing to undo on that charge')
        con.execute('UPDATE fix SET undone_at = ? WHERE id = ?', (db.now(), f['id']))
        extra = ''
        if f['rule_id']:
            con.execute('UPDATE rule SET active = 0 WHERE id = ?', (f['rule_id'],))
            extra = ' and the rule it made'
        return f'{what}: undid the {f["kind"]} answer{extra}'


def _category(con, guide, t, line, row, force, what):
    mixed = guide.is_mixed(t['text'] + ' ' + t['merchant'])
    if force and mixed:
        raise Problem(f'{t["merchant"]} is a mixed merchant, so it never gets a rule; use category for this charge')
    history = collections.Counter(r['line'] for r in con.execute(
        "SELECT a.line FROM allocation a JOIN txn x ON x.id = a.txn_id WHERE x.merchant_key = ? AND x.id != ? AND a.line IS NOT NULL "
        "AND a.basis IN ('fix', 'rule', 'guide', 'manual')", (t['merchant_key'], t['id'])))
    other = [(n, c) for n, c in history.most_common() if n != line.name and c >= STRONG_HISTORY]
    rule_id, said = None, ''
    if mixed or line.one_time:
        said = ''
    elif other and not force:
        said = f'; {t["merchant"]} usually goes to {other[0][0]}, so only this charge changed (answer "always" to change the rule)'
    else:
        con.execute('UPDATE rule SET active = 0 WHERE merchant_key = ?', (t['merchant_key'],))
        con.execute('UPDATE suggestion SET active = 0 WHERE merchant_key = ?', (t['merchant_key'],))
        rule_id = con.execute('INSERT INTO rule (merchant_key, line, created_at) VALUES (?, ?, ?)', (t['merchant_key'], line.name, db.now())).lastrowid
        said = f'; {t["merchant"]} will be {line.name} from now on'
    _fix(con, t['id'], 'category', {'line': line.name}, row, rule_id)
    return f'{what}: {line.name}{said}'


def month_ready(con, settings, month, today=None):
    """-> list of what stops a month from closing (empty when it can close)."""
    stops = []
    end = (dt.date.fromisoformat(month + '-01') + dt.timedelta(days=32)).replace(day=1) - dt.timedelta(days=1)
    if end >= (dt.date.fromisoformat(today) if today else dt.date.today()):
        stops.append('the month has not ended')
    n = con.execute('SELECT COUNT(*) FROM question WHERE closed_at IS NULL AND substr(posted, 1, 7) = ?', (month,)).fetchone()[0]
    if n:
        stops.append(f'{n} open question{"s" if n != 1 else ""}')
    for a in settings.accounts:
        if a['source'] != 'statements' or not a.get('in_budget', True):
            continue
        got = con.execute('SELECT MAX(s.period_end) FROM statement s JOIN account x ON x.id = s.account_id WHERE x.slug = ?', (a['slug'],)).fetchone()[0]
        # A statement or export reaching the month's last week counts: exports end on the last transaction's date.
        if not got or got < (end - dt.timedelta(days=7)).isoformat():
            stops.append(f'no {a["nickname"]} statement reaching the end of {month}')
    return stops


def _month(con, settings, row, kind, today=None):
    month = row['ref'].strip()
    if not re.fullmatch(r'\d{4}-\d{2}', month):
        raise Problem('ref is the month, YYYY-MM')
    if kind == 'reopen_month':
        if not _closed(con, month):
            raise Problem(f'{month} is not closed')
        con.execute("UPDATE month SET state = 'open', snapshot = NULL, closed_at = NULL WHERE month = ?", (month,))
        return f'{month} reopened'
    if _closed(con, month):
        raise Problem(f'{month} is already closed')
    call = CALLS.get(row['answer'].strip().lower())
    if not call:
        raise Problem('close_month answer is trim, new target or one-off')
    stops = month_ready(con, settings, month, today)
    if stops:
        raise Problem(f'{month} can\'t close yet: ' + '; '.join(stops))
    con.execute("INSERT INTO month (month, state, call, note) VALUES (?, 'closing', ?, ?) "
                "ON CONFLICT(month) DO UPDATE SET state = 'closing', call = excluded.call, note = excluded.note", (month, call, row['note']))
    return f'{month} closed ({call}{": " + row["note"] if row["note"] else ""})'


# ---------------------------------------------------------------- the inbox
def process(con, settings, guide, path, today, dry_run=False, only=None):
    """Apply new rows. `only` limits it to 'txn' or 'month' kinds (the run does transactions first, then months, so a
    month can close on answers given in the same batch). -> list of {row, status, result}."""
    rows = read(path)
    ks = keys(rows)
    out = []
    for r, k in zip(rows, ks):
        known = con.execute('SELECT * FROM answer_row WHERE row_key = ?', (k,)).fetchone()
        if known:
            if not r['imported_at']:
                r['imported_at'], r['result'] = known['imported_at'][:10], known['result']
            continue
        is_month = r['kind'].lower() in MONTH_KINDS
        if only == 'txn' and is_month or only == 'month' and not is_month:
            continue
        try:
            result, status = apply(con, settings, guide, r, today), 'applied'
        except Problem as e:
            result, status = f'not applied: {e}', 'not applied'
        out.append({'ref': r['ref'], 'kind': r['kind'], 'status': status, 'result': result})
        if dry_run:
            con.rollback()
            continue
        con.execute('INSERT INTO answer_row (row_key, status, result, imported_at) VALUES (?, ?, ?, ?)', (k, status, result, db.now()))
        con.commit()
        r['imported_at'], r['result'] = today, result
    if not dry_run and rows:
        write(path, rows)
    return out


def not_applied(con, since):
    return [dict(r) for r in con.execute("SELECT * FROM answer_row WHERE status = 'not applied' AND imported_at >= ? ORDER BY imported_at DESC", (since,))]
