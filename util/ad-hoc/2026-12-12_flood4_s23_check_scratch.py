#!/usr/bin/env python3
"""Session 23: confirm a lane's scratch repo is clean at its manifest head and its files match the manifest sha256.

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 23)
Author: Paul Calnon
Created: 2026-12-12
Status: ad-hoc -- written and run by session 23 from tmp/flood4/session23/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session23/STATE_S23.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_flood4-session23-local-main-and-d11-landed-rulings-s23-builders-next.md
"""
import hashlib, json, os, subprocess, sys
from pathlib import Path
S = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast"
lane = Path(sys.argv[1]); m = json.loads((lane / "manifest.json").read_text()); repo = Path(m["repo"])
e = dict(os.environ); e["GIT_CEILING_DIRECTORIES"] = f"{S}/tmp:{e.get('GIT_CEILING_DIRECTORIES','')}".rstrip(":")
g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, env=e).stdout.strip()
print("HEAD", g("rev-parse", "HEAD")[:10], "manifest head", m["head"][:10], "parent", g("rev-parse", "HEAD~1")[:10], "base", m["base"][:10])
print("status:", g("status", "--porcelain", "--untracked-files=no") or "clean")
bad = 0
for f in m["files"]:
    if f.get("status") == "D": continue
    h = hashlib.sha256((repo / f["path"]).read_bytes()).hexdigest()
    if f.get("sha256") and h != f["sha256"]: bad += 1; print("SHA MISMATCH", f["path"])
print("files", len(m["files"]), "sha mismatches", bad)
print("trailer:", [l for l in g("log", "-1", "--format=%B").splitlines() if l.startswith(("Allow-Symbol-Loss", "Co-Authored", "Claude-Session"))])
