"""The manual CSV the household fills in for cash or accounts with no export: `projects/household-ledger/manual.csv`.

    date,account,amount,description,line,note
    2027-01-03,Cash,12.50,Farmers market,Groceries,

`amount` is what was spent (positive) or received (negative). `line` is optional; it counts as the line unless an
answer says otherwise. The file is read whole every run, so editing or deleting a row there changes the ledger.
"""
import csv
import os

from ..money import to_cents
from . import Row, parse_date

FIELDS = ['date', 'account', 'amount', 'description', 'line', 'note']


def read(path):
    """-> ({account nickname: [Row]}, notes)"""
    out, notes = {}, []
    if not os.path.exists(path):
        return out, notes
    for n, r in enumerate(csv.DictReader(open(path, newline='', encoding='utf-8-sig')), 2):
        r = {k: (v or '').strip() for k, v in r.items() if k}
        if not any(r.values()):
            continue
        try:
            row = Row(parse_date(r['date']), to_cents(r['amount']), r.get('description') or 'Cash', hint=r.get('line', ''))
        except (KeyError, ValueError) as e:
            notes.append(f'manual.csv line {n} skipped: {e}')
            continue
        out.setdefault(r.get('account') or 'Cash', []).append(row)
    return out, notes
