# Archived 2026-10-29: Phase 16 review, round 16, Lane 16P-R16A (replay and re-derivation of round 15's generated pass, records, probes, the CodeQL fixer's empty-except rule and the G5 tool's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_archived_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R16A p03: count archived probes in two util/ad-hoc listings by the two name families.

Usage: python3 p03_archived_counts.py <listing> [<listing> ...]
"""

import collections
import re
import sys
from pathlib import Path

P12 = re.compile(r"^util/ad-hoc/2026-10-10_phase12_r\d+_")
P16 = re.compile(r"^util/ad-hoc/2026-10-2\d_phase16_(r\d+)_([a-z]+)_")
for f in sys.argv[1:]:
    names = Path(f).read_text().split()
    a = [n for n in names if P12.match(n)]
    b = [n for n in names if P16.match(n)]
    c = collections.Counter(P16.match(n).group(1) + P16.match(n).group(2) for n in b)
    print(f, "total", len(names), "phase12", len(a), "phase16", len(b), "sum", len(a) + len(b))
    print("  ", dict(sorted(c.items(), key=lambda kv: (int(kv[0][1:].rstrip("abcdefghijklmnopqrstuvwxyz")), kv[0]))))
    print("   non-.py among them:", [n for n in a + b if not n.endswith(".py")][:10])
