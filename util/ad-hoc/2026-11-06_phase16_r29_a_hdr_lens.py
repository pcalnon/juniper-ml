#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'hdr_lens.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Header-line lengths of archived files listed in a file (one `git show` dump per path, saved under a directory).

    python3 hdr_lens.py <dir of extracted archived files> [<label file>]
"""
import sys
from collections import Counter
from pathlib import Path

d = Path(sys.argv[1])
c1, c2, c3 = Counter(), Counter(), Counter()
labels = Counter()
for p in sorted(d.glob("*")):
    if not p.is_file():
        continue
    lines = p.read_text(encoding="utf-8").split("\n")
    c1[len(lines[0])] += 1
    c2[len(lines[1])] += 1
    c3[len(lines[2])] += 1
    if lines[0].startswith("# Archived "):
        head = lines[0]
        # "# Archived <date>: Phase 16 review, round NN, <label> (lane 'x')."
        pre = head.split(", ", 2)
        labels[pre[2].rsplit(" (lane ", 1)[0] if len(pre) > 2 else "?"] += 1
print("line1 lengths:", dict(c1))
print("line2 lengths:", dict(sorted(c2.items())))
print("line3 lengths:", dict(c3))
for lab, n in labels.items():
    print(f"label used {n}x, {len(lab)} chars")
if len(sys.argv) > 2:
    want = Path(sys.argv[2]).read_text(encoding="utf-8").rstrip("\n")
    print("label file", len(want), "chars; equals header label:", want in labels)
