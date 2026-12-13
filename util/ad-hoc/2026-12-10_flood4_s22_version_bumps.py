#!/usr/bin/env python3
"""Session 22: which open PRs change docs/REFERENCE.md's version / date header lines (the stamp every merge moves).

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 22)
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- written and run by session 22 from tmp/flood4/session22/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session22/STATE_S22.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md

Usage: python3 version_bumps.py <repo_root> <predict_batch.json>
"""
import json
import re
import subprocess
import sys
from pathlib import Path

repo = sys.argv[1]
rep = json.loads(Path(sys.argv[2]).read_text())
pat = re.compile(r"^[-+](\*\*Version\*\*|\*\*Last Updated\*\*|\*\*Version:|Version:)")
stamp, nostamp = [], []
for v in rep["prs"]:
    n = v["pr"]
    out = subprocess.run(["git", "-C", repo, "diff", f"origin/main...origin/prhead/{n}", "--", "docs/REFERENCE.md"], capture_output=True, text=True).stdout
    if not out:
        continue
    lines = [ln for ln in out.splitlines() if pat.match(ln)]
    (stamp if lines else nostamp).append((n, lines[:2]))
print(f"PRs whose REFERENCE.md diff moves the header stamp: {len(stamp)}")
for n, ls in stamp[:6]:
    print(" ", n, ls)
print(f"PRs touching REFERENCE.md WITHOUT a stamp change: {len(nostamp)} {[n for n, _ in nostamp]}")
hdr = subprocess.run(["git", "-C", repo, "show", "origin/main:docs/REFERENCE.md"], capture_output=True, text=True).stdout.splitlines()[:12]
print("main's header:", [h for h in hdr if "Version" in h or "Updated" in h])
