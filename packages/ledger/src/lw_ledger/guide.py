"""The rules page in the person's wiki: the budget lines the ledger categorizes against.

It reads two parts of the page and ignores the rest (that's for people and agents):

    ## Budget lines

    | Line | Group | Monthly target | Matches |
    |---|---|---|---|
    | Groceries | everyday | $600 | grocer, market, food co-op |
    | Rent | bills | $1,800 | property mgmt |

    ## Mixed merchants

    - Big-box store
    - Online marketplace

Group is free text; `personal` marks spending that belongs to one person (a joint-account charge on a personal line asks
"Whose was this?"), `one-time` lines sit outside the monthly total, and `income` lines hold money coming in. Matches are
comma-separated words found in the transaction text (case doesn't matter). A mixed merchant never gets a learned rule,
and a big charge there asks which line it belongs to.
"""
import re

from .money import to_cents


class Line:
    def __init__(self, name, group, target, matches, order):
        self.name, self.group, self.target, self.matches, self.order = name, group, target, matches, order

    @property
    def personal(self):
        return self.group == 'personal'

    @property
    def one_time(self):
        return self.group in ('one-time', 'one time', 'onetime')

    @property
    def income(self):
        return self.group == 'income'

    def __repr__(self):
        return f'Line({self.name!r}, {self.group!r}, {self.target})'


class Guide:
    def __init__(self, lines, mixed):
        self.lines = lines
        self.by_name = {l.name.lower(): l for l in lines}
        self.mixed = [m.lower() for m in mixed]

    def line(self, name):
        """Exact name, or a unique start ("Dining" for "Dining out")."""
        if not name:
            return None
        n = name.strip().lower()
        if n in self.by_name:
            return self.by_name[n]
        hits = [l for l in self.lines if l.name.lower().startswith(n)]
        return hits[0] if len(hits) == 1 else None

    def match(self, text):
        t = text.lower()
        for l in self.lines:
            for m in l.matches:
                if m and m in t:
                    return l
        return None

    def is_mixed(self, text):
        t = text.lower()
        return any(m and m in t for m in self.mixed)

    @property
    def monthly_target(self):
        return sum(l.target or 0 for l in self.lines if not l.one_time and not l.income)


def _section(text, title):
    m = re.search(rf'^##\s+{re.escape(title)}\s*$(.*?)(?=^##\s|\Z)', text, re.M | re.S | re.I)
    return m.group(1) if m else ''


def _cells(row):
    return [c.strip() for c in row.strip().strip('|').split('|')]


def parse(text):
    body = _section(text, 'Budget lines')
    rows = [l for l in body.splitlines() if l.strip().startswith('|')]
    if len(rows) < 2:
        raise ValueError('the rules page has no "## Budget lines" table')
    head = [h.lower() for h in _cells(rows[0])]

    def col(*names):
        for n in names:
            for i, h in enumerate(head):
                if h.startswith(n):
                    return i
        return None

    ci, cg, ct, cm = col('line'), col('group'), col('monthly target', 'target'), col('matches', 'match')
    if ci is None:
        raise ValueError('the Budget lines table needs a Line column')
    lines = []
    for i, r in enumerate(rows[2:]):
        c = _cells(r)
        name = c[ci] if ci < len(c) else ''
        if not name:
            continue
        group = (c[cg].lower() if cg is not None and cg < len(c) else '') or 'everyday'
        raw_t = c[ct] if ct is not None and ct < len(c) else ''
        target = None
        if re.search(r'\d', raw_t):
            target = to_cents(re.sub(r'[^\d.,\-]', '', raw_t))
        matches = [m.strip().lower() for m in (c[cm] if cm is not None and cm < len(c) else '').split(',') if m.strip()]
        lines.append(Line(name, group, target, matches, i))
    mixed = [re.sub(r'^[-*]\s+', '', l).strip() for l in _section(text, 'Mixed merchants').splitlines()
             if re.match(r'^\s*[-*]\s+\S', l)]
    return Guide(lines, mixed)


def load(path):
    return parse(open(path, encoding='utf-8').read())
