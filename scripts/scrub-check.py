#!/usr/bin/env python3
"""Privacy check for this public repo: fails if anything personal might be in it.

Scans every file that would be pushed (tracked and untracked-but-not-ignored), every file version in the git
history, and every commit's author, committer and message, for:

  - generic patterns: email addresses, phone numbers, home-directory and cloud-sync paths, Google Drive and Docs
    IDs, claude.ai artifact links, workers.dev and ts.net hostnames, street addresses, IP addresses, and
    secret-shaped strings;
  - a private denylist (names, places, anything else the maintainer never wants published), kept OUTSIDE this
    repo. Its path comes from `git config lifeworkspace.scrubDenylist` or the SCRUB_DENYLIST environment
    variable: one case-insensitive regex per line, # for comments.

Known-safe matches (example addresses and the like) are listed in .scrub-allow at the repo root, one regex per line;
a match that fully matches any of them is ignored.

Usage: scripts/scrub-check.py   (exit 1 when anything is found; the pre-push hook runs it)
Set SCRUB_NO_DENYLIST=1 to run without a denylist (for contributors who aren't the maintainer).
"""
import os
import re
import subprocess
import sys

ROOT = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip()
# Binary files, third-party lock files, and this check's own pattern lists.
SKIP_PATHS = re.compile(r"(^|/)(package-lock\.json|LICENSE|scrub-check\.py|\.scrub-allow)$|\.(png|jpe?g|gif|ico|webp|pdf|zip|woff2?)$")

GENERIC = {
    "email": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    "phone": r"(?<![\w.])\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?![\w.])",
    "home path": r"/Users/[A-Za-z][\w.-]*|/home/[a-z][\w.-]*|[A-Z]:\\Users\\[\w.-]+",
    "cloud sync path": r"CloudStorage/[\w.-]+|Mobile Documents/com~apple~CloudDocs/[^\s`'\"]+",
    "Google file ID": r"(?:drive|docs)\.google\.com/[\w/]*?(?:folders|d)/[A-Za-z0-9_-]{15,}",
    "artifact link": r"claude\.ai/artifact/[A-Za-z0-9-]{8,}",
    "workers.dev host": r"[a-z0-9-]+\.[a-z0-9-]+\.workers\.dev",
    "tailnet host": r"[a-z0-9-]+\.[a-z0-9-]+\.ts\.net",
    "street address": r"\b\d{1,5} [A-Z][a-z]+(?: [A-Z][a-z]+)? (?:St|Street|Ave|Avenue|Rd|Road|Ct|Court|Dr|Drive|Ln|Lane|Way|Pl|Place|Blvd|Ter|Terrace|Cir|Circle)\b",
    "IP address": r"(?<![\w.])\d{1,3}(?:\.\d{1,3}){3}(?![\w.])",
    "secret": r"gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[abp]-[A-Za-z0-9-]{10,}",
}


def read_lines(path):
    try:
        with open(path, encoding="utf-8") as f:
            return [l.rstrip("\n") for l in f if not l.lstrip().startswith("#") and l.strip()]
    except FileNotFoundError:
        return None


def git(*args, input=None):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, input=input, check=True).stdout


allow = [re.compile(a) for a in (read_lines(os.path.join(ROOT, ".scrub-allow")) or [])]

deny_path = os.environ.get("SCRUB_DENYLIST") or subprocess.run(
    ["git", "config", "lifeworkspace.scrubDenylist"], cwd=ROOT, capture_output=True, text=True
).stdout.strip()
deny_lines = read_lines(os.path.expanduser(deny_path)) if deny_path else None
if deny_lines is None and os.environ.get("SCRUB_NO_DENYLIST") != "1":
    print("scrub-check: no private denylist found. Set `git config lifeworkspace.scrubDenylist <path>`,"
          " or SCRUB_NO_DENYLIST=1 if you're not the maintainer.", file=sys.stderr)
    sys.exit(2)

patterns = [(name, re.compile(rx)) for name, rx in GENERIC.items()]
patterns += [("denylist", re.compile(rx, re.IGNORECASE)) for rx in (deny_lines or [])]


def allowed(text):
    return any(a.fullmatch(text) for a in allow)


findings = []  # (label, line number, pattern name, matched text)


def scan(label, text):
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        for name, rx in patterns:
            for m in rx.finditer(line):
                if not allowed(m.group(0)):
                    out.append((label, n, name, m.group(0)[:80]))
    return out


# 1. What would be pushed now.
files = git("ls-files", "-z", "--cached", "--others", "--exclude-standard").decode().split("\0")
for rel in filter(None, files):
    if SKIP_PATHS.search(rel) or not os.path.isfile(os.path.join(ROOT, rel)):
        continue
    with open(os.path.join(ROOT, rel), "rb") as f:
        data = f.read()
    if b"\0" not in data:
        findings += scan(rel, data.decode("utf-8", "replace"))

# 2. Every file version in history (a file deleted later is still published). Matches already reported from the
# current files aren't repeated.
current = {(name, text) for _, _, name, text in findings}
has_commits = subprocess.run(["git", "rev-parse", "--verify", "-q", "HEAD"], cwd=ROOT, capture_output=True).returncode == 0
if has_commits:
    seen = set()
    for line in git("rev-list", "--objects", "--all").decode().splitlines():
        parts = line.split(" ", 1)
        if len(parts) < 2 or parts[0] in seen or SKIP_PATHS.search(parts[1]):
            continue
        seen.add(parts[0])
        if git("cat-file", "-t", parts[0]).strip() != b"blob":
            continue
        data = git("cat-file", "blob", parts[0])
        if b"\0" not in data:
            hits = scan(f"history {parts[0][:8]} {parts[1]}", data.decode("utf-8", "replace"))
            findings += [h for h in hits if (h[2], h[3]) not in current]

    # 3. Commit authors, committers and messages.
    log = git("log", "--all", "--format=%H%n%an <%ae>%n%cn <%ce>%n%B%n---END---").decode()
    for entry in log.split("---END---"):
        entry = entry.strip()
        if entry:
            sha, _, rest = entry.partition("\n")
            findings += scan(f"commit {sha[:8]}", rest)

if findings:
    print("scrub-check: possible personal information. Remove it, or add a known-safe pattern to .scrub-allow:\n")
    for label, n, name, text in sorted(set(findings)):
        print(f"  {label}:{n}: {name}: {text}")
    sys.exit(1)
print("scrub-check: clean")
