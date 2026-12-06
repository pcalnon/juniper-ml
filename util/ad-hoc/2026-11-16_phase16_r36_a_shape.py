# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: shape checks on Markdown files a pass changed.

Usage: python3 -B shape.py <width> <before file> <after file> [<before> <after> ...]
For each pair: the lines the after file adds (difflib against the before file), each one's length (flagging any over
<width> or over 512) and backtick count (flagging an odd count outside fenced code); and every table in the after
file (a header row, a separator row of dashes, then rows), each row's cell count against its header's, cells split
on pipes outside code spans and not escaped. Pass a width of 0 to skip the width check for a pair's file by naming it
with a trailing ``:nowidth`` on the after path. Writes nothing.
"""

import difflib
import re
import sys
from pathlib import Path

SEP = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")


def cells(row):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    out, cur, span, i = [], "", False, 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s):
            cur += s[i : i + 2]
            i += 2
            continue
        if ch == "`":
            span = not span
        if ch == "|" and not span:
            out.append(cur)
            cur = ""
        else:
            cur += ch
        i += 1
    out.append(cur)
    return len(out)


def fenced_lines(lines):
    inside, fence = set(), False
    for k, ln in enumerate(lines):
        if ln.lstrip().startswith(("```", "~~~")):
            fence = not fence
            inside.add(k)
            continue
        if fence:
            inside.add(k)
    return inside


def main():
    width = int(sys.argv[1])
    args = sys.argv[2:]
    for before, after in zip(args[0::2], args[1::2]):
        nowidth = after.endswith(":nowidth")
        after = after.removesuffix(":nowidth")
        a = Path(before).read_text(encoding="utf-8").split("\n")
        b = Path(after).read_text(encoding="utf-8").split("\n")
        fenced = fenced_lines(b)
        added = []
        for op, _i1, _i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
            if op in ("replace", "insert"):
                added.extend(range(j1, j2))
        over = [(k + 1, len(b[k])) for k in added if (not nowidth and len(b[k]) > width) or len(b[k]) > 512]
        odd = [k + 1 for k in added if k not in fenced and b[k].count("`") % 2]
        widest = max((len(b[k]) for k in added), default=0)
        print(f"{Path(after).name}: {len(added)} added lines, widest {widest}, over: {over}, odd backticks: {odd}")
        bad, tables, rows = [], 0, 0
        k = 0
        while k < len(b) - 1:
            if "|" in b[k] and SEP.match(b[k + 1]) and k not in fenced:
                tables += 1
                n = cells(b[k])
                if cells(b[k + 1]) != n:
                    bad.append((k + 2, cells(b[k + 1]), n))
                j = k + 2
                while j < len(b) and b[j].strip() and "|" in b[j]:
                    rows += 1
                    if cells(b[j]) != n:
                        bad.append((j + 1, cells(b[j]), n))
                    j += 1
                k = j
            else:
                k += 1
        print(f"    tables {tables}, body rows {rows}, mismatched rows {bad}")


if __name__ == "__main__":
    main()
