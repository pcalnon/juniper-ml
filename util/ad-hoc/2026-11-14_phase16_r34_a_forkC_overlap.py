#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkC/overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A fork C: main's counts past f694a450 and its path overlap with the branch.

Reads the files written by plain `git rev-list --count` / `git diff --name-only` commands in this directory.
"""
from pathlib import Path

here = Path(__file__).parent
branch = set(here.joinpath("branch_paths_1e5a.txt").read_text().split("\n")) - {""}
print(f"branch paths f694a450..1e5ac104: {len(branch)}")
for tag in ("15b5", "c85c", "f958"):
    count = here.joinpath(f"ml_count_{tag}.txt").read_text().strip()
    paths = set(here.joinpath(f"ml_paths_{tag}.txt").read_text().split("\n")) - {""}
    both = sorted(paths & branch)
    print(f"main at {tag}: {count} commits, {len(paths)} paths past f694a450, {len(both)} shared with the branch")
    for p in both[:10]:
        print("   shared:", p)
