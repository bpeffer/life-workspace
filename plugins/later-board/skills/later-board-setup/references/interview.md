# Later board: interview

Ask in this order, one topic at a time, in plain words. Each answer's destination is in brackets.

1. **Where it lives in the wiki.** Usually the reference section. [`{{SECTION}}`]
2. **How they'll save links.** Any combination (details for each are in `references/capture.md`):
   - a phone share-sheet shortcut that appends to a synced text file;
   - the Inbox at the bottom of their task list;
   - an email label they forward links to (needs an email connector);
   - pasting a batch into a session, which always works.
   [settings `capture.methods`, `capture.inbox_path`, `capture.email_label`]
3. **Card sections.** The themes their saved links fall into. Offer a default (tools, home, money, hobbies, life) and adjust. [`{{CARD_SECTIONS}}`]
4. **Where reference links go.** Which wiki pages take recipes, books, shows, places and the like, so those skip the board. Only pages that exist or that they want created. [`{{ROUTES}}`]
5. **Paid products.** How the take should treat them: neutral, prefer free and open-source options, or avoid subscriptions. [`{{PAID_STANCE}}`]
6. **Waiting period.** How long an undecided card stays before moving to Someday (default 60 days). [`{{STALE_DAYS}}`, settings `stale_days`]
7. **The view.** A Claude artifact (cards with Pursue / Someday / Drop buttons; Claude only) or a wiki page every agent can update. [settings `view`: `artifact` or `wiki`]
8. **Rhythm.** Which day to sort, and whether an agent should do it on its own that day (a Claude Code scheduled task, or their own scheduler). A shortcut inbox on a computer's synced folder can only be read by an agent running on that computer. [settings `sort_day`, `schedule`]
