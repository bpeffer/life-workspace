# Changelog

## 0.2.1

A new rule tells agents to share what they learn: when you correct an agent and the lesson would hold for any agent, it goes in `USER.md`, `AGENTS.md` or a skill instead of that agent's private memory. The Safety section is now "Needs your OK first", gathering every ask-first rule in one place. Fact sheet and archive details moved from `AGENTS.md` into the `wiki` skill.

## 0.2.0

Every agent now sees the same rules, not just Claude. Project rules live in `projects/<slug>/AGENTS.md`, and each project's `CLAUDE.md` only imports that file and `memory.md`. The skill list and the rule about cloud-synced folders moved from `CLAUDE.md` into `AGENTS.md`. A new pre-push check (`.agents/tools/check-agent-files.sh`) keeps rules out of `CLAUDE.md` files and makes sure every skill is listed. The orientation skill is now a short pointer to the repo instead of a second copy of the rules.

Existing workspaces: copy `.agents/tools/check-agent-files.sh` and `.agents/templates/project-agents.md` from the template, then move each project's rules out of its `CLAUDE.md` into an `AGENTS.md` beside it.

## 0.1.0

First release: the `setup` interview and workspace template, `publish-site` with Cloudflare, local-only and self-hosted tracks, and the upkeep skills `wiki`, `filing`, `wrap-up` and `handoff`.
