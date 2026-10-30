# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p19_archive_tail_fix.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p19: the archive record's Round 19 tail (probe_archive_runs.md:553-555 at bc31fc3c) rewrapped at
118 with indent 2 by round 19's span-safe rule, as a candidate fix for the short lines the late placeholder fill left.

Usage: python3 p19_archive_tail_fix.py <r19_wrap_spans.py copy> <probe_archive_runs.md at bc31fc3c>
"""

import importlib.util
import sys
from pathlib import Path

sp = importlib.util.spec_from_file_location("ws", sys.argv[1])
ws = importlib.util.module_from_spec(sp)
sp.loader.exec_module(ws)
lines = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
text = " ".join(x.strip() for x in lines[552:555])
out, cur = [], "  "
for tok in ws.tokens(text):
    if cur.strip() and len(cur) + 1 + len(tok) > 118:
        out.append(cur)
        cur = "  " + tok
    else:
        cur = (cur + " " + tok) if cur.strip() else ("  " + tok)
out.append(cur)
for ln in out:
    print(f"({len(ln):3d}) odd={ln.count('`') % 2} {ln}")
