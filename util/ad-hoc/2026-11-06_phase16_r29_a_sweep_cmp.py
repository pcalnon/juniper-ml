#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'sweep_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare ask-sweep outputs: list each file's question headers (time, session, line), and whether two files hold the
same questions and answers (the lines after each header), printing no question or answer text.

    python3 sweep_cmp.py <sweep file> [...]
"""
import hashlib
import re
import sys
from pathlib import Path

parsed = {}
for f in sys.argv[1:]:
    blocks, cur = [], None
    for ln in Path(f).read_text(encoding="utf-8").split("\n"):
        m = re.match(r"=== (\S+) session (\S+) .* line (\d+)", ln)
        if m:
            cur = [m.groups(), []]
            blocks.append(cur)
        elif cur is not None and ln.strip():
            cur[1].append(ln)
    parsed[f] = blocks
    print(f"{Path(f).name}: {len(blocks)} questions")
    for (t, s, n), body in blocks:
        h = hashlib.sha256("\n".join(body).encode()).hexdigest()[:10]
        ans = [b for b in body if b.lstrip().startswith("A ")]
        ans_t = re.search(r"\(line (\d+), (\S+)\)", ans[0]) if ans else None
        print(f"   {t} {s} line {n}; answer {ans_t.groups() if ans_t else None}; body sha {h}")
names = list(parsed)
for a in names:
    for b in names:
        if a < b:
            ka = [(k, "\n".join(v)) for k, v in parsed[a]]
            kb = [(k, "\n".join(v)) for k, v in parsed[b]]
            common = [x for x in ka if x in kb]
            print(f"{Path(a).name} vs {Path(b).name}: {len(common)} identical question blocks; only in first {len(ka) - len(common)}, only in second {len(kb) - len(common)}")
