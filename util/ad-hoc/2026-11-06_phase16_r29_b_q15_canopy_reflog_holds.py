#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q15_canopy_reflog_holds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count, per reflog file under juniper-canopy/.git/logs/, the entries whose new sha is one of the five
reflog-only commits, and print the newest such entry's UTC time per commit. Reads files only; prints file names,
counts, shas (8 chars) and times, never an identity or message."""
import datetime as dt
from pathlib import Path

ROOT = Path.home() / "Development" / "python" / "Juniper" / "juniper-canopy" / ".git"
SHAS = ["26bf27b3", "78c057e2", "96e7b105", "b07943d6", "eab7cf43"]
newest = {s: None for s in SHAS}
hits = {}
files = list((ROOT / "logs").rglob("*")) + list((ROOT / "worktrees").glob("*/logs/HEAD"))
for f in files:
    if not f.is_file():
        continue
    for ln in f.read_text(errors="replace").splitlines():
        head = ln.split("\t", 1)[0].split(" ")
        if len(head) < 4:
            continue
        old, new = head[0][:8], head[1][:8]
        for s in SHAS:
            if s in (old, new):
                key = (str(f.relative_to(ROOT)), s)
                hits[key] = hits.get(key, 0) + 1
                t = int(head[-2])
                if newest[s] is None or t > newest[s]:
                    newest[s] = t
for (f, s), n in sorted(hits.items()):
    print(f"{s} {n:3d} {f}")
for s, t in newest.items():
    print(s, "newest entry", dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat() if t else None)
print("gc.log present:", (ROOT / "gc.log").exists())
