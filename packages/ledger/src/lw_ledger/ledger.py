"""The pipeline: pair transfers, categorize every transaction into allocations, and keep the questions in step.

Categorizing goes in this order, first answer wins:
  1. an answer (a fix): a line, a split, not spending
  2. a transfer between the household's own accounts (paired by amount within a few days)
  3. a rule learned from an earlier answer about the same merchant
  4. the line a manual row names
  5. a suggested line for a merchant never seen before (counts, marked unconfirmed, until someone answers)
  6. the rules page's Matches words
  7. money into a bank account: income; anything else: uncategorized
"""
import datetime as dt
import json
import re

from . import db

TRANSFER_WORDS = re.compile(r'transfer|xfer|payment|pmt|autopay|auto pay|deposit from|withdrawal to|to savings|to checking|'
                            r'from savings|from checking|online banking|thank you', re.I)
ASK = {'unknown': 'What was this?', 'whose': 'Whose was this?', 'which_line': 'Which line?',
       'transfer': 'Which account was this to or from?'}


def _days(a, b):
    return abs((dt.date.fromisoformat(a) - dt.date.fromisoformat(b)).days)


def active_fixes(con):
    """{txn_id: {kind: value}}, the latest fix of each kind that isn't undone."""
    out = {}
    for f in con.execute('SELECT txn_id, kind, value FROM fix WHERE undone_at IS NULL ORDER BY id'):
        out.setdefault(f['txn_id'], {})[f['kind']] = json.loads(f['value'])
    return out


def txns(con):
    return [dict(r) for r in con.execute(
        'SELECT t.*, a.slug, a.nickname, a.type AS account_type, a.owner FROM txn t JOIN account a ON a.id = t.account_id '
        'WHERE t.duplicate_of IS NULL ORDER BY t.posted, t.id')]


def pair_transfers(rows, fixes, days):
    """{txn_id: other txn_id} for money that left one own account and arrived in another."""
    free = [r for r in rows if not ({'category', 'split', 'not_spending'} & set(fixes.get(r['id'], {})))]
    outs = [r for r in free if r['amount'] > 0]
    ins = [r for r in free if r['amount'] < 0]
    pairs = {}
    for o in outs:
        cands = [i for i in ins if i['id'] not in pairs and i['account_id'] != o['account_id'] and i['amount'] == -o['amount']
                 and _days(i['posted'], o['posted']) <= days and (TRANSFER_WORDS.search(o['text']) or TRANSFER_WORDS.search(i['text']))]
        if cands:
            best = min(cands, key=lambda i: (_days(i['posted'], o['posted']), i['id']))
            pairs[o['id']], pairs[best['id']] = best['id'], o['id']
    return pairs


