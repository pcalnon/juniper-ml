#!/usr/bin/env python3
"""Session 23: run unittest suites in a scratch repo with S/tmp first in the git ceiling. Usage: run_suites.py REPO PY SUITE...

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 23)
Author: Paul Calnon
Created: 2026-12-12
Status: ad-hoc -- written and run by session 23 from tmp/flood4/session23/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session23/STATE_S23.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_flood4-session23-local-main-and-d11-landed-rulings-s23-builders-next.md
"""
from pathlib import Path
import os, subprocess, sys, time
S = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast"
repo, py, suites = sys.argv[1], sys.argv[2], sys.argv[3:]
e = dict(os.environ); e["GIT_CEILING_DIRECTORIES"] = f"{S}/tmp:{e.get('GIT_CEILING_DIRECTORIES','')}".rstrip(":")
for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"): e.pop(k, None)
bad = 0
for s in suites:
    t = time.time(); r = subprocess.run([py, "-m", "unittest", s], cwd=repo, env=e, capture_output=True, text=True)
    tail = (r.stderr.strip().splitlines() or [""])[-1]
    print(f"{'OK ' if r.returncode == 0 else 'FAIL'} {s} ({time.time()-t:.0f}s) {tail[:120]}")
    bad += r.returncode != 0
print("failed suites:", bad); sys.exit(1 if bad else 0)
