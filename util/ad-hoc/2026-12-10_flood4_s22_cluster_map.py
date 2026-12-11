#!/usr/bin/env python3
"""Session 22: the file -> PR cluster map and the stack tree of the new Cursor flood (API file lists).

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 22)
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- written and run by session 22 from tmp/flood4/session22/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session22/STATE_S22.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md

Usage: python3 cluster_map.py <open_prs_initial.json> <open_prs_files.json>
"""
import collections
import json
import sys
from pathlib import Path

meta = {p["number"]: p for p in json.loads(Path(sys.argv[1]).read_text())}
files_d = {p["number"]: p for p in json.loads(Path(sys.argv[2]).read_text())}

cursor = sorted(n for n, p in meta.items() if p["author"]["login"] == "app/cursor")
files = collections.defaultdict(list)
for n in cursor:
    for f in files_d[n]["files"]:
        files[f["path"]].append(n)

print("== files touched by >1 Cursor PR (API lists; stacked PRs list their base's files too) ==")
for f, ns in sorted(files.items(), key=lambda kv: (-len(kv[1]), kv[0])):
    if len(ns) > 1:
        print(f"{len(ns):3d} {f}  {sorted(ns)}")
print()
print("== single-PR files ==")
for f, ns in sorted(files.items()):
    if len(ns) == 1:
        print(f"  {ns[0]} {f}")

# stack tree: base branch -> the PR whose head is that branch
head_to_pr = {files_d[n]["headRefName"]: n for n in files_d}
print()
print("== stacks (child -> base PR) ==")
for n in cursor:
    base = files_d[n]["baseRefName"]
    if base != "main":
        parent = head_to_pr.get(base)
        pstate = "OPEN" if parent else "no open PR has this head"
        print(f"  #{n} on {base} -> #{parent} ({pstate})")
