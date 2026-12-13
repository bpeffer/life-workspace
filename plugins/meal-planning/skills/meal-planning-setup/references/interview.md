# Meal planning: interview

Ask in this order, one topic at a time, in plain words. Each answer's destination is in brackets. Skip what the workspace already answers (who's in the household, where files live). Write their answers as rules in their own terms, not as a form.

1. **Where it lives in the wiki.** Usually the food section; offer to create one if there isn't one. [`{{SECTION}}`]
2. **Who's eating.** Who eats these meals, and anything that differs between them (one vegetarian, a kid who eats plain food). [`{{EATERS}}`]
3. **Dietary needs and allergies.** Say why you're asking and that it stays in their private workspace. Ask them to confirm each one back to you. [`{{DIETARY}}`; "None." if none]
4. **Which meals.** Dinners only, or breakfasts and lunches too. [`{{MEALS_RULE}}`, settings `meals`: `dinners` or `all`]
5. **The week's shape.** How many nights they cook, how many no-shopping backups to keep, the most hands-on time on a weeknight and on a weekend, and how they feel about leftovers. [`{{WEEK_SHAPE}}`]
6. **Staples.** What should always be in the house, snacks and drinks included. [`{{STAPLES}}`]
7. **Favorites and no-gos.** Cuisines and dinners they love, and anything they won't eat. Then go through the starter formulas together: keep, drop or add. [`{{FAVORITES}}`, the formulas page]
8. **Budget.** A monthly grocery number, none, or (if they have the household-ledger add-on) its grocery line: ask which line on the ledger's rules page it is, if it isn't called Groceries. [`{{BUDGET_RULE}}`, settings `integrations.budget`: `rules`, `ledger` or `off`]
9. **How they shop.** Where, and how: in store, pickup or delivery. If they order online, whether an agent should fill the cart, through their signed-in browser on the store's or platform's site (`browser`) or a connection they've already set up (`api`). Explain that it always stops at the cart: checkout and payment stay theirs. Ask how they like the list grouped for the store. [`{{SHOPPING}}`, settings `integrations.ordering` (`off`, `browser`, `api`) and `ordering_where`]
10. **Receipts.** Whether an agent should read order emails or receipt photos to update the pantry, and whether to keep receipts as records. [`{{RECEIPTS_RULE}}`, settings `integrations.receipts`: `email`, `photo` or `off`]
11. **Calendar.** If they have a calendar connected, whether to check it for nights out when planning. [settings `integrations.calendar`: `on` or `off`]
12. **The view.** A Claude artifact (a phone-friendly planner with buttons; Claude only) or a wiki page every agent can update (the default when they use other agents). [settings `view`: `artifact` or `wiki`]
13. **Rhythm.** Which day they plan and shop. Whether an agent should start the draft on its own that day, and with what (a Claude Code scheduled task, or their own scheduler). [settings `planning_day`, `schedule`]
14. **Starting pantry.** Walk the fridge, freezer and pantry with them, or start empty and let the first weeks fill it in. [`projects/meal-planning/data/pantry.csv`]
