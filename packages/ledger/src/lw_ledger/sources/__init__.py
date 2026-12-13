"""Sources: each reads one kind of input into a Statement of Rows. Amounts use the ledger's sign (positive = out)."""
import dataclasses
import datetime as dt
import re


@dataclasses.dataclass
class Row:
    posted: str            # YYYY-MM-DD
    amount: int            # cents, positive = money out
    text: str
    source_id: str = ''    # the feed's id; statement rows get one from their content when stored
    hint: str = ''         # a category the source already gives (manual rows)


@dataclasses.dataclass
class Statement:
    rows: list
    format: str
    period_start: str = None
    period_end: str = None
    opening: int = None    # deposit accounts: the balance; liabilities: what's owed (positive)
    closing: int = None
    notes: list = dataclasses.field(default_factory=list)

    def fill_period(self):
        if self.rows:
            self.period_start = self.period_start or min(r.posted for r in self.rows)
            self.period_end = self.period_end or max(r.posted for r in self.rows)
        return self


DATE_FORMATS = ('%Y-%m-%d', '%m/%d/%Y', '%m/%d/%y', '%d/%m/%Y', '%Y/%m/%d', '%b %d, %Y', '%d %b %Y', '%B %d, %Y', '%Y%m%d')


def parse_date(s, fmt=None):
    s = str(s).strip()
    if fmt:
        return dt.datetime.strptime(s, fmt).date().isoformat()
    for f in DATE_FORMATS:
        try:
            return dt.datetime.strptime(s, f).date().isoformat()
        except ValueError:
            pass
    m = re.match(r'^(\d{4})-(\d{2})-(\d{2})', s)
    if m:
        return '-'.join(m.groups())
    raise ValueError(f'not a date: {s!r}')
