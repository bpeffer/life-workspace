# Local only

No accounts and nothing online: the site runs on the person's computer when they want to read it.

```bash
cd <workspace>/site
npm install          # once
npm run dev          # http://localhost:4321, refreshes as pages change
```

`npm run build && npm run preview` serves the finished build instead, which is faster to browse.

- It's reachable only from that computer. Don't add `--host` to reach it from a phone on the home network unless they understand that anyone else on that network can read it too.
- Agents still edit `wiki/` and push to GitHub as usual. The local site shows the latest pages after a `git pull`.
- Moving to Cloudflare later takes about 15 minutes (`cloudflare.md`), and nothing in the workspace changes except the `url` setting.
