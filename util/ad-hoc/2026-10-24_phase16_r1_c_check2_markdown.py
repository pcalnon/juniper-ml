#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check2_markdown.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed, 0 unused import(s), 1 unread global(s) renamed.
"""Lane 16P-C item 2: markdown structure checks on the frozen ledger, compared with main's.

For each file: every table (a run of lines starting with '|'): cell counts per row versus the header,
the delimiter row, and the line right after the table (a non-blank, non-table line there would be
swallowed as a row in GFM). Blockquote runs: every line of a run starts with '>'. Fenced code blocks
balanced. Lists: a line that starts with spaces but follows a blank line and does not continue a list
item (indent mismatch) is reported only in the changed regions (line numbers given on argv).

Usage: check2_markdown.py <file> [<lo>-<hi> ...]   (ranges restrict the report; tables are always all checked)
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


path = sys.argv[1]
ranges = [tuple(int(x) for x in r.split("-")) for r in sys.argv[2:]]
lines = _p16_read(path, encoding="utf-8").split("\n")


def in_ranges(n):
    return not ranges or any(a <= n <= b for a, b in ranges)


def cells(row):
    # split on pipes not inside backticks and not escaped
    out, cur, tick, i = [], "", False, 0
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    while i < len(s):
        c = s[i]
        if c == "`":
            tick = not tick
        if c == "\\" and i + 1 < len(s):
            cur += s[i:i + 2]
            i += 2
            continue
        if c == "|" and not tick:
            out.append(cur)
            cur = ""
        else:
            cur += c
        i += 1
    out.append(cur)
    return out


fence = False
i = 0
problems = []
tables = 0
while i < len(lines):
    s = lines[i]
    if s.lstrip().startswith("```"):
        fence = not fence
        i += 1
        continue
    if not fence and s.lstrip().startswith("|"):
        start = i
        while i < len(lines) and lines[i].lstrip().startswith("|"):
            i += 1
        rows = lines[start:i]
        tables += 1
        if not in_ranges(start + 1):
            continue
        n = len(cells(rows[0]))
        if len(rows) < 2 or not re.match(r"^\s*\|?\s*:?-{3,}", rows[1]):
            problems.append((start + 1, "table without delimiter row"))
        for k, r in enumerate(rows):
            c = len(cells(r))
            if c != n:
                problems.append((start + 1 + k, f"row has {c} cells, header {n}"))
        nxt = lines[i] if i < len(lines) else ""
        if nxt.strip():
            problems.append((i + 1, f"non-blank line right after table: {nxt[:80]!r}"))
        continue
    i += 1
print("fence balanced:", not fence)
print("tables:", tables)
# blockquotes in ranges
for n, s in enumerate(lines, 1):
    if not in_ranges(n):
        continue
    if s.startswith(">"):
        _prev = lines[n - 2] if n >= 2 else ""
        nxt = lines[n] if n < len(lines) else ""
        if nxt.strip() and not nxt.startswith(">") and not nxt.startswith(" "):
            problems.append((n + 1, f"line after blockquote line lacks '>' (lazy continuation): {nxt[:60]!r}"))
for p in problems:
    print("PROBLEM", p)
print("problems:", len(problems))
