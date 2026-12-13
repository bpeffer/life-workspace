"""The bank feed: pulls into the database, the account mapping, and the balance check."""
import datetime as dt
import json

from . import db, keychain, store
from .money import fmt
from .sources import simplefin

FIRST_DAYS = 60
OVERLAP_DAYS = 3


def access_url(settings):
    url = keychain.get(settings.keychain_service, simplefin.KEYCHAIN_ACCOUNT)
    if not url:
        raise simplefin.FeedError('no feed connected: run lw-ledger feed connect')
    return url


def connect(settings, setup_token, opener=None):
    url = simplefin.claim(setup_token, **({'opener': opener} if opener else {}))
    keychain.put(settings.keychain_service, simplefin.KEYCHAIN_ACCOUNT, url)


def list_accounts(con, settings, opener=None, days=7):
    """The accounts the feed can see, numbered, with the nickname each maps to. Shown on this machine only."""
    today = dt.date.today()
    data = simplefin.fetch(access_url(settings), today - dt.timedelta(days=days), today, **({'opener': opener} if opener else {}))
    listing = [{'n': i + 1, 'id': a['id'], 'org': a['org'], 'name': a['name']} for i, a in enumerate(data['accounts'])]
    con.execute('INSERT OR REPLACE INTO meta (key, value) VALUES ("feed_accounts", ?)', (json.dumps(listing),))
    con.commit()
    mapped = {r['feed_id']: r['nickname'] for r in con.execute('SELECT feed_id, nickname FROM account WHERE feed_id IS NOT NULL')}
    for a in listing:
        a['nickname'] = mapped.get(a['id'])
    return listing


def map_account(con, settings, which, nickname):
    row = con.execute('SELECT value FROM meta WHERE key = "feed_accounts"').fetchone()
    listing = json.loads(row['value']) if row else []
    pick = [a for a in listing if str(a['n']) == str(which) or a['name'] == which]
    if len(pick) != 1:
        raise ValueError('run lw-ledger feed accounts first, then map by its number')
    a = settings.account(nickname)
    con.execute('UPDATE account SET feed_id = NULL WHERE feed_id = ?', (pick[0]['id'],))
    con.execute('UPDATE account SET feed_id = ? WHERE slug = ?', (pick[0]['id'], a['slug']))
    con.commit()
    return a['nickname']


def pull(con, settings, today=None, dry_run=False, opener=None):
    today = today or dt.date.today()
    last = con.execute("SELECT to_date FROM pull WHERE status = 'ok' ORDER BY id DESC LIMIT 1").fetchone()
    start = (dt.date.fromisoformat(last['to_date']) - dt.timedelta(days=OVERLAP_DAYS)) if last else today - dt.timedelta(days=FIRST_DAYS)
    plan = {'from': start.isoformat(), 'to': today.isoformat(), 'requests': -(-((today - start).days + 1) // simplefin.MAX_DAYS)}
    if dry_run:
        return plan
    try:
        data = simplefin.fetch(access_url(settings), start, today, **({'opener': opener} if opener else {}))
    except simplefin.FeedError as e:
        con.execute('INSERT INTO pull (at, from_date, to_date, status, errors, rows) VALUES (?, ?, ?, ?, ?, 0)',
                    (db.now(), plan['from'], plan['to'], 'failed', json.dumps([str(e)])))
        con.commit()
        return {**plan, 'status': 'failed', 'errors': [str(e)]}
    cur = con.execute('INSERT INTO pull (at, from_date, to_date, status, errors, rows) VALUES (?, ?, ?, ?, ?, 0)',
                      (db.now(), plan['from'], plan['to'], 'ok', json.dumps(data['errors'])))
    pid = cur.lastrowid
    by_feed = {r['feed_id']: r for r in con.execute('SELECT * FROM account WHERE feed_id IS NOT NULL')}
    total, unmapped, checks = 0, [], {}
    for a in data['accounts']:
        acc = by_feed.get(a['id'])
        if not acc:
            unmapped.append(a['id'])
            continue
        new, _ = store.add_rows(con, acc['slug'], a['transactions'], 'feed', f'pull {plan["to"]}')
        total += len(new)
        if a['balance'] is not None:
            checks[acc['nickname']] = _check(con, acc, a['balance'], new, pid)
    con.execute('UPDATE pull SET rows = ?, balance_check = ? WHERE id = ?', (total, json.dumps(checks), pid))
    con.commit()
    store.check_statements(con)
    return {**plan, 'status': 'ok', 'new_rows': total, 'requests': data['requests'], 'errors': data['errors'],
            'unmapped_accounts': len(unmapped), 'balance_check': checks}


def _check(con, acc, balance, new_ids, pid):
    """Last balance plus what arrived since should be this balance. Feed timing makes small gaps normal for a day."""
    liability = acc['type'] in ('card', 'loan', 'line_of_credit')
    owed = -balance if liability else balance
    prev = con.execute('SELECT balance FROM feed_balance WHERE account_id = ? ORDER BY at DESC LIMIT 1', (acc['id'],)).fetchone()
    con.execute('INSERT OR REPLACE INTO feed_balance (account_id, at, balance, pull_id) VALUES (?, ?, ?, ?)', (acc['id'], db.now(), owed, pid))
    if not prev:
        return 'baseline'
    net = 0
    if new_ids:
        q = f'SELECT COALESCE(SUM(amount), 0) FROM txn WHERE id IN ({",".join("?" * len(new_ids))})'
        net = con.execute(q, new_ids).fetchone()[0]
    expected = prev['balance'] + (net if liability else -net)
    gap = owed - expected
    return 'ties' if gap == 0 else f'off by {fmt(abs(gap))}'
