#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p11_table_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count the cells of every markdown table row against its table's header row (GFM rules: an unescaped `|` splits
cells, inside code spans too; leading and trailing pipes are optional), and list the over-long lines a diff adds.

Usage: p11_table_shape.py [--diff UNIFIED_DIFF] FILE [FILE ...]
"""
import re
import sys
from pathlib import Path

SEP = re.compile(r"^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$")


def cells(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    parts, cur, i = [], "", 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            cur += s[i:i + 2]
            i += 2
            continue
        if c == "|":
            parts.append(cur)
            cur = ""
        else:
            cur += c
        i += 1
    parts.append(cur)
    return len(parts)


def tables(lines):
    """Yield (header_line_no, header_cells, [(line_no, cells)]) for each table: a header row, a separator row, rows."""
    i, n = 0, len(lines)
    in_fence = False
    while i < n:
        ln = lines[i]
        if ln.lstrip().startswith("```"):
            in_fence = not in_fence
            i += 1
            continue
        if not in_fence and "|" in ln and i + 1 < n and SEP.match(lines[i + 1]) and "-" in lines[i + 1]:
            h = cells(ln)
            sep_cells = cells(lines[i + 1])
            rows = []
            j = i + 2
            while j < n and lines[j].strip() and "|" in lines[j] and not lines[j].lstrip().startswith("```"):
                rows.append((j + 1, cells(lines[j])))
                j += 1
            yield i + 1, h, sep_cells, rows
            i = j
            continue
        i += 1


def main():
    args = sys.argv[1:]
    diff = None
    if args and args[0] == "--diff":
        diff, args = args[1], args[2:]
    total_bad = 0
    for f in args:
        lines = Path(f).read_text(encoding="utf-8").splitlines()
        nt = nr = 0
        bad = []
        for hl, h, sc, rows in tables(lines):
            nt += 1
            nr += len(rows)
            if sc != h:
                bad.append((hl + 1, sc, h, "separator"))
            for ln, c in rows:
                if c != h:
                    bad.append((ln, c, h, "row"))
        total_bad += len(bad)
        print(f"{Path(f).name}: tables={nt} rows={nr} mismatched={len(bad)}")
        for ln, c, h, kind in bad:
            print(f"   line {ln}: {kind} has {c} cells, header {h}")
    print(f"TOTAL mismatched rows: {total_bad}")
    if diff:
        cur = None
        over = []
        added = 0
        for ln in Path(diff).read_text(encoding="utf-8").splitlines():
            if ln.startswith("+++ "):
                cur = ln[6:] if ln.startswith("+++ b/") else ln[4:]
                continue
            if ln.startswith("+") and not ln.startswith("+++"):
                added += 1
                if len(ln) - 1 > 512:
                    over.append((cur, len(ln) - 1, ln[1:80]))
        print(f"added lines in diff: {added}; over 512 characters: {len(over)}")
        for f, n, head in over:
            print(f"   {f}: {n} chars: {head}…")


if __name__ == "__main__":
    main()
