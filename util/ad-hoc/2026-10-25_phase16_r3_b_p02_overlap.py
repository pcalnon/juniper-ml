#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p02_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: intersect the paths main changed since f694a450 with the paths the branch changes."""
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
branch = {}
for ln in (OUT / "ns_f694_5b6f.txt").read_text().splitlines():
    st, path = ln.split("\t", 1)
    branch[path] = st
main = {}
for ln in (OUT / "main_since_f694_files.tsv").read_text().splitlines():
    if "\t" in ln:
        st, path = ln.split("\t", 1)
        main[path] = st
inter = sorted(set(branch) & set(main))
print("branch paths:", len(branch), "statuses:", sorted(set(branch.values())))
print("main paths since f694a450:", len(main))
print("intersection:", len(inter))
for p in inter:
    print("  ", branch[p], main[p], p)
# same directory neighbours
bdirs = {str(Path(p).parent) for p in branch}
for p in sorted(main):
    if str(Path(p).parent) in bdirs:
        print("same dir:", p)
