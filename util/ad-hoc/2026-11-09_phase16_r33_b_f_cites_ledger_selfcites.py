#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_cites/ledger_selfcites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B fork f_cites: in the given files, find backticked cites `:N` or `:N-M` with N >= a threshold (default
14242, the first ledger line round 32 moved) and print each with its file line, whether an ` at `<sha>`` dating follows
within 60 characters, and 150 characters of context. Used for ledger self-cites into Phase 16's moved region.

Usage: python3 ledger_selfcites.py <threshold> <file> [<file> ...]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


thr = int(sys.argv[1])
for f in sys.argv[2:]:
    L = _p16_read(f, encoding="utf-8").splitlines()
    offs, txt = [], ""
    for i, ln in enumerate(L):
        offs.append((len(txt), i + 1))
        txt += ln.strip() + " "
    import bisect
    starts = [o for o, _ in offs]
    for m in re.finditer(r"`:([0-9]+)(?:-([0-9]+))?`", txt):
        n = int(m.group(1))
        if n < thr:
            continue
        k = bisect.bisect_right(starts, m.start()) - 1
        ln = offs[k][1]
        after = txt[m.end():m.end() + 60]
        dated = bool(re.match(r"[^.;]*? at `[0-9a-f]{7,8}`", after))
        print(f"{f.split('/')[-1]}:{ln}: {m.group(0)} dated={dated} <<{txt[max(0, m.start() - 150):m.start()]}|{after}>>")
