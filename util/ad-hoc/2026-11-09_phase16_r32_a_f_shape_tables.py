# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/tables.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count the cells of every markdown table row against its table's header (Lane 16P-R32A fork, item 7 (1)).

Usage: python3 -B tables.py <file.md> [...]

A table is a run of consecutive lines whose stripped form starts with "|" (indented tables inside list items count),
outside fenced code blocks. Cells are split two ways: LENIENT (escaped pipes and pipes inside a code span do not split;
a code span opens and closes on a backtick run of the same length) and GFM (only escaped pipes do not split; GFM splits
on a bare pipe even inside a code span). Each row is compared with its table's first row; the second row must be a
delimiter row. Prints every mismatch and a per-file summary.
"""

import re
import sys
from pathlib import Path

FENCE = re.compile(r"^\s*(```|~~~)")


def split_cells(line, lenient):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    out, cur, i, n = [], "", 0, len(s)
    while i < n:
        ch = s[i]
        if ch == "\\" and i + 1 < n:
            cur += s[i : i + 2]
            i += 2
            continue
        if ch == "`" and lenient:
            j = i
            while j < n and s[j] == "`":
                j += 1
            run = s[i:j]
            k = s.find(run, j)
            # the closing run must be exactly the same length
            while k != -1 and (k + len(run) < n and s[k + len(run)] == "`"):
                k2 = k
                while k2 < n and s[k2] == "`":
                    k2 += 1
                k = s.find(run, k2)
            if k == -1:
                cur += run
                i = j
                continue
            cur += s[i : k + len(run)]
            i = k + len(run)
            continue
        if ch == "|":
            out.append(cur)
            cur = ""
            i += 1
            continue
        cur += ch
        i += 1
    out.append(cur)
    return out


def main(paths):
    total_bad = 0
    for p in paths:
        lines = Path(p).read_text(encoding="utf-8").splitlines()
        in_fence = False
        tables = []
        cur = []
        for i, line in enumerate(lines, 1):
            if FENCE.match(line):
                in_fence = not in_fence
                if cur:
                    tables.append(cur)
                    cur = []
                continue
            if not in_fence and line.strip().startswith("|"):
                cur.append((i, line))
            else:
                if cur:
                    tables.append(cur)
                    cur = []
        if cur:
            tables.append(cur)
        bad = {True: 0, False: 0}
        rows = 0
        for t in tables:
            for lenient in (True, False):
                h = len(split_cells(t[0][1], lenient))
                for idx, (i, line) in enumerate(t):
                    n = len(split_cells(line, lenient))
                    if lenient:
                        rows += 1
                    if n != h:
                        bad[lenient] += 1
                        mode = "LENIENT" if lenient else "GFM"
                        print(f"{p}:{i}: {mode} {n} cells, header {h} (table at :{t[0][0]})")
            if len(t) > 1 and not re.fullmatch(r"\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*", t[1][1]):
                print(f"{p}:{t[1][0]}: second row is not a delimiter row (table at :{t[0][0]})")
        total_bad += bad[True]
        print(f"{p}: {len(tables)} tables, {rows} rows, lenient mismatches {bad[True]}, GFM mismatches {bad[False]}")
    print(f"TOTAL lenient mismatches {total_bad}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
