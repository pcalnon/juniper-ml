#!/usr/bin/env python3
"""Session 23: run one suite verbosely in a scratch repo (S/tmp ceiling) and print skip/ok/fail lines. Usage: REPO PY SUITE

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 23)
Author: Paul Calnon
Created: 2026-12-12
Status: ad-hoc -- written and run by session 23 from tmp/flood4/session23/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session23/STATE_S23.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_flood4-session23-local-main-and-d11-landed-rulings-s23-builders-next.md
"""
from pathlib import Path
import os, subprocess, sys
S = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast"
repo, py, suite = sys.argv[1:4]
e = dict(os.environ); e["GIT_CEILING_DIRECTORIES"] = f"{S}/tmp:{e.get('GIT_CEILING_DIRECTORIES','')}".rstrip(":")
r = subprocess.run([py, "-m", "unittest", "-v", suite], cwd=repo, env=e, capture_output=True, text=True)
lines = r.stderr.splitlines()
for ln in lines:
    if "maintenance" in ln.lower() or "skipped" in ln.lower() or "FAIL" in ln or "ERROR" in ln:
        print(ln[:200])
print(lines[-1] if lines else "", "rc", r.returncode)
