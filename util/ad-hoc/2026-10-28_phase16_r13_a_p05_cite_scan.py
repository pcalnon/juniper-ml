#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_cite_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 5: where round 12's new stack citations stand in each of the 8 files at cc2bd0ba.

For each cited range, counts its occurrences (as a backticked `:N` or `:N-M`) in each file at 4dcd0cd7 (replay/
before the pass is gone, so r4d_8.tar is re-read) and at cc2bd0ba (want/), and prints the cc2bd0ba line numbers.
"""

import re
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CITES = [":79-88", ":103-105", ":115-117", ":231-244", ":361-368", ":361-380", ":380", ":412", ":522", ":538",
         ":556-560", ":556-557", ":572-576", ":596-602", ":607-608", ":623", ":368", ":531-542"]


def files_from_tar(tar):
    out = {}
    with tarfile.open(HERE / tar) as tf:
        for m in tf.getmembers():
            if m.isfile():
                out[m.name] = tf.extractfile(m).read().decode("utf-8")
    return out


before = files_from_tar("r4d_8.tar")
after = files_from_tar("cc2_8.tar")
for c in CITES:
    pat = re.compile(r"`" + re.escape(c) + r"`")
    for f in sorted(after):
        nb = len(pat.findall(before[f]))
        lines = [i + 1 for i, ln in enumerate(after[f].splitlines()) if pat.search(ln)]
        if nb or lines:
            print(f"{c:10} {f.split('/')[-1][:60]:60} before={nb} after={len(lines)} at {lines}")
