# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/tables.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count the cells of every Markdown table row against its table's header (Lane 16P-R33A, shape fork, item 7).

A table row is a line whose text, after any indent and any blockquote ``>`` prefixes, starts with ``|``. Rows are
grouped into tables by adjacency. Each row is counted two ways:

- ``span``: pipes outside code spans, ``\\|`` escaped (the orchestrator's tool's reading, plus escapes and indents);
- ``gfm``: GitHub's reading, which splits on every unescaped pipe, inside a code span too.

Also checks that each table's second row is a delimiter row. Usage:
    python3 -B tables.py <file> [<file> ...]
"""

import re
import sys
from pathlib import Path

DELIM = re.compile(r"^\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$")


def body_of(line):
    s = line.lstrip(" ")
    while s.startswith(">"):
        s = s[1:].lstrip(" ")
    return s


def split(row, gfm):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    # a trailing unescaped pipe closes the row
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    out, cur, tick, i = [], "", False, 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur += "\\|"
            i += 2
            continue
        if ch == "`":
            tick = not tick
        if ch == "|" and (gfm or not tick):
            out.append(cur)
            cur = ""
        else:
            cur += ch
        i += 1
    out.append(cur)
    return out


def main(paths):
    total_bad = 0
    for p in paths:
        lines = Path(p).read_text(encoding="utf-8").split("\n")
        tables, cur = [], []
        fence = False
        for i, line in enumerate(lines, 1):
            b = body_of(line)
            if b.startswith("```") or b.startswith("~~~"):
                fence = not fence
            if not fence and b.startswith("|"):
                cur.append((i, b))
            else:
                if cur:
                    tables.append(cur)
                cur = []
        if cur:
            tables.append(cur)
        bad = 0
        for t in tables:
            h_span, h_gfm = len(split(t[0][1], False)), len(split(t[0][1], True))
            if len(t) < 2 or not DELIM.match(t[1][1]):
                print(f"{p}:{t[0][0]}: table of {len(t)} rows without a delimiter row second: {t[0][1][:80]!r}")
            for i, b in t[1:]:
                n_span, n_gfm = len(split(b, False)), len(split(b, True))
                if n_span != h_span or n_gfm != h_gfm:
                    bad += 1
                    print(f"{p}:{i}: span {n_span}/{h_span} gfm {n_gfm}/{h_gfm}: {b[:70]!r} ... {b[-50:]!r}")
        total_bad += bad
        print(f"{p}: {len(tables)} tables, {sum(len(t) for t in tables)} rows, {bad} mismatched")
    print(f"TOTAL mismatched {total_bad}")


if __name__ == "__main__":
    main(sys.argv[1:])
