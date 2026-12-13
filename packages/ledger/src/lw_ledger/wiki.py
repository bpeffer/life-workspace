"""The generated Budget section of the wiki.

Writes into the folder settings name (`budget_dir`, by default `wiki/<section>/budget/`), and owns it: every file
there is written by this module, and files it no longer writes are removed. Pages carry `generated:` front matter.

    index.md            this month: tiles, each line against its target, the months so far
    questions.md        open questions with their ids, and answers the run couldn't use
    <YYYY-MM>.md        one page per month
    data/lines.csv      this month's lines (label, spent, target, pace): other add-ons read it
    data/summary.csv, data/months.csv, data/<YYYY-MM>-lines.csv, and with wiki_detail "transactions",
    data/<YYYY-MM>-transactions.csv

Nothing here may identify an account: `check()` refuses the whole write if any file holds a long digit run, masked
digits, an account's balance or the bank's raw wording. Pages show merchants' clean names and the household's own
nicknames for accounts.
"""
import calendar
import csv
import datetime as dt
import io
import json
import pathlib
import re

from . import answers, imports, ledger
from .money import fmt, plain

GENERATED = 'Written by the household ledger from the bank feed, statements and answers. Answer questions through the answers inbox; edits here are overwritten.'


class PrivacyError(Exception):
    pass


def _month_name(m, short=False):
    d = dt.date.fromisoformat(m + '-01')
    return d.strftime('%b %Y' if short else '%B %Y')


def figures(con, settings, guide, month):
    """The month's totals by line. A closed month returns the figures it closed with."""
    snap = con.execute("SELECT snapshot FROM month WHERE month = ? AND state = 'closed'", (month,)).fetchone()
    if snap and snap['snapshot']:
        return json.loads(snap['snapshot'])
    budget = {a['slug'] for a in settings.accounts if a.get('in_budget', True)}
    spent = {l.name: 0 for l in guide.lines}
    one_time = income = uncategorized = unconfirmed = 0
    by_person = {}
    n = 0
    for r in con.execute('SELECT a.*, ac.slug FROM allocation a JOIN txn t ON t.id = a.txn_id JOIN account ac ON ac.id = t.account_id '
                         'WHERE substr(t.posted, 1, 7) = ?', (month,)):
        if r['slug'] not in budget:
            continue
        n += 1
        if r['kind'] in ('transfer', 'not_spending'):
            continue
        if r['kind'] == 'income':
            income += -r['amount']
            continue
        if r['kind'] == 'uncategorized':
            uncategorized += r['amount']
            continue
        if r['one_time']:
            one_time += r['amount']
            continue
        spent[r['line']] = spent.get(r['line'], 0) + r['amount']
        if not r['confirmed']:
            unconfirmed += r['amount']
        if r['whose']:
            by_person[r['whose']] = by_person.get(r['whose'], 0) + r['amount']
    lines = [{'name': l.name, 'group': l.group, 'target': l.target, 'spent': spent.get(l.name, 0)}
             for l in guide.lines if not l.one_time and not l.income]
    total = sum(x['spent'] for x in lines) + uncategorized
    return {'month': month, 'lines': lines, 'spent': total, 'target': guide.monthly_target, 'one_time': one_time,
            'income': income, 'uncategorized': uncategorized, 'unconfirmed': unconfirmed, 'by_person': by_person, 'rows': n}


def finalize_closing(con, settings, guide):
    """Months an answer just closed: keep their figures as they stand now."""
    for r in con.execute("SELECT month FROM month WHERE state = 'closing'").fetchall():
        snap = figures(con, settings, guide, r['month'])
        con.execute("UPDATE month SET state = 'closed', closed_at = ?, snapshot = ? WHERE month = ?",
                    (dt.datetime.now().replace(microsecond=0).isoformat(), json.dumps(snap), r['month']))
    con.commit()


def _pace(month, today):
    if month != today[:7]:
        return 1.0
    d = dt.date.fromisoformat(today)
    return round(d.day / calendar.monthrange(d.year, d.month)[1], 2)


