#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'cq/compile_prescreen.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compile every round-1 and round-2 archived probe at the freeze, and run the prescreen over them all.

Usage: compile_prescreen.py <freeze_adhoc_dir>
"""
import subprocess
import sys
from pathlib import Path

adhoc = Path(sys.argv[1])
files = sorted(adhoc.glob("2026-10-24_phase16_r1_*.py")) + sorted(adhoc.glob("2026-10-24_phase16_r2_*.py"))
print("probes:", len(files), "r1:", sum("_r1_" in f.name for f in files), "r2:", sum("_r2_" in f.name for f in files))
bad = []
for f in files:
    try:
        compile(f.read_text(encoding="utf-8"), str(f), "exec")
    except SyntaxError as e:
        bad.append((f.name, str(e)))
print("compile failures:", bad if bad else "none")
r = subprocess.run([sys.executable, "-I", "-B", str(adhoc / "2026-10-05_codeql_python_prescreen.py"), *map(str, files)], capture_output=True, text=True, check=False)
print("prescreen exit", r.returncode)
print("\n".join(r.stdout.splitlines()[-5:]))
