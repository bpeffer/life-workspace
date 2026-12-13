"""SimpleFIN, the first bank-feed client. SimpleFIN is an open protocol; the SimpleFIN Bridge service that connects
most US banks charges a small yearly fee (paid to them, not to this project).

Setup: the person makes a setup token at their SimpleFIN server, and `lw-ledger feed connect` claims it once. The
claim returns an access URL with credentials in it; it goes straight into the keychain and is read for each pull.
Nothing else stores it.

A pull asks for one date range (one request on a normal day) and returns every account the connection can see. The
feed's opaque account ids are mapped to the person's nicknames once (`lw-ledger feed accounts`, `feed map`) and kept
in the database only.
"""
import base64
import datetime as dt
import json
import urllib.error
import urllib.parse
import urllib.request

from ..money import to_cents
from . import Row

KEYCHAIN_ACCOUNT = 'simplefin-access-url'
MAX_DAYS = 60   # the Bridge refuses longer ranges; longer pulls go in steps


class FeedError(Exception):
    pass


def claim(setup_token, opener=urllib.request.urlopen):
    """A setup token (base64 of a claim URL) -> the access URL. A token can be claimed only once."""
    try:
        claim_url = base64.b64decode(setup_token.strip()).decode()
    except Exception:
        raise FeedError('that is not a SimpleFIN setup token') from None
    if not claim_url.startswith('https://'):
        raise FeedError('the setup token does not hold an https claim URL')
    req = urllib.request.Request(claim_url, data=b'', method='POST', headers={'Content-Length': '0'})
    try:
        with opener(req, timeout=60) as r:
            return r.read().decode().strip()
    except urllib.error.HTTPError as e:
        raise FeedError(f'claim refused ({e.code}): the token may already be used') from None


def _request(access_url, path, params, opener):
    u = urllib.parse.urlsplit(access_url)
    base = urllib.parse.urlunsplit((u.scheme, u.hostname + (f':{u.port}' if u.port else ''), u.path.rstrip('/') + path,
                                    urllib.parse.urlencode(params), ''))
    auth = base64.b64encode(f'{urllib.parse.unquote(u.username or "")}:{urllib.parse.unquote(u.password or "")}'.encode()).decode()
    req = urllib.request.Request(base, headers={'Authorization': f'Basic {auth}', 'Accept': 'application/json'})
    try:
        with opener(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 403:
            raise FeedError('the feed refused the access URL (403): reconnect with a new setup token') from None
        raise FeedError(f'the feed answered {e.code}') from None
    except urllib.error.URLError as e:
        raise FeedError(f'could not reach the feed: {e.reason}') from None


def _epoch(d):
    return int(dt.datetime.combine(d, dt.time()).replace(tzinfo=dt.timezone.utc).timestamp())


def fetch(access_url, start, end, opener=urllib.request.urlopen):
    """-> {'accounts': [{'id', 'name', 'org', 'balance', 'transactions': [Row]}], 'errors': [str], 'requests': n}"""
    accounts, errors, requests = {}, [], 0
    s = start
    while s <= end:
        e = min(end, s + dt.timedelta(days=MAX_DAYS - 1))
        data = _request(access_url, '/accounts', {'start-date': _epoch(s), 'end-date': _epoch(e + dt.timedelta(days=1)), 'pending': 0}, opener)
        requests += 1
        errors += [str(x.get('msg', x)) if isinstance(x, dict) else str(x) for x in (data.get('errors') or data.get('errlist') or [])]
        for a in data.get('accounts', []):
            acc = accounts.setdefault(a['id'], {'id': a['id'], 'name': a.get('name', ''), 'org': (a.get('org') or {}).get('name', ''),
                                                'balance': None, 'balance_date': None, 'transactions': {}})
            if a.get('balance') not in (None, ''):
                acc['balance'], acc['balance_date'] = to_cents(a['balance']), a.get('balance-date')
            for t in a.get('transactions', []):
                if t.get('pending'):
                    continue
                posted = dt.datetime.fromtimestamp(int(t.get('posted') or t.get('transacted_at')), dt.timezone.utc).date().isoformat()
                text = ' '.join(x for x in (t.get('payee'), t.get('description'), t.get('memo')) if x) or 'No description'
                acc['transactions'][t['id']] = Row(posted, -to_cents(t['amount']), text, source_id=str(t['id']))
        s = e + dt.timedelta(days=1)
    for acc in accounts.values():
        acc['transactions'] = sorted(acc['transactions'].values(), key=lambda r: (r.posted, r.source_id))
    return {'accounts': list(accounts.values()), 'errors': errors, 'requests': requests}
