#!/usr/bin/env python3
# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30B (adversarial on round 29's changes: O13 and h1025's step 7 with v1.15.13 merged, canopy#788 and the pulls, item 37, the records as corrected, the one-off and the archive record, the banners and r29f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p09_count_adhoc.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count archived Phase 12 and Phase 16 lane probes (.py) and hand-archived gate scripts (.bash) in a ls-tree list."""
import re
import sys

for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as fh:
        names = [ln.strip() for ln in fh if ln.strip()]
    p12 = [n for n in names if re.match(r"util/ad-hoc/2026-10-10_phase12_r\d+_[ab]\d*_.*\.py$", n)]
    p16 = [n for n in names if re.match(r"util/ad-hoc/2026-1[01]-\d\d_phase16_r\d+_[abo]_.*\.py$", n)]
    bash = [n for n in names if re.match(r"util/ad-hoc/2026-1[01]-\d\d_phase16_r\d+_o_.*\.bash$", n)]
    print(path, "p12", len(p12), "p16py", len(p16), "total", len(p12) + len(p16), "bash", len(bash))
