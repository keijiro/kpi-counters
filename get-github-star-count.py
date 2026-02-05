#!/usr/bin/env python3
import os
import requests
import time
from datetime import date

USERNAME = "keijiro"
PER_PAGE = 100

TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    raise RuntimeError("GITHUB_TOKEN is not set")

HEADERS = {
    "Authorization": f"token {TOKEN}",
    "Accept": "application/vnd.github+json",
}

def stream_repo_stars(write_row):
    page = 1

    while True:
        print(f"Page: {page}")

        params = {
            "q": f"user:{USERNAME} fork:false",
            "per_page": PER_PAGE,
            "page": page,
        }

        resp = requests.get(
            "https://api.github.com/search/repositories",
            headers=HEADERS,
            params=params,
        )
        resp.raise_for_status()

        data = resp.json()
        items = data.get("items", [])

        if not items:
            break

        for repo in items:
            name = repo.get("name", "")
            stars = repo.get("stargazers_count", 0)
            write_row(name, stars)

        # Search API is rate-limited (30 req/min)
        time.sleep(2)
        page += 1

if __name__ == "__main__":
    out_path = f"github-stars-{date.today().isoformat()}.csv"
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        def write_row(name, stars):
            line = f"{name},{stars}\n"
            f.write(line)
            print(line, end="")

        f.write("repo,stars\n")
        print("repo,stars")
        stream_repo_stars(write_row)
