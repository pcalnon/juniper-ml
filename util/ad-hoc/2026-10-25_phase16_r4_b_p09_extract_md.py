#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p09_extract_md.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 09: copy the branch's changed reports/**/*.md (and two base controls) out of the tars into
mdl/, keeping their repo paths, so markdownlint-cli 0.42.0 (the pinned hook) can lint the copies. Writes only under
mdl/ in this lane's scratch directory.
"""
import sys
import tarfile
from pathlib import Path

D = Path(sys.argv[1])
out = D / "mdl"
branch = set((D / "branch_names.txt").read_text(encoding="utf-8").split())
controls = {"reports/2026-09-02_canopy-selection-deadlock/laneA2.md", "reports/2026-09-05_canopy-deadlock-consensus/laneB1.md"}
n = 0
for tar, keep in ((D / "freeze/reports_45f3.tar", lambda p: p in branch and p.endswith(".md")), (D / "freeze/reports_f694.tar", lambda p: p in controls)):
    with tarfile.open(tar) as t:
        for m in t.getmembers():
            if m.isfile() and keep(m.name):
                dest = out / ("base" if "f694" in tar.name else "branch") / m.name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(t.extractfile(m).read())
                n += 1
print("copied", n)
