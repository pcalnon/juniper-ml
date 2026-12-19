#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p11_extract_bash.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 11: copy the branch's .bash/.sh files at 45f3281f out of the util tar into sc/ (flat names),
for shellcheck 0.10.0 (the pinned shellcheck-py v0.10.0.1) at the hook's --severity=warning. Writes only under sc/.
"""
import sys
import tarfile
from pathlib import Path

D = Path(sys.argv[1])
out = D / "sc"
out.mkdir(exist_ok=True)
branch = set((D / "branch_names.txt").read_text(encoding="utf-8").split())
n = 0
with tarfile.open(D / "freeze/util_notes_45f3.tar") as t:
    for m in t.getmembers():
        if m.isfile() and m.name in branch and m.name.endswith((".bash", ".sh")):
            (out / Path(m.name).name).write_bytes(t.extractfile(m).read())
            n += 1
print("copied", n)
