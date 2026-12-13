#!/usr/bin/env python3
"""Build a sample workspace from the setup template, for a made-up person, to test the template end to end.

Does mechanically what the setup skill does by hand: copies the template, fills the placeholders, resolves the
setup:if blocks, adds sections, two collections and a few pages that exercise the charts, then checks that no
placeholders are left. Build the site afterwards:

    scripts/sample-workspace.py /tmp/sample && cd /tmp/sample/site && npm install && npm run build

Usage: scripts/sample-workspace.py <empty or new folder> [--addons name,name]

--addons installs those add-ons from plugins/ with their sample.json answers (scripts/addon_install.py), the way
their setup skills would, so the site build and the agent-file check cover them too.
"""
import argparse
import pathlib
import re
import shutil
import sys

ap = argparse.ArgumentParser(usage=__doc__)
ap.add_argument("folder")
ap.add_argument("--addons", default="")
args = ap.parse_args()
here = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(here / "scripts"))
template = here / "plugins/life-workspace/skills/setup/template"
out = pathlib.Path(args.folder).resolve()
if out.exists() and any(out.iterdir()):
    sys.exit(f"{out} isn't empty")
shutil.copytree(template, out, dirs_exist_ok=True)

VALUES = {
    "NAME": "Sam", "FULL_NAME": "Sam Rivera", "LOCATION": "Portland, Oregon",
    "HOUSEHOLD": "Partner Alex; a dog, Biscuit",
    "BACKGROUND": "Nurse on rotating shifts, so plans change a lot. Likes things written down once and findable later.",
    "VOICE": "- Plain and friendly, short sentences.\n- Lists over paragraphs for anything practical.\n- No jargon.",
    "VOICE_SHORT": "Plain, friendly and short. Lists for anything practical; no jargon.",
    "WORKING_STYLE": "- Recommend one option, then act on routine things.\n- Ask before anything that sends a message, books something or costs money.",
    "REPO": "samrivera/workspace", "LOCAL_PATH": "~/workspace", "TASKS_HOME": "`wiki/tasks.md`",
    "RECORDS": "Google Drive › `My Drive/Documents`", "WORKING": "Google Drive › `My Drive/Projects`",
    "RECORD_SECTIONS": "Home, Money, Health, Travel",
    "GIT_HABIT": "commit and push straight to `main`; agents may merge their own pull requests.",
    "OTHER_PEOPLE": "Alex", "TODAY": "2026-12-12",
}
OPT_INS = {"finances", "health", "other-people", "claude-ai"}

for p in out.rglob("*"):
    if p.is_file() and p.suffix in (".md", ".mjs") and "node_modules" not in p.parts:
        s = p.read_text()
        s = re.sub(r"<!-- setup:if ([\w-]+) -->\n?(.*?)<!-- setup:end -->\n?",
                   lambda m: m.group(2) if m.group(1) in OPT_INS else "", s, flags=re.S)
        s = re.sub(r"<!-- setup:.*?-->\n?", "", s, flags=re.S)
        for k, v in VALUES.items():
            s = s.replace("{{" + k + "}}", v)
        p.write_text(s)


def write(rel, text):
    f = out / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)


SECTIONS = [("home", "Home", "The apartment, appliances, contractors and home projects."),
            ("money", "Money", "How we run money, plus fact sheets for insurance, the car and taxes."),
            ("food", "Food", "Recipes, meal ideas and restaurants."),
            ("health", "Health", "My own health notes. Records stay in Drive."),
            ("travel", "Travel", "Trips, packing and places."),
            ("media", "Hobbies & Media", "Books, film and music.")]
for folder, title, desc in SECTIONS:
    write(f"wiki/{folder}/index.md", f'---\ntitle: "{title}"\ndescription: "{desc}"\nlastUpdated: 2026-12-12\n---\n\n{desc}\n')

write("wiki/food/recipes/index.md", "---\ntitle: Recipes\ndescription: Every recipe we cook, one page each.\nlastUpdated: 2026-12-12\n---\n\n| Recipe | Cuisine | Time | Rating |\n|---|---|---|---|\n")
write("wiki/travel/trips/index.md", "---\ntitle: Trips\ndescription: Every trip, planned or taken.\nlastUpdated: 2026-12-12\n---\n\n| Trip | When | With | Status |\n|---|---|---|---|\n| [Lisbon](./lisbon/index.md) | May 2027 | Alex | Planning |\n")
write("wiki/travel/trips/lisbon/index.md", """---
title: Lisbon
description: "Lisbon in May with Alex: flights booked, places to stay narrowed to two."
lastUpdated: 2026-12-12
tags: [travel]
status: current
date: 2027-05-08
endDate: 2027-05-16
type: case
---

Flights are booked. Next up is choosing between the two apartments by Jan 15.

![](./data/stats.csv "tiles")

## Next up

1. Pick the apartment (Alfama or Príncipe Real).
2. Ask Alex's sister about watching Biscuit.

## Dates

![Lisbon · key dates](./data/dates.csv "timeline")
""")
write("wiki/travel/trips/lisbon/data/stats.csv", "label,value,note\nFlights,Booked,May 8–16\nStay,2 options,decide by Jan 15\n")
write("wiki/travel/trips/lisbon/data/dates.csv", "date,label,state,note\n2026-12-01,Flights booked,done,\n2027-01-15,Choose the apartment,,\n2027-05-08,Fly out,,\n")
write("wiki/money/spending.md", """---
title: Spending this month
description: Where the household's everyday spending stands against its targets.
lastUpdated: 2026-12-12
type: reference
---

On pace overall; dining out is over.

![Household · everyday · Dec 1–12](./data/lines.csv "bars")

![Household · savings by goal](./data/savings.csv "donut")
""")
write("wiki/money/data/lines.csv", "label,spent,target,pace\nGroceries,410,700,0.39\nDining out,260,200,0.39\nGas,90,180,0.39\n")
write("wiki/money/data/savings.csv", "label,value,color\nEmergency fund,6000,household\nLisbon,1800,household\nSam,900,sam\nAlex,700,alex\n")

cfg = out / "site/site.config.mjs"
s = cfg.read_text()
s = s.replace("title: 'Notebook',", "title: 'Sam’s Notebook',")
s = s.replace("timeZone: 'America/New_York'", "timeZone: 'America/Los_Angeles'")
s = s.replace("chartScopes: ['household'],", "chartScopes: ['household', 'sam', 'alex'],")
s = s.replace("\t\t['Projects', 'projects'],", "".join(f"\t\t['{t}', '{f}'],\n" for f, t, _ in SECTIONS) + "\t\t['Projects', 'projects'],")
cfg.write_text(s)

home = out / "wiki/index.md"
rows = "".join(f"| [{t}](./{f}/index.md) | {d} |\n" for f, t, d in SECTIONS)
home.write_text(home.read_text().replace("| [Projects](./projects/index.md)", rows + "| [Projects](./projects/index.md)", 1))

for addon in filter(None, args.addons.split(",")):
    import addon_install
    src = here / "plugins" / addon
    if not (src / "skills" / f"{addon}-setup").is_dir():
        sys.exit(f"no add-on called {addon} in plugins/")
    addon_install.install(src, out, VALUES, VALUES["TODAY"])

left = [f"{p.relative_to(out)}: {m}" for p in out.rglob("*") if p.is_file() and p.suffix in (".md", ".mjs")
        for m in re.findall(r"\{\{\w+\}\}|setup:\w+", p.read_text())]
if left:
    sys.exit("placeholders left:\n  " + "\n  ".join(left))
print(f"sample workspace written to {out}")
