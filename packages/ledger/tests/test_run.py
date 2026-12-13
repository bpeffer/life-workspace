import csv
import shutil

import pytest

from lw_ledger import answers, db, feed, imports, keychain, run, wiki
from lw_ledger.sources import simplefin
from conftest import FIX, SAM_CARD_LINES, feed_opener
from makepdf import lines_pdf

TODAY = '2026-12-06'


@pytest.fixture
def loaded(workspace, settings, con, tmp_path, monkeypatch):
    """The fictional household's November: checking CSV and card OFX through the upload inbox, Sam's card PDF by hand,
    savings from the feed, cash from manual.csv."""
    pytest.importorskip('pdfplumber')
    monkeypatch.setattr(keychain, 'get', lambda s, a: 'https://user:pass@example.com/simplefin')
    inbox = tmp_path / 'inbox'
    (inbox / 'Joint checking').mkdir()
    shutil.copy(FIX / 'joint-checking-2026-11.csv', inbox / 'Joint checking' / 'november.csv')
    shutil.copy(FIX / 'shared-card-2026-11.ofx', inbox / 'shared-card-2026-11.ofx')
    lines_pdf(tmp_path / 'sam.pdf', SAM_CARD_LINES)
    imports.import_file(con, settings, tmp_path / 'sam.pdf', 'Sam card')
    con.execute('UPDATE account SET feed_id = "ACT-SAV" WHERE slug = "joint-savings"')
    con.commit()
    out = run.daily(settings, con, today=TODAY, opener=feed_opener())
    return out


def lines(workspace, name='lines.csv'):
    return {r['label']: r for r in csv.DictReader(open(workspace / 'wiki/money/budget/data' / name))}


def test_month_ties_and_inbox_moves(loaded, con, tmp_path):
    assert {r['file']: r.get('tie') for r in loaded['inbox']} == {'november.csv': 'tied', 'shared-card-2026-11.ofx': 'no balance'}
    assert (tmp_path / 'inbox/imported/2026/november.csv').exists()
    assert not (tmp_path / 'inbox/Joint checking/november.csv').exists()
    st = {r['file']: r['status'] for r in con.execute('SELECT file, status FROM statement')}
    assert st == {'november.csv': 'tied', 'shared-card-2026-11.ofx': 'no balance', 'sam.pdf': 'tied'}
    assert loaded['pull']['status'] == 'ok' and loaded['pull']['balance_check'] == {'Joint savings': 'baseline'}


def test_transfers_pair_and_stay_out_of_lines(loaded, con):
    kinds = {r['merchant']: r['kind'] for r in con.execute('SELECT t.merchant, a.kind FROM allocation a JOIN txn t ON t.id = a.txn_id')}
    assert kinds['Online Transfer To Savings'] == 'transfer'
    assert kinds['Transfer From Checking'] == 'transfer'
    assert kinds['Shared Card Payment'] == 'transfer' and kinds['Payment Thank You'] == 'transfer'
    assert kinds['Payment Received'] == 'uncategorized'   # Sam's card is paid from outside the ledger
    assert kinds['Payroll Deposit Acme Clinic'] == 'income'


def test_lines_and_questions(loaded, workspace, con):
    nov = lines(workspace, '2026-11-lines.csv')
    assert nov['Groceries']['spent'] == '280.10'          # 84.12 + 61.08 + 122.40 + 12.50 cash
    assert nov['Dining out']['spent'] == '107.55'
    assert nov['Personal']['spent'] == '63.19'            # both Booknook charges
    assert 'Travel' not in nov                             # one-time sits outside the lines
    qs = {(q['merchant'], q['kind']) for q in con.execute('SELECT * FROM question WHERE closed_at IS NULL')}
    assert qs == {('Hilltop Vet Clinic', 'unknown'), ('Zelle To Jordan', 'unknown'), ('Bigbox Store', 'which_line'),
                  ('Booknook', 'whose'), ('Payment Received', 'transfer')}
    assert loaded['questions'] == 5
    assert {m['merchant'] for m in loaded['suggest']} >= {'Hilltop Vet Clinic', 'Zelle To Jordan'}


def test_pages_are_generated_and_private(loaded, workspace):
    root = workspace / 'wiki/money/budget'
    names = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    assert {'index.md', 'questions.md', '2026-11.md', '2026-12.md', 'data/lines.csv', 'data/summary.csv', 'data/months.csv',
            'data/2026-11-transactions.csv'} <= names
    for p in root.rglob('*.md'):
        assert 'generated: "' in p.read_text()
    text = ''.join(p.read_text() for p in root.rglob('*') if p.is_file())
    for raw in ('POS PURCHASE', '#0231', '4411', 'ACT-SAV', '4398.22', '350.43'):
        assert raw not in text
    assert 'Tied to the statement' in (root / '2026-11.md').read_text()
    assert 'q1' in (root / 'questions.md').read_text()


