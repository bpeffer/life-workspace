#!/usr/bin/env python3
"""Start a new add-on from scripts/addon-skeleton/ and list it in the marketplace.

Usage: scripts/new-addon.py <name> "<Title>" "<One-sentence description.>"

Writes plugins/<name>/ (plugin manifest, <name>-setup and <name>-update skills, the template the setup installs)
and adds the plugin to .claude-plugin/marketplace.json. Then fill in the interview, the template's skill and rules
page, and sample.json, and test with: scripts/sample-workspace.py /tmp/sample --addons <name>
"""
import json
import pathlib
import re
import shutil
import sys

if len(sys.argv) != 4 or not re.fullmatch(r"[a-z][a-z0-9-]*", sys.argv[1]):
    sys.exit(__doc__)
name, title, desc = sys.argv[1:]
here = pathlib.Path(__file__).resolve().parent.parent
skeleton = here / "scripts/addon-skeleton"
dest = here / "plugins" / name
if dest.exists():
    sys.exit(f"{dest} already exists")
tokens = {"__ADDON__": name, "__TITLE__": title, "__DESCRIPTION__": desc,
          "__SKILL_DESCRIPTION__": f"Use for {title}: the regular run, changes to its rules or settings, and questions about it."}


def fill(s):
    for k, v in tokens.items():
        s = s.replace(k, v)
    return s


for src in sorted(skeleton.rglob("*")):
    if src.is_file():
        out = dest / fill(str(src.relative_to(skeleton)))
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(fill(src.read_text()))

market = here / ".claude-plugin/marketplace.json"
m = json.loads(market.read_text())
m["plugins"].append({"name": name, "description": f"{desc} An add-on for a life workspace.",
                     "source": f"./plugins/{name}", "category": "productivity"})
market.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n")
print(f"wrote plugins/{name}/ and listed it in the marketplace")
