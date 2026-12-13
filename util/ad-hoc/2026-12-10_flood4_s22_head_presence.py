#!/usr/bin/env python3
"""Session 22: which open PRs' head branches still exist on origin, and does each match the PR's headRefOid.

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 22)
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- written and run by session 22 from tmp/flood4/session22/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session22/STATE_S22.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md

Usage: python3 head_presence.py <open_prs_files.json> <ls_remote_heads.txt>
"""
import json
import sys
from pathlib import Path

prs = json.loads(Path(sys.argv[1]).read_text())
heads = {}
for line in Path(sys.argv[2]).read_text().splitlines():
    sha, ref = line.split()
    heads[ref[len("refs/heads/"):]] = sha

missing, moved, ok = [], [], []
for p in sorted(prs, key=lambda p: p["number"]):
    h = p["headRefName"]
    if h not in heads:
        missing.append((p["number"], h))
    elif heads[h] != p["headRefOid"]:
        moved.append((p["number"], h, heads[h][:8], p["headRefOid"][:8]))
    else:
        ok.append(p["number"])
print(f"head present and == headRefOid: {len(ok)}")
print(f"head branch MISSING on origin: {len(missing)}")
for n, h in missing:
    print(f"  #{n} {h}")
print(f"head present but != headRefOid: {len(moved)}")
for row in moved:
    print("  #%d %s origin=%s pr=%s" % row)
