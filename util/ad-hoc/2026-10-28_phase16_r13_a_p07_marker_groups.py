#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_marker_groups.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 7: group the 83 files carrying the G5 tool's exact marker line by origin; check aliases."""

import collections
import importlib.util
import re
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("g5", HERE / "tools" / "g5_cc2.py")
g5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g5)
with tarfile.open(HERE / "adhoc_cc2.tar") as tf:
    files = {m.name: tf.extractfile(m).read().decode() for m in tf.getmembers() if m.isfile() and m.name.endswith(".py")}
marked = sorted(f for f, t in files.items() if g5.MARKER in t.splitlines(keepends=True))
grp = collections.Counter()
for f in marked:
    b = f.split("/")[-1]
    if b.startswith("2026-10-10_phase12"):
        grp["2026-10-10"] += 1
    else:
        m = re.match(r"2026-10-2\d_phase16_r(\d+)_", b)
        grp["round " + (m.group(1) if m else "?")] += 1
print(dict(grp), "total", len(marked))
print([f.split("/")[-1] for f in marked if not f.split("/")[-1].startswith("2026-10-10")])
ali = [f for f in marked if re.search(r"^from pathlib import .*\bPath as\b", files[f], re.M)]
print("aliased Path among marked:", ali)
print("py files in util/ad-hoc at cc2bd0ba:", len(files))
