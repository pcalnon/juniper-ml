#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'doc_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32B: find line cites into h1025 and the parent (both lengthened by round 31) in other documents, and
compare the cited line at 36f40700 and 1067347f.

A cite is `h1025` / `the parent` / the file name, followed within one clause (160 characters, no sentence end) by a
backticked `:N`. Prints each with whether a revision qualifier follows and whether the target line is the same at
both revisions.

Usage: python3 doc_cites.py <h1025_36f4> <h1025_1067> <parent_36f4> <parent_1067> <file> [<file> ...]
"""
import re
import sys
from pathlib import Path

h36, h10, p36, p10 = (Path(x).read_text(encoding="utf-8").splitlines() for x in sys.argv[1:5])
T = {
    "h1025": (r"h1025|HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next\.md", h36, h10),
    "parent": (r"the parent's|HANDOFF_2026-10-03_canopy-consolidated\.md", p36, p10),
}
DATED = re.compile(r"^[^.;]{0,80}?(at `[0-9a-f]{7,8}`|there|as written|with its banner|as archived)")
for f in sys.argv[5:]:
    text = Path(f).read_text(encoding="utf-8")
    flat = text.replace("\n", " ")
    offs = [0]
    for s in text.splitlines():
        offs.append(offs[-1] + len(s) + 1)
    for key, (pat, a, b) in T.items():
        for m in re.finditer(pat, flat):
            seg = flat[m.end():m.end() + 160]
            cut = re.search(r"[.;](\s|$)", seg)
            seg = seg[:cut.start()] if cut else seg
            for c in re.finditer(r"`:(\d+)(?:-\d+)?`", seg):
                n = int(c.group(1))
                dated = bool(DATED.match(seg[c.end():]))
                la = a[n - 1].strip()[:60] if n <= len(a) else "(past end)"
                lb = b[n - 1].strip()[:60] if n <= len(b) else "(past end)"
                ln = next(i for i, o in enumerate(offs) if o > m.start())
                if la != lb:
                    print(f"{Path(f).name}:{ln} {key} :{n} dated={dated}\n    36f4 {la!r}\n    1067 {lb!r}")
