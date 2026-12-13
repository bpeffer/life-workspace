"""Settings and paths.

The person's choices live in their workspace: `projects/household-ledger/settings.json` (accounts by nickname, sources,
where the Budget section goes, how much detail it shows) and the rules page it names (budget lines and targets). The
database lives on this machine only, outside any git repository and any cloud-synced folder.
"""
import json
import os
import pathlib
import sys

SETTINGS = 'projects/household-ledger/settings.json'
LIABILITIES = {'card', 'loan', 'line_of_credit'}
ACCOUNT_TYPES = {'checking', 'savings', 'card', 'loan', 'line_of_credit', 'cash', 'other'}
SOURCES = {'feed', 'statements', 'manual'}
# Folder names cloud-sync clients use. Nothing that holds the database or a snapshot may sit under one.
SYNCED = ('/Library/CloudStorage/', '/Mobile Documents/', '/Dropbox/', '/OneDrive', '/Google Drive/', '/My Drive/',
          '/iCloud Drive/', '/Box/', '/pCloud Drive/', '/Nextcloud/', '/Syncthing/', '/Sync/')


class ConfigError(Exception):
    pass


def data_home():
    """Where the database goes by default: the platform's per-user application data folder."""
    if os.environ.get('LW_LEDGER_HOME'):
        return pathlib.Path(os.environ['LW_LEDGER_HOME']).expanduser()
    if sys.platform == 'darwin':
        return pathlib.Path.home() / 'Library' / 'Application Support' / 'lw-ledger'
    if os.name == 'nt':
        return pathlib.Path(os.environ.get('LOCALAPPDATA', pathlib.Path.home())) / 'lw-ledger'
    return pathlib.Path(os.environ.get('XDG_DATA_HOME', pathlib.Path.home() / '.local' / 'share')) / 'lw-ledger'


def in_git_repo(path):
    p = pathlib.Path(path).resolve()
    for d in [p, *p.parents]:
        if (d / '.git').exists():
            return True
    return False


def check_private(path, what='the database'):
    """Refuse a git working tree or a cloud-synced folder for anything holding the database or its snapshots."""
    real = str(pathlib.Path(path).expanduser().resolve())
    probe = real.replace('\\', '/') + '/'
    for marker in SYNCED:
        if marker in probe:
            raise ConfigError(f'{what} must be outside cloud-synced folders ({marker.strip("/")}): {path}')
    if in_git_repo(pathlib.Path(real).parent if pathlib.Path(real).suffix else real):
        raise ConfigError(f'{what} must be outside any git repository: {path}')


def find_workspace(start=None):
    """The workspace root: LW_WORKSPACE, or the nearest folder up from `start` that has the settings file."""
    if os.environ.get('LW_WORKSPACE'):
        return pathlib.Path(os.environ['LW_WORKSPACE']).expanduser().resolve()
    p = pathlib.Path(start or os.getcwd()).resolve()
    for d in [p, *p.parents]:
        if (d / SETTINGS).exists():
            return d
    raise ConfigError(f'no {SETTINGS} here or above; run inside the workspace or set LW_WORKSPACE')


def _slug(s):
    return ''.join(c if c.isalnum() else '-' for c in s.lower()).strip('-').replace('--', '-')


class Settings:
    def __init__(self, workspace, data):
        self.workspace = pathlib.Path(workspace)
        self.data = data
        self.people = list(data.get('people') or [])
        self.wiki_detail = data.get('wiki_detail', 'totals')
        if self.wiki_detail not in ('totals', 'transactions'):
            raise ConfigError('wiki_detail is "totals" or "transactions"')
        self.question_floor = int(data.get('question_floor', 25))
        self.mixed_floor = int(data.get('mixed_floor', 75))
        self.transfer_days = int(data.get('transfer_days', 4))
        self.accounts = []
        seen = set()
        for a in data.get('accounts', []):
            a = dict(a)
            if not a.get('nickname'):
                raise ConfigError('every account needs a nickname')
            if any(ch.isdigit() for ch in a['nickname']) and sum(ch.isdigit() for ch in a['nickname']) >= 4:
                raise ConfigError(f'nicknames never hold account numbers: {a["nickname"]!r}')
            a.setdefault('type', 'checking')
            if a['type'] not in ACCOUNT_TYPES:
                raise ConfigError(f'{a["nickname"]}: type is one of {sorted(ACCOUNT_TYPES)}')
            a.setdefault('owner', 'joint')
            a.setdefault('source', 'statements')
            if a['source'] not in SOURCES:
                raise ConfigError(f'{a["nickname"]}: source is one of {sorted(SOURCES)}')
            a.setdefault('in_budget', True)
            a['slug'] = _slug(a['nickname'])
            if a['slug'] in seen:
                raise ConfigError(f'two accounts share the nickname {a["nickname"]!r}')
            seen.add(a['slug'])
            self.accounts.append(a)

    # paths in the workspace
    def ws(self, key, default):
        return self.workspace / self.data.get(key, default)

    @property
    def rules_page(self):
        return self.ws('rules_page', f'wiki/{self.data.get("section", "money")}/household-ledger-rules.md')

    @property
    def budget_dir(self):
        return self.ws('budget_dir', f'wiki/{self.data.get("section", "money")}/budget')

    @property
    def answers(self):
        return self.ws('answers', 'projects/household-ledger/answers.csv')

    @property
    def manual(self):
        return self.ws('manual', 'projects/household-ledger/manual.csv')

    @property
    def upload_inbox(self):
        p = self.data.get('upload_inbox')
        return pathlib.Path(p).expanduser() if p else None

    @property
    def feed(self):
        return self.data.get('bank_feed', 'off')

    @property
    def keychain_service(self):
        return self.data.get('keychain_service', 'lw-ledger')

    @property
    def db_path(self):
        p = self.data.get('database')
        return pathlib.Path(p).expanduser() if p else data_home() / 'ledger.sqlite3'

    def account(self, name):
        """By nickname or slug, case-insensitive."""
        key = _slug(name)
        for a in self.accounts:
            if a['slug'] == key:
                return a
        raise ConfigError(f'no account called {name!r} in settings (accounts: {", ".join(a["nickname"] for a in self.accounts)})')

    def liability(self, nickname):
        return self.account(nickname)['type'] in LIABILITIES


def load(workspace=None):
    ws = pathlib.Path(workspace).expanduser().resolve() if workspace else find_workspace()
    f = ws / SETTINGS
    if not f.exists():
        raise ConfigError(f'missing {f}')
    return Settings(ws, json.loads(f.read_text(encoding='utf-8')))
