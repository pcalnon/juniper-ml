#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q09_transcript_window.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print line number, `type` and `timestamp` of each record of a transcript (argv[1]) whose timestamp falls in
[argv[2], argv[3]) (ISO strings compared lexically, both ending in Z). Prints nothing else."""
import json
import sys
from pathlib import Path

lo, hi = sys.argv[2], sys.argv[3]
with Path(sys.argv[1]).expanduser().open("r", errors="replace") as fh:
    for n, line in enumerate(fh, 1):
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        ts = rec.get("timestamp")
        if isinstance(ts, str) and lo <= ts < hi:
            print(n, rec.get("type"), ts)
