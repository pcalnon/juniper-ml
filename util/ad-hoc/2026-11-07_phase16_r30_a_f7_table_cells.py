# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f7/table_cells.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count the cells of every Markdown table row against its table's header row, outside fences. A cell boundary is a
'|' that is not escaped and not inside a code span. Also counts naively (every '|') so a pipe inside a code span shows.
Prints each table's start line, header cell count and row count, and every mismatched row.

Usage: python3 -I table_cells.py <file> [<file> ...]
"""

import sys
from pathlib import Path


def cells(row):
    n = 0
    in_code = False
    esc = False
    out = []
    cur = ""
    s = row.strip()
    for ch in s:
        if esc:
            cur += ch
            esc = False
            continue
        if ch == "\\":
            esc = True
            cur += ch
            continue
        if ch == "`":
            in_code = not in_code
            cur += ch
            continue
        if ch == "|" and not in_code:
            out.append(cur)
            cur = ""
            n += 1
            continue
        cur += ch
    out.append(cur)
    # leading and trailing pipes delimit; drop the empty ends
    if s.startswith("|"):
        out = out[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        out = out[:-1]
    return len(out)


def main():
    for f in sys.argv[1:]:
        lines = Path(f).read_text(encoding="utf-8").split("\n")
        fence = False
        tables = []
        cur = None
        for k, ln in enumerate(lines, 1):
            if ln.lstrip().startswith("```"):
                fence = not fence
                cur = None
                continue
            if fence:
                continue
            if ln.lstrip().startswith("|"):
                if cur is None:
                    cur = [k, []]
                    tables.append(cur)
                cur[1].append((k, ln))
            else:
                cur = None
        bad = 0
        for start, rows in tables:
            head = cells(rows[0][1])
            for k, ln in rows[1:]:
                c = cells(ln)
                naive = ln.strip().strip("|").count("|") + 1
                if c != head:
                    bad += 1
                    print(f"  {f}:{k}: {c} cells vs header {head} (table at :{start}); naive {naive}")
                elif naive != head:
                    print(f"  {f}:{k}: {c} cells (header {head}) but a pipe inside a code span (naive {naive})")
        print(f"{f}: {len(tables)} tables, {sum(len(r) for _, r in tables)} rows, {bad} mismatched")


if __name__ == "__main__":
    main()
