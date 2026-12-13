#!/usr/bin/env python3
"""Session 22: diff two `gh pr list` snapshots (number, author, headRefOid).

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 22)
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- written and run by session 22 from tmp/flood4/session22/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session22/STATE_S22.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md

Usage: python3 diff_open.py <older.json> <newer.json> [<older_files.json with headRefOid>]
"""
import collections
import json
import sys
from pathlib import Path

a = json.loads(Path(sys.argv[1]).read_text())
d = json.loads(Path(sys.argv[2]).read_text())
old = {p["number"] for p in a}
new = {p["number"] for p in d}
print("open now", len(d), dict(collections.Counter(p["author"]["login"] for p in d)))
print("gone since the older snapshot:", sorted(old - new))
print("new since:", sorted(new - old))
if len(sys.argv) > 3:
    oid = {p["number"]: p.get("headRefOid") for p in json.loads(Path(sys.argv[3]).read_text())}
    print("heads moved:", [p["number"] for p in d if p["number"] in oid and oid[p["number"]] != p.get("headRefOid")])
