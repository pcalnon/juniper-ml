# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_added_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: ind_nx -> _ind_nx.
"""Shape of the lines round 17 added: from a `git diff -U0` file, the added line numbers per file; each added line's
width against 512, the file's wrap (120 unless named) and 140 for the parent; and each added line that is not its
paragraph's last whose next line's first word would have fitted under the given wrap (a break without cause).
Also counts the cells of every table row in each file against its table's header.

Usage: python3 p04_added_shape.py <diff -U0 file> <frozen tree> [<extra new file> ...]
"""

import re
import sys
from pathlib import Path

diff, ftree = Path(sys.argv[1]), Path(sys.argv[2])
extra = [Path(p) for p in sys.argv[3:]]
added = {}
cur = None
for line in diff.read_text(encoding="utf-8").split("\n"):
    if line.startswith("+++ b/"):
        cur = line[6:]
        added[cur] = set()
    m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
    if m and cur:
        s, n = int(m.group(1)), int(m.group(2) or 1)
        added[cur].update(range(s, s + n))
WRAP = {"prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": 140}
OPEN = re.compile(r"\s*([-*+] |#|\d+[.)] |>|\||```)")


def cells(row):
    # split a markdown table row on unescaped pipes outside code spans
    out, buf, tick = [], "", False
    i = 0
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    while i < len(s):
        c = s[i]
        if c == "`":
            tick = not tick
        if c == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            buf += "\\|"
            i += 2
            continue
        if c == "|" and not tick:
            out.append(buf)
            buf = ""
        else:
            buf += c
        i += 1
    out.append(buf)
    return len(out)


def tables(lines):
    bad = []
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"\s*\|?\s*:?-{3,}", lines[i + 1]):
            hdr = cells(lines[i])
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                n = cells(lines[j])
                if n != hdr:
                    bad.append((j + 1, n, hdr))
                j += 1
            i = j
        else:
            i += 1
    return bad


def check(path, lines, nums, wrap):
    print(f"== {path}: {len(nums)} added lines, wrap {wrap}")
    for k in sorted(nums):
        ln = lines[k - 1]
        w = len(ln)
        if w > 512:
            print(f"   {k}: {w} chars > 512")
        elif w > wrap:
            print(f"   {k}: {w} chars > {wrap}")
        # break without cause
        if k < len(lines):
            nx = lines[k]
            if not nx.strip() or not ln.strip() or OPEN.match(nx) or nx.lstrip().startswith("|") or ln.lstrip().startswith("|"):
                continue
            _ind_nx = len(nx) - len(nx.lstrip(" "))
            word = nx.strip().split(" ")[0]
            if ln.strip().startswith(("```",)) or nx.strip().startswith("```"):
                continue
            for W in (118, wrap):
                if w + 1 + len(word) <= W:
                    print(f"   {k}: ({w}) next word {word[:60]!r} ({len(word)}) would fit at {W}")
                    break
    tb = tables(lines)
    for row, n, hdr in tb:
        print(f"   table row {row}: {n} cells under a {hdr}-cell header{' (added)' if row in nums else ''}")


for path, nums in added.items():
    p = ftree / path
    lines = p.read_text(encoding="utf-8").split("\n")
    check(path, lines, nums, WRAP.get(path, 120))
for p in extra:
    lines = p.read_text(encoding="utf-8").split("\n")
    check(str(p.name), lines, set(range(1, len(lines) + 1)), 120)
