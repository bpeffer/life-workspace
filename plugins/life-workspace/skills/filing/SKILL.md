---
name: filing
description: "Use in a life workspace (a repo with AGENTS.md and wiki/) when deciding where something belongs (the wiki, the task list, the records folder, the working-files folder, or the repo), naming a file, filing a document someone hands over, importing notes from another app, or moving and cleaning up files."
---

# Filing

The rules are in the workspace's `AGENTS.md` (Where things live, the Routing test, Records) and `.agents/standards/file-conventions.md`. Read both before a real filing job; this skill is the working procedure.

## Routing test (by purpose and reader, not file type)

1. A note, list, recipe, quick reference or summary the person reads → the wiki, in the page that owns the topic.
2. A to-do they can do without an agent open → the task list named in `AGENTS.md`. Work for an agent → `.agents/backlog.md`.
3. A file they may want to open, use, sign, share or keep → the records folder, in the matter it belongs to (a property, vehicle, employer, trip, tax year). If the matter has no folder yet, create it with this first file.
4. A working file for one AI-assisted effort (research, drafts, analysis, agent data) → the working-files folder, under the project.
5. Something that tells agents how to work → the repo, outside `wiki/`.
6. Unclear → look at the content and check for a newer copy. Ask before moving or deleting anything ambiguous.

## Filing a document someone hands over

1. Read it and work out what it is, whose it is, and its date.
2. Name it per `file-conventions.md` (`[Document Type] - [Vendor or Person] - [Descriptor] - [YYYY-MM-DD].ext`) and put it in its matter folder in the records folder.
3. Update the wiki: the fact sheet or page that owns the matter gets the facts that matter (dates, coverage, terms, amounts) and a link to the file. **Never** copy account, policy, member, license, passport or ID numbers into the wiki, even when they're on the document.
4. If the document creates a to-do (a renewal date, a form to return), add it to the task list with its due date.
5. Tell them in one or two lines where the file went and what changed in the wiki.

## Importing from another app

When the person wants to bring in notes from another tool (Apple Notes, Notion, Evernote, Google Docs, a folder of text files):

1. Do it one source at a time. Ask them for the export, or read it through a connector.
2. Propose a map before writing anything: each note → its wiki page (new or existing) → why. Notes that are really records go to the records folder; stale ones go to `wiki/archive/` or are left behind, as they decide.
3. Copy their writing as-is. Put the formatting into Markdown, but don't reword it.
4. Put the original location in each page's `source:` field. Keep the export until they've checked the result, and don't delete anything in the source app.

## Moving and cleaning up

1. For a mixed or large set, present a disposition map (source → destination → reason) and get approval before moving anything.
2. Use `mv -n` and check afterwards (`-n` skips name collisions silently). In a cloud-synced folder, confirm the sync caught up before deleting anything at the source.
3. Preserve provenance. Never edit a historical record in place.
4. Credentials, recovery codes and keys don't get filed anywhere in the workspace. Tell the person to move them to a password manager.
5. Build leftovers (`node_modules`, caches, logs) don't belong in cloud folders. They can be deleted with permission.
6. Afterwards, fix links in the wiki and project memory, and run `wrap-up` if a canonical location changed.
