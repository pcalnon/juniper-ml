#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'count_suites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32B: count AGENTS.md's suite figure and ci.yml's `python3 -m unittest` lines in extracted copies.

Usage: python3 count_suites.py <ext_dir>
Reads agents_<tag>.md and ci_<tag>.yml pairs from <ext_dir>; prints, per tag, the AGENTS.md
"full ordered list of N" figure(s) and the count of ci.yml lines holding `python3 -m unittest`,
plus the two ci.yml lines that are not plain single-suite invocations (a `-k` run, a templated loop).
"""
import re
import sys
from pathlib import Path

ext = Path(sys.argv[1])
tags = sorted({p.stem.split("_", 1)[1] for p in ext.glob("agents_*.md")})
for tag in tags:
    a = ext / f"agents_{tag}.md"
    c = ext / f"ci_{tag}.yml"
    atext = a.read_text(encoding="utf-8")
    figs = re.findall(r"full ordered list of (\d+)", atext)
    conflict = "<<<<<<<" in atext
    line = "-"
    odd = []
    if c.exists():
        clines = c.read_text(encoding="utf-8").splitlines()
        hits = [(i + 1, s) for i, s in enumerate(clines) if "python3 -m unittest" in s]
        line = str(len(hits))
        for n, s in hits:
            st = s.strip()
            if " -k " in st or "$" in st or "{" in st or "for " in st:
                odd.append(f"{n}: {st[:160]}")
        cconf = any(s.startswith("<<<<<<<") for s in clines)
    else:
        cconf = False
    print(f"{tag}: AGENTS.md figures={figs} conflict={conflict} | ci.yml unittest lines={line} conflict={cconf}")
    for o in odd:
        print(f"    odd: {o}")
