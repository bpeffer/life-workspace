# Cloudflare: Workers plus Access

Cloudflare builds the site from the private GitHub repo on every push, serves it from its `workers.dev` address (or the person's own domain), and Cloudflare Access puts an email sign-in in front of it: only addresses on the list get a one-time code. Both fit within the free plan for one person or a household.

The person clicks through the dashboard and you guide them. You never sign in for them or handle their password. Dashboard labels change now and then; if one doesn't match, look for the nearest equivalent rather than stopping.

## 1. Account and the Worker

1. They create a free account at dash.cloudflare.com (or sign in).
2. **Workers & Pages › Create › Import a repository.** They connect GitHub, granting access to the workspace repo only, and pick it.
3. Settings for the build:
   - **Project name:** must match `name` in `site/wrangler.jsonc` (default `notebook`). Change the file instead if they want another name.
   - **Root directory (path):** `site`
   - **Build command:** `npm run build`
   - **Deploy command:** `npx wrangler deploy`
   - **Variable:** `NODE_VERSION` = `24`
   - **Production branch:** `main`. Leave preview builds off: `site/wrangler.jsonc` sets `preview_urls: false`, so there are no unprotected preview addresses.
4. Deploy. The first build takes a minute or two. The first Worker on an account asks them to pick a `workers.dev` subdomain. It's visible in the address, so suggest something that doesn't include their full name.

**Don't share the address yet:** it's public until step 2 is done.

## 2. Lock it with Access

1. Open the Worker › **Settings › Domains & Routes**. On the `workers.dev` row, turn on **Cloudflare Access**. If the account has never used Zero Trust, Cloudflare first asks them to choose a team name and the **Free** plan. It may ask for a card even for the free plan, and the free plan doesn't charge it.
2. Open the Access application it created (**Zero Trust › Access › Applications**) and edit its policy: **Action: Allow**, **Include › Emails:** their own email address (and a partner's, if they want). Remove any broader rule, such as an everyone or email-domain rule.
3. Login method: the default **One-time PIN** (a code by email) is fine. Signing in with Google or GitHub can be added later.
4. Test in a private window: the address should show Cloudflare's sign-in page, and only their email should get a code.

## 3. Finish

- Put the `https://<name>.<subdomain>.workers.dev` address in `url` in `site/site.config.mjs`, then commit and push. That push also checks that automatic deploys work: watch the Worker's Deployments tab.
- Optional custom domain: the domain has to be on Cloudflare. Add it under **Settings › Domains & Routes › Add › Custom domain**, then add that hostname to the same Access application, so both addresses are protected.
- Record it in the workspace `README.md`: hosted on Cloudflare Workers (Worker `<name>`), built from `main`, root `site`, protected by Cloudflare Access (one allowed email).
