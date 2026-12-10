#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p19_table_cells.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 19: GFM table rows whose cell count differs from their header's, in pairs of files.

Arguments: pairs of (before, after) markdown files. A table is a header row, a delimiter row (|---|...), and the
rows that follow until a line that does not start with '|'. Pipes inside backtick code spans are not cell breaks
here only if escaped; GFM splits on unescaped pipes even in code spans, so this counts unescaped pipes, as GFM does.
Prints, per file, each row whose cell count is not the header's (GFM pads a short row with empty cells and DROPS a
long row's excess cells), and whether that row is new relative to the 'before' file.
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
    return len(re.split(r"(?<!\\)\|", s))


def bad_rows(text):
    lines = text.splitlines()
    out = []
    i = 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            n = cells(lines[i])
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                c = cells(lines[j])
                if c != n:
                    out.append((j + 1, n, c, lines[j][:110]))
                j += 1
            i = j
        else:
            i += 1
    return out


args = sys.argv[1:]
for k in range(0, len(args), 2):
    before, after = Path(args[k]).read_text(encoding="utf-8"), Path(args[k + 1]).read_text(encoding="utf-8")
    b_rows = {r[3] for r in bad_rows(before)}
    rows = bad_rows(after)
    print(f"{Path(args[k + 1]).name}: {len(rows)} rows with a cell count other than the header's")
    for ln, n, c, txt in rows:
        print(f"   line {ln}: header {n} cells, row {c}{'' if txt in b_rows else '   (NEW)'}  {txt}")
