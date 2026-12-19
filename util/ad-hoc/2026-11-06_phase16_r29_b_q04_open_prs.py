#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q04_open_prs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""From a saved `gh pr list --json number,headRefName,createdAt,files` (argv[1]), #2360's path list (argv[2]) and
the branch's path list (argv[3]), print: the open PR count, paths counted by PR and distinct, the PRs sharing a
path with #2360 (other than #2360) and the shared paths, any PR sharing a branch path, any PR whose head names
phase16/phase17, and the PRs created after a cutoff (argv[4])."""
import json
import sys
from pathlib import Path

prs = json.loads(Path(sys.argv[1]).read_text())
p2360 = set(Path(sys.argv[2]).read_text().split("\n")) - {""}
branch = set(Path(sys.argv[3]).read_text().split("\n")) - {""}
cutoff = sys.argv[4] if len(sys.argv) > 4 else "2026-11-06T13:49:57Z"
byp = 0
distinct = set()
sharing = []
shared_paths = set()
branch_hits = []
for pr in prs:
    paths = {f["path"] for f in pr.get("files") or []}
    byp += len(paths)
    distinct |= paths
    if pr["number"] != 2360:
        s = paths & p2360
        if s:
            sharing.append(pr["number"])
            shared_paths |= s
    b = paths & branch
    if b:
        branch_hits.append((pr["number"], sorted(b)[:5]))
print("open PRs:", len(prs), "paths by PR:", byp, "distinct:", len(distinct))
print("sharing with #2360:", len(sharing), "shared paths:", len(shared_paths))
for p in sorted(shared_paths):
    print("   ", p)
print("PRs touching a branch path:", branch_hits)
print("heads naming phase16/17:", [(p["number"], p["headRefName"]) for p in prs if "phase16" in p["headRefName"] or "phase17" in p["headRefName"]])
new = sorted((p["createdAt"], p["number"], p["headRefName"]) for p in prs if p["createdAt"] > cutoff)
print("created after", cutoff, ":", len(new))
for c in new:
    print("   ", c)
print("max files on one PR:", max((len(p.get("files") or []) for p in prs), default=0))
