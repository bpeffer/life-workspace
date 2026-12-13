import json
import pathlib
import shutil

import pytest

FIX = pathlib.Path(__file__).parent / 'fixtures'

ACCOUNTS = [
    {'nickname': 'Joint checking', 'type': 'checking', 'owner': 'joint', 'source': 'statements',
     'csv': {'date': 'Date', 'description': 'Description', 'amount': 'Amount', 'amount_sign': 'out_negative', 'balance': 'Balance'}},
    {'nickname': 'Shared card', 'type': 'card', 'owner': 'joint', 'source': 'statements'},
    {'nickname': 'Sam card', 'type': 'card', 'owner': 'Sam', 'source': 'statements', 'pdf': {'parser': 'generic'}},
    {'nickname': 'Joint savings', 'type': 'savings', 'owner': 'joint', 'source': 'feed'},
    {'nickname': 'Cash', 'type': 'cash', 'owner': 'joint', 'source': 'manual'},
]


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    ws = tmp_path / 'ws'
    (ws / 'projects/household-ledger').mkdir(parents=True)
    (ws / 'wiki/money').mkdir(parents=True)
    shutil.copy(FIX / 'rules.md', ws / 'wiki/money/household-ledger-rules.md')
    settings = {'addon': 'household-ledger', 'section': 'money', 'people': ['Sam', 'Alex'], 'wiki_detail': 'transactions',
                'bank_feed': 'simplefin', 'upload_inbox': str(tmp_path / 'inbox'), 'database': str(tmp_path / 'data' / 'ledger.sqlite3'),
                'accounts': ACCOUNTS}
    (ws / 'projects/household-ledger/settings.json').write_text(json.dumps(settings, indent=2))
    (ws / 'projects/household-ledger/answers.csv').write_text('asked_at,by,agent,ref,kind,answer,note,imported_at,result\n')
    (ws / 'projects/household-ledger/manual.csv').write_text('date,account,amount,description,line,note\n2026-11-09,Cash,12.50,Farmers market,Groceries,\n')
    (tmp_path / 'inbox').mkdir()
    monkeypatch.setenv('LW_WORKSPACE', str(ws))
    return ws


@pytest.fixture
def settings(workspace):
    from lw_ledger import config
    return config.load(workspace)


@pytest.fixture
def con(settings):
    from lw_ledger import db
    c = db.connect(settings.db_path)
    db.sync_accounts(c, settings)
    return c


SAM_CARD_LINES = [
    'Example Card Services',
    'Statement period 11/01/2026 - 11/30/2026',
    'Previous balance $210.00',
    'New balance $187.45',
    'Payments and credits',
    '11/04 PAYMENT RECEIVED 210.00',
    'Purchases',
    '11/07 BOOKNOOK 34.20',
    '11/16 TRAILHEAD COFFEE 6.75',
    '11/29 AIRLINE TICKETS ONLINE 146.50',
    'Total purchases 187.45',
]


class FakeResponse:
    def __init__(self, body):
        self.body = body.encode() if isinstance(body, str) else body

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def feed_opener(balance='1450.00', extra=()):
    """A stand-in for the SimpleFIN server: one savings account with the transfer in."""
    def opener(req, timeout=None):
        txns = [{'id': 'T-1', 'posted': 1793836800, 'amount': '200.00', 'description': 'TRANSFER FROM CHECKING'},
                {'id': 'T-2', 'posted': 1796428800, 'amount': '1.25', 'description': 'INTEREST PAID'}, *extra]
        return FakeResponse(json.dumps({'errors': [], 'accounts': [
            {'id': 'ACT-SAV', 'name': 'Savings', 'org': {'name': 'Example Bank'}, 'balance': balance, 'balance-date': 1796500000,
             'transactions': txns}]}))
    return opener
