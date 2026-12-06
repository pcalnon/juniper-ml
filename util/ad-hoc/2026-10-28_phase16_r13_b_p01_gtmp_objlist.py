#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13B (adversarial on round 12's changes: the trio's stop or restart with its own guard directory, C1 and A9's copy step, the G-TMP step now that #2360 is DIRTY, the leg restart's log copy) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_gtmp_objlist.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13B probe p01: list the in-scope blob ids of several tree listings for `git cat-file --batch`.

Reads `mt/lstree_<tag>.txt` (`git ls-tree -r --format='%(objectname) %(path)' <rev>`), keeps the paths gate
G-TMP scans (juniper-ml#2360's checker at 96c54b9f, imported from tools/), and writes the union of their
object ids to `mt/gtmp_objids.txt`, one per line. Writes nothing else.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gtmp", HERE / "tools" / "tmp_path_literal_check_96c54b9f.py")
gtmp = importlib.util.module_from_spec(spec)
sys.modules["gtmp"] = gtmp
spec.loader.exec_module(gtmp)

TAGS = ["merged_1f59", "c77b", "96c5", "cc2b", "ff6c"]
ids = set()
for tag in TAGS:
    for line in (HERE / "mt" / f"lstree_{tag}.txt").read_text(encoding="utf-8").splitlines():
        oid, _, path = line.partition(" ")
        if gtmp.in_scope(path):
            ids.add(oid)
(HERE / "mt" / "gtmp_objids.txt").write_text("".join(f"{i}\n" for i in sorted(ids)), encoding="utf-8")
print(f"in-scope blob ids: {len(ids)}")
