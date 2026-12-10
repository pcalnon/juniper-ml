#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List every line-number citation (``:N`` or ``:N-M`` inside backticks) in the text round 30's pass adds: for each
of the pass's 33 blocks, the cites in its new text that are not in its old text (counted, so a cite already present
is not re-listed), with 100 characters of context, joined across line breaks. Run from this directory:
    python3 cites.py > cites.txt
"""
import collections
import importlib.util
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pass30", HERE / "pass_r30.py")
p30 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p30)

CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")
total = 0
for k, (path, old, new) in enumerate(p30.SUBS):
    jo = re.sub(r"\s+", " ", old)
    jn = re.sub(r"\s+", " ", new)
    before = collections.Counter(m.group(0) for m in CITE.finditer(jo))
    seen = collections.Counter()
    for m in CITE.finditer(jn):
        seen[m.group(0)] += 1
        if seen[m.group(0)] <= before[m.group(0)]:
            continue
        total += 1
        lo, hi = max(0, m.start() - 110), min(len(jn), m.end() + 60)
        print(f"[{k:2d}] {path.rsplit('/', 1)[-1][:40]} {m.group(0)}: …{jn[lo:hi]}…")
print(f"{total} new cites")
