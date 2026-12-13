# Later board: capture routes

Set up only the routes they chose, and test each with one real link before finishing.

## Phone share-sheet shortcut

The goal: from any app's share sheet, one tap appends `date<TAB>shared link or text` to a text file that syncs to the computer where the agent runs.

**iPhone or iPad (Shortcuts app):**

1. New shortcut, named "Save for Later". In its details, turn on Show in Share Sheet, accepting URLs and text.
2. Add **Current Date**, then **Format Date** (ISO 8601, date only).
3. Add **Text** with the formatted date, a tab, then **Shortcut Input**.
4. Add **Append to Text File**: the Text result, into a file such as `Later/inbox.txt` in the Shortcuts folder of iCloud Drive, with Make New Line on.
5. Share any page to it once. On the computer, the file appears under iCloud Drive › Shortcuts › Later; record its full path in settings as `capture.inbox_path`.

**Android:** use an automation or note app they already trust that can append shared text to a file in a folder that syncs to the computer, in the same line format. Record that file's path in settings. If they'd rather not add an app, use the email route instead.

The inbox stays append-only: the phone keeps writing to its own copy, so nothing on the computer edits or empties it. The skill records what it sorted in `data/processed/`.

## Task-list Inbox

Nothing to install: links captured under Inbox in their task list (by them, or by any agent they dictate to) are picked up at the next sort.

## Email label

They forward or email links to themselves and apply one label or folder. Record its name in `capture.email_label`. Needs an email connector for the agent doing the sort; the agent only reads those messages.

## Paste

Always on: paste a list of links or tabs into a session and ask for a sort.
