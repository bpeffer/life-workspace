"""Helpers the PDF parsers share: dates without years, amounts, the period, opening and closing balances."""
import datetime as dt
import re

from ...money import to_cents
from .. import parse_date

MONTHS = 'jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec'
DATE = rf'(?:\d{{1,2}}/\d{{1,2}}(?:/\d{{2,4}})?|(?:{MONTHS})[a-z]*\.? \d{{1,2}}(?:,? \d{{4}})?|\d{{4}}-\d{{2}}-\d{{2}})'
AMOUNT = r'(?:-|−)?\(?\$?\d{1,3}(?:,\d{3})*\.\d{2}\)?(?:\s?(?:CR|DR)\b|-)?'
FULL_DATE = rf'(?:\d{{1,2}}/\d{{1,2}}/\d{{2,4}}|(?:{MONTHS})[a-z]*\.? \d{{1,2}},? \d{{4}}|\d{{4}}-\d{{2}}-\d{{2}})'

OPENING = re.compile(rf'(?:opening|beginning|previous|starting|prior) balance[^\d\n$(−-]*({AMOUNT})', re.I)
CLOSING = re.compile(rf'(?:closing|ending|new) balance[^\d\n$(−-]*({AMOUNT})', re.I)
PERIOD = re.compile(rf'({FULL_DATE})\s*(?:-|–|—|to|through|thru)\s*({FULL_DATE})', re.I)
IN_WORDS = re.compile(r'payments?|credits?|deposits?|refunds?|additions|money in', re.I)
OUT_WORDS = re.compile(r'purchases?|charges?|withdrawals?|debits?|fees|subtractions|checks paid|money out|interest charged', re.I)


def period(text):
    m = PERIOD.search(text)
    if not m:
        return None, None
    return parse_date(_norm(m.group(1))), parse_date(_norm(m.group(2)))


def balances(text):
    o, c = OPENING.search(text), CLOSING.search(text)
    return (to_cents(o.group(1)) if o else None), (to_cents(c.group(1)) if c else None)


def _norm(s):
    s = re.sub(r'\.', '', s.strip())
    s = re.sub(r'\s+', ' ', s)
    m = re.match(rf'^({MONTHS})[a-z]* (\d{{1,2}}),? (\d{{4}})$', s, re.I)
    if m:
        return f'{m.group(1)[:3].title()} {int(m.group(2)):02d}, {m.group(3)}'
    return s


def date_in_period(token, start, end):
    """'11/03' or 'Nov 3' -> an ISO date inside (or nearest to) the statement period."""
    token = _norm(token)
    try:
        return parse_date(token)
    except ValueError:
        pass
    end_d = dt.date.fromisoformat(end) if end else dt.date.today()
    m = re.match(r'^(\d{1,2})/(\d{1,2})$', token)
    if m:
        mo, d = int(m.group(1)), int(m.group(2))
    else:
        m = re.match(rf'^({MONTHS})[a-z]* (\d{{1,2}})$', token, re.I)
        if not m:
            raise ValueError(f'not a date: {token!r}')
        mo = dt.datetime.strptime(m.group(1)[:3].title(), '%b').month
        d = int(m.group(2))
    year = end_d.year if mo <= end_d.month else end_d.year - 1
    return dt.date(year, mo, d).isoformat()


def signed(amount_text, section_sign, default_out_positive):
    """The ledger amount (positive = out). An explicit sign wins; then the section; then the account's default."""
    v = to_cents(amount_text)
    explicit = bool(re.search(r'^[-−(]|-$|CR$', amount_text.strip()))
    if explicit:
        return v if default_out_positive else -v
    if section_sign is not None:
        return abs(v) * section_sign
    return v if default_out_positive else -v


def section_of(line):
    """+1 for a money-out heading, -1 for money-in, None otherwise. A heading is a short line without an amount."""
    if re.search(AMOUNT, line) or len(line) > 60:
        return None
    if OUT_WORDS.search(line):
        return 1
    if IN_WORDS.search(line):
        return -1
    return None


def default_out_positive(liability, options):
    sign = options.get('sign')
    if sign:
        return sign == 'out_positive'
    return liability
