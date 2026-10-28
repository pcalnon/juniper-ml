#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_gtmp_rounds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 13: G-TMP lines (by #2360's checker at 96c54b9f, tools/gtmp_96c5.py) in the files each round
archived, at cc2bd0ba (arch_r1_11/ and arch30/), grouped by round and lane; and the whole branch's util/ad-hoc
G-TMP total at cc2bd0ba and 4dcd0cd7 from the adhoc tars."""

import collections
import importlib.util
import re
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gtmp", HERE / "tools" / "gtmp_96c5.py")
gtmp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gtmp)
pat = re.compile(r"^2026-10-2\d_phase16_r(\d+)_([a-z])_")
per = collections.defaultdict(list)
for d in ("arch_r1_11", "arch30"):
    for p in sorted((HERE / d).glob("*.py")):
        m = pat.match(p.name)
        lit = gtmp.literal_lines(p.read_bytes())
        if lit and m:
            per[(int(m.group(1)), m.group(2))].append((p.name, [n for n, _ in lit]))
for k in sorted(per):
    if k[0] >= 10:
        print(k, per[k])
for tar in ("adhoc_4d.tar", "adhoc_cc2.tar"):
    tot, nf, passes = 0, 0, 0
    with tarfile.open(HERE / tar) as tf:
        for m in tf.getmembers():
            if m.isfile() and m.name.endswith((".py", ".bash", ".sh")):
                lit = gtmp.literal_lines(tf.extractfile(m).read())
                if lit:
                    tot += len(lit)
                    nf += 1
    print(f"{tar}: util/ad-hoc G-TMP lines {tot} in {nf} files")
