import pytest

from lw_ledger import config, guide, merchants
from lw_ledger.money import fmt, plain, to_cents
from conftest import FIX


def test_to_cents():
    assert to_cents('1,234.56') == 123456
    assert to_cents('$-12.00') == -1200
    assert to_cents('(12.00)') == -1200
    assert to_cents('12.00-') == -1200
    assert to_cents('5.00 CR') == -500
    assert to_cents('−5') == -500
    assert to_cents(40) == 4000
    with pytest.raises(ValueError):
        to_cents('twelve')


def test_fmt():
    assert fmt(123456) == '$1,234.56'
    assert fmt(-500) == '−$5.00'
    assert fmt(123456, whole=True) == '$1,235'
    assert plain(-1234) == '-12.34'


@pytest.mark.parametrize('raw, clean', [
    ('SQ *CORNER BAKERY 4411 PORTLAND OR', 'Corner Bakery Portland'),
    ('POS PURCHASE FRESH HARVEST MKT #0231', 'Fresh Harvest Mkt'),
    ('ONLINE TRANSFER TO SAVINGS XXXXXX9876 REF #IB0XYZ1234', 'Online Transfer To Savings'),
    ('TST* THAI GARDEN', 'Thai Garden'),
    ('DEBIT CARD PURCHASE ****4321 BOOKNOOK', 'Booknook'),
    ('SHARED CARD PAYMENT', 'Shared Card Payment'),
])
def test_merchant_clean_drops_digits_and_masks(raw, clean):
    assert merchants.clean(raw) == clean


def test_guide_reads_lines_and_mixed():
    g = guide.load(FIX / 'rules.md')
    assert [l.name for l in g.lines][:3] == ['Rent', 'Utilities', 'Groceries']
    assert g.line('dining').name == 'Dining out'
    assert g.line('Gro').name == 'Groceries'
    assert g.line('P') is None                      # Pets, Personal, Pay: not unique
    assert g.match('POS PURCHASE FRESH HARVEST MKT').name == 'Groceries'
    assert g.is_mixed('BIGBOX STORE 0412')
    assert g.line('Personal').personal and g.line('Travel').one_time and g.line('Pay').income
    assert g.monthly_target == 165000 + 15000 + 60000 + 20000 + 12000 + 4000 + 8000 + 15000


def test_guide_needs_the_table():
    with pytest.raises(ValueError):
        guide.parse('# nothing here\n')


def test_database_refuses_repos_and_synced_folders(tmp_path):
    (tmp_path / 'repo' / '.git').mkdir(parents=True)
    with pytest.raises(config.ConfigError):
        config.check_private(tmp_path / 'repo' / 'ledger.sqlite3')
    with pytest.raises(config.ConfigError):
        config.check_private(tmp_path / 'Dropbox' / 'ledger.sqlite3')
    config.check_private(tmp_path / 'plain' / 'ledger.sqlite3')


def test_nicknames_never_hold_numbers(workspace):
    with pytest.raises(config.ConfigError):
        config.Settings(workspace, {'accounts': [{'nickname': 'Checking 4821'}]})
