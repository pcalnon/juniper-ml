#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9A (replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: cur -> _cur.
"""Lane 16P-R9A probe p08: table shape and long added lines.

Tables: a header row containing '|' followed by a delimiter row (cells of -, :, spaces); body rows run until a blank
line or a line with no '|'. Each row's cells are counted two ways: GitHub's rule (split on every unescaped '|', a
pipe inside a code span included) and the backtick rule (a '|' inside a code span does not split). A row whose count
differs from its header's is reported, with the table's starting line. Lines inside fenced code blocks are skipped.

Long lines: lines present in AFTER and not in BEFORE (difflib opcodes), longer than 512 characters, are reported.

Usage: p08_shape.py --pair BEFORE AFTER [--pair ...] [--tables-only FILE ...]
"""
import difflib
import re
import sys
from pathlib import Path

DELIM = re.compile(r"^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$")


def split_gfm(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


def split_backtick(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells, _cur, i, n = 1, 0, 0, len(s)
    while i < n:
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c == "`":
            j = i
            while j < n and s[j] == "`":
                j += 1
            run = s[i:j]
            k = s.find(run, j)
            if k == -1:
                i = j
                continue
            i = k + len(run)
            continue
        if c == "|":
            cells += 1
        i += 1
    return cells


def tables(path):
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    out = []
    fence = False
    i = 0
    while i < len(lines) - 1:
        ln = lines[i]
        if ln.lstrip().startswith("```"):
            fence = not fence
            i += 1
            continue
        if not fence and "|" in ln and DELIM.match(lines[i + 1]) and "-" in lines[i + 1]:
            start = i
            hdr = (split_gfm(ln), split_backtick(ln))
            rows = [(i + 1, ln), (i + 2, lines[i + 1])]
            j = i + 2
            while j < len(lines) and lines[j].strip() and "|" in lines[j]:
                rows.append((j + 1, lines[j]))
                j += 1
            out.append((start + 1, hdr, rows))
            i = j
            continue
        i += 1
    return out


def check_tables(path):
    ts = tables(path)
    nrows = sum(len(r) for _s, _h, r in ts)
    bad = []
    for start, (hg, hb), rows in ts:
        for n, row in rows:
            g, b = split_gfm(row), split_backtick(row)
            if g != hg or b != hb:
                bad.append((start, n, hg, g, hb, b, row[:120]))
    print(f"{path}: tables {len(ts)}, rows {nrows}, mismatched rows {len(bad)}")
    for start, n, hg, g, hb, b, row in bad:
        print(f"   table@{start} row@{n}: gfm {g}/{hg} backtick {b}/{hb}: {row}")
    return len(ts), nrows, len(bad)


def long_added(before, after):
    a = Path(before).read_text(encoding="utf-8").split("\n")
    b = Path(after).read_text(encoding="utf-8").split("\n")
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    added = []
    for tag, _i1, _i2, j1, j2 in sm.get_opcodes():
        if tag in ("replace", "insert"):
            added.extend((j + 1, b[j]) for j in range(j1, j2))
    longest = max((len(t) for _n, t in added), default=0)
    over = [(n, len(t)) for n, t in added if len(t) > 512]
    print(f"{after}: added lines {len(added)}, longest {longest}, over 512: {over}")
    return over


def main(argv):
    pairs, singles = [], []
    i = 0
    while i < len(argv):
        if argv[i] == "--pair":
            pairs.append((argv[i + 1], argv[i + 2]))
            i += 3
        elif argv[i] == "--tables-only":
            i += 1
            while i < len(argv) and not argv[i].startswith("--"):
                singles.append(argv[i])
                i += 1
        else:
            i += 1
    tot = [0, 0, 0]
    for before, after in pairs:
        r = check_tables(after)
        tot = [x + y for x, y in zip(tot, r)]
        long_added(before, after)
    for f in singles:
        r = check_tables(f)
        tot = [x + y for x, y in zip(tot, r)]
    print(f"TOTAL tables {tot[0]}, rows {tot[1]}, mismatched rows {tot[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
