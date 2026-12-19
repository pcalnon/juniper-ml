#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkN/o13_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork N (Lane 16P-R34A): print, from each of the six handoffs at a root, the sentences (below the banner) that
mention "who made" or "pulls" together with "O13", flattened, with the line each starts on.

usage: o13_lines.py <root> [key ...]
"""
import re
import sys
from pathlib import Path

D = "prompts/thread-handoff_automated-prompts"
HANDOFFS = {
    "r30rp": "HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
    "r30f": "HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "r31rp": "HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
    "r31f": "HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    "r32rp": "HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",
    "r33rp": "HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md",
}
root = Path(sys.argv[1])
for key in sys.argv[2:] or list(HANDOFFS):
    rows = (root / D / HANDOFFS[key]).read_text(encoding="utf-8").split("\n")
    end = 2
    while end < len(rows) and rows[end].startswith(">"):
        end += 1
    print(f"==== {key} (body from line {end + 2})")
    # paragraphs / list items: group consecutive non-blank lines
    i = end + 1
    while i < len(rows):
        if not rows[i].strip():
            i += 1
            continue
        j = i
        while j < len(rows) and rows[j].strip():
            j += 1
        para = " ".join(r.strip() for r in rows[i:j])
        if "O13" in para and re.search(r"who made|pulls", para):
            # print only the sentences around the O13 mention(s)
            for m in re.finditer(r"O13", para):
                s = max(0, m.start() - 420)
                e = min(len(para), m.end() + 520)
                print(f"  lines {i + 1}-{j}: …{para[s:e]}…")
                print()
                break
        i = j
