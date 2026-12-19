# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 14: the shape of round 16's six files at a2c5572e.

1. Tables: every GFM table (a row starting with '|' followed by a delimiter row); each body row's cell count against
   the header's, splitting on unescaped '|' (GFM splits inside code spans too). Reports every mismatch in the file,
   marking whether the row is a line round 16 added.
2. Widths: each line round 16 added (difflib against cb1186d2's copy) over 512 characters, or over <wrap> where the
   file is wrapped (given per file).
3. Short breaks: each added line followed, in the same paragraph, by a line whose first token (a backtick code span
   taken whole, with what follows it up to the next space) would have fitted on it within that paragraph's widest
   line. Reported with both lines' widths and the token.

Usage: python3 p14_shape.py <base root> <frozen root> <path>=<wrap or 0> [...]
"""

import difflib
import re
import sys
from pathlib import Path

base_root, frozen_root = Path(sys.argv[1]), Path(sys.argv[2])
OPEN = re.compile(r"^\s*([-*+] |\d+[.)] |#|>|\||```|~~~)")
ITEM = re.compile(r"^(\s*)([-*+] |\d+[.)] )")
DELIM = re.compile(r"^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$")


def cells(row):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


def cont_indent(line):
    m = ITEM.match(line)
    if m:
        return len(m.group(1)) + len(m.group(2))
    return len(line) - len(line.lstrip(" "))


def first_token(s):
    s = s.lstrip(" ")
    if s.startswith("`"):
        n = len(s) - len(s.lstrip("`"))
        close = s.find("`" * n, n)
        if close != -1:
            end = close + n
            while end < len(s) and s[end] != " ":
                end += 1
            return s[:end]
    return s.split(" ", 1)[0]


for spec in sys.argv[3:]:
    rel, wrap = spec.rsplit("=", 1)
    wrap = int(wrap)
    old = (base_root / rel).read_text(encoding="utf-8").split("\n")
    new = (frozen_root / rel).read_text(encoding="utf-8").split("\n")
    added = set()
    for tag, _i1, _i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag in ("insert", "replace"):
            added.update(range(j1, j2))
    print(f"== {rel}  ({len(added)} added or changed lines)")
    # 1. tables
    k = 0
    tables = mism = 0
    while k < len(new) - 1:
        if new[k].lstrip().startswith("|") and DELIM.match(new[k + 1]) and "-" in new[k + 1]:
            tables += 1
            want = cells(new[k])
            dcount = cells(new[k + 1])
            if dcount != want:
                mism += 1
                print(f"   TABLE delimiter {k + 2}: {dcount} cells vs header {want}")
            r = k + 2
            while r < len(new) and new[r].lstrip().startswith("|"):
                c = cells(new[r])
                if c != want:
                    mism += 1
                    print(f"   TABLE row {r + 1}: {c} cells vs header {want} (header line {k + 1}){' ADDED' if r in added else ''}: {new[r][:90]!r}")
                r += 1
            k = r
        else:
            k += 1
    print(f"   tables: {tables}, rows not matching their header: {mism}")
    # 2. widths
    for j in sorted(added):
        if len(new[j]) > 512 or (wrap and len(new[j]) > wrap):
            print(f"   WIDTH line {j + 1}: {len(new[j])} > {512 if len(new[j]) > 512 else wrap}")
    # 3. short breaks
    if not wrap:
        continue
    for j in sorted(added):
        line = new[j]
        if not line.strip() or j + 1 >= len(new):
            continue
        nxt = new[j + 1]
        if not nxt.strip() or OPEN.match(nxt):
            continue
        ci = cont_indent(line)
        ni = len(nxt) - len(nxt.lstrip(" "))
        if ni != ci:
            continue
        # the paragraph's widest line: walk back to its first line and forward to its last
        a = j
        while a > 0 and new[a - 1].strip() and not OPEN.match(new[a]) and (len(new[a]) - len(new[a].lstrip(" "))) == cont_indent(new[a - 1]):
            a -= 1
        b = j + 1
        while b + 1 < len(new) and new[b + 1].strip() and not OPEN.match(new[b + 1]) and (len(new[b + 1]) - len(new[b + 1].lstrip(" "))) == ci:
            b += 1
        widest = max(len(x) for x in new[a:b + 1])
        tok = first_token(nxt)
        if len(line) + 1 + len(tok) <= widest:
            print(f"   SHORT line {j + 1} ({len(line)}) could take {tok!r} ({len(tok)}) within the paragraph's widest {widest} (lines {a + 1}-{b + 1})")
