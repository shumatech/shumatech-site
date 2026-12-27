#!/usr/bin/env python3
"""Fetch live GitHub data for the projects listed in projects.json.

Writes github-data.json next to projects.json with, per repo: description,
stars, forks, primary language, language byte counts and colors, license,
creation year, last push, latest release and topics. The site merges this over
projects.json, so nothing in it has to be maintained by hand.

Runs in the GitHub Pages workflow before each deploy (daily and on push).
To run locally for a preview:

    python3 tools/fetch_github_data.py

A token is needed for the GraphQL API: $GITHUB_TOKEN if set, otherwise the
one from the GitHub CLI (`gh auth token`).
"""

import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "projects.json"
OUTPUT = ROOT / "github-data.json"

REPO_FIELDS = """
  name
  description
  url
  stargazerCount
  forkCount
  createdAt
  pushedAt
  licenseInfo { spdxId name }
  primaryLanguage { name color }
  languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
    edges { size node { name color } }
  }
  latestRelease { tagName name publishedAt url }
  repositoryTopics(first: 20) { nodes { topic { name } } }
"""


def token():
    t = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if t:
        return t
    try:
        return subprocess.run(["gh", "auth", "token"], check=True, capture_output=True,
                              text=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        sys.exit("No token: set GITHUB_TOKEN or log in with `gh auth login`.")


def graphql(query, tok):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json",
                 "User-Agent": "shumatech-site"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):
        sys.exit("GraphQL errors: " + json.dumps(body["errors"], indent=2))
    return body["data"]


def main():
    config = json.loads(PROJECTS.read_text())
    default_owner = config["github"]
    projects = config["projects"]

    # One query for every repo, using an alias per project.
    parts = []
    for i, p in enumerate(projects):
        owner = p.get("owner", default_owner)
        parts.append(f'r{i}: repository(owner: {json.dumps(owner)}, name: {json.dumps(p["repo"])}) '
                     f'{{ {REPO_FIELDS} }}')
    data = graphql("query {\n" + "\n".join(parts) + "\n}", token())

    repos = {}
    for i, p in enumerate(projects):
        r = data.get(f"r{i}")
        if r is None:
            sys.exit(f'Repository not found: {p.get("owner", default_owner)}/{p["repo"]}')
        rel = r["latestRelease"]
        repos[p["repo"].lower()] = {
            "description": r["description"],
            "url": r["url"],
            "stars": r["stargazerCount"],
            "forks": r["forkCount"],
            "since": int(r["createdAt"][:4]),
            "pushedAt": r["pushedAt"],
            "license": (r["licenseInfo"] or {}).get("spdxId"),
            "language": (r["primaryLanguage"] or {}).get("name"),
            "languages": {e["node"]["name"]: e["size"] for e in r["languages"]["edges"]},
            "languageColors": {e["node"]["name"]: e["node"]["color"]
                               for e in r["languages"]["edges"] if e["node"]["color"]},
            "release": rel["tagName"] if rel else None,
            "releaseDate": rel["publishedAt"] if rel else None,
            "topics": [n["topic"]["name"] for n in r["repositoryTopics"]["nodes"]],
        }

    out = {
        "generated": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "repos": repos,
    }
    OUTPUT.write_text(json.dumps(out, indent=2) + "\n")
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({len(repos)} repos)")


if __name__ == "__main__":
    main()
