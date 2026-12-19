# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p19_table_cells_gfm.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 19: table rows whose cell count differs from their table's header, counted two ways: by GFM's
rule (every unescaped ``|`` splits, inside code spans too) and with code-span pipes not splitting. Prints each
mismatch's file, line, both counts and the header's.

Usage: python3 p19_table_cells_gfm.py <file> [<file> ...]
"""

import re
import sys
from pathlib import Path


def count(row, spans_split):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    n, i, in_span = 1, 0, False
    while i < len(s):
        ch = s[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "`":
            in_span = not in_span
        elif ch == "|" and (spans_split or not in_span):
            n += 1
        i += 1
    return n


total = 0
for f in sys.argv[1:]:
    text = Path(f).read_text(encoding="utf-8").split("\n")
    k = 0
    while k < len(text):
        if text[k].lstrip().startswith("|") and k + 1 < len(text) and re.match(r"^\s*\|?\s*:?-{2,}", text[k + 1]):
            hg, hs = count(text[k], True), count(text[k], False)
            j = k + 1
            while j < len(text) and text[j].lstrip().startswith("|"):
                total += 1
                g, s = count(text[j], True), count(text[j], False)
                if g != hg or s != hs:
                    print(f"{Path(f).name[:50]}:{j + 1}: GFM {g} vs header {hg}; span-aware {s} vs header {hs}")
                j += 1
            k = j
        else:
            k += 1
print("rows checked:", total)
