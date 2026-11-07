#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'compile61.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compile every archived round-28 .py file, writing each .pyc under this lane's pyc61/ (never beside the source).

    python3 compile61.py <dir holding the archived files>
"""
import py_compile
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
out = HERE / "pyc61"
out.mkdir(exist_ok=True)
ok = bad = 0
for f in sorted(Path(sys.argv[1]).glob("2026-11-06_phase16_*.py")):
    try:
        py_compile.compile(str(f), cfile=str(out / (f.name + "c")), doraise=True)
        ok += 1
    except py_compile.PyCompileError as exc:
        bad += 1
        print("FAIL", f.name, str(exc)[:200])
print(f"compiled {ok}, failed {bad}")
