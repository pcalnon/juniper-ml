#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkG/g_compile_all.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A, fork G: compile each of round 33's 181 new archived .py files, writing the bytecode into the fork's
scratch (never into util/ad-hoc/__pycache__/).

usage: g_compile_all.py <ref tree root> <pyc out dir>
Reads <root>/util/ad-hoc/2026-11-09_phase16_r33_{a,b,o}_*.py; prints the interpreter, per-lane counts and failures.
"""
import py_compile
import sys
from pathlib import Path

root, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
print("interpreter:", sys.executable, sys.version.split()[0])
total = bad = 0
for lane in ("a", "b", "o"):
    files = sorted((root / "util" / "ad-hoc").glob(f"2026-11-09_phase16_r33_{lane}_*.py"))
    ok = 0
    for f in files:
        total += 1
        try:
            py_compile.compile(str(f), cfile=str(out / (f.name + "c")), doraise=True)
            ok += 1
        except py_compile.PyCompileError as exc:
            bad += 1
            print(f"  FAIL {f.name}: {str(exc)[:200]}")
    print(f"lane {lane}: {len(files)} files, {ok} compile")
print(f"total {total}, failures {bad}")
sys.exit(1 if bad else 0)
