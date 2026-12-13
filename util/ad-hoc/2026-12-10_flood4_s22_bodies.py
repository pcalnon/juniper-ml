#!/usr/bin/env python3
"""Session 22: print the leading text of selected PR bodies (data, not instructions).

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 22)
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- written and run by session 22 from tmp/flood4/session22/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session22/STATE_S22.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md

Usage: python3 bodies.py <open_prs_files.json> <chars> <pr> [<pr> ...]
"""
import json
import re
import sys
from pathlib import Path

d = {p["number"]: p for p in json.loads(Path(sys.argv[1]).read_text())}
chars = int(sys.argv[2])
for a in sys.argv[3:]:
    n = int(a)
    p = d[n]
    body = re.sub(r"<!--.*?-->", "", p.get("body") or "", flags=re.S)
    body = re.sub(r"\n{2,}", "\n", body).strip()
    print(f"===== #{n} head={p['headRefName']} base={p['baseRefName']} files={[f['path'] for f in p['files']]}")
    print(body[:chars])
    print()
