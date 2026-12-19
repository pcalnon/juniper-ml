# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p15_table_cells.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count the cells of every GFM table row in each given file against its table's header (a `|` splits a cell unless
escaped with a backslash, inside a code span too, as GFM splits rows before inline parsing). Prints each table's
location and size, and each mismatching row.

Usage: python3 p15_table_cells.py FILE [FILE ...]
"""

import re
import sys
from pathlib import Path

SEP = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")


def cells(row):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


for name in sys.argv[1:]:
    lines = Path(name).read_text(encoding="utf-8").split("\n")
    i, tables, bad = 0, 0, []
    while i < len(lines) - 1:
        if "|" in lines[i] and SEP.match(lines[i + 1]) and "-" in lines[i + 1]:
            tables += 1
            hdr = cells(lines[i])
            sep = cells(lines[i + 1])
            if sep != hdr:
                bad.append((i + 2, sep, hdr, "separator"))
            j = i + 2
            while j < len(lines) and lines[j].strip() and "|" in lines[j]:
                n = cells(lines[j])
                if n != hdr:
                    bad.append((j + 1, n, hdr, "row"))
                j += 1
            i = j
        else:
            i += 1
    print(f"== {name.rsplit('/', 1)[-1]}: {tables} tables, {len(bad)} mismatching rows")
    for row, n, hdr, kind in bad:
        print(f"   {kind} {row}: {n} cells under a {hdr}-cell header")
