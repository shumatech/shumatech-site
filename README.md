# shumatech-offline

Placeholder "site offline" page for shumatech.com, served by GitHub Pages
while the real site is down.

- `index.html` — the offline page (self-contained; only external asset is `/logo.png`)
- `404.html` — identical copy, so any old deep link (e.g. `/dro-350/`, `/web/node/42`)
  shows the offline page instead of GitHub's default 404
- `CNAME` — custom domain for GitHub Pages (`www.shumatech.com`)
- `.nojekyll` — serve files as-is, skip Jekyll

If you edit `index.html`, copy it over `404.html` too: `cp index.html 404.html`.

## Setup

1. Push to a **public** GitHub repo (Pages on private repos needs a paid plan).
2. Settings → Pages → Source: *Deploy from a branch*, `main` / `(root)`.
   Custom domain should pick up `www.shumatech.com` from `CNAME`.
3. DNS (DigitalOcean → Networking → Domains → shumatech.com):
   - delete the old A records for `@`, `www`, `esquilo` (167.71.85.214)
   - `A  @` → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - `CNAME www` → `<github-username>.github.io.`
   - leave the Zoho MX / SPF / verification TXT records alone
4. GitHub account Settings → Pages → *Add a domain* → verify `shumatech.com`
   (adds a `_github-pages-challenge-<user>` TXT record; prevents domain takeover).
5. Once the certificate is issued, tick **Enforce HTTPS**.

The apex `shumatech.com` redirects to `www.shumatech.com` automatically.
