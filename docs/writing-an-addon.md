# Writing an add-on

An add-on is an optional system that plugs into a life workspace: its own plugin in this marketplace, with a setup skill that interviews the person and installs a fixed set of pieces into their workspace. The standard every add-on follows is `plugins/life-workspace/skills/setup/template/.agents/standards/addons.md`, which every workspace gets as `.agents/standards/addons.md`. Read it first.

## Start one

```bash
scripts/new-addon.py <name> "<Title>" "<One-sentence description.>"
```

This copies `scripts/addon-skeleton/` to `plugins/<name>/` and lists it in `.claude-plugin/marketplace.json`. You get:

```
plugins/<name>/
  .claude-plugin/plugin.json
  skills/<name>-setup/
    SKILL.md                  the install steps (usually only the intro needs changing)
    references/interview.md   the questions, each with where its answer goes
    sample.json               answers for the fictional household, used by the tests
    template/                 what setup writes into the workspace
      .claude/skills/<name>/SKILL.md      the managed skill: the method
      wiki/{{SECTION}}/<name>-rules.md    the person's rules
      wiki/projects/<name>.md             the project page
      projects/<name>/                    AGENTS.md, CLAUDE.md, memory.md, settings.json, data/
  skills/<name>-update/SKILL.md
```

## What to write

- **The method goes in the managed skill; the person goes in the rules page and settings.** The skill reads both first and defers to them. Anything that differs between people (their store, bank, device, budget, sections, schedule) is a rule or a setting, never text in the skill, so updates can replace the skill safely.
- **Every integration is optional,** with a manual path that always works. Write it as a kind of thing ("your store's site or an ordering platform", "a bank feed or statement exports"), not as one named service. Put each integration's instructions in a `<!-- setup:if <name> -->` block so setup keeps only the ones the person chose, and record the choice in `settings.json`.
- **Files are the source of truth.** Data lives in plain files any agent can read. A Claude artifact is an optional view, chosen in the interview.
- **Nothing personal.** Examples use the fictional household in `scripts/sample-workspace.py`. The scrub check runs on every push.
- **Placeholders:** `{{NAME}}`, `{{TODAY}}` and `{{VERSION}}` are filled for every add-on; `{{SECTION}}` and anything else come from `sample.json` in tests and from the interview for real. Folder names can hold placeholders.

## Test it

```bash
scripts/scrub-check.py
claude plugin validate plugins/<name> --strict && claude plugin validate .
rm -rf /tmp/lw-sample && scripts/sample-workspace.py /tmp/lw-sample --addons <name>
(cd /tmp/lw-sample && git init -q && .agents/tools/check-agent-files.sh)
(cd /tmp/lw-sample/site && npm install && npm run build)
```

Then run the real setup skill once, by hand, in a copy of the sample workspace, as the fictional person.

## Release it

Set the add-on's `version` in its `plugin.json`, add a `## <name> <version>` entry to `CHANGELOG.md` (with any steps an update needs beyond swapping files), and push. Add-ons are versioned on their own; the core's version moves only when the core changes.
