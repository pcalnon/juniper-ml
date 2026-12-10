#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/recount_open_prs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Recount an open-PR path listing ("<pr> <path>" per line): PRs, paths counted by PR, distinct paths, and the PRs
(other than #2360) sharing a path with #2360, with the shared paths. Optionally the branch's path list for overlap."""
import sys
from collections import defaultdict

listing = sys.argv[1]
branch = set()
if len(sys.argv) > 2:
    with open(sys.argv[2], encoding="utf-8") as fh:
        branch = {ln.rstrip("\n") for ln in fh if ln.strip()}
by_pr = defaultdict(set)
with open(listing, encoding="utf-8") as fh:
    for ln in fh:
        ln = ln.rstrip("\n")
        if not ln.strip():
            continue
        pr, _, path = ln.partition(" ")
        by_pr[pr].add(path)
counted = sum(len(v) for v in by_pr.values())
distinct = set().union(*by_pr.values()) if by_pr else set()
p2360 = by_pr.get("2360", set())
sharing = {pr: (paths & p2360) for pr, paths in by_pr.items() if pr != "2360" and paths & p2360}
shared_union = set().union(*sharing.values()) if sharing else set()
print(f"PRs {len(by_pr)}; counted by PR {counted}; distinct {len(distinct)}; #2360 paths {len(p2360)}; "
      f"PRs sharing with #2360 {len(sharing)}; shared paths {len(shared_union)}; branch overlap {len(distinct & branch)}")
for p in sorted(shared_union):
    print("   ", p)
