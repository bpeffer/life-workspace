"""Secrets in the operating system's keychain, never in a file: macOS Keychain (`security`), the Secret Service on
Linux (`secret-tool`), or the `keyring` package wherever it's installed (Windows Credential Manager and others)."""
import shutil
import subprocess
import sys


class KeychainError(Exception):
    pass


def _keyring():
    try:
        import keyring
        return keyring
    except ImportError:
        return None


def get(service, account):
    if sys.platform == 'darwin' and shutil.which('security'):
        r = subprocess.run(['security', 'find-generic-password', '-s', service, '-a', account, '-w'], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else None
    if shutil.which('secret-tool'):
        r = subprocess.run(['secret-tool', 'lookup', 'service', service, 'account', account], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None
    kr = _keyring()
    if kr:
        return kr.get_password(service, account)
    raise KeychainError('no keychain found: install the keyring package (pip install keyring)')


def put(service, account, secret):
    if sys.platform == 'darwin' and shutil.which('security'):
        # -U updates an existing item. The secret goes in as an argument to a local process and is never logged.
        r = subprocess.run(['security', 'add-generic-password', '-U', '-s', service, '-a', account, '-w', secret], capture_output=True, text=True)
        if r.returncode:
            raise KeychainError(r.stderr.strip() or 'security add-generic-password failed')
        return
    if shutil.which('secret-tool'):
        r = subprocess.run(['secret-tool', 'store', '--label', f'{service} {account}', 'service', service, 'account', account],
                           input=secret, capture_output=True, text=True)
        if r.returncode:
            raise KeychainError(r.stderr.strip() or 'secret-tool store failed')
        return
    kr = _keyring()
    if kr:
        kr.set_password(service, account, secret)
        return
    raise KeychainError('no keychain found: install the keyring package (pip install keyring)')
