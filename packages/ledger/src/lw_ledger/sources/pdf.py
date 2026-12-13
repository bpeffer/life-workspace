"""PDF statements: text and tables out of the PDF (pdfplumber, the `pdf` extra), then a parser per layout.

Parsers live in `pdf_parsers/`, one module each, chosen per account in settings (`accounts[].pdf.parser`):

- `generic`: one transaction per text line (date, description, amount, maybe a running balance). Section headings
  such as "Payments and credits" or "Withdrawals" set the sign when amounts don't carry one.
- `table`: the tables pdfplumber finds, for statements drawn as ruled tables.
- `two_column`: withdrawals and deposits in separate columns, told apart by where they sit on the page.

All three read the statement period and the opening and closing balances from the text when it states them, so the
statement can be tied. A bank whose layout none of them reads gets its own module (copy `generic.py`, keep the
`parse(doc, liability, options)` signature, and add a test with a made-up statement in the same layout).
"""
import importlib
import pkgutil


class Page:
    def __init__(self, text, words=(), tables=()):
        self.text, self.words, self.tables = text, list(words), list(tables)


class Doc:
    def __init__(self, pages):
        self.pages = pages

    @property
    def text(self):
        return '\n'.join(p.text for p in self.pages)


def load(path):
    try:
        import pdfplumber
    except ImportError:
        raise SystemExit('PDF statements need pdfplumber: reinstall with the pdf extra (lw-ledger[pdf])') from None
    pages = []
    with pdfplumber.open(path) as pdf:
        for p in pdf.pages:
            pages.append(Page(p.extract_text() or '', p.extract_words(keep_blank_chars=False, use_text_flow=False) or [],
                              p.extract_tables() or []))
    return Doc(pages)


def parsers():
    from . import pdf_parsers
    return sorted(m.name for m in pkgutil.iter_modules(pdf_parsers.__path__) if not m.name.startswith('_'))


def read(path, liability=False, options=None, doc=None):
    options = dict(options or {})
    name = options.get('parser', 'generic')
    if name not in parsers():
        raise ValueError(f'no PDF parser called {name!r} (have: {", ".join(parsers())})')
    mod = importlib.import_module(f'.pdf_parsers.{name}', __package__)
    st = mod.parse(doc or load(path), liability, options)
    st.format = f'pdf:{name}'
    return st.fill_period()
