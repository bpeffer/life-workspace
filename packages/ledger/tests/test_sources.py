import pytest

from lw_ledger.sources import csvfile, manual, ofx, pdf
from conftest import FIX, SAM_CARD_LINES
from makepdf import lines_pdf

MAPPING = {'date': 'Date', 'description': 'Description', 'amount': 'Amount', 'amount_sign': 'out_negative', 'balance': 'Balance'}


def test_csv_running_balance_newest_first():
    st = csvfile.read(FIX / 'joint-checking-2026-11.csv', MAPPING)
    assert len(st.rows) == 13
    assert st.opening == 250000 and st.closing == 439822
    assert (st.period_start, st.period_end) == ('2026-11-01', '2026-11-28')
    rent = next(r for r in st.rows if 'PARKSIDE' in r.text)
    assert rent.amount == 165000                    # money out is positive in the ledger
    pay = next(r for r in st.rows if 'PAYROLL' in r.text)
    assert pay.amount == -240000


def test_csv_debit_credit_columns(tmp_path):
    f = tmp_path / 'x.csv'
    f.write_text('Posted,Payee,Debit,Credit\n2026-11-02,Grocer,10.00,\n2026-11-03,Refund,,4.00\nbad,row,,\n')
    st = csvfile.read(f, {'date': 'Posted', 'description': 'Payee', 'debit': 'Debit', 'credit': 'Credit'})
    assert [r.amount for r in st.rows] == [1000, -400]
    assert st.notes and 'skipped' in st.notes[0]
    assert st.closing is None


def test_csv_guess_mapping():
    m = csvfile.guess_mapping(['Transaction Date', 'Description', 'Amount', 'Running Balance'])
    assert m['date'] == 'Transaction Date' and m['amount'] == 'Amount' and m['balance'] == 'Running Balance'


def test_ofx_card():
    st = ofx.read(FIX / 'shared-card-2026-11.ofx', liability=True)
    assert len(st.rows) == 7
    assert st.closing == 35043                      # owed, as a positive number
    assert st.opening is None
    pay = next(r for r in st.rows if 'PAYMENT' in r.text)
    assert pay.amount == -31260 and pay.source_id == 'F-1112-A'
    assert (st.period_start, st.period_end) == ('2026-11-01', '2026-11-30')


def test_manual(workspace):
    rows, notes = manual.read(workspace / 'projects/household-ledger/manual.csv')
    assert rows['Cash'][0].amount == 1250 and rows['Cash'][0].hint == 'Groceries'
    assert notes == []


def test_pdf_generic(tmp_path):
    pytest.importorskip('pdfplumber')
    f = tmp_path / 'sam-card.pdf'
    lines_pdf(f, SAM_CARD_LINES)
    st = pdf.read(f, liability=True, options={'parser': 'generic'})
    assert (st.period_start, st.period_end, st.opening, st.closing) == ('2026-11-01', '2026-11-30', 21000, 18745)
    assert [(r.posted, r.amount) for r in st.rows] == [('2026-11-04', -21000), ('2026-11-07', 3420), ('2026-11-16', 675), ('2026-11-29', 14650)]


def test_pdf_year_rolls_back_for_december_rows():
    doc = pdf.Doc([pdf.Page('Statement period 12/15/2026 - 01/14/2027\nPurchases\n12/20 SNOW GEAR 80.00\n01/02 GROCER 20.00\n')])
    st = pdf.read(None, liability=True, options={'parser': 'generic'}, doc=doc)
    assert [r.posted for r in st.rows] == ['2026-12-20', '2027-01-02']


def test_pdf_table_parser():
    table = [['Date', 'Description', 'Withdrawals', 'Deposits', 'Balance'],
             ['11/02', 'RENT PAYMENT', '1,650.00', '', '850.00'],
             ['11/15', 'PAYROLL', '', '2,400.00', '3,250.00']]
    doc = pdf.Doc([pdf.Page('Statement period 11/01/2026 - 11/30/2026\nBeginning balance $2,500.00\nEnding balance $3,250.00', tables=[table])])
    st = pdf.read(None, options={'parser': 'table'}, doc=doc)
    assert [(r.text, r.amount) for r in st.rows] == [('RENT PAYMENT', 165000), ('PAYROLL', -240000)]
    assert (st.opening, st.closing) == (250000, 325000)


def test_pdf_two_column_parser():
    def w(text, x, top):
        return {'text': text, 'x0': x, 'x1': x + 6 * len(text), 'top': top}
    words = [w('Date', 40, 100), w('Description', 90, 100), w('Withdrawals', 300, 100), w('Deposits', 400, 100), w('Balance', 500, 100),
             w('11/02', 40, 120), w('RENT', 90, 120), w('PAYMENT', 125, 120), w('1,650.00', 305, 120), w('850.00', 505, 120),
             w('11/15', 40, 140), w('PAYROLL', 90, 140), w('2,400.00', 402, 140), w('3,250.00', 502, 140)]
    doc = pdf.Doc([pdf.Page('Statement period 11/01/2026 - 11/30/2026', words=words)])
    st = pdf.read(None, options={'parser': 'two_column'}, doc=doc)
    assert [(r.text, r.amount) for r in st.rows] == [('RENT PAYMENT', 165000), ('PAYROLL', -240000)]


def test_unknown_parser():
    with pytest.raises(ValueError):
        pdf.read(None, options={'parser': 'nope'}, doc=pdf.Doc([]))
