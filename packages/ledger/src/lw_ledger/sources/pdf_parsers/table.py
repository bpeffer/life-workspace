"""Statements drawn as ruled tables: each table row with a date cell and an amount cell is a transaction.

A header row naming debit/withdrawal and credit/deposit columns sets the sign; otherwise the account's default does.
"""
import re

from .. import Row, Statement
from . import _common as c

DATE_CELL = re.compile(rf'^{c.DATE}$', re.I)
AMOUNT_CELL = re.compile(rf'^{c.AMOUNT}$', re.I)


def parse(doc, liability, options):
    text = doc.text
    start, end = c.period(text)
    st = Statement([], 'pdf')
    st.period_start, st.period_end = start, end
    st.opening, st.closing = c.balances(text)
    out_pos = c.default_out_positive(liability, options)
    for page in doc.pages:
        for table in page.tables:
            cols = {}
            for row in table:
                cells = [' '.join((x or '').split()) for x in row]
                low = [x.lower() for x in cells]
                if not any(DATE_CELL.match(x) for x in cells) and any(re.search(r'debit|withdraw|credit|deposit|amount|balance', x) for x in low):
                    cols = {i: (1 if re.search(r'debit|withdraw|charge', x) else -1 if re.search(r'credit|deposit|payment', x)
                                else 0 if 'balance' in x else None) for i, x in enumerate(low)}
                    continue
                di = next((i for i, x in enumerate(cells) if DATE_CELL.match(x)), None)
                if di is None:
                    continue
                amts = [(i, x) for i, x in enumerate(cells) if AMOUNT_CELL.match(x) and cols.get(i) != 0]
                if not amts:
                    continue
                i, a = amts[0]
                desc = max((x for j, x in enumerate(cells) if j != di and not AMOUNT_CELL.match(x)), key=len, default='')
                if not desc or re.search(r'balance|total', desc, re.I):
                    continue
                try:
                    posted = c.date_in_period(cells[di], start, end)
                except ValueError:
                    continue
                st.rows.append(Row(posted, c.signed(a, cols.get(i), out_pos), desc))
    return st
