# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_line11_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p02: the width of h1025's Supersedes lines (10 and 11) in each commit that changed them, from a
saved `git log -L10,11:<h1025> bc31fc3c` output.

Usage: python3 p02_line11_widths.py <log -L output>
"""

import re
import sys
from pathlib import Path

rev = None
for line in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"):
    m = re.match(r"^([0-9a-f]{8}) (\S+)$", line)
    if m:
        rev = m.group(1)
        continue
    if line.startswith("+") and not line.startswith("+++"):
        body = line[1:]
        print(f"{rev} +{len(body):4d}  {body[:70]}")
