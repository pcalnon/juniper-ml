# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12b_headers_tmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 12b: archived files whose provenance header names /tmp, with a header found by its own lines.

A header line is one of: the archiver's three lines ('# Archived <date>: Phase 16 review', '# Its own probe, copied
from', '# Paths and ports inside'), the CodeQL fixer's '# CodeQL fixes by', the G5 rewrite marker ('# Rewritten
2026-10-24 for gate G5'), and the 2026-10-10 archive block (from '# ARCHIVED VERBATIM' to its closing '# ----' rule),
all within the first 15 lines. Reports, per round and lane, the files with a header line that #2360's G-TMP PATTERN
matches, and the files with a header line holding the bare substring '/tmp'.

Usage: python3 p12b_headers_tmp.py <checker copy> <dir of archived files>
"""

import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path

spec = importlib.util.spec_from_file_location("gtmp", sys.argv[1])
gtmp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gtmp)
P16 = re.compile(r"^# (Archived \d{4}-\d{2}-\d{2}: Phase 16 review|Its own probe, copied from|Paths and ports inside|CodeQL fixes by|Rewritten 2026-10-24 for gate G5)")
tally_pat, tally_sub, nohead = Counter(), Counter(), []
files = sorted(Path(sys.argv[2]).rglob("*.py"))
for f in files:
    lines = f.read_text(encoding="utf-8", errors="replace").split("\n")[:15]
    head = [ln for ln in lines if P16.match(ln)]
    if any(ln.startswith("# ARCHIVED VERBATIM") for ln in lines):
        start = next(i for i, ln in enumerate(lines) if ln.startswith("# ARCHIVED VERBATIM"))
        block = []
        for ln in lines[start:]:
            if not ln.startswith("#"):
                break
            block.append(ln)
            if ln.startswith("# ----") and len(block) > 1:
                break
        head += block
    m = re.match(r"^(\d{4}-\d{2}-\d{2})_phase(1[26])_r(\d+)_([a-z0-9]+)_", f.name)
    key = f"phase{m.group(2)} r{int(m.group(3)):02d} {m.group(4)}"
    if not head:
        nohead.append(f.name)
    if any(gtmp.PATTERN.search(h) for h in head):
        tally_pat[key] += 1
    if any("/tmp" in h for h in head):
        tally_sub[key] += 1
print("files scanned:", len(files), "| no header found:", len(nohead), nohead[:5])
print("files whose header holds a G-TMP literal:", sum(tally_pat.values()), dict(sorted(tally_pat.items())))
print("files whose header holds the substring /tmp:", sum(tally_sub.values()), dict(sorted(tally_sub.items())))
