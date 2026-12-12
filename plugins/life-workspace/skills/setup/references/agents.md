# Connecting other agents

The workspace is agent-neutral: any agent that can read the repo and follow `AGENTS.md` can work in it. Set up each agent the person named.

## Claude Code (desktop app or terminal)

Already working: start sessions in the workspace folder and `CLAUDE.md` loads the rules. To keep the upkeep skills available in every project, the plugin stays installed at user scope, which is the default.

Turn on the pre-push check in each new clone: `git config core.hooksPath .githooks`.

## Claude chat and Cowork (claude.ai)

They can't open the local folder, so they reach the repo through GitHub:

1. Have the person connect GitHub in claude.ai (Settings › Connectors), with access to the workspace repo. They do the sign-in themselves.
2. Package the orientation skill and have them upload it (Settings › Capabilities › Skills):
   ```bash
   cd <workspace> && .agents/tools/package-skill.sh orientation
   ```
   The zip is in `dist/skills/`, which git ignores. The orientation skill tells those agents to read the full rules from the repo, so it only needs re-uploading when it changes.
3. Optional: a claude.ai Project for the workspace, with instructions like "Read AGENTS.md and USER.md from <repo> before working on anything of mine."

## Other agents (Codex, Cursor, Gemini CLI and the like)

Many read `AGENTS.md` at the repo root on their own. For any that don't, put a line in that tool's instructions file: "Read AGENTS.md and USER.md first; they're the rules for this repo." Their skills are plain files in `.claude/skills/<name>/SKILL.md`, and `AGENTS.md` already tells agents to read one when a task matches.

## Phones

The published site is the reading view; add it to the home screen (Share › Add to Home Screen on iPhone) and it opens like an app. For capture on the go, the person can dictate to any agent that can commit to the repo (Claude chat with the GitHub connector, for example): "Add to my notebook inbox: ..."
