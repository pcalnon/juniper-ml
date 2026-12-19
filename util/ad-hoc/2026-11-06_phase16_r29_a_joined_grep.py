#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'joined_grep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Search files with their lines joined (whitespace runs collapsed), so a phrase split across lines is found; print the
count per file and the line where each hit starts.

    python3 joined_grep.py '<phrase>' <file> [...]
"""
import re
import sys
from pathlib import Path

phrase = re.sub(r"\s+", " ", sys.argv[1])
for f in sys.argv[2:]:
    lines = Path(f).read_text(encoding="utf-8").split("\n")
    starts, text = [], ""
    for ln in lines:
        starts.append(len(text))
        text += re.sub(r"\s+", " ", ln.strip()) + " "
    hits = [m.start() for m in re.finditer(re.escape(phrase), text)]
    where = []
    for h in hits:
        k = max(i for i, s in enumerate(starts) if s <= h)
        where.append(k + 1)
    print(f"{len(hits)} {where} {f}")
