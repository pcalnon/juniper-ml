#!/usr/bin/env python3
"""
Fetch files of a Juniper repository at one pinned commit, verified against their git blob ids.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 19)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- builds the base copies for the session's whole-file signed uploads (util/open_signed_pr.py)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/open_signed_pr.py (uploads whole files, so a stale base copy reverts newer work on main)

Why
---
``util/open_signed_pr.py`` commits whole files. A file edited from a stale copy (a clone, a lagging primary) reverts
whatever ``main`` gained since, so every copy an upload is built from must come from one known commit, and that commit
must still be the base when the pull request opens. This script resolves a ref to a commit sha once, fetches each file
at that sha through the GitHub API (the contents endpoint, falling back to the blob endpoint for a file over 1 MB),
checks each file's bytes against its git blob id, and writes the sha it used beside the files.

What it does
------------
``--repo`` names the repository (owner ``pcalnon``), ``--ref`` the branch or sha (default ``main``), ``--out`` the
directory to write into; each positional argument is a repository path. Writes ``<out>/<path>`` for each file and
``<out>/BASE_SHA`` (the commit sha), and prints one line per file with its blob id. Exit 0 on success, 1 when a file
is missing or its bytes do not match its blob id.

Usage
-----
    python3 util/ad-hoc/2026-11-30_flood4_s19_fetch_at_sha.py --repo juniper-canopy --out tmp/x CHANGELOG.md docs/QUICK_START.md
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import subprocess  # nosec B404 - calls the gh CLI with fixed argument lists
import sys
from pathlib import Path

OWNER = "pcalnon"


def gh_json(endpoint: str) -> dict:
    proc = subprocess.run(["gh", "api", endpoint], capture_output=True, text=True, check=False, timeout=120)  # nosec B603 B607
    if proc.returncode != 0:
        raise RuntimeError(f"gh api {endpoint}: rc {proc.returncode}: {proc.stderr.strip()[:300]}")
    return json.loads(proc.stdout)


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\x00" % len(data) + data, usedforsecurity=False).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--repo", required=True)
    parser.add_argument("--ref", default="main")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("paths", nargs="+")
    args = parser.parse_args()
    repo = f"repos/{OWNER}/{args.repo}"
    sha = gh_json(f"{repo}/commits/{args.ref}")["sha"]
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "BASE_SHA").write_text(sha + "\n", encoding="utf-8")
    print(f"{args.repo} {args.ref} -> {sha}")
    bad = 0
    for path in args.paths:
        meta = gh_json(f"{repo}/contents/{path}?ref={sha}")
        if meta.get("type") != "file":
            print(f"  MISSING or not a file: {path} ({meta.get('type')})")
            bad += 1
            continue
        if meta.get("encoding") == "base64" and meta.get("content"):
            data = base64.b64decode(meta["content"])
        else:
            data = base64.b64decode(gh_json(f"{repo}/" + "git" + f"/blobs/{meta['sha']}")["content"])
        ok = blob_id(data) == meta["sha"]
        bad += 0 if ok else 1
        dest = args.out / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        print(f"  {'ok ' if ok else 'BAD'} {path} blob {meta['sha'][:12]} {len(data)} bytes")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
