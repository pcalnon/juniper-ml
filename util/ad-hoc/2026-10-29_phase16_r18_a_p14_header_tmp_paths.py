# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_header_tmp_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""In an extracted util/ad-hoc tree, the archived lane probes (Phase 16's and 2026-10-10's) whose leading comment block
names /tmp as a path (not preceded by a word character, '.', '-' or '~'), by family, round and lane, and the header
lines holding it (line numbers only).

Usage: python3 p14_header_tmp_paths.py <util/ad-hoc dir>
"""

import re
import sys
from collections import Counter
from pathlib import Path

d = Path(sys.argv[1])
P16 = re.compile(r"^\d{4}-\d{2}-\d{2}_phase16_r(\d+)_([a-z0-9]+)_.*\.py$")
P12 = re.compile(r"^2026-10-10_phase12_r(\d+)_([a-z0-9]+)_.*\.py$")
TMP = re.compile(r"(?<![\w.~-])/tmp\b")
fam = Counter()
rows = []
for p in sorted(d.iterdir()):
    m = P16.match(p.name) or P12.match(p.name)
    if not m:
        continue
    lines = p.read_text(encoding="utf-8", errors="replace").split("\n")
    k = 1 if lines and lines[0].startswith("#!") else 0
    hits = []
    while k < len(lines) and lines[k].startswith("#"):
        if TMP.search(lines[k]):
            hits.append(k + 1)
        k += 1
    if hits:
        key = ("phase16" if P16.match(p.name) else "2026-10-10", int(m.group(1)), m.group(2))
        fam[key] += 1
        rows.append((p.name, hits))
print("files:", len(rows))
for k, v in sorted(fam.items()):
    print("  ", k, v)
for n, h in rows:
    print("   ", n, h)
