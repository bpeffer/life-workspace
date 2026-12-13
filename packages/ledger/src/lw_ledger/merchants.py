"""Turning a bank's wording into a merchant: a stable key for rules, and a clean name that's safe for the wiki.

Bank text carries card fragments, store numbers, reference codes and cities. The clean name drops every token with a
run of digits, masked digits (XX1234, ****1234), processor prefixes and payment-network noise, so nothing that could
identify an account reaches a page.
"""
import re

PREFIXES = [
    r'POS (?:DEBIT|PURCHASE|WITHDRAWAL)', r'DEBIT CARD (?:PURCHASE|PAYMENT)', r'CHECKCARD', r'CHECK CARD', r'PURCHASE AUTHORIZED ON',
    r'RECURRING (?:PAYMENT|CHARGE)', r'ACH (?:DEBIT|CREDIT|PAYMENT)', r'ONLINE PAYMENT', r'ELECTRONIC (?:PAYMENT|WITHDRAWAL)',
    r'PREAUTHORIZED (?:DEBIT|CREDIT)', r'VISA DDA PUR', r'DBT CRD', r'PAYPAL \* ?', r'SQ \* ?', r'SQU \* ?', r'TST \* ?', r'SP \* ?', r'IN \* ?', r'PY \* ?',
]
_PREFIX = re.compile(r'^(?:' + '|'.join(PREFIXES) + r')\s*', re.I)
_DIGITS = re.compile(r'\S*\d{3,}\S*|\b(?=\w*\d)(?=\w*[A-Za-z])\w{6,}\b|\b\d+\b')
_MASK = re.compile(r'\S*(?:[Xx*•#]{2,})\S*')
_NOISE = re.compile(r'\b(?:REF|TRACE|AUTH|CONF|TXN|PPD|CCD|INDN|CO ID)\b[:#]?', re.I)
_STATE = re.compile(r'\s+(?:[A-Z]{2})$')


def clean(text):
    """'SQ *CORNER BAKERY 4411 PORTLAND OR' -> 'Corner Bakery Portland'."""
    t = ' '.join(str(text).replace('*', ' * ').split())
    for _ in range(2):
        t = _PREFIX.sub('', t)
    t = re.split(r'\s{2,}| - | \| ', t)[0] if re.search(r'\s{2,}| - | \| ', t) else t
    t = _MASK.sub(' ', t)
    t = _DIGITS.sub(' ', t)
    t = _NOISE.sub(' ', t)
    t = re.sub(r'[^\w&\'. ]+', ' ', t)
    t = ' '.join(t.split())
    t = _STATE.sub('', t) if len(t.split()) > 1 else t
    t = t.strip(" .'")
    if not t:
        return 'Other'
    if t.isupper() or t.islower():
        t = ' '.join(w.capitalize() for w in t.lower().split())
    return t[:60]


def key(text):
    """A rule key: the first three words of the clean name, upper-case, letters only."""
    words = re.sub(r'[^A-Za-z& ]+', ' ', clean(text)).upper().split()
    return ' '.join(words[:3]) or 'OTHER'
