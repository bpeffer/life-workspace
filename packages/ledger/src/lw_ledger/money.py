"""Money is integer cents. In the ledger a positive amount is money out of an account, negative is money in."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def to_cents(value):
    """'1,234.56', '$-12.00', '(12.00)', '12.00-', '−5', 40 -> cents. Raises ValueError on anything else."""
    if isinstance(value, int):
        return value * 100
    if isinstance(value, float):
        value = repr(value)
    s = str(value).strip().replace('$', '').replace(',', '').replace(' ', '').replace('−', '-')
    neg = False
    if s.startswith('(') and s.endswith(')'):
        neg, s = True, s[1:-1]
    if s.endswith('-'):
        neg, s = True, s[:-1]
    for suffix, sign in (('CR', True), ('DR', False)):
        if s.upper().endswith(suffix):
            neg, s = neg or sign, s[:-2]
    try:
        cents = int((Decimal(s) * 100).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
    except InvalidOperation:
        raise ValueError(f'not an amount: {value!r}') from None
    return -cents if neg else cents


def fmt(cents, whole=False):
    """1234567 -> '$12,345.67'; whole=True -> '$12,346'. Negative -> '−$5.00'."""
    sign = '−' if cents < 0 else ''
    c = abs(cents)
    if whole:
        return f'{sign}${(c + 50) // 100:,}'
    return f'{sign}${c // 100:,}.{c % 100:02d}'


def plain(cents):
    """For CSVs: -1234 -> '-12.34'."""
    sign = '-' if cents < 0 else ''
    c = abs(cents)
    return f'{sign}{c // 100}.{c % 100:02d}'
