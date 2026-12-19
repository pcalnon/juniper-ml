# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_suite_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count the `python3 -m unittest` suites in each ci.yml copy given (invocations and unique), and the suites #2360's
head adds over its merge base with main, to check "228 while main runs 226".

Usage: python3 p08_suite_counts.py <dir holding ci_*.yml.txt>
"""

import re
import sys
from pathlib import Path

d = Path(sys.argv[1])
PAT = re.compile(r"python3? -m unittest\s+(?:-v\s+)?(tests[/.][\w/.]+)")
got = {}
for p in sorted(d.glob("ci_*.yml.txt")):
    s = [m.group(1) for m in PAT.finditer(p.read_text(encoding="utf-8"))]
    got[p.name] = s
    print(f"{p.name}: invocations {len(s)}, unique {len(set(s))}")
mb, h = set(got["ci_mb.yml.txt"]), set(got["ci_96c5.yml.txt"])
print("96c5 adds over the merge base:", sorted(h - mb), "drops:", sorted(mb - h))
mn = set(got["ci_main.yml.txt"])
print("main adds over the merge base:", sorted(mn - mb), "drops:", sorted(mb - mn))
print("union main + 96c5's additions:", len(mn | (h - mb)))
