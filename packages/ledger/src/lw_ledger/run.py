"""The regular run: pull, manual rows, upload inbox, answers, the pipeline, the Budget section, a snapshot.

`daily()` returns a summary dict; the CLI prints it as JSON on its last line for whatever scheduled it.
"""
import datetime as dt
import subprocess

from . import answers, db, feed, guide as guide_mod, imports, ledger, store, wiki
from .sources import manual


def refresh(con, settings, guide, today):
    ledger.rebuild(con, settings, guide)
    return ledger.sync_questions(con, settings, guide)


def daily(settings, con=None, today=None, pull=True, publish=True, opener=None):
    today = today or dt.date.today().isoformat()
    con = con or db.connect(settings.db_path)
    db.sync_accounts(con, settings)
    guide = guide_mod.load(settings.rules_page)
    out = {'today': today}
    if pull and settings.feed == 'simplefin':
        out['pull'] = feed.pull(con, settings, dt.date.fromisoformat(today), opener=opener)
    by_account, notes = manual.read(settings.manual)
    notes += store.sync_manual(con, settings, by_account)
    out['manual_notes'] = notes
    out['inbox'] = imports.scan_inbox(con, settings, today)
    store.check_statements(con)
    refresh(con, settings, guide, today)
    out['answers'] = answers.process(con, settings, guide, settings.answers, today, only='txn')
    refresh(con, settings, guide, today)
    out['answers'] += answers.process(con, settings, guide, settings.answers, today, only='month')
    wiki.finalize_closing(con, settings, guide)
    qs = refresh(con, settings, guide, today)
    out['questions'] = len(qs)
    out['suggest'] = ledger.new_merchants(con, settings)
    if publish:
        files = wiki.build(con, settings, guide, today)
        wiki.check(files, con)
        out['wiki_changed'] = wiki.write(settings, files)
    out['statements'] = {s['status']: s['n'] for s in con.execute('SELECT status, COUNT(*) AS n FROM statement GROUP BY status')}
    return out


def suggest(con, settings, pairs, by='agent'):
    """Record suggested lines for never-seen merchants: [("Merchant", "Line")]. -> what was recorded."""
    from . import merchants
    guide = guide_mod.load(settings.rules_page)
    done = []
    for merchant, line in pairs:
        gl = guide.line(line)
        if not gl:
            raise ValueError(f'no line called {line!r} on the rules page')
        key = merchants.key(merchant)
        con.execute('UPDATE suggestion SET active = 0 WHERE merchant_key = ?', (key,))
        con.execute('INSERT INTO suggestion (merchant_key, line, by, at) VALUES (?, ?, ?, ?)', (key, gl.name, by, db.now()))
        done.append((merchant, gl.name))
    con.commit()
    return done


def commit(settings, summary, push=False):
    """Commit only the Budget section and the answers inbox; leave everything else in the checkout alone."""
    ws = str(settings.workspace)
    paths = [str(settings.budget_dir.relative_to(settings.workspace)), str(settings.answers.relative_to(settings.workspace))]
    subprocess.run(['git', '-C', ws, 'add', '-A', '--', *paths], check=True)
    if subprocess.run(['git', '-C', ws, 'diff', '--cached', '--quiet', '--', *paths]).returncode == 0:
        return False
    msg = f'household-ledger: refresh, {summary.get("questions", 0)} open questions'
    subprocess.run(['git', '-C', ws, 'commit', '-q', '-m', msg, '--', *paths], check=True)
    if push:
        subprocess.run(['git', '-C', ws, 'pull', '-q', '--rebase', '--autostash'], check=True)
        subprocess.run(['git', '-C', ws, 'push', '-q'], check=True)
    return True
