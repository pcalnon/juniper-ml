#!/usr/bin/env python3
"""Session 23: show the round-3 delta of the local-main carrier (16654e59 -> 8863585b) for util/local_main_sync.py.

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
repo = f"{S}/tmp/flood4/session23/val/localmain/repo"
e = dict(os.environ); e["GIT_CEILING_DIRECTORIES"] = f"{S}/tmp:{e.get('GIT_CEILING_DIRECTORIES','')}".rstrip(":")
args = sys.argv[1:] or ["util/local_main_sync.py"]
r = subprocess.run(["git", "-C", repo, "diff", "--stat", "16654e59", "8863585b"], capture_output=True, text=True, env=e)
print(r.stdout)
r = subprocess.run(["git", "-C", repo, "diff", "-U2", "16654e59", "8863585b", "--", *args], capture_output=True, text=True, env=e)
print(r.stdout[:9000])
