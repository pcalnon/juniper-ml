# Archived 2026-10-29: Phase 16 review, round 16, Lane 16P-R16A (replay and re-derivation of round 15's generated pass, records, probes, the CodeQL fixer's empty-except rule and the G5 tool's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_headers_tmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R16A p07: archived files whose archiver header lines name /tmp (substring or #2360's G-TMP pattern).

Header lines: the "# Archived ", "# Its own probe", "# Paths and ports inside", "# CodeQL fixes by" lines in the
first 8 lines, and for the 2026-10-10 probes any comment line in the leading comment block.

Usage: python3 p07_headers_tmp.py <util/ad-hoc dir>
"""

import collections
import re
import sys
from pathlib import Path

PATTERN = re.compile(r"(?<![\w.~$})\]/])/(?:var/|private/)?tmp(?![\w-])")
P12 = re.compile(r"^2026-10-10_phase12_(r\d+)_([a-z]+)_")
P16 = re.compile(r"^2026-10-2\d_phase16_(r\d+)_([a-z]+)_")
d = Path(sys.argv[1])
hits = collections.Counter()
detail = []
for p in sorted(d.iterdir()):
    m = P12.match(p.name) or P16.match(p.name)
    if not m:
        continue
    lines = p.read_text(encoding="utf-8").splitlines()
    block = []
    for i, ln in enumerate(lines[:40]):
        if i == 0 and ln.startswith("#!"):
            continue
        if ln.startswith("#"):
            block.append((i + 1, ln))
        else:
            break
    hit = [(n, ln) for n, ln in block if "/tmp" in ln or PATTERN.search(ln)]
    if hit:
        fam = ("p12 " if p.name.startswith("2026-10-10") else "p16 ") + m.group(1) + m.group(2)
        hits[fam] += 1
        gt = [n for n, ln in hit if PATTERN.search(ln)]
        detail.append((p.name, [n for n, _ in hit], gt))
print("files:", sum(hits.values()), dict(hits))
for x in detail:
    print("  ", x)
