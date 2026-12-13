"""lw-ledger: the household-ledger add-on's command line. Run it inside the workspace (or set LW_WORKSPACE)."""
import argparse
import getpass
import json
import pathlib
import sys

from . import __version__, answers, config, db, feed, guide as guide_mod, imports, ledger, run, wiki
from .sources import csvfile, pdf


def _ctx(args):
    settings = config.load(args.workspace)
    con = db.connect(settings.db_path)
    db.sync_accounts(con, settings)
    return settings, con


def main(argv=None):
    ap = argparse.ArgumentParser(prog='lw-ledger', description=__doc__)
    ap.add_argument('--version', action='version', version=__version__)
    ap.add_argument('--workspace', help='the workspace folder (default: found from here, or LW_WORKSPACE)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('init', help='check settings and the rules page, create the database')
    sub.add_parser('status', help='where things stand, as JSON')
    f = sub.add_parser('feed', help='the bank feed').add_subparsers(dest='feed_cmd', required=True)
    f.add_parser('connect', help='claim a SimpleFIN setup token (read from the prompt) into the keychain')
    f.add_parser('accounts', help='list the accounts the feed sees, numbered (shown here only)')
    fm = f.add_parser('map', help='map a feed account (its number from `feed accounts`) to a nickname')
    fm.add_argument('number')
    fm.add_argument('nickname')
    p = sub.add_parser('pull', help='pull from the bank feed now')
    p.add_argument('--dry-run', action='store_true')
    i = sub.add_parser('import', help='import a statement file (CSV, OFX/QFX, PDF) for one account')
    i.add_argument('file')
    i.add_argument('--account', required=True)
    g = sub.add_parser('guess-mapping', help='print a first guess at a CSV export\'s column mapping')
    g.add_argument('file')
    sub.add_parser('parsers', help='list the PDF statement parsers')
    a = sub.add_parser('answers', help='apply the answers inbox now')
    a.add_argument('--dry-run', action='store_true', help='say what each new row would do; change nothing')
    s = sub.add_parser('suggest', help='list merchants that need a suggested line, or record "Merchant=Line" suggestions')
    s.add_argument('pairs', nargs='*')
    s.add_argument('--by', default='agent')
    sub.add_parser('wiki', help='rebuild and write the Budget section (no pull, no inbox)')
    d = sub.add_parser('daily', help='the regular run')
    d.add_argument('--no-pull', action='store_true')
    d.add_argument('--no-publish', action='store_true')
    d.add_argument('--commit', action='store_true', help='commit the Budget section and the answers inbox')
    d.add_argument('--push', action='store_true', help='with --commit: pull --rebase, then push')
    b = sub.add_parser('backup', help='copy the database (outside any repo or synced folder)')
    b.add_argument('dest')
    args = ap.parse_args(argv)
    try:
        return _run(args)
    except (config.ConfigError, ValueError, wiki.PrivacyError, feed.simplefin.FeedError) as e:
        print(f'lw-ledger: {e}', file=sys.stderr)
        return 1


def _run(args):
    if args.cmd == 'guess-mapping':
        import csv
        header = next(csv.reader(open(args.file, encoding='utf-8-sig')))
        print(json.dumps(csvfile.guess_mapping(header), indent=2))
        return 0
    if args.cmd == 'parsers':
        print('\n'.join(pdf.parsers()))
        return 0
    settings, con = _ctx(args)
    if args.cmd == 'init':
        g = guide_mod.load(settings.rules_page)
        print(json.dumps({'database': str(settings.db_path), 'accounts': [a['nickname'] for a in settings.accounts],
                          'lines': [l.name for l in g.lines], 'monthly_target': g.monthly_target / 100,
                          'budget_dir': str(settings.budget_dir), 'upload_inbox': str(settings.upload_inbox or '')}, indent=2))
        return 0
    if args.cmd == 'status':
        n = con.execute('SELECT COUNT(*), MAX(posted) FROM txn WHERE duplicate_of IS NULL').fetchone()
        last = con.execute('SELECT at, status FROM pull ORDER BY id DESC LIMIT 1').fetchone()
        print(json.dumps({'transactions': n[0], 'through': n[1], 'open_questions': len(ledger.current_questions(con)),
                          'last_pull': dict(last) if last else None, 'waiting_in_inbox': imports.waiting(con),
                          'months_closed': [r[0] for r in con.execute("SELECT month FROM month WHERE state = 'closed'")]}, indent=2))
        return 0
    if args.cmd == 'feed':
        if args.feed_cmd == 'connect':
            token = getpass.getpass('SimpleFIN setup token (input hidden): ')
            feed.connect(settings, token)
            print('connected; the access URL is in the keychain. Next: lw-ledger feed accounts')
        elif args.feed_cmd == 'accounts':
            for a in feed.list_accounts(con, settings):
                print(f'{a["n"]:>3}  {a["org"]} · {a["name"]}' + (f'  -> {a["nickname"]}' if a['nickname'] else ''))
        else:
            print(f'mapped to {feed.map_account(con, settings, args.number, args.nickname)}')
        return 0
    if args.cmd == 'pull':
        print(json.dumps(feed.pull(con, settings, dry_run=args.dry_run), indent=2))
        return 0
    if args.cmd == 'import':
        print(json.dumps(imports.import_file(con, settings, args.file, args.account), indent=2))
        return 0
    if args.cmd == 'answers':
        g = guide_mod.load(settings.rules_page)
        run.refresh(con, settings, g, None)
        import datetime as dt
        out = answers.process(con, settings, g, settings.answers, dt.date.today().isoformat(), dry_run=args.dry_run)
        print(json.dumps(out, indent=2))
        return 0
    if args.cmd == 'suggest':
        if not args.pairs:
            g = guide_mod.load(settings.rules_page)
            run.refresh(con, settings, g, None)
            print(json.dumps({'new_merchants': ledger.new_merchants(con, settings), 'lines': [l.name for l in g.lines]}, indent=2))
            return 0
        pairs = [tuple(x.rsplit('=', 1)) for x in args.pairs]
        print(json.dumps(run.suggest(con, settings, pairs, args.by)))
        return 0
    if args.cmd == 'wiki':
        out = run.daily(settings, con, pull=False)
        print(json.dumps({'changed': out.get('wiki_changed', []), 'questions': out['questions']}))
        return 0
    if args.cmd == 'daily':
        try:
            out = run.daily(settings, con, pull=not args.no_pull, publish=not args.no_publish)
        except wiki.PrivacyError as e:
            print(json.dumps({'error': f'nothing published: {e}'}))
            return 1
        db.snapshot(con, settings.db_path)
        if args.commit and not args.no_publish:
            out['committed'] = run.commit(settings, out, push=args.push)
        print(json.dumps(out))
        return 0
    if args.cmd == 'backup':
        print(db.backup(con, args.dest))
        return 0
    return 2


if __name__ == '__main__':
    sys.exit(main())
