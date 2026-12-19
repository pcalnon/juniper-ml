# Archived 2026-10-29: Phase 16 review, round 16, Lane 16P-R16A (replay and re-derivation of round 15's generated pass, records, probes, the CodeQL fixer's empty-except rule and the G5 tool's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_c77b_e2e_vs_baseline.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R16A p02: the 34 util/ad-hoc scripts at c77b7be5 that name /tmp/juniper-e2e: G-TMP line count (#2360's
PATTERN, allow pragma excluded) against #2360's baseline at 96c54b9f.

Usage: python3 p02_c77b_e2e_vs_baseline.py <x_c77b root> <baseline.json> <grep listing>
"""

import json
import re
import sys
from pathlib import Path

PATTERN = re.compile(r"(?<![\w.~$})\]/])/(?:var/|private/)?tmp(?![\w-])")
root, base = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
files = base.get("files", base)
names = sorted({ln.split(":")[1] for ln in Path(sys.argv[3]).read_text().splitlines()} - {"util/ad-hoc/README.md"})
print(len(names), "scripts")
over = 0
for n in names:
    lines = (root / n).read_text(encoding="utf-8").splitlines()
    c = sum(1 for l in lines if PATTERN.search(l) and "tmp-path-literal: allow" not in l)
    b = files.get(n)
    flag = "" if b is not None and c <= b else "  <-- OVER/ABSENT"
    over += bool(flag)
    print(f"{c:3d} base={b}  {n}{flag}")
print("over or absent:", over)
