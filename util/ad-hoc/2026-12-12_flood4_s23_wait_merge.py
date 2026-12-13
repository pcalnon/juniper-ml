#!/usr/bin/env python3
"""Session 23: wait (<= 55 min) for a juniper-ml PR to merge; then fetch origin main into S and print the result.

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 23)
Author: Paul Calnon
Created: 2026-12-12
Status: ad-hoc -- written and run by session 23 from tmp/flood4/session23/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session23/STATE_S23.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_flood4-session23-local-main-and-d11-landed-rulings-s23-builders-next.md
"""
from pathlib import Path
import subprocess, sys, time
pr = sys.argv[1]; S = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast"
t0 = time.time()
while time.time() - t0 < 3300:
    r = subprocess.run(["gh", "pr", "view", pr, "--repo", "pcalnon/juniper-ml", "--json", "state,mergedAt,mergeCommit,headRefOid,autoMergeRequest"], capture_output=True, text=True)
    if r.returncode == 0 and '"state":"MERGED"' in r.stdout.replace(" ", ""):
        print("MERGED", r.stdout.strip()); subprocess.run(["git", "-C", S, "fetch", "origin", "main", "--quiet"])
        print("origin/main now", subprocess.run(["git", "-C", S, "log", "-1", "--format=%h %s", "refs/remotes/origin/main"], capture_output=True, text=True).stdout.strip()); sys.exit(0)
    if r.returncode == 0 and '"state":"CLOSED"' in r.stdout.replace(" ", ""):
        print("CLOSED without merge", r.stdout.strip()); sys.exit(2)
    time.sleep(60)
print("TIMEOUT; last:", r.stdout.strip()[:300]); sys.exit(1)
