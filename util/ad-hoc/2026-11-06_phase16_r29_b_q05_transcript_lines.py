#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q05_transcript_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For a transcript (argv[1]) and line numbers (argv[2:]), print for each line: its number, the record's `type`
and `timestamp` keys, and nothing else. Lines are 1-based. Also prints the file's total line count."""
import json
import sys
from pathlib import Path

path = Path(sys.argv[1]).expanduser()
want = {int(x) for x in sys.argv[2:]}
n = 0
with path.open("r", errors="replace") as fh:
    for n, line in enumerate(fh, 1):
        if n in want:
            try:
                rec = json.loads(line)
                print(n, rec.get("type"), rec.get("timestamp"))
            except json.JSONDecodeError:
                print(n, "UNPARSEABLE")
print("total lines:", n)
