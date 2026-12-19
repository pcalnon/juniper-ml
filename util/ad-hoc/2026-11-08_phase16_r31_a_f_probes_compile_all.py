# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/compile_all.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compile each archived round-30 probe (the extracted copies) to a .pyc under <pycdir>; report failures.
Usage: python3 -B compile_all.py <dir with extracted util/ad-hoc> <pycdir>"""
import py_compile
import sys
from pathlib import Path

src = Path(sys.argv[1])
pyc = Path(sys.argv[2])
pyc.mkdir(parents=True, exist_ok=True)
files = sorted(p for p in src.glob("*.py") if "_phase16_r30_" in p.name)
bad = 0
groups = {"a": 0, "b": 0, "o": 0}
for f in files:
    g = f.name.split("_phase16_r30_")[1][0]
    groups[g] += 1
    try:
        py_compile.compile(str(f), cfile=str(pyc / (f.name + "c")), doraise=True)
    except py_compile.PyCompileError as e:
        bad += 1
        print("FAIL", f.name, str(e)[:200])
print(f"{len(files)} files ({groups}); {bad} failed")