def rebuild(con, settings, guide):
    """Rewrite every allocation from the transactions, fixes, rules and the rules page. Returns the rows used."""
    fixes = active_fixes(con)
    rows = txns(con)
    pairs = pair_transfers(rows, fixes, settings.transfer_days)
    rules = {r['merchant_key']: r['line'] for r in con.execute('SELECT merchant_key, line FROM rule WHERE active = 1 ORDER BY id')}
    sugg = {r['merchant_key']: r['line'] for r in con.execute('SELECT merchant_key, line FROM suggestion WHERE active = 1 ORDER BY id')}
    liab = {'card', 'loan', 'line_of_credit'}
    income_line = next((l.name for l in guide.lines if l.income), None)
    con.execute('DELETE FROM allocation')
    for r in rows:
        f = fixes.get(r['id'], {})
        owner = None if r['owner'] == 'joint' else r['owner']
        whose = f.get('whose', {}).get('who') if 'whose' in f else owner
        parts = []   # (amount, line, kind, basis, confirmed, link)
        if 'not_spending' in f:
            parts.append((r['amount'], None, 'not_spending', 'fix', 1, None))
        elif 'split' in f:
            sign = 1 if r['amount'] >= 0 else -1
            for name, cents in f['split']['parts']:
                parts.append((sign * cents, name, None, 'fix', 1, None))
        elif 'category' in f:
            parts.append((r['amount'], f['category']['line'], None, 'fix', 1, None))
        elif r['id'] in pairs:
            parts.append((r['amount'], None, 'transfer', 'transfer', 1, pairs[r['id']]))
        elif r['merchant_key'] in rules:
            parts.append((r['amount'], rules[r['merchant_key']], None, 'rule', 1, None))
        elif r['hint'] and guide.line(r['hint']):
            parts.append((r['amount'], guide.line(r['hint']).name, None, 'manual', 1, None))
        elif r['merchant_key'] in sugg:
            parts.append((r['amount'], sugg[r['merchant_key']], None, 'suggested', 0, None))
        elif guide.match(r['text']) or guide.match(r['merchant']):
            parts.append((r['amount'], (guide.match(r['text']) or guide.match(r['merchant'])).name, None, 'guide', 1, None))
        elif r['amount'] < 0 and r['account_type'] not in liab:
            parts.append((r['amount'], income_line, 'income', 'default', 1, None))
        else:
            parts.append((r['amount'], None, 'uncategorized', 'default', 1, None))
        for seq, (amount, line, kind, basis, confirmed, link) in enumerate(parts):
            gl = guide.line(line) if line else None
            if line and not gl and basis != 'default':
                kind, line = 'uncategorized', None     # a line that's no longer on the rules page
            if kind is None:
                kind = 'income' if gl and gl.income else 'spend'
            one_time = f['one_time']['value'] if 'one_time' in f else bool(gl and gl.one_time)
            con.execute('INSERT INTO allocation (txn_id, seq, amount, line, kind, whose, one_time, basis, confirmed, link) '
                        'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                        (r['id'], seq, amount, gl.name if gl else line, kind, whose, int(bool(one_time)), basis, confirmed, link))
    con.commit()
    return rows


def closed_months(con):
    return {r['month'] for r in con.execute("SELECT month FROM month WHERE state = 'closed'")}


def open_questions(con, settings, guide):
    """What needs an answer, from the allocations just built: [(txn_id, kind, suggested)]."""
    fixes = active_fixes(con)
    closed = closed_months(con)
    budget = {a['slug'] for a in settings.accounts if a.get('in_budget', True)}
    out = []
    for r in con.execute('SELECT a.*, t.posted, t.text, t.merchant, t.merchant_key, t.amount AS total, ac.slug, ac.owner '
                         'FROM allocation a JOIN txn t ON t.id = a.txn_id JOIN account ac ON ac.id = t.account_id ORDER BY t.posted, t.id, a.seq'):
        if r['slug'] not in budget or r['posted'][:7] in closed or r['seq'] != 0:
            continue
        f = fixes.get(r['txn_id'], {})
        big = abs(r['total']) >= settings.question_floor * 100
        gl = guide.line(r['line']) if r['line'] else None
        if (r['kind'] in ('spend', 'uncategorized') and r['total'] > 0 and guide.is_mixed(r['text'] + ' ' + r['merchant'])
                and r['total'] >= settings.mixed_floor * 100 and not ({'category', 'split', 'not_spending'} & set(f))):
            out.append((r['txn_id'], 'which_line', None))
        elif r['kind'] == 'uncategorized' and big:
            out.append((r['txn_id'], 'transfer' if TRANSFER_WORDS.search(r['text']) else 'unknown', None))
        elif r['basis'] == 'suggested':
            out.append((r['txn_id'], 'unknown', r['line']))
        if (len(settings.people) > 1 and r['owner'] == 'joint' and gl and gl.personal and r['kind'] == 'spend' and 'whose' not in f
                and r['total'] > 0):
            out.append((r['txn_id'], 'whose', None))
    return out


def sync_questions(con, settings, guide):
    """Keep the question table in step. An open question keeps its id; one no longer asked is closed, never deleted."""
    want = {(t, k): s for t, k, s in open_questions(con, settings, guide)}
    have = {(r['txn_id'], r['kind']): r for r in con.execute('SELECT * FROM question WHERE closed_at IS NULL')}
    closed = closed_months(con)
    fixes = active_fixes(con)
    for k, q in have.items():
        if k not in want and (q['posted'] or '')[:7] not in closed:
            reason = 'answered' if fixes.get(q['txn_id']) else 'no longer asked'
            con.execute('UPDATE question SET closed_at = ?, closed_reason = ? WHERE id = ?', (db.now(), reason, q['id']))
    info = {r['id']: r for r in con.execute('SELECT t.id, t.posted, t.amount, t.merchant, a.nickname FROM txn t JOIN account a ON a.id = t.account_id')}
    for (tid, kind), sug in want.items():
        t = info[tid]
        if (tid, kind) in have:
            con.execute('UPDATE question SET suggested = ?, merchant = ?, account = ? WHERE id = ?', (sug, t['merchant'], t['nickname'], have[(tid, kind)]['id']))
        else:
            con.execute('INSERT INTO question (txn_id, kind, ask, suggested, posted, amount, merchant, account, opened_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
                        (tid, kind, ASK[kind], sug, t['posted'], t['amount'], t['merchant'], t['nickname'], db.now()))
    con.commit()
    return current_questions(con)


def current_questions(con):
    return [dict(r) for r in con.execute('SELECT * FROM question WHERE closed_at IS NULL ORDER BY posted DESC, id DESC')]


def new_merchants(con, settings):
    """Uncategorized spending from merchants with no rule, suggestion or history: what an agent may suggest a line for.
    Only the merchant, amount and date go out."""
    seen = {r['merchant_key'] for r in con.execute('SELECT merchant_key FROM suggestion WHERE active = 1')}
    out = {}
    for r in con.execute("SELECT t.merchant_key, t.merchant, t.amount, t.posted FROM allocation a JOIN txn t ON t.id = a.txn_id "
                         "WHERE a.kind = 'uncategorized' AND a.seq = 0 AND t.amount > 0 ORDER BY t.posted DESC"):
        if r['merchant_key'] not in seen and r['merchant_key'] not in out:
            out[r['merchant_key']] = {'merchant': r['merchant'], 'amount': r['amount'] / 100, 'date': r['posted']}
    return list(out.values())
