#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_extract_rounds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 10: extract Phase 16's archived round files (rounds 1 to 11) from adhoc_cc2.tar into arch_r1_11/,
and list them by round, for the CodeQL prescreen. Also counts the 2026-10-10 phase12 probes (arch_p12/)."""

import collections
import re
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
d1 = HERE / "arch_r1_11"
d2 = HERE / "arch_p12"
d1.mkdir(exist_ok=True)
d2.mkdir(exist_ok=True)
pat = re.compile(r"^2026-10-2\d_phase16_r(\d+)_")
by = collections.Counter()
n12 = 0
with tarfile.open(HERE / "adhoc_cc2.tar") as tf:
    for m in tf.getmembers():
        if not (m.isfile() and m.name.endswith(".py")):
            continue
        b = Path(m.name).name
        mm = pat.match(b)
        if mm and int(mm.group(1)) <= 11:
            (d1 / b).write_bytes(tf.extractfile(m).read())
            by[int(mm.group(1))] += 1
        elif re.match(r"^2026-10-10_phase12_r\d+_", b):
            (d2 / b).write_bytes(tf.extractfile(m).read())
            n12 += 1
print("phase16 rounds 1-11 by round:", dict(sorted(by.items())), "total", sum(by.values()))
print("2026-10-10 phase12 round probes:", n12)