def test_second_run_changes_nothing(loaded, settings, con):
    again = run.daily(settings, con, today=TODAY, pull=False)
    assert again['wiki_changed'] == []


def test_totals_only_detail(loaded, settings, con, workspace):
    settings.wiki_detail = 'totals'
    out = run.daily(settings, con, today=TODAY, pull=False)
    assert 'data/2026-11-transactions.csv' in out['wiki_changed']
    assert not (workspace / 'wiki/money/budget/data/2026-11-transactions.csv').exists()


def append(workspace, *rows):
    with open(workspace / 'projects/household-ledger/answers.csv', 'a', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        for r in rows:
            w.writerow(['2026-12-06', 'Sam', 'test', *r, '', ''])


def qid(con, merchant, kind):
    return 'q%d' % con.execute('SELECT id FROM question WHERE merchant = ? AND kind = ? AND closed_at IS NULL', (merchant, kind)).fetchone()[0]


def test_answers_apply_learn_and_stay_append_only(loaded, settings, con, workspace):
    vet = qid(con, 'Hilltop Vet Clinic', 'unknown')
    append(workspace,
           [vet, 'category', 'Pets', 'annual checkup'],
           [qid(con, 'Booknook', 'whose'), 'whose', 'alex', ''],
           [qid(con, 'Bigbox Store', 'which_line'), 'split', 'Groceries=100.00;Personal=42.33', ''],
           ['2026-11-25|40.00|zelle', 'not_spending', '', 'paid back for concert tickets'],
           [qid(con, 'Payment Received', 'transfer'), 'not_spending', '', ''],
           ['q999', 'category', 'Pets', ''],
           ['2026-11-20|260.00|vet', 'category', 'Nonsense', ''])
    before = list(csv.DictReader(open(workspace / 'projects/household-ledger/answers.csv')))
    preview = answers.process(con, settings, __import__('lw_ledger.guide', fromlist=['x']).load(settings.rules_page),
                              settings.answers, TODAY, dry_run=True)
    assert [p['status'] for p in preview].count('applied') == 5
    assert list(csv.DictReader(open(workspace / 'projects/household-ledger/answers.csv'))) == before
    out = run.daily(settings, con, today=TODAY, pull=False)
    res = {a['ref']: a for a in out['answers']}
    assert 'Hilltop Vet Clinic will be Pets from now on' in res[vet]['result']
    assert res['q999']['status'] == 'not applied'
    assert 'no line called' in res['2026-11-20|260.00|vet']['result']
    after = list(csv.DictReader(open(workspace / 'projects/household-ledger/answers.csv')))
    assert [{k: r[k] for k in answers.OWN} for r in after] == [{k: r[k] for k in answers.OWN} for r in before]
    assert all(r['imported_at'] == TODAY and r['result'] for r in after)
    assert out['questions'] == 0
    nov = lines(workspace, '2026-11-lines.csv')
    assert nov['Pets']['spent'] == '260.00' and nov['Groceries']['spent'] == '380.10' and nov['Personal']['spent'] == '105.52'
    assert "Counted as Alex's" in (workspace / 'wiki/money/budget/2026-11.md').read_text()
    # applied once: a second run leaves every row alone
    assert run.daily(settings, con, today=TODAY, pull=False)['answers'] == []
    # undo takes back the answer and the rule it made
    append(workspace, ['2026-11-20|260.00|vet', 'undo', '', ''])
    out = run.daily(settings, con, today=TODAY, pull=False)
    assert 'undid the category answer and the rule it made' in out['answers'][0]['result']
    assert out['questions'] == 1


def test_month_close_and_reopen(loaded, settings, con, workspace):
    append(workspace, ['2026-11', 'close_month', 'trim', 'Dining out'])
    out = run.daily(settings, con, today=TODAY, pull=False)
    assert "can't close yet" in out['answers'][0]['result'] and 'open question' in out['answers'][0]['result']
    for (m, k), a in {('Hilltop Vet Clinic', 'unknown'): ('category', 'Pets'), ('Booknook', 'whose'): ('whose', 'Sam'),
                      ('Bigbox Store', 'which_line'): ('category', 'Groceries'), ('Zelle To Jordan', 'unknown'): ('not_spending', ''),
                      ('Payment Received', 'transfer'): ('not_spending', '')}.items():
        append(workspace, [qid(con, m, k), *a, ''])
    append(workspace, ['2026-11', 'close_month', 'trim', 'Dining out'])
    out = run.daily(settings, con, today=TODAY, pull=False)
    assert out['answers'][-1]['result'] == '2026-11 closed (trim: Dining out)'
    assert 'as the month closed' in (workspace / 'wiki/money/budget/2026-11.md').read_text()
    append(workspace, ['2026-11-28|36.50|taqueria', 'category', 'Groceries', ''])
    out = run.daily(settings, con, today=TODAY, pull=False)
    assert 'is closed; reopen it first' in out['answers'][0]['result']
    append(workspace, ['2026-11', 'reopen_month', '', ''])
    out = run.daily(settings, con, today=TODAY, pull=False)
    assert out['answers'][0]['result'] == '2026-11 reopened'


def test_suggestion_counts_unconfirmed_then_yes_accepts(loaded, settings, con, workspace):
    run.suggest(con, settings, [('Hilltop Vet Clinic', 'Pets')])
    run.daily(settings, con, today=TODAY, pull=False)
    q = con.execute("SELECT * FROM question WHERE merchant = 'Hilltop Vet Clinic' AND closed_at IS NULL").fetchone()
    assert q['suggested'] == 'Pets'
    assert 'suggestion, not confirmed' in (workspace / 'wiki/money/budget/2026-11.md').read_text()
    append(workspace, [f'q{q["id"]}', 'category', 'yes', ''])
    out = run.daily(settings, con, today=TODAY, pull=False)
    assert out['answers'][0]['status'] == 'applied'


def test_feed_second_pull_ties_and_dedupes(loaded, settings, con):
    import datetime as dt
    out = feed.pull(con, settings, dt.date(2026, 12, 7), opener=feed_opener('1450.00'))
    assert out['new_rows'] == 0 and out['balance_check'] == {'Joint savings': 'ties'}
    out = feed.pull(con, settings, dt.date(2026, 12, 8), opener=feed_opener('1440.00', extra=[
        {'id': 'T-3', 'posted': 1796515200, 'amount': '-10.00', 'description': 'SERVICE FEE'}]))
    assert out['new_rows'] == 1 and out['balance_check'] == {'Joint savings': 'ties'}


def test_feed_failure_is_recorded(settings, con, monkeypatch):
    import datetime as dt
    monkeypatch.setattr(keychain, 'get', lambda s, a: None)
    out = feed.pull(con, settings, dt.date(2026, 12, 7))
    assert out['status'] == 'failed' and 'feed connect' in out['errors'][0]


def test_claim_setup_token():
    import base64
    from conftest import FakeResponse
    seen = {}

    def opener(req, timeout=None):
        seen['url'], seen['method'] = req.full_url, req.get_method()
        return FakeResponse('https://user:secret@example.com/simplefin')
    token = base64.b64encode(b'https://bridge.example.com/simplefin/claim/demo').decode()
    assert simplefin.claim(token, opener=opener).endswith('/simplefin')
    assert seen == {'url': 'https://bridge.example.com/simplefin/claim/demo', 'method': 'POST'}
    with pytest.raises(simplefin.FeedError):
        simplefin.claim('not base64 at all!', opener=opener)


def test_refused_file_stays_and_is_listed(settings, con, workspace, tmp_path):
    (tmp_path / 'inbox' / 'mystery.csv').write_text('a,b\n1,2\n')
    out = run.daily(settings, con, today=TODAY, pull=False)
    assert 'which account' in out['inbox'][0]['refused']
    assert (tmp_path / 'inbox' / 'mystery.csv').exists()
    assert 'mystery.csv' in (workspace / 'wiki/money/budget/questions.md').read_text()


def test_same_statement_twice_is_refused(settings, con):
    imports.import_file(con, settings, FIX / 'shared-card-2026-11.ofx', 'Shared card')
    with pytest.raises(ValueError, match='already imported'):
        imports.import_file(con, settings, FIX / 'shared-card-2026-11.ofx', 'Shared card')


def test_feed_and_statement_overlap_is_not_double_counted(settings, con):
    from lw_ledger import store
    from lw_ledger.sources import Row
    store.add_rows(con, 'joint-savings', [Row('2026-11-05', -20000, 'TRANSFER FROM CHECKING', source_id='X1')], 'feed')
    new, _ = store.add_rows(con, 'joint-savings', [Row('2026-11-06', -20000, 'Transfer from checking')], 'csv')
    assert con.execute('SELECT duplicate_of FROM txn WHERE id = ?', (new[0],)).fetchone()[0] is not None


def test_privacy_check_refuses():
    with pytest.raises(wiki.PrivacyError):
        wiki.check({'x.md': 'Card ending in 4821'})
    with pytest.raises(wiki.PrivacyError):
        wiki.check({'x.md': 'ref 12345678'})
    with pytest.raises(wiki.PrivacyError):
        wiki.check({'x.md': 'XXXX9876'})
    wiki.check({'x.md': 'Spent $12,345.67 on 2026-11-02 (1234.56)'})