def _state_words(spent, target, pace):
    if target is None:
        return ''
    if spent > target:
        return f'over by {fmt(spent - target, True)}'
    if pace < 1 and spent > target * pace * 1.1:
        return f'ahead of pace · {fmt(target - spent, True)} left'
    return f'{fmt(target - spent, True)} left' if pace < 1 else f'under by {fmt(target - spent, True)}'


def _short(day):
    d = dt.date.fromisoformat(day)
    return f'{d:%b} {d.day}'


def _csv(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def _front(title, description, updated, extra=''):
    return (f'---\ntitle: "{title}"\ndescription: "{description}"\nlastUpdated: {updated}\nstatus: current\n'
            f'generated: "{GENERATED}"\n{extra}---\n\n')


def _table(header, rows):
    if not rows:
        return ''
    out = '| ' + ' | '.join(header) + ' |\n|' + '---|' * len(header) + '\n'
    return out + ''.join('| ' + ' | '.join(str(c).replace('|', '/') for c in r) + ' |\n' for r in rows)


def _ties(con, month):
    """Each account's statement result for the month: tied, off, no balance to check, or nothing yet."""
    out = []
    for a in con.execute('SELECT id, nickname FROM account ORDER BY nickname'):
        ss = con.execute('SELECT status, gap FROM statement WHERE account_id = ? AND substr(period_end, 1, 7) = ?', (a['id'], month)).fetchall()
        if not ss:
            continue
        if all(s['status'] == 'tied' for s in ss):
            out.append((a['nickname'], 'Tied to the statement'))
        elif any(s['status'] == 'off' for s in ss):
            gap = sum(abs(s['gap'] or 0) for s in ss if s['status'] == 'off')
            out.append((a['nickname'], f'Not tied: the rows miss the statement by {fmt(gap)}'))
        else:
            out.append((a['nickname'], 'Not tied: the statement gives no balance to check'))
    return out


def build(con, settings, guide, today):
    """-> {relative path: text} for the whole section."""
    files = {}
    months = sorted({r[0] for r in con.execute('SELECT DISTINCT substr(posted, 1, 7) FROM txn WHERE duplicate_of IS NULL')} | {today[:7]})
    through = con.execute('SELECT MAX(posted) FROM txn WHERE duplicate_of IS NULL').fetchone()[0] or today
    qs = ledger.current_questions(con)
    states = {r['month']: dict(r) for r in con.execute('SELECT * FROM month')}
    month_rows = []
    for m in months:
        f = figures(con, settings, guide, m)
        pace = _pace(m, today)
        closed = states.get(m, {}).get('state') == 'closed'
        ties = _ties(con, m)
        mq = [q for q in qs if (q['posted'] or '')[:7] == m]
        lines_csv = _csv(['label', 'spent', 'target', 'pace', 'state'],
                         [[l['name'], plain(l['spent']), plain(l['target']) if l['target'] is not None else '', pace,
                           _state_words(l['spent'], l['target'], pace)] for l in f['lines'] if l['target'] is not None or l['spent']])
        files[f'data/{m}-lines.csv'] = lines_csv
        if m == today[:7]:
            files['data/lines.csv'] = lines_csv
        status = 'Closed' if closed else ('In progress' if m == today[:7] else 'Open')
        n_tied = sum(t[1].startswith('Tied') for t in ties)
        tie_word = f'{n_tied} of {len(ties)} tied' if ties else '—'
        month_rows.append((m, f, status, tie_word, len(mq)))
        body = [f'{_month_name(m)}: {fmt(f["spent"], True)} spent against {fmt(f["target"], True)} in targets. {status}.'
                + (f' The figures are as the month closed ({states[m]["call"]}{": " + states[m]["note"] if states[m].get("note") else ""}).' if closed else '')]
        body.append(f'\n![Household · {_month_name(m, True)} · lines](./data/{m}-lines.csv "bars")\n')
        extra = []
        if f['one_time']:
            extra.append(('One-time', fmt(f['one_time'])))
        if f['uncategorized']:
            extra.append(('Not categorized yet', fmt(f['uncategorized'])))
        if f['unconfirmed']:
            extra.append(('Counted on a suggestion, not confirmed', fmt(f['unconfirmed'])))
        if f['income']:
            extra.append(('Money in', fmt(f['income'])))
        for who, amt in sorted(f['by_person'].items()):
            extra.append((f'Counted as {who}\'s (in the lines above)', fmt(amt)))
        if extra:
            body.append('## Outside the lines\n\n' + _table(['', 'Amount'], extra))
        body.append('## Statements\n\n' + (_table(['Account', 'Check'], ties) if ties else 'No statements for this month; nothing to tie yet.\n'))
        if mq:
            body.append(f'## Questions\n\n{len(mq)} open for this month on [Questions](./questions.md).\n')
        if settings.wiki_detail == 'transactions':
            rows = []
            for r in con.execute('SELECT t.posted, t.merchant, ac.nickname, ac.slug, a.line, a.kind, a.amount, a.one_time, a.whose, a.confirmed '
                                 'FROM allocation a JOIN txn t ON t.id = a.txn_id JOIN account ac ON ac.id = t.account_id '
                                 'WHERE substr(t.posted, 1, 7) = ? ORDER BY t.posted, t.id, a.seq', (m,)):
                if not settings.account(r['slug']).get('in_budget', True):
                    continue
                note = '; '.join(x for x in ('one-time' if r['one_time'] else '', r['whose'] or '', 'suggested' if not r['confirmed'] else '') if x)
                label = r['line'] or {'transfer': 'Transfer', 'not_spending': 'Not spending', 'uncategorized': 'Not categorized', 'income': 'Money in'}[r['kind']]
                rows.append([r['posted'], r['merchant'], r['nickname'], label, plain(r['amount']), note])
            files[f'data/{m}-transactions.csv'] = _csv(['date', 'merchant', 'account', 'line', 'amount', 'note'], rows)
            body.append(f'## Transactions\n\nMoney out is positive.\n\n![{_month_name(m)} transactions](./data/{m}-transactions.csv)\n')
        last = con.execute('SELECT MAX(posted) FROM txn WHERE duplicate_of IS NULL AND substr(posted, 1, 7) = ?', (m,)).fetchone()[0]
        updated = last or m + '-01'
        files[f'{m}.md'] = _front(f'{_month_name(m)}', f'Household spending for {_month_name(m)} against the budget lines.',
                                  updated if not closed else (states[m]['closed_at'] or today)[:10]) + '\n'.join(body)

    # index
    cur = next(f for m, f, *_ in month_rows if m == today[:7])
    pace = _pace(today[:7], today)
    left = cur['target'] - cur['spent']
    summary = [['Spent', fmt(cur['spent'], True), f'of {fmt(cur["target"], True)}', 'over' if left < 0 else ''],
               ['Left' if left >= 0 else 'Over', fmt(abs(left), True), f'{int(pace * 100)}% of the month gone', 'over' if left < 0 else ''],
               ['Questions', str(len(qs)), 'open', 'muted' if not qs else ''],
               ['Data through', _short(through), '', '']]
    files['data/summary.csv'] = _csv(['label', 'value', 'note', 'state'], summary)
    files['data/months.csv'] = _csv(['label', 'value', 'target', 'partial'],
                                    [[_month_name(m, True), plain(f['spent']), plain(f['target']), '1' if m == today[:7] else ''] for m, f, *_ in month_rows[-12:]])
    pull = con.execute('SELECT status, errors FROM pull ORDER BY id DESC LIMIT 1').fetchone()
    feed_note = ''
    if pull and pull['status'] != 'ok':
        feed_note = '\n> The last bank-feed pull failed; the figures stop at the last good one. An agent can say why.\n'
    over = [l for l in cur['lines'] if l['target'] is not None and l['spent'] > l['target']]
    pace_words = ('over budget' if left < 0 else 'ahead of pace' if cur['spent'] > cur['target'] * pace * 1.1 else 'on pace')
    idx = [f'{_month_name(today[:7])} is {pace_words}: {fmt(cur["spent"], True)} of {fmt(cur["target"], True)}'
           + (f', with {", ".join(l["name"] for l in over)} over.' if over else '.') + feed_note,
           '\n![](./data/summary.csv "tiles")\n',
           f'![Household · {_month_name(today[:7], True)} · lines](./data/lines.csv "bars")\n',
           '![Household · spending by month](./data/months.csv "columns")\n',
           '## Months\n\n' + _table(['Month', 'Spent', 'Target', 'Status', 'Statements', 'Questions'],
                                    [[f'[{_month_name(m)}](./{m}.md)', fmt(f['spent'], True), fmt(f['target'], True), st, tw, n or '']
                                     for m, f, st, tw, n in reversed(month_rows)]),
           f'## Questions\n\n{len(qs)} open: see [Questions](./questions.md).\n' if qs else '## Questions\n\nNone open.\n']
    files['index.md'] = _front('Budget', 'Household spending against the budget lines, month by month.', through[:10]) + '\n'.join(idx)

    # questions
    since = (dt.date.fromisoformat(today) - dt.timedelta(days=14)).isoformat()
    bad = answers.not_applied(con, since)
    waiting = imports.waiting(con)
    qrows = [[f'q{q["id"]}', q['posted'], fmt(abs(q['amount'])) + (' in' if q['amount'] < 0 else ''), q['merchant'], q['account'],
              q['ask'], q['suggested'] or ''] for q in qs]
    qbody = ['Answer each one through the answers inbox, by its id. An id stays the same until the question is answered.\n',
             _table(['Id', 'Date', 'Amount', 'Merchant', 'Account', 'Question', 'Suggested'], qrows) or 'No open questions.\n']
    if bad:
        qbody.append('## Answers the run couldn\'t use\n\nFrom the last two weeks. Add a corrected row; never edit the old one.\n\n'
                     + _table(['When', 'What happened'], [[b['imported_at'][:10], b['result']] for b in bad]))
    if waiting:
        qbody.append('## Waiting in the upload inbox\n\n' + _table(['File', 'Why it\'s waiting'], [[w['name'], w['reason']] for w in waiting]))
    files['questions.md'] = _front('Questions', 'Charges the ledger needs a person to explain.', through[:10]) + '\n'.join(qbody)
    return files


DIGITS = re.compile(r'(?<![\d.])\d{5,}(?![\d.]|\.\d)')
MASKED = re.compile(r'[xX*•#]{2,}\d{2,}|(?:ending|ends) in \d|\.{3}\d{3,}', re.I)


def check(files, con=None):
    """Refuse anything that could identify an account. Amounts with cents and ISO dates are fine."""
    problems = []
    raw = set()
    balances = set()
    if con is not None:
        raw = {r['text'] for r in con.execute('SELECT DISTINCT text, merchant FROM txn') if len(r['text']) >= 12 and r['text'] != r['merchant']}
        balances = {plain(r[0]) for r in con.execute('SELECT closing FROM statement WHERE closing IS NOT NULL UNION SELECT opening FROM statement '
                                                    'WHERE opening IS NOT NULL UNION SELECT balance FROM feed_balance') if r[0] and abs(r[0]) >= 10000 and r[0] % 100}
    for path, text in files.items():
        stripped = re.sub(r'-?\d[\d,]*\.\d{2}', '', text)
        if DIGITS.search(stripped):
            problems.append(f'{path}: a long run of digits')
        if MASKED.search(text):
            problems.append(f'{path}: masked account digits')
        for b in balances:
            if re.search(rf'(?<![\d.]){re.escape(b)}(?!\d)', text) or re.search(rf'(?<![\d.]){re.escape(fmt(int(round(float(b) * 100))))}(?!\d)', text):
                problems.append(f'{path}: an account balance')
                break
        for t in raw:
            if t in text:
                problems.append(f'{path}: the bank\'s own wording')
                break
    if problems:
        raise PrivacyError('; '.join(problems))


def write(settings, files):
    """Write the section, touching only files whose text changed, and remove files it no longer has.
    -> list of changed relative paths."""
    root = pathlib.Path(settings.budget_dir)
    root.mkdir(parents=True, exist_ok=True)
    changed = []
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists() or p.read_text(encoding='utf-8') != text:
            p.write_text(text, encoding='utf-8')
            changed.append(rel)
    for p in sorted(root.rglob('*')):
        if p.is_file() and p.suffix in ('.md', '.csv') and str(p.relative_to(root)) not in files:
            p.unlink()
            changed.append(str(p.relative_to(root)))
    return changed
