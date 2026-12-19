# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'tables.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: count the cells of every table row against its table's header, outside fences.

A table is a run of lines whose stripped text starts with '|', whose second line is a delimiter row. Cells are
split on unescaped '|' (GFM splits on a pipe inside a code span too unless it is escaped); a row whose count differs
from the header's is reported, with the code-span-aware count beside it.
Usage: python3 tables.py <file> ...
"""
import re
import sys
from pathlib import Path

DELIM = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?$")


def cells(row, spans=False):
    s = row.strip()
    out, cur, in_span, i = [], "", False, 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s):
            cur += s[i:i + 2]
            i += 2
            continue
        if ch == "`" and spans:
            in_span = not in_span
        if ch == "|" and not in_span:
            out.append(cur)
            cur = ""
        else:
            cur += ch
        i += 1
    out.append(cur)
    if s.startswith("|"):
        out = out[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        out = out[:-1]
    return len(out)


def main():
    total_tables = total_rows = bad = 0
    for p in sys.argv[1:]:
        lines = Path(p).read_text(encoding="utf-8").split("\n")
        fence = False
        k = 0
        ftables = frows = fbad = 0
        while k < len(lines):
            t = lines[k].strip()
            if t.startswith(("```", "~~~")):
                fence = not fence
                k += 1
                continue
            if not fence and t.startswith("|") and k + 1 < len(lines) and DELIM.match(lines[k + 1].strip()):
                head = cells(lines[k])
                j = k + 1
                ftables += 1
                while j < len(lines) and lines[j].strip().startswith("|"):
                    n = cells(lines[j])
                    frows += 1
                    if n != head:
                        fbad += 1
                        print(f"{Path(p).name}:{j + 1}: {n} cells, header {head} (span-aware {cells(lines[j], True)})")
                    j += 1
                k = j
                continue
            k += 1
        print(f"{Path(p).name}: {ftables} tables, {frows} rows, {fbad} mismatched")
        total_tables += ftables
        total_rows += frows
        bad += fbad
    print(f"TOTAL {total_tables} tables, {total_rows} rows, {bad} mismatched")


if __name__ == "__main__":
    main()
