---
name: publish-site
description: "Use when someone with a life workspace (a repo with AGENTS.md, wiki/ and site/) wants their notebook wiki published as a private website they can read on their phone, wants to change how it's hosted, or their site build or deploy is broken. Covers Cloudflare (recommended), local-only, and self-hosted tracks."
---

# Publish the notebook site

The site in `site/` turns `wiki/` into a static website (Astro with Starlight). Building it needs no service, and publishing it is a choice between three tracks. The wiki holds someone's life, so **a published site must sit behind access control**. Never put it on an open URL unless they insist, knowing what's on it.

## Pick the track

| Track | Good for | Cost | Guide |
|---|---|---|---|
| Cloudflare | Most people: private, on the phone anywhere, rebuilds on every push | Free for one person | `references/cloudflare.md` |
| Local only | Trying it out, or people who don't want an account | Free, no account | `references/local.md` |
| Self-hosted | People with a home server or NAS | Their hardware | `references/self-hosted.md` |

If they haven't chosen, recommend Cloudflare and say why in one line. Leave GitHub Pages out: on free plans the site is public. Vercel protects a site's main address only on paid plans, and Netlify's password protection is a paid feature too (check their current pricing if someone asks), so neither is worth suggesting for this.

## Before any track

1. `cd site && npm install && npm run build` must succeed. Fix any error it names first (usually a page's front matter).
2. Check `site/site.config.mjs`: the title and time zone are set.

## After publishing

1. Put the real address in `url` in `site/site.config.mjs`, commit, and push.
2. Check privacy: open the address in a private browser window. It must ask for sign-in (Cloudflare) or not load at all off their network (self-hosted). Have them try it on their phone too.
3. Phone: on iPhone, Share › Add to Home Screen; on Android, the menu's Install app or Add to Home screen. It opens like an app with the notebook icon.
4. Record where it's hosted and how it deploys in the workspace's `README.md` (the Site section), without secrets.

## When a deploy fails

Read the build log first. The usual causes:

- **A page's front matter:** a `status:` other than `current`, `draft` or `archived`, `tags` not written as a list, or a bad date. The log names the file. The pre-push hook catches these when it's turned on (`git config core.hooksPath .githooks`).
- **Node version:** the site needs Node 22 or newer. On Cloudflare, set the `NODE_VERSION` variable to `24`.
- **A broken embed:** a CSV or page path that doesn't exist. The page shows a red "missing" note instead of failing, so check the page itself.
