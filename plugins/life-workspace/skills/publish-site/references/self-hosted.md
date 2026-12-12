# Self-hosted (home server or NAS) over Tailscale

For people who already run a home server. The server keeps a read-only clone of the workspace and rebuilds the site when `main` changes. Caddy serves the built files on the server only, and Tailscale makes them reachable from the person's own devices, over HTTPS, with no ports opened to the internet. Adapt the paths and tools to what they already run (Docker, Unraid, a NAS app store, plain systemd).

## 1. A read-only clone on the server

1. On the server, make an SSH key for this clone only: `ssh-keygen -t ed25519 -f ~/.ssh/notebook_deploy -N ""`.
2. The person adds the public key to the repo on GitHub as a **deploy key, read-only** (repo › Settings › Deploy keys).
3. Clone it: `GIT_SSH_COMMAND="ssh -i ~/.ssh/notebook_deploy" git clone git@github.com:<user>/<repo>.git /srv/notebook`, then `git -C /srv/notebook config core.sshCommand "ssh -i ~/.ssh/notebook_deploy"`.
4. Node 22 or newer on the server (or run the build in a `node:24` container).

## 2. Rebuild when main changes

`/srv/notebook-update.sh`:

```sh
#!/bin/sh
# Pull the workspace and rebuild the site when main has moved.
set -e
cd /srv/notebook
before=$(git rev-parse HEAD)
git pull --quiet --ff-only
after=$(git rev-parse HEAD)
if [ "$before" != "$after" ] || [ ! -d site/dist ]; then
	cd site && npm ci --silent && npm run --silent build
fi
```

Run it every 10 minutes from cron (`*/10 * * * * /srv/notebook-update.sh >> /var/log/notebook.log 2>&1`), or from the NAS's scheduler.

## 3. Serve it on the server only

`docker-compose.yml`:

```yaml
services:
  notebook:
    image: caddy:2
    restart: unless-stopped
    ports:
      - "127.0.0.1:8080:80"      # the server only; Tailscale exposes it below
    volumes:
      - /srv/notebook/site/dist:/usr/share/caddy:ro
```

## 4. Reach it over Tailscale

With Tailscale on the server and on their phone and laptop:

```bash
tailscale serve --bg --https=443 http://127.0.0.1:8080
```

The site is then at `https://<server-name>.<tailnet>.ts.net` from their own devices only. Put that address in `url` in `site/site.config.mjs`.

Check from a device that isn't on Tailscale (a phone on cellular data with Tailscale off): the address must not load.

## Alternatives

- **Cloudflare Tunnel plus Access** instead of Tailscale: reachable from anywhere with an email sign-in, without opening ports. Set up the Access policy before the tunnel goes live.
- **No container:** any static web server pointed at `site/dist` works, provided it listens only on `127.0.0.1` or the Tailscale interface.
