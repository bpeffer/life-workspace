# Agent backlog

Work agents do for {{NAME}}: research, follow-ups, re-checks, housekeeping, reminders an agent set for itself, and hand-offs between agents, plus {{NAME}}'s steps that happen in a session with an agent (marked Needs {{NAME}}). Anything they can do without an agent open is a task in {{TASKS_HOME}}.

## How to use this file

- **Add** an item under **Open** with the fields below. The title starts with a verb and names the outcome.
- **For** is who picks it up: `Any agent` (the repo and connectors are enough), `Local` (an agent on {{NAME}}'s computer: local files, the browser, scheduled tasks), or a named agent.
- **Hand-off notes** go in the item, using the outline in the `handoff` skill. Keep them short.
- **Needs {{NAME}}:** when an item waits on a step they do in a session (answers, a sign-in, a decision talked through), add a `Needs {{NAME}}:` line saying exactly what, and set Status to Waiting if nothing else can move. When it waits on something they can do alone, that step is a task instead: link it here as `Waiting on: <task>`.
- **Close** an item by moving it to **Done** with the date and a one-line result. Prune Done entries older than about 30 days; `git log` keeps the history.
- No secrets or account numbers. Facts {{NAME}} owns stay in the wiki; link the page.

Item fields: **For**, **Project** (repo slug), **Due** (only a real date), **Status** (To do, Doing, Waiting), **Added** (agent, date), **Notes**, optional **Hand-off**, **Needs {{NAME}}** and **Waiting on**.

## Open

## Done
