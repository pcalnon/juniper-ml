# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Line-length distribution of a file (characters and UTF-8 bytes), overall and within a line range.

Usage: python3 p03_widths.py <file> [<first>-<last>]
"""

import collections
import sys
from pathlib import Path

lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
lo, hi = 1, len(lines)
if len(sys.argv) > 2:
    lo, hi = (int(x) for x in sys.argv[2].split("-"))
sel = lines[lo - 1:hi]
chars = collections.Counter(len(x) for x in sel)
over = {w: sum(1 for x in sel if len(x) > w) for w in (112, 114, 116, 117, 118, 119, 120, 130, 135, 140)}
print(f"lines {lo}-{hi}: {len(sel)}; max chars {max(len(x) for x in sel)}; max bytes {max(len(x.encode()) for x in sel)}")
print("over:", over)
print("top widths:", sorted(chars.items())[-8:])
