# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'b_reflog_read.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35B: read a repository's reflog file directly (no git), printing for each entry at or after a UTC date
only its old and new sha (8 chars), its UTC time and the first words of its message. Never prints the identity part
(name, email). Usage: python3 -B b_reflog_read.py <reflog file> <YYYY-MM-DD> [<label>]
"""

import sys
from datetime import datetime, timezone

path, since = sys.argv[1], sys.argv[2]
label = sys.argv[3] if len(sys.argv) > 3 else path
t0 = datetime.strptime(since, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
with open(path, encoding="utf-8", errors="replace") as fh:
    for line in fh:
        head, _, msg = line.rstrip("\n").partition("\t")
        parts = head.split()
        if len(parts) < 4:
            continue
        old, new = parts[0], parts[1]
        try:
            ts = int(parts[-2])
        except ValueError:
            continue
        if ts < t0:
            continue
        when = datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
        words = " ".join(msg.split()[:6])
        print(f"{label} {when} {old[:8]} -> {new[:8]} {words}")
