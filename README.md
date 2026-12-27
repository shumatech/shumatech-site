# shumatech-site

Source for [www.shumatech.com](https://www.shumatech.com), a showcase of
ShumaTech open-source projects. It's a plain static site, no framework,
deployed to GitHub Pages by a workflow that also pulls in fresh GitHub data
(stars, forks, languages, license, latest release) every day.

```
index.html              Home page shell (header, hero, footer)
404.html                "Page has moved" page for old shumatech.com links
projects.json           The project list (the only file to edit to add a project)
github-data.json        Generated GitHub data (not committed; see below)
tools/fetch_github_data.py  Generates github-data.json
.github/workflows/pages.yml Deploys the site on push and daily
assets/css/theme.css    Color schemes (every color is a variable here)
assets/css/site.css     Layout and components (uses only theme variables)
assets/js/site.js       Renders the cards, filters, stats and language bar
assets/screenshots/     Card images
assets/img/favicon.svg  Tab icon
CNAME                   Custom domain for GitHub Pages
.nojekyll               Serve files as-is
```

## Preview locally

The page loads its data with `fetch`, so open it through a web server rather
than as a file. Generate the GitHub data first (uses your `gh` login):

```sh
python3 tools/fetch_github_data.py
python3 -m http.server 8000
# then browse to http://localhost:8000
```

Without `github-data.json` the page still works, but cards show no stars,
forks, language, license or release.

## Adding a project

1. Add a screenshot to `assets/screenshots/`. Keep it around 1000 px wide;
   WebP keeps it small:
   `magick ~/Repos/foo/docs/screenshot.png -resize '1000x>' -quality 85 assets/screenshots/foo.webp`
2. Add an entry to the `projects` array in `projects.json`. Cards appear in
   the order listed.

```json
{
  "repo": "foo",
  "name": "Foo",
  "description": "One or two sentences about what it does.",
  "language": "Go",
  "license": "MIT",
  "tags": ["Audio"],
  "image": { "src": "/assets/screenshots/foo.webp", "alt": "What the screenshot shows" }
}
```

| Field | Required | Notes |
|---|---|---|
| `repo` | yes | GitHub repository name under `shumatech`. Also the card's anchor, e.g. `/#foo`. |
| `name` | yes | Display name. |
| `description` | no | Short summary shown on the card. Leave it out to use the repo's GitHub description. |
| `tags` | no | Filter categories. Buttons are created from the tags in use. |
| `badge` | no | `"Featured"` (accent) or `"New"` (green). Any other text uses the plain style. |
| `image` | one of | `src`, `alt`, and optional `position` (CSS `object-position`, default `left top`) to choose which part of the screenshot shows in the card. Clicking the card image opens it full size in a pop-up; add `full` to show a different, larger file there. |
| `terminal` | one of | Instead of an image: lines of console output. A line is a string, `{ "cmd": "..." }` for a command (drawn with a `$` prompt), or `{ "ok": "..." }` for a success line. |
| `homepage` | no | Adds a "Docs" button linking there. |
| `url`, `releasesUrl`, `owner` | no | Overrides for a repo outside `github.com/shumatech`. |
| `release` | no | Set to `false` to hide the Releases button. |

Top-level settings:

| Field | Notes |
|---|---|
| `github` | GitHub account that owns the repos. |
| `languageBar` | `"projects"` (default): share of projects by main language. `"bytes"`: share of all code, as GitHub measures it (sap's Rust would dominate). |
| `languageColors` | Overrides GitHub's language colors, e.g. C, whose GitHub color (#555555) is invisible on a dark background. |

## GitHub data

Everything that GitHub already knows is fetched, not written by hand:
stars, forks, main language, language sizes and colors, license, year
created and latest release. `tools/fetch_github_data.py` queries the GitHub
GraphQL API for every repo in `projects.json` and writes `github-data.json`;
the page merges it under `projects.json`. Any field written in
`projects.json` (for example `"language"` or `"license"`) wins over the
fetched value.

The deploy workflow runs the script on every push to `main` and once a day,
so the live site is never more than a day out of date. You can also run it
from the Actions tab (*Deploy site → Run workflow*). `github-data.json` is not
committed, so the daily refresh adds no commits.

The hero stats (project count, total stars, first year) and the Languages bar
are computed from the merged data.

## Changing the color scheme

All colors are CSS variables in `assets/css/theme.css`. Either edit the values
in `:root`, or switch to a preset by adding `data-theme` to the `<html>` tag in
both `index.html` and `404.html`:

```html
<html lang="en" data-theme="ocean">     <!-- teal -->
<html lang="en" data-theme="phosphor">  <!-- green-screen terminal -->
<html lang="en" data-theme="paper">     <!-- light -->
```

To make your own, copy a `[data-theme]` block in `theme.css`, rename it and
change the values. Two places hold a hard-coded color and should be updated by
hand: the favicon (`assets/img/favicon.svg`) and the `theme-color` meta tag
(browser chrome color on mobile) in the two HTML files.

## Hosting

GitHub Pages serves the site at `www.shumatech.com` (see `CNAME`), deployed
by `.github/workflows/pages.yml`. In the repo's Settings → Pages, the source
must be **GitHub Actions**. Pushing to `main` publishes the site.

DNS is at DigitalOcean: apex `A` records point to GitHub Pages and `www` is a
`CNAME` to `shumatech.github.io`. HTTPS is enforced.

GitHub turns off scheduled workflows in repos with no activity for 60 days.
The workflow's `keepalive` job re-enables itself through the API each day to
reset that timer, so the daily refresh keeps running.
