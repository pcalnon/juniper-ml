# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'table_cells.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R35A: count each Markdown table row's cells against its header (pipes outside code spans, '\\|' escaped),
outside fenced code blocks. Prints, per file, the tables and any row whose count differs.
Usage: python3 -B table_cells.py <file> [...]
"""

import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def cells(line):
    n, span, i = 0, False, 0
    s = line.strip()
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s):
            i += 2
            continue
        if ch == "`":
            span = not span
        elif ch == "|" and not span:
            n += 1
        i += 1
    return n


for path in sys.argv[1:]:
    lines = _p16_read(path, encoding="utf-8").split("\n")
    fence, tables, bad, i = False, 0, [], 0
    while i < len(lines):
        ln = lines[i]
        if ln.strip().startswith(("```", "~~~")):
            fence = not fence
            i += 1
            continue
        if not fence and ln.lstrip().startswith("|"):
            head = cells(ln)
            tables += 1
            j = i + 1
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                if cells(lines[j]) != head:
                    bad.append((j + 1, head, cells(lines[j])))
                j += 1
            i = j
            continue
        i += 1
    print(f"{path.rsplit('/', 1)[-1]}: {tables} tables, {len(bad)} mismatched rows {bad[:5]}")
