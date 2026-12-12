<!-- setup: Fill the placeholders. If records stay unmanaged (no cloud folder), keep only "Naming" and "Link, don't
copy". Delete this comment. -->
# File conventions

## Records: matter folders

Records live in {{RECORDS}}, under these sections: {{RECORD_SECTIONS}}. Don't add a section without asking {{NAME}}.

- **Matters.** A matter is a named thing with its own life: a property, a vehicle, an employer, a trip or event, a tax year, a dispute, a person's records. A file that belongs to a matter goes in that matter's folder. **Create the folder with the matter's first file**, not once it grows. A section's root holds only true one-offs.
- **Group related matters** under a plain folder when there are several of a kind: `Home/Rentals/`, `Money/Vehicles/`.
- **Inside a matter, stay flat** until it passes about 20 files, then split by stage or kind, using these names where they fit: `Contracts`, `Correspondence`, `Forms`, `Invoices`, `Receipts`, `Statements`, `Photos`, `Archive`. Never `Misc`, `Old`, `Latest` or `Stuff`.
- **Folder names:** `Name` for an ongoing matter (`12 Elm St`, `2019 Subaru Outback`), `Name — YYYY` when the year tells matters apart (`Taxes — 2026`). An em dash with spaces; years at the end.
- **Series folders** (statements, bills, paystubs) are a matter whose files repeat.
- **Working files** for a project (models, analysis, agent data) go in {{WORKING}}, not with the records.

## Naming

Standalone records:

`[Document Type] - [Vendor or Person] - [Descriptor] - [YYYY-MM-DD].ext`

In a series folder, the date goes first so files sort by date:

`[YYYY-MM-DD] — [Vendor] [Document Type] — [Descriptor].ext`

Plain language, title case where natural, ISO dates, stable names. Don't rename established records just to fit the pattern; rename them when a reorganization touches them anyway.

## Link, don't copy

The wiki page that owns a matter links its folder near the top and its key records inline, by URL. Records never get copied into the repo or the wiki: git history is permanent.

## Formats

Keep the format that suits the file: PDFs for signed and fixed-layout records, spreadsheets where formulas matter, native docs for prose that gets shared or edited. Don't convert just for uniformity.
