"""OFX and QFX downloads (the SGML 1.x form and the XML 2.x form). Reads each STMTTRN and the ledger balance.

OFX gives the closing balance (LEDGERBAL) but no opening one, so the tie uses the account's previous statement.
Account ids in the file are never stored.
"""
import re

from ..money import to_cents
from . import Row, Statement


def _tag(block, name):
    m = re.search(rf'<{name}>\s*([^<\r\n]*)', block, re.I)
    return m.group(1).strip() if m else ''


def _date(v):
    return f'{v[:4]}-{v[4:6]}-{v[6:8]}' if len(v) >= 8 and v[:8].isdigit() else None


def read(path, liability=False):
    text = open(path, 'rb').read().decode('utf-8', 'replace')
    if '<OFX>' not in text.upper():
        raise ValueError('not an OFX file')
    rows = []
    for block in re.findall(r'<STMTTRN>(.*?)(?=<STMTTRN>|</BANKTRANLIST>|</STMTTRN>)', text, re.S | re.I):
        posted = _date(_tag(block, 'DTPOSTED'))
        amt = _tag(block, 'TRNAMT')
        if not posted or not amt:
            continue
        desc = ' '.join(x for x in (_tag(block, 'NAME'), _tag(block, 'MEMO')) if x) or 'No description'
        rows.append(Row(posted, -to_cents(amt), desc, source_id=_tag(block, 'FITID')))
    st = Statement(rows, 'ofx')
    lb = re.search(r'<LEDGERBAL>(.*?)(?:</LEDGERBAL>|<AVAILBAL>|</STMTRS>|</CCSTMTRS>)', text, re.S | re.I)
    if lb and _tag(lb.group(1), 'BALAMT'):
        bal = to_cents(_tag(lb.group(1), 'BALAMT'))
        st.closing = -bal if liability and bal <= 0 else bal
    st.period_start = _date(_tag(text, 'DTSTART'))
    st.period_end = _date(_tag(text, 'DTEND'))
    return st.fill_period()
