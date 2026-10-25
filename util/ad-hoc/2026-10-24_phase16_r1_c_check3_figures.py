#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check3_figures.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Lane 16P-C item 3: list numeric figures in the Phase 16 text and the eight edits, grouped by value,
so every figure that appears more than once can be compared across its occurrences.

Usage: check3_figures.py <ledger_freeze.md> <ledger_diff.txt>
Phase 16 = from '## Phase 16 ' to EOF; the edits = the '+' lines of the diff hunks before Phase 16.
"""
import re
import sys
from collections import defaultdict


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


ledger, diff = sys.argv[1:3]
text = _p16_read(ledger, encoding="utf-8")
p16 = text[text.index("## Phase 16 "):]
edits = []
in_p16 = False
for line in _p16_lines(diff, encoding="utf-8"):
    if line.startswith("@@") and "-13285,3 +13337,920" in line:
        in_p16 = True
    if in_p16:
        continue
    if line.startswith("+") and not line.startswith("+++"):
        edits.append(line[1:].rstrip("\n"))
src = {"P16": p16, "EDITS": "\n".join(edits)}

PATS = [
    ("of", re.compile(r"\b(\d[\d,]*) of (?:its |the |their |his )?(\d[\d,]*)\b")),
    ("range_s", re.compile(r"\b(\d+(?:\.\d+)?)[–-](\d+(?:\.\d+)?) ?(s|ms|minutes)\b")),
    ("val_s", re.compile(r"(?<![\d.–-])(\d+(?:\.\d+)?) ?(s|ms)\b(?![–-]\d)")),
    ("pct", re.compile(r"\b(\d+(?:\.\d+)?) ?%")),
    ("count", re.compile(r"\b(\d+) (findings|fixed|open|answered|evicted|requests|responses|injections|references|files|briefs|probes|callbacks|samples|fires|runs|changes|known answers|lanes|rounds)\b")),
]
groups = defaultdict(list)
for sname, s in src.items():
    for kind, pat in PATS:
        for m in pat.finditer(s):
            key = (kind, m.group(0))
            lo = max(0, m.start() - 70)
            hi = min(len(s), m.end() + 50)
            ctx = " ".join(s[lo:hi].split())
            groups[key].append((sname, ctx))
for (kind, val), occ in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1])):
    print(f"[{kind}] {val!r} x{len(occ)}")
    for sname, ctx in occ:
        print(f"      {sname}: …{ctx}…")
