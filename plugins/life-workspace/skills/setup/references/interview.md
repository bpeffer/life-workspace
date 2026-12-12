# The setup interview

Ask in rounds of two to four questions. Each question has a recommended default; "you pick" means take it. Skipped questions take the default, except the opt-ins (round 4), where a skip means "no". Each answer's destination is listed in brackets so you know what it fills.

## Round 1: who they are

1. **Their name**, and what agents should call them. [`{{NAME}}` (first name or nickname), `{{FULL_NAME}}`]
2. **Where they live**, at the city or region level, never a street address. It sets the time zone. [`{{LOCATION}}`, `timeZone` in `site/site.config.mjs`]
3. **Who's in the household**, by first name and role ("partner Sam, two kids, one dog"). They can skip it. [`{{HOUSEHOLD}}`; `chartScopes`; the `other-people` block when anyone is named, with `{{OTHER_PEOPLE}}`]
4. **What they do** and anything about their background that helps an agent pitch its help right. Two or three lines. [`{{BACKGROUND}}`]

## Round 2: how they organize their life

5. **Which areas of life the notebook should cover.** Offer this list and let them keep, drop, rename or add:

   | Section | Folder | Holds |
   |---|---|---|
   | Home | `home` | Where they live, home projects, appliances, contractors |
   | Money | `money` | How they run money, fact sheets for insurance, vehicles, taxes |
   | Food | `food` | Recipes, meal plans, restaurants |
   | Health | `health` | Their own health notes and references |
   | Work | `work` | Career notes, benefits, side business |
   | Family & Friends | `personal` | Gift ideas, celebrations, letters |
   | Travel | `travel` | Trips, packing, places |
   | Hobbies & Media | `media` | Books, film, music, games, collections |

   Projects, Reference & How-tos, and Archive are always there, at the end. Recommend starting with five or six sections; more can be added any time. [section folders; `sections` in `site.config.mjs`; the Sections table in `wiki/index.md`]

6. **Collections**, which are folders that work like databases: an index table plus one page per entry. Suggest the ones their sections imply (Recipes in Food, Trips in Travel, Reading list in Hobbies & Media), plus anything they already keep in a spreadsheet or a notes app. For each, ask for the three to five fields worth a column. [collection folders and index tables]

7. **What to call the notebook.** It's the site's title and the name of the home-screen app. Default: "Notebook". [`title` in `site.config.mjs`]

## Round 3: where things go

8. **Where their files live.** [`{{RECORDS}}`, `{{WORKING}}`, `{{RECORD_SECTIONS}}`]
   - Google Drive, iCloud Drive, Dropbox or OneDrive: recommend a `Documents` folder for records (sections inside it to match the wiki's) and a `Projects` folder for working files. Find the local sync path (`~/Library/CloudStorage/...` on a Mac, `~/Library/Mobile Documents/com~apple~CloudDocs/` for iCloud) and confirm it.
   - "Nowhere in particular" is fine: records stay wherever they are, and the wiki links to files by URL when one is given. Working files go in a folder of their choice outside the repo.
   - Write the values as a human would say them, with the path: "Google Drive › `My Drive/Documents`".
9. **Where their to-dos live.** [`{{TASKS_HOME}}`]
   - Recommended: `wiki/tasks.md`, a checklist page agents can add to and tick, which shows overdue dates on the site.
   - Or their existing app (Todoist, Things, Reminders, and so on). `{{TASKS_HOME}}` then names the app. Agents add to it only through a connector the person has set up; otherwise they list proposed tasks in their reply for the person to add. Keep `wiki/tasks.md` anyway for its Inbox, which handles quick capture.
10. **Which agents they use or plan to use**: Claude Code (this one), Claude chat or Cowork, others such as Codex or Cursor. [the `claude-ai` block in `CLAUDE.md`; step 6]
11. **Git habit.** [`{{GIT_HABIT}}`]
    - Recommended for one person: "commit and push straight to `main`; agents may merge their own pull requests."
    - Or: "use a branch and a pull request for anything bigger than a page edit; {{NAME}} merges."

## Round 4: what they'll trust it with

Ask about each opt-in separately, and say plainly what it means:

12. **Finances**: balances, budgets and plans in the wiki, with statements in the records folder. Agents never get passwords or account numbers and never move money. [the `finances` block]
13. **Health**: their own notes and references. Records stay in the records folder, with no member or policy IDs. [the `health` block]
14. **Documents** in general: leases, insurance cards, tax forms, filed by agents. Default: yes, if they have a records folder.

## Round 5: how they work

15. **How they write.** Ask for three or four adjectives, or a paragraph they wrote that they like. Turn it into three to five bullets in their terms. [`{{VOICE}}`, plus a one-line `{{VOICE_SHORT}}` for the orientation skill]
16. **How much agents should do on their own.** Default: "Recommend, then act on routine things; ask before anything that changes scope, sends something, or costs money." [`{{WORKING_STYLE}}` as two or three bullets]

## Round 6: the site

17. **Hosting**, run by the `publish-site` skill:
    - **Cloudflare (recommended):** free and private behind an email sign-in. It reads well on a phone and rebuilds on every push. About 15 minutes, with a free Cloudflare account.
    - **Local only:** no accounts. It runs on their computer when they want it. Good for trying it first; they can move to Cloudflare later.
    - **Self-hosted:** for people with a home server or NAS. A small container serves it, and Tailscale (or their own VPN) keeps it private.
    - **Later.**
18. **The repo's name on GitHub.** Default: `workspace`. [`{{REPO}}` as `<their-github-user>/<name>`; `{{LOCAL_PATH}}`]

`{{TODAY}}` is today's date (`YYYY-MM-DD`).
