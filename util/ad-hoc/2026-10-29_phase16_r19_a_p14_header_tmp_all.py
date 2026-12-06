# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_header_tmp_all.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 14: every leading comment block in util/ad-hoc/ that names /tmp, whatever its header form.

For each .py file, takes the leading comment block (after any shebang) and, for 2026-10-10 files, also the
'# ARCHIVED VERBATIM' block up to its closing '# ----' rule; prints the files whose block names /tmp as a path
(not preceded by a word character, '.', '-' or '~'), grouped by name prefix up to the lane.

Usage: python3 p14_header_tmp_all.py <util/ad-hoc dir>
"""

import re
import sys
from collections import Counter
from pathlib import Path

d = Path(sys.argv[1])
TMP = re.compile(r"(?<![\w.~-])/tmp\b")
hits = Counter()
names = []
for f in sorted(d.glob("*.py")):
    lines = f.read_text(encoding="utf-8", errors="replace").split("\n")
    k = 1 if lines and lines[0].startswith("#!") else 0
    block = []
    while k < len(lines) and lines[k].startswith("#"):
        block.append(lines[k])
        k += 1
    if not any(x.startswith("# Archived ") or x.startswith("# ARCHIVED VERBATIM") for x in block):
        continue
    if any(TMP.search(x) for x in block):
        m = re.match(r"^(\d{4}-\d{2}-\d{2}_phase1[26]_r\d+_[a-z0-9]+)_", f.name)
        hits[m.group(1) if m else "other"] += 1
        names.append(f.name)
print(f"files: {len(names)}")
for k, v in sorted(hits.items()):
    print(f"  {k}: {v}")
