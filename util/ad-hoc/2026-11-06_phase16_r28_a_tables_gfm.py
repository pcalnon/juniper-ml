# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'tables_gfm.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: count every table row's cells against its header, GFM-strict (a pipe splits a cell unless escaped
with a backslash, even inside a code span), outside fences. Prints mismatched rows by line.
Usage: python3 tables_gfm.py <file> [<file> ...]
"""

import re
import sys
from pathlib import Path


def cells(row):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


for f in sys.argv[1:]:
    lines = Path(f).read_text(encoding="utf-8").split("\n")
    inside, bad, ntab = False, [], 0
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.lstrip().startswith(("```", "~~~")):
            inside = not inside
            i += 1
            continue
        if not inside and ln.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            ntab += 1
            n = cells(ln)
            j = i + 1
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                if cells(lines[j]) != n:
                    bad.append((j + 1, cells(lines[j]), n))
                j += 1
            i = j
            continue
        i += 1
    print(f"{Path(f).name}: {ntab} tables, {len(bad)} GFM-mismatched rows {bad[:6]}")
