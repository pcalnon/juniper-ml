#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12B (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p12_added_line_lengths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12B probe 12: lengths of the lines round 11's diff added to the seven pass files (r11_diff_docs.txt).

The ledger and handoffs wrap at 120 characters; the PR body draft and the parent use long lines by design. Prints,
per file, the added lines over 120 characters (file line numbers from the hunk headers) and the longest.
"""

import re
import sys
from pathlib import Path

lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
cur = None
newno = 0
over = {}
longest = {}
for line in lines:
    if line.startswith("diff --git "):
        cur = line.split(" b/", 1)[1]
        continue
    m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", line)
    if m:
        newno = int(m.group(1))
        continue
    if cur is None or line.startswith(("+++", "---", "index ")):
        continue
    if line.startswith("+"):
        n = len(line) - 1
        longest[cur] = max(longest.get(cur, 0), n)
        if n > 120:
            over.setdefault(cur, []).append((newno, n))
        newno += 1
    elif line.startswith("-"):
        pass
    else:
        newno += 1
for f in longest:
    print(f"{f.split('/')[-1]}: longest added {longest[f]}; over 120: {over.get(f, [])}")
