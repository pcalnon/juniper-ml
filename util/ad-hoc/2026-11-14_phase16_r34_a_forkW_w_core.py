#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkW/w_core.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork W of Lane 16P-R34A: for each EXACT block of a built spec, how many of its lines the rewrap really changed.

Prints, per block: old and new line counts, the number of leading lines and of trailing lines that are identical in
old and new (reproduced by the rewrap, so not in the commit's diff), and the changed core (old lines -> new lines).
A long rewrap whose trailing lines are identical re-synchronised with the old wrap before the window's end.

usage: w_core.py <built spec>
"""
import sys
from pathlib import Path


def blocks(path):
    out, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            cur = {"head": line, "old": [], "new": [], "side": None}
            out.append(cur)
        elif cur is not None:
            if line == "<<<":
                cur["side"] = "old"
            elif line == ">>>":
                cur["side"] = "new"
            elif cur["side"]:
                cur[cur["side"]].append(line)
    if out and out[-1]["new"] and out[-1]["new"][-1] == "":
        out[-1]["new"].pop()
    return out


for k, b in enumerate(blocks(sys.argv[1]), 1):
    old = b["old"]
    new = [ln for ln in b["new"] if not ln.startswith("{{+ ")]
    p = 0
    while p < min(len(old), len(new)) and old[p] == new[p]:
        p += 1
    s = 0
    while s < min(len(old), len(new)) - p and old[-1 - s] == new[-1 - s]:
        s += 1
    print(f"[{k:2d}] {b['head'].split(' | ')[0][3:]:22s} old {len(old):3d} new {len(new):3d} | same leading {p:2d}, same trailing {s:2d} | changed core {len(old) - p - s:3d} -> {len(new) - p - s:3d}")
