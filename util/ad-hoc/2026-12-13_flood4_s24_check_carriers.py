#!/usr/bin/env python3
"""Session 24: Integrity check: each carrier lane's manifest sha256s vs its scratch head's blobs and working tree.

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 24)
Author: Paul Calnon
Created: 2026-12-13
Status: ad-hoc -- written and run by session 24 from tmp/flood4/session24/i2/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session24/STATE_S24.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-13_flood4-session24-all-27-cursor-prs-landed-rulings-s24-followups-next.md

Usage: python3 2026-12-13_flood4_s24_check_carriers.py LANE_DIR [LANE_DIR ...]
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

S = Path(str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast")
env = dict(os.environ)
env["GIT_CEILING_DIRECTORIES"] = str(S / "tmp") + (":" + env["GIT_CEILING_DIRECTORIES"] if env.get("GIT_CEILING_DIRECTORIES") else "")


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, env=env, check=False)


problems = 0
for lane in sys.argv[1:]:
    m = json.loads(Path(Path(lane) / "manifest.json").read_text())
    repo = Path(m["repo"])
    head = m["head"]
    r = git(repo, "rev-parse", "HEAD")
    cur = r.stdout.decode().strip()
    st = git(repo, "status", "--porcelain", "--untracked-files=no").stdout.decode()
    print(f"== {lane}: repo HEAD {cur[:8]} (manifest head {head[:8]}) {'OK' if cur == head else 'DIFFERENT'}; tracked changes: {len(st.splitlines())}")
    if cur != head or st.strip():
        problems += 1
        print(st[:2000])
    for f in m["files"]:
        p = f["path"]
        want = f.get("sha256")
        if f.get("status") == "D":
            continue
        blob = git(repo, "show", f"{head}:{p}")
        hb = hashlib.sha256(blob.stdout).hexdigest() if blob.returncode == 0 else None
        wt = repo / p
        hw = hashlib.sha256(wt.read_bytes()).hexdigest() if wt.exists() else None
        ok = (hb == want) and (hw == want)
        if not ok:
            problems += 1
        print(f"   {'ok ' if ok else 'BAD'} {p}  blob={'=' if hb == want else hb}  wt={'=' if hw == want else hw}")
print("PROBLEMS:", problems)
