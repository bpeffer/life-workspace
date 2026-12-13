"""One transaction per text line: DATE [DATE] DESCRIPTION AMOUNT [BALANCE]."""
import re

from .. import Row, Statement
from . import _common as c

LINE = re.compile(rf'^({c.DATE})\s+(?:{c.DATE}\s+)?(.+?)\s+({c.AMOUNT})(?:\s+({c.AMOUNT}))?\s*$', re.I)
SKIP = re.compile(r'balance|total|subtotal|page \d', re.I)


def parse(doc, liability, options):
    text = doc.text
    start, end = c.period(text)
    st = Statement([], 'pdf')
    st.period_start, st.period_end = start, end
    st.opening, st.closing = c.balances(text)
    out_pos = c.default_out_positive(liability, options)
    section = None
    for line in text.splitlines():
        line = ' '.join(line.split())
        s = c.section_of(line)
        if s is not None:
            section = s
            continue
        m = LINE.match(line)
        if not m or SKIP.search(m.group(2)):
            continue
        try:
            posted = c.date_in_period(m.group(1), start, end)
        except ValueError:
            continue
        st.rows.append(Row(posted, c.signed(m.group(3), section, out_pos), m.group(2)))
    return st
