#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_cites/named_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B fork f_cites: for a name pattern (e.g. "h1025", "the parent's|parent's O13|O13 \\(", "r28rp|round-28
reports-in"), print every backticked line cite that follows a match of the name within the same clause (up to the
next ';' or ')' after the cites), with its file line, the following 70 characters (to read any dating) and 120
characters of context before the name.

Usage: python3 named_cites.py "<name regex>" <file> [<file> ...]
"""
import bisect
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


pat = re.compile(sys.argv[1])
for f in sys.argv[2:]:
    L = _p16_read(f, encoding="utf-8").splitlines()
    offs, txt = [], ""
    for i, ln in enumerate(L):
        offs.append(len(txt))
        txt += ln.strip() + " "
    for m in pat.finditer(txt):
        seg = txt[m.end():m.end() + 260]
        cites = list(re.finditer(r"`:[0-9]+(?:-[0-9]+)?`", seg))
        if not cites:
            continue
        # keep only cites before the clause ends at a ';' or a sentence end
        stop = re.search(r";|\. [A-Z]", seg)
        lim = stop.start() if stop else len(seg)
        cs = [c.group(0) for c in cites if c.start() < lim]
        if not cs:
            continue
        ln = bisect.bisect_right(offs, m.start())
        print(f"{f.split('/')[-1]}:{ln}: {m.group(0)!r} -> {cs} <<{txt[max(0, m.start() - 120):m.start()]}|{seg[:lim + 60]}>>")
