#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkN/o13_class.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork N (Lane 16P-R34A): the O13-omission class across every Phase 16 round handoff in a tree.

For each `HANDOFF_*canopy-phase16-round*.md` under prompts/thread-handoff_automated-prompts/ at <root>: whether its
body (below the banner) holds a "who made the pulls" phrase, the dates (YYYY-MM-DD) named between that phrase and the
next ";" or the paragraph's end, and whether its banner says "leaving out" or "pulls that O13 keeps open" (the
sentence round 33 added to five banners).

usage: o13_class.py <root>
"""
import re
import sys
from pathlib import Path

d = Path(sys.argv[1]) / "prompts" / "thread-handoff_automated-prompts"
for p in sorted(d.glob("HANDOFF_*canopy-phase16-round*.md")):
    rows = p.read_text(encoding="utf-8").split("\n")
    end = 2
    while end < len(rows) and rows[end].startswith(">"):
        end += 1
    banner = " ".join(r[2:].strip() for r in rows[2:end])
    body = " ".join(r.strip() for r in rows[end:])
    hits = []
    for m in re.finditer(r"who made the pulls", body):
        seg = body[m.start():m.start() + 600]
        seg = seg.split(";")[0] if ";" in seg[:400] and "(" not in seg[:25] else seg[:420]
        hits.append(sorted(set(re.findall(r"2026-\d\d-\d\d", seg))))
    flag = "leaving out" in banner or "O13 keeps open" in banner
    print(f"{p.name[8:]:70s} banner lines {end - 2:2d}; 'who made the pulls' x{len(hits)} dates {hits}; banner flags the omission: {flag}")
