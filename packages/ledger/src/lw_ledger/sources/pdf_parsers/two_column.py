"""Withdrawals and deposits in separate columns (a common checking layout), told apart by position on the page.

Finds the header line naming the withdrawal and deposit columns, then gives each amount on a transaction line to the
column whose header sits nearest above it. A third, balance column is ignored.
"""
import re

from .. import Row, Statement
from . import _common as c

OUT_HEAD = re.compile(r'withdrawals?|debits?|subtractions|charges', re.I)
IN_HEAD = re.compile(r'deposits?|credits?|additions', re.I)
BAL_HEAD = re.compile(r'balance', re.I)
DATE_TOKEN = re.compile(rf'^(?:\d{{1,2}}/\d{{1,2}}(?:/\d{{2,4}})?|\d{{4}}-\d{{2}}-\d{{2}})$')
AMOUNT_TOKEN = re.compile(rf'^{c.AMOUNT}$', re.I)


def _lines(words, tol=3):
    rows = []
    for w in sorted(words, key=lambda w: (round(w['top']), w['x0'])):
        if rows and abs(rows[-1][0] - w['top']) <= tol:
            rows[-1][1].append(w)
        else:
            rows.append([w['top'], [w]])
    return [sorted(ws, key=lambda w: w['x0']) for _, ws in rows]


def parse(doc, liability, options):
    text = doc.text
    start, end = c.period(text)
    st = Statement([], 'pdf')
    st.period_start, st.period_end = start, end
    st.opening, st.closing = c.balances(text)
    for page in doc.pages:
        heads = None
        for ws in _lines(page.words):
            words = [w['text'] for w in ws]
            if heads is None or not DATE_TOKEN.match(words[0]):
                found = {}
                for w in ws:
                    for name, rx in (('out', OUT_HEAD), ('in', IN_HEAD), ('bal', BAL_HEAD)):
                        if rx.fullmatch(w['text'].strip(':')):
                            found[name] = (w['x0'] + w['x1']) / 2
                if 'out' in found and 'in' in found:
                    heads = found
                continue
            amounts = [w for w in ws[1:] if AMOUNT_TOKEN.match(w['text'])]
            if not amounts:
                continue
            desc = ' '.join(w['text'] for w in ws[1:] if w not in amounts)
            if re.search(r'balance|total', desc, re.I):
                continue
            try:
                posted = c.date_in_period(words[0], start, end)
            except ValueError:
                continue
            for a in amounts:
                x = (a['x0'] + a['x1']) / 2
                col = min(heads, key=lambda k: abs(heads[k] - x))
                if col == 'bal':
                    continue
                v = abs(c.to_cents(a['text']))
                st.rows.append(Row(posted, v if col == 'out' else -v, desc))
    return st
