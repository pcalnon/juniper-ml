#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p05_g5_headers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: read the 2026-10-10 header line of each of the 70 rewritten probes (at 3050eaec) and classify it."""
import re
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
T5 = BASE / "tree_5b6f" / "util" / "ad-hoc"
T3 = BASE / "tree_3050" / "util" / "ad-hoc"
MARK = "# Rewritten 2026-10-24 for gate G5"
PROBE = re.compile(r"^2026-10-10_phase12_r[0-9][^/]*_.*\.py$")
marked = sorted(p.name for p in T5.iterdir() if PROBE.match(p.name) and MARK in p.read_text(encoding="utf-8"))
kinds = Counter()
examples = {}
for n in marked:
    lines = (T3 / n).read_text(encoding="utf-8").splitlines()
    hdr = [ln for ln in lines[:15] if "2026-10-10" in ln and ("unmodified" in ln or "CodeQL" in ln or "modified" in ln)]
    key = "none"
    if hdr:
        h = hdr[0]
        if "only for CodeQL" in h:
            key = "CodeQL"
        elif "unmodified" in h:
            key = "unmodified"
        else:
            key = "other: " + h.strip()[:100]
    kinds[key] += 1
    examples.setdefault(key, (n, hdr[0].strip()[:160] if hdr else lines[:3]))
for k, v in kinds.items():
    print(v, k, "| e.g.", examples[k])
# Files whose first 15 lines contain BOTH words
both = [n for n in marked if "only for CodeQL" in "\n".join((T3 / n).read_text(encoding="utf-8").splitlines()[:15]) and "unmodified" in "\n".join((T3 / n).read_text(encoding="utf-8").splitlines()[:15])]
print("both words in the first 15 lines:", both)
