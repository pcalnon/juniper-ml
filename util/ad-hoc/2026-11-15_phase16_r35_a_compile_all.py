# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'compile_all.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A: compile every archived round-34 .py in <arch root>/util/ad-hoc/ (the _r34_[abo]_ files), each .pyc
written under <pyc dir>, never beside the source. Prints the count compiled and any failure.
Usage: python3 -B compile_all.py <arch root> <pyc dir>
"""

import py_compile
import re
import sys
from pathlib import Path

A, out = Path(sys.argv[1]) / "util/ad-hoc", Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
ok, bad = 0, []
for p in sorted(A.glob("*.py")):
    if not re.search(r"_r34_[abo]_", p.name):
        continue
    try:
        py_compile.compile(str(p), cfile=str(out / (p.stem + ".pyc")), doraise=True)
        ok += 1
    except py_compile.PyCompileError as e:
        bad.append((p.name, str(e)[:120]))
print(f"compiled {ok}, failed {len(bad)} {bad}")
