#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p23_extract_r3_probes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 23: copy round 3's 40 archived probes (util/ad-hoc/2026-10-25_phase16_r3_*.py at 45f3281f) out
of the util tar into r3probes/, for the freeze's CodeQL prescreen. Writes only under r3probes/.
"""
import sys
import tarfile
from pathlib import Path

D = Path(sys.argv[1])
out = D / "r3probes"
out.mkdir(exist_ok=True)
n = 0
with tarfile.open(D / "freeze/util_notes_45f3.tar") as t:
    for m in t.getmembers():
        if m.isfile() and Path(m.name).name.startswith("2026-10-25_phase16_r3_") and m.name.endswith(".py"):
            (out / Path(m.name).name).write_bytes(t.extractfile(m).read())
            n += 1
print("copied", n)
