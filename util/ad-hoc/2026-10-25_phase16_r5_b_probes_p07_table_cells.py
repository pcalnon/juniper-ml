# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5B (adversarial on round 4's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p07_table_cells.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R5B p07: for each markdown file given, find every pipe table (a header row followed by a separator row) and
report each row whose cell count differs from its header's, outside fenced code. Cells are split on unescaped `|`
outside backtick spans.

Usage: python3 -I p07_table_cells.py <file> [<file> ...]
"""
import re
import sys
from pathlib import Path


def cells(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    out, cur, tick = [], [], 0
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "`":
            run = len(re.match(r"`+", s[i:]).group(0))
            if tick == 0:
                tick = run
            elif tick == run:
                tick = 0
            cur.append(s[i:i + run])
            i += run
            continue
        if ch == "\\" and i + 1 < len(s):
            cur.append(s[i:i + 2])
            i += 2
            continue
        if ch == "|" and tick == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
        i += 1
    out.append("".join(cur))
    return len(out)


SEP = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")
total_bad = 0
for f in sys.argv[1:]:
    lines = Path(f).read_text(encoding="utf-8").splitlines()
    fence = False
    i = 0
    tables = bad = 0
    while i < len(lines):
        ln = lines[i]
        if ln.lstrip().startswith("```"):
            fence = not fence
            i += 1
            continue
        if not fence and "|" in ln and i + 1 < len(lines) and SEP.match(lines[i + 1]):
            tables += 1
            want = cells(ln)
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                got = cells(lines[j])
                if got != want:
                    bad += 1
                    print(f"{f}:{j + 1}: {got} cells, header {want}: {lines[j][:120]}")
                j += 1
            i = j
            continue
        i += 1
    total_bad += bad
    print(f"{Path(f).name}: {tables} tables, {bad} mismatched rows")
print("total mismatched rows:", total_bad)
