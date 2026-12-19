#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/headers_g5.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (fork g5cq): what the 70 G5-rewritten probes' own header blocks claim about edits to their bodies.

The header block is the run of '#' comment lines from line 2 up to and including the second '# ----' rule.
"""
from collections import Counter
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
seventy = [line.split("\t", 1)[1] for line in (BASE / "namestatus.txt").read_text().splitlines() if "2026-10-10_phase12_r" in line]
claims = Counter()
mention_g5 = []
examples = {}
verb = Counter()
for rel in seventy:
    lines = (BASE / "t486" / rel).read_text(encoding="utf-8").split("\n")
    block, rules = [], 0
    for ln in lines[:60]:
        if ln.startswith("# ----"):
            rules += 1
            block.append(ln)
            if rules == 2:
                break
            continue
        if rules == 1:
            block.append(ln)
    h = "\n".join(block)
    if "home_path_literal" in h or "G5" in h or "2026-10-24" in h or "Path.home" in h:
        mention_g5.append(rel)
    verb[sum(1 for ln in block if ln.startswith("# ARCHIVED VERBATIM"))] += 1
    for ln in block:
        if ln.startswith("# Everything below this block"):
            key = ln[:110]
            claims[key] += 1
            examples.setdefault(key, rel)
print("header blocks mentioning the G5 rewrite:", len(mention_g5), "of", len(seventy), mention_g5[:3])
print("ARCHIVED VERBATIM lines per header block:", dict(verb))
for k, v in claims.most_common():
    print(v, "|", k, "| e.g.", examples.get(k, ""))
