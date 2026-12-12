# {{NAME}}'s workspace

A private repo that holds {{NAME}}'s notebook wiki and the rules every agent follows. Built with the [life-workspace](https://github.com/bpeffer/life-workspace) plugin.

- `wiki/`: the notebook, published as a private site from `site/`. Start at `wiki/index.md`.
- `AGENTS.md`: the rulebook for every agent. `USER.md`: who {{NAME}} is and how they work.
- `.agents/`: the agent backlog, the project index, templates and standards.
- `projects/<slug>/`: per-project agent memory.

Keep this repo private: it's {{NAME}}'s life in Markdown.

## The site

```bash
cd site
npm install
npm run dev      # http://localhost:4321, live reload
npm run build    # static site in dist/
npm run check    # validate every page's front matter (the pre-push hook runs this)
```

Turn on the pre-push check once per clone: `git config core.hooksPath .githooks`.
