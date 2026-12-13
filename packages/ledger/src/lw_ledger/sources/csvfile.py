"""CSV exports through a column mapping, set up once per account in settings (`accounts[].csv`):

    {"date": "Date", "description": "Description", "amount": "Amount", "amount_sign": "out_negative",
     "debit": null, "credit": null, "balance": null, "date_format": null, "skip_rows": 0}

- `amount` with `amount_sign`: `out_negative` (money out is negative: most bank exports) or `out_positive` (charges are
  positive: many card exports). Or leave `amount` out and name `debit` and `credit` columns instead.
- `balance`: a running-balance column, if the export has one. The import then checks the rows against it and takes the
  statement's opening and closing balance from it.
- `description` may be a list of columns, joined with spaces.
"""
import csv
import io

from ..money import to_cents
from . import Row, Statement, parse_date


def _text(path):
    raw = open(path, 'rb').read()
    for enc in ('utf-8-sig', 'cp1252', 'latin-1'):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw.decode('utf-8', 'replace')


def guess_mapping(header):
    """A first guess at the mapping from a header row, for setup to confirm with the person."""
    low = {h.lower().strip(): h for h in header}

    def pick(*names):
        for n in names:
            for k, h in low.items():
                if k == n or k.startswith(n):
                    return h
        return None
    m = {'date': pick('posted date', 'posting date', 'transaction date', 'date'),
         'description': pick('description', 'payee', 'merchant', 'name', 'memo'),
         'amount': pick('amount'), 'debit': pick('debit', 'withdrawal'), 'credit': pick('credit', 'deposit'),
         'balance': pick('balance', 'running balance'), 'amount_sign': 'out_negative'}
    if m['amount']:
        m['debit'] = m['credit'] = None
    return m


def read(path, mapping, liability=False):
    text = _text(path)
    lines = text.splitlines()[int(mapping.get('skip_rows') or 0):]
    reader = csv.DictReader(io.StringIO('\n'.join(lines)))
    desc_cols = mapping.get('description') or 'Description'
    if isinstance(desc_cols, str):
        desc_cols = [desc_cols]
    out, balances, notes = [], [], []
    for n, rec in enumerate(reader, 2):
        rec = {(k or '').strip(): (v or '').strip() for k, v in rec.items()}
        if not any(rec.values()):
            continue
        try:
            posted = parse_date(rec[mapping['date']], mapping.get('date_format'))
            if mapping.get('amount'):
                v = to_cents(rec[mapping['amount']])
                amount = -v if mapping.get('amount_sign', 'out_negative') == 'out_negative' else v
            else:
                d = rec.get(mapping['debit'], '') if mapping.get('debit') else ''
                c = rec.get(mapping['credit'], '') if mapping.get('credit') else ''
                amount = (abs(to_cents(d)) if d else 0) - (abs(to_cents(c)) if c else 0)
        except (KeyError, ValueError) as e:
            notes.append(f'line {n} skipped: {e}')
            continue
        text_ = ' '.join(rec.get(c, '') for c in desc_cols).strip() or 'No description'
        out.append(Row(posted, amount, text_))
        if mapping.get('balance') and rec.get(mapping['balance']):
            b = to_cents(rec[mapping['balance']])
            if liability and mapping.get('balance_sign') == 'owed_negative':
                b = -b
            balances.append(b)
        else:
            balances.append(None)
    st = Statement(out, 'csv', notes=notes)
    if out and all(b is not None for b in balances):
        _from_running(st, balances, liability)
    return st.fill_period()


def _effect(amount, liability):
    """How a row moves the balance: deposits fall with money out; what's owed on a card rises with it."""
    return amount if liability else -amount


def _from_running(st, balances, liability):
    """Opening and closing from a running-balance column, in whichever order the file lists rows."""
    rows = st.rows
    fwd = all(balances[i] == balances[i - 1] + _effect(rows[i].amount, liability) for i in range(1, len(rows)))
    rev = all(balances[i - 1] == balances[i] + _effect(rows[i - 1].amount, liability) for i in range(1, len(rows)))
    if fwd:
        st.opening, st.closing = balances[0] - _effect(rows[0].amount, liability), balances[-1]
    elif rev:
        st.opening, st.closing = balances[-1] - _effect(rows[-1].amount, liability), balances[0]
    else:
        st.notes.append('the running balance column does not follow the rows; not tied')
