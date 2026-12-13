"""Importing a statement file for one account, and the upload inbox that does it for files the household drops in.

The upload inbox is a folder (usually in the workspace's working-files folder). Put each file in a subfolder named
for the account's nickname (`Joint checking/`), or put the nickname in the file name. Imported files move to
`imported/<year>/` inside the inbox; a file the run can't use stays where it is and is listed on the Questions page.
"""
import hashlib
import pathlib
import shutil

from . import db, store
from .sources import csvfile, ofx, pdf

SKIP_DIRS = {'imported'}
KINDS = {'.csv': 'csv', '.ofx': 'ofx', '.qfx': 'ofx', '.pdf': 'pdf'}


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def read_statement(path, account, liability):
    kind = KINDS.get(pathlib.Path(path).suffix.lower())
    if kind == 'csv':
        mapping = account.get('csv')
        if not mapping:
            raise ValueError('no CSV column mapping for this account yet; set it with lw-ledger guess-mapping')
        return csvfile.read(path, mapping, liability)
    if kind == 'ofx':
        return ofx.read(path, liability)
    if kind == 'pdf':
        return pdf.read(path, liability, account.get('pdf'))
    raise ValueError(f'not a statement format this reads ({", ".join(KINDS)})')


def import_file(con, settings, path, nickname):
    """-> dict with what happened. Raises ValueError when the file can't be used."""
    a = settings.account(nickname)
    digest = sha(path)
    acc = db.account_id(con, a['slug'])
    if con.execute('SELECT 1 FROM statement WHERE account_id = ? AND sha = ?', (acc, digest)).fetchone():
        raise ValueError('this file was already imported')
    st = read_statement(path, a, settings.liability(nickname))
    if not st.rows:
        raise ValueError('no transactions found in it' + (f' ({"; ".join(st.notes)})' if st.notes else ''))
    if st.period_start and st.period_end:
        clash = con.execute('SELECT file FROM statement WHERE account_id = ? AND period_start = ? AND period_end = ?',
                            (acc, st.period_start, st.period_end)).fetchone()
        if clash:
            raise ValueError(f'a statement for the same dates is already in ({clash["file"]})')
    name = pathlib.Path(path).name
    new, skipped = store.add_rows(con, a['slug'], st.rows, st.format.split(':')[0], name)
    s = store.record_statement(con, a['slug'], st, name, digest)
    store.log(con, st.format, name, len(st.rows), len(new), skipped, st.notes)
    return {'file': name, 'account': a['nickname'], 'rows': len(st.rows), 'new': len(new), 'skipped': skipped,
            'period': [st.period_start, st.period_end], 'tie': s['status'], 'notes': st.notes}


def _account_for(settings, path, inbox):
    rel = pathlib.Path(path).relative_to(inbox)
    if len(rel.parts) > 1:
        try:
            return settings.account(rel.parts[0])['nickname']
        except Exception:
            pass
    low = rel.name.lower().replace('_', '-').replace(' ', '-')
    hits = [a for a in settings.accounts if a['slug'] in low]
    if len(hits) == 1:
        return hits[0]['nickname']
    return None


def scan_inbox(con, settings, today):
    inbox = settings.upload_inbox
    results = []
    if not inbox or not inbox.exists():
        return results
    for path in sorted(p for p in inbox.rglob('*') if p.is_file()):
        rel = path.relative_to(inbox)
        if rel.parts[0] in SKIP_DIRS or any(part.startswith('.') for part in rel.parts):
            continue
        digest = sha(path)
        nick = _account_for(settings, path, inbox)
        try:
            if not nick:
                raise ValueError('which account? Put it in a folder named for the account, or put the nickname in the file name')
            r = import_file(con, settings, path, nick)
            dest = inbox / 'imported' / today[:4] / path.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.exists():
                dest = dest.with_name(f'{dest.stem}-{digest[:6]}{dest.suffix}')
            shutil.move(str(path), str(dest))
            r['moved_to'] = str(dest.relative_to(inbox))
            status, reason = 'imported', None
        except (ValueError, KeyError) as e:
            r = {'file': path.name, 'account': nick, 'refused': str(e)}
            status, reason = 'refused', str(e)
        con.execute('INSERT OR REPLACE INTO inbox_file (sha, name, account, status, reason, moved_to, seen_at) VALUES (?, ?, ?, ?, ?, ?, ?)',
                    (digest, path.name, nick, status, reason, r.get('moved_to'), db.now()))
        con.commit()
        results.append(r)
    return results


def waiting(con):
    """Files the last runs refused that are still in the inbox."""
    return [dict(r) for r in con.execute("SELECT name, account, reason, seen_at FROM inbox_file WHERE status = 'refused' ORDER BY seen_at DESC")]
