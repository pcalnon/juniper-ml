#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/run_prescreen55.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (fork g5cq): run 486e05ba's CodeQL prescreen on the 55 archived round-1 probes, and py_compile each.

Also runs the fixer's own --check against a scratch copy of util/ad-hoc (its glob is HERE-relative), which must
report 0 predicted alerts; and the prescreen's --known-answer from the scratch copy of util/ad-hoc.
"""
import py_compile
import subprocess
import sys
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
AD = BASE / "t486" / "util" / "ad-hoc"
files = sorted(AD.glob("2026-10-24_phase16_r1_*.py"))
print("files:", len(files))
pyc_dir = BASE / "pyc"
pyc_dir.mkdir(exist_ok=True)
bad = 0
for f in files:
    try:
        py_compile.compile(str(f), cfile=str(pyc_dir / (f.name + "c")), doraise=True)
    except py_compile.PyCompileError as e:
        bad += 1
        print("COMPILE FAIL", f.name, e)
print("py_compile failures:", bad)
r = subprocess.run([sys.executable, "-I", "-B", str(AD / "2026-10-05_codeql_python_prescreen.py"), *map(str, files)], capture_output=True, text=True)
print("prescreen exit:", r.returncode)
print("prescreen output:", r.stdout.strip().splitlines()[-3:])
r2 = subprocess.run([sys.executable, "-I", "-B", str(AD / "2026-10-24_phase16_probes_codeql_fixes.py"), "--round", "r1", "--check"], capture_output=True, text=True)
print("fixer --check exit:", r2.returncode, "|", r2.stdout.strip(), "|", r2.stderr.strip()[:200])
r3 = subprocess.run([sys.executable, "-I", "-B", str(AD / "2026-10-05_codeql_python_prescreen.py"), "--known-answer"], capture_output=True, text=True)
print("prescreen --known-answer exit:", r3.returncode, "|", r3.stdout.strip().splitlines()[-1] if r3.stdout.strip() else r3.stderr[-300:])
