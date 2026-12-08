#!/usr/bin/env python3
"""Refresh assets/log.svg with the latest public commits.

Uses the repos and commits REST endpoints. Set GITHUB_TOKEN to avoid rate limits (the
workflow passes the built-in token). Falls back to --sample for offline tests.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_assets  # noqa: E402

USER = gen_assets.HANDLE


def age(ts):
    t = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    s = int((datetime.now(timezone.utc) - t).total_seconds())
    for unit, n in (("d", 86400), ("h", 3600), ("m", 60)):
        if s >= n:
            return f"{s // n}{unit} ago"
    return "now"


def api(path):
    req = urllib.request.Request(
        f"https://api.github.com{path}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-log"},
    )
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def fetch():
    """Latest commits by USER in the 10 most recently pushed public repos."""
    found = []
    for repo in api(f"/users/{USER}/repos?sort=pushed&per_page=10"):
        name = repo["full_name"]
        try:
            commits = api(f"/repos/{name}/commits?author={USER}&per_page=8")
        except urllib.error.HTTPError as ex:  # e.g. 409 on an empty repo
            print("skipped", name, ex.code)
            continue
        for c in commits:
            lines = c["commit"]["message"].splitlines() or [""]
            found.append((c["commit"]["author"]["date"], c["sha"][:7], name, lines[0]))
    found.sort(reverse=True)
    return [(sha, name, msg, age(date)) for date, sha, name, msg in found[:8]]


if __name__ == "__main__":
    if "--sample" in sys.argv:
        ents = [
            ("a3f9c2e", "QDeinmaar/AI_Rev_agent", "add ghidra headless wrapper", "2h ago"),
            ("7be41d0", "QDeinmaar/EDR", "hook NtCreateThreadEx telemetry", "1d ago"),
            ("c0ffee1", "QDeinmaar/ST4F1T_CTF", "writeup: affine cipher key recovery", "3d ago"),
        ]
    else:
        try:
            ents = fetch()
        except Exception as ex:  # keep the old image if the API is unreachable
            print("fetch failed:", ex)
            sys.exit(0)
    if ents:
        gen_assets.main(entries=ents, only_log=True)
    else:
        print("no recent commits; leaving log.svg untouched")
