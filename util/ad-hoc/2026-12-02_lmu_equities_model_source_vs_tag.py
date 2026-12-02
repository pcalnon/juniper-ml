#!/usr/bin/env python3
"""
Compare the installed juniper-recurrence-model source with a git tag's tree on GitHub, by git blob sha (read-only).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-02
Status: ad-hoc -- investigation (LMU equities skill study, round-2 check of note B.6)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md (B.6)

Lists the tag's `.py` files under the package, hashes the local ones the way git does (sha1 of "blob <size>\\0" +
bytes), and prints a unified diff for every file that differs. Runs no git command: the tag's tree and blobs come from
the GitHub API through `gh`. Usage:
    python3 util/ad-hoc/2026-12-02_lmu_equities_model_source_vs_tag.py TAG LOCAL_PACKAGE_DIR
"""

from __future__ import annotations

import base64
import difflib
import hashlib
import json
import os
import subprocess
import sys

PREFIX = "juniper-recurrence-model/juniper_recurrence_model/"


def gh_json(path: str) -> dict:
    return json.loads(subprocess.run(["gh", "api", path], capture_output=True, text=True, check=True).stdout)


def blob_sha(path: str) -> str:
    with open(path, "rb") as fh:
        data = fh.read()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main() -> int:
    tag, local_root = sys.argv[1], sys.argv[2]
    tree = gh_json(f"repos/pcalnon/juniper-recurrence/git/trees/{tag}?recursive=1")
    remote = {e["path"][len(PREFIX) :]: e["sha"] for e in tree["tree"] if e["type"] == "blob" and e["path"].startswith(PREFIX) and e["path"].endswith(".py")}
    local = {}
    for dirpath, _, files in os.walk(local_root):
        for f in files:
            if f.endswith(".py"):
                p = os.path.join(dirpath, f)
                local[os.path.relpath(p, local_root)] = blob_sha(p)
    same = sorted(k for k in local if remote.get(k) == local[k])
    differ = sorted(k for k in local if k in remote and remote[k] != local[k])
    print(f"tag {tag}: {len(remote)} .py files; local {len(local)}; identical {len(same)}; differ {differ}; only local {sorted(set(local) - set(remote))}; only in tag {sorted(set(remote) - set(local))}")
    for k in differ:
        tag_text = base64.b64decode(gh_json(f"repos/pcalnon/juniper-recurrence/git/blobs/{remote[k]}")["content"]).decode().splitlines()
        with open(os.path.join(local_root, k)) as fh:
            loc_text = fh.read().splitlines()
        for line in difflib.unified_diff(tag_text, loc_text, f"tag:{k}", f"local:{k}", n=0, lineterm=""):
            print("   ", line[:200])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
