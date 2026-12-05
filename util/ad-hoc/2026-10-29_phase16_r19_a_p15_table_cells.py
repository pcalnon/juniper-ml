# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p15_table_cells.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 15: count every table row's cells against its table's header, GFM-style.

A table starts at a row followed by a delimiter row (cells of -, : only); it runs until a line that does not start
with '|' (after its indentation, inside lists too). Cells are split on '|' not preceded by a backslash (GFM splits on
pipes inside code spans too, unless escaped). Prints the number of tables and rows per file and every row whose
cell count differs from its header's, and whether that row was added by round 18 (given the -U0 diff).

Usage: python3 p15_table_cells.py <diff.txt> <frozen root> FILE [FILE ...]
"""

import re
import sys
from pathlib import Path

diff_path, root = Path(sys.argv[1]), Path(sys.argv[2])
added = {}
cur = None
newno = 0
for line in diff_path.read_text(encoding="utf-8").split("\n"):
    if line.startswith("+++ "):
        cur = line[6:] if line.startswith("+++ b/") else None
        continue
    if line.startswith("--- "):
        continue
    if line.startswith("@@ "):
        newno = int(line.split(" ")[2][1:].split(",")[0])
        continue
    if cur and line.startswith("+"):
        added.setdefault(cur, set()).add(newno)
        newno += 1


def cells(row):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


DELIM = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")
for rel in sys.argv[3:]:
    lines = (root / rel).read_text(encoding="utf-8").split("\n")
    i, tables, rows, bad = 0, 0, 0, []
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and DELIM.match(lines[i + 1]) and "-" in lines[i + 1]:
            tables += 1
            want = cells(lines[i])
            dcount = cells(lines[i + 1])
            if dcount != want:
                bad.append((i + 2, dcount, want, "delimiter"))
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows += 1
                n = cells(lines[j])
                if n != want:
                    bad.append((j + 1, n, want, lines[j].strip()[:90]))
                j += 1
            i = j
        else:
            i += 1
    print(f"{rel}: {tables} tables, {rows} body rows, {len(bad)} rows off their header")
    for ln, n, want, txt in bad:
        print(f"   :{ln} {n} cells, header {want}; added by round 18: {ln in added.get(rel, set())} :: {txt!r}")
