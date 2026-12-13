# Add-ons

Add-ons are optional systems from the life-workspace marketplace (a meal planner, a save-for-later board, a household ledger). Each one installs the same set of pieces into this workspace, so the rest of the rules already cover them. This page says what those pieces are and how they change over time. Every agent follows it; installing and updating add-ons needs Claude Code, because add-ons are Claude Code plugins.

## What an add-on puts here

| Piece | Where | Who changes it |
|---|---|---|
| Rules page | `wiki/<section>/<addon>-rules.md` | {{NAME}}, any time: their preferences and rules for this system |
| Settings | `projects/<addon>/settings.json` | Setup writes it; agents and {{NAME}} change it: stores, inboxes, sources, the view, the schedule (never secrets) |
| Skill | `.claude/skills/<addon>/SKILL.md` | The add-on only. It holds the method, never anyone's specifics |
| Project rules and memory | `projects/<addon>/AGENTS.md`, `CLAUDE.md`, `memory.md` | As for any project |
| Project page | `wiki/projects/<addon>.md`, which the dashboard lists | As for any project |
| Skill row | `AGENTS.md` › Skills | Setup adds it |
| Data | Plain files (Markdown, CSV, JSON) in `projects/<addon>/data/` or the working-files folder | The skill |
| View (optional) | A Claude artifact, or wiki pages | The skill; files stay the source of truth |
| Manifest entry | `.agents/addons.json` | Setup and update only |

## Managed skills

An add-on's skill starts with a line like this, right after its front matter:

```
<!-- managed by the meal-planning add-on 0.1.0. Change how it works through wiki/food/meal-planning-rules.md and projects/meal-planning/settings.json; this file is replaced when the add-on updates. -->
```

The skill reads the rules page and settings first, and they win over it. To change how an add-on behaves, change the rules page or the settings, not the skill. If the method itself needs a change, edit the skill anyway: the next update shows the difference and asks before replacing it.

## The manifest

`.agents/addons.json` records each installed add-on, its version, and a fingerprint of every file it manages:

```json
{
  "meal-planning": {
    "version": "0.1.0",
    "installed": "2027-01-04",
    "updated": "2027-01-04",
    "managed": {
      ".claude/skills/meal-planning/SKILL.md": "sha256:…"
    }
  }
}
```

Only managed files are listed; the rules page, settings and data belong to {{NAME}}. A fingerprint is the SHA-256 of the file's bytes (`shasum -a 256 <file>`).

## Updating an add-on

Run by the add-on's `<addon>-update` skill, after `/plugin marketplace update life-workspace`:

1. Read the add-on's entry in `.agents/addons.json` and the new version's template.
2. For each managed file, compare its fingerprint with the manifest. If it matches, nobody has edited it: replace it with the new template, filled with the same values. If it differs, show {{NAME}} the local change and the new version side by side, and ask which to keep.
3. If the new version adds a setting or a section to the rules page, add it with its default and say so. Never rewrite what {{NAME}} wrote there.
4. Write the new fingerprints, version and `updated` date to the manifest, and commit (`<addon>: update to <version>`).

## Integrations, credentials and schedules

- Every integration (a store, a bank feed, a phone shortcut) is optional and has a manual path that always works.
- Credentials live in the operating system's keychain or the provider's own sign-in, never in this repo, the wiki, settings, memory or a page.
- Browser steps use {{NAME}}'s own signed-in browser, go slowly, stop at any bot check, and never check out or pay.
- A recurring run is offered at setup, never assumed. The add-on's settings record the command and the schedule; the person picks what runs it (Claude Code scheduled tasks, cron, launchd, Task Scheduler).

## Removing an add-on

Ask first. Remove its managed files, its skill row and its manifest entry, and uninstall the plugin. Keep the rules page, settings and data unless {{NAME}} asks to delete them, and mark the project page archived.
