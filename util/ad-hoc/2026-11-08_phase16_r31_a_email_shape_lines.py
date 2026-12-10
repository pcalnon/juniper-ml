#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'email_shape_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print the line numbers of email-shaped strings in the given files, each shape masked (local part and domain
replaced by their lengths and the domain's last label), with 60 characters of context either side, the shape
itself replaced by <EMAIL-SHAPE>. Never prints an address. Usage: email_shape_lines.py FILE [FILE ...]"""
import re
import sys
from pathlib import Path

SHAPE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
for f in sys.argv[1:]:
    for n, line in enumerate(Path(f).read_text(encoding="utf-8").split("\n"), 1):
        for m in SHAPE.finditer(line):
            local, dom = m.group(0).split("@", 1)
            ctx = (line[max(0, m.start() - 60):m.start()] + "<EMAIL-SHAPE>" + line[m.end():m.end() + 60])
            print(f"{f}:{n}: local {len(local)} chars, domain {len(dom)} chars ending '.{dom.rsplit('.', 1)[-1]}', "
                  f"domain is github.com: {dom == 'github.com'}, local is 'git': {local == 'git'}; context: {ctx!r}")
