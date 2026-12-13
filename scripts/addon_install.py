"""Install an add-on into a workspace mechanically, the way its <name>-setup skill does by hand.

Used by sample-workspace.py to test add-ons end to end. Not for real installs: real setups interview the person.
"""
import hashlib
import json
import pathlib
import re
import shutil


def _fill(s, values, opt_ins):
    s = re.sub(r"<!-- setup:if ([\w-]+) -->\n?(.*?)<!-- setup:end -->\n?",
               lambda m: m.group(2) if m.group(1) in opt_ins else "", s, flags=re.S)
    s = re.sub(r"<!-- setup:.*?-->\n?", "", s, flags=re.S)
    for k, v in values.items():
        s = s.replace("{{" + k + "}}", v)
    return s


def _sha(p):
    return "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()


def _insert_row(path, header_prefix, row):
    """Add a row to the first table whose header starts with header_prefix."""
    lines = path.read_text().split("\n")
    for i, line in enumerate(lines):
        if line.startswith(header_prefix) and i + 1 < len(lines) and "---" in lines[i + 1]:
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            lines.insert(j, row)
            path.write_text("\n".join(lines))
            return
    raise SystemExit(f"no table starting {header_prefix!r} in {path}")


def install(addon_dir, workspace, base_values, today):
    addon_dir, ws = pathlib.Path(addon_dir), pathlib.Path(workspace)
    name = addon_dir.name
    manifest_src = json.loads((addon_dir / ".claude-plugin/plugin.json").read_text())
    setup = addon_dir / "skills" / f"{name}-setup"
    sample = json.loads((setup / "sample.json").read_text())
    values = {**base_values, **sample["values"], "VERSION": manifest_src["version"], "TODAY": today}
    opt_ins = set(sample.get("opt_ins", []))
    template = setup / "template"
    for src in sorted(template.rglob("*")):
        if not src.is_file():
            continue
        dest = ws / _fill(str(src.relative_to(template)), values, opt_ins)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix in (".md", ".json", ".mjs", ".csv", ".txt"):
            dest.write_text(_fill(src.read_text(), values, opt_ins))
        else:
            shutil.copyfile(src, dest)

    title = re.search(r'^title: "?(.*?)"?$', (template / "wiki/projects" / f"{name}.md").read_text(), re.M).group(1)
    section = values["SECTION"]
    short = manifest_src["description"].split(" An add-on for")[0]
    _insert_row(ws / "AGENTS.md", "| Skill |", f"| `{name}` | {short} (managed by the {name} add-on) |")
    # A dashboard built from project pages lists the add-on's page by itself; an older hand-kept one gets a row.
    dash = ws / "wiki/projects/index.md"
    if "\n| Project |" in dash.read_text():
        _insert_row(dash, "| Project |",
                    f"| [{title}](./{name}.md) | {section} | Set up {today} | The next regular run | {today} |")
    pidx = ws / ".agents/project-index.md"
    status = "Active | " if "| Status |" in pidx.read_text() else ""
    _insert_row(pidx, "| Project |",
                f"| {title} | {status}`projects/{name}/memory.md`, `wiki/{section}/{name}-rules.md` | `projects/{name}/data/` |")
    idx = ws / "wiki" / section / "index.md"
    if idx.exists():
        idx.write_text(idx.read_text().rstrip("\n") + f"\n\n- [{title} rules](./{name}-rules.md)\n")

    skill = ws / ".claude/skills" / name / "SKILL.md"
    mf = ws / ".agents/addons.json"
    data = json.loads(mf.read_text()) if mf.exists() else {}
    data[name] = {"version": manifest_src["version"], "installed": today, "updated": today,
                  "managed": {str(skill.relative_to(ws)): _sha(skill)}}
    mf.write_text(json.dumps(data, indent=2) + "\n")
    return name
