#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9A (replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_compile_prescreen.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9A probe p04: compile every archived Phase 16 round probe, and run the CodeQL prescreen (the freeze's
copy, staged under its own name in tools/) on round 8's 28 and on rounds 1 to 7's 258, separately.

Usage: p04_compile_prescreen.py PROBE_DIR PRESCREEN
"""
import re
import subprocess
import sys
from pathlib import Path

PAT = re.compile(r"^2026-10-2\d_phase16_r(\d+)_([a-z])_.+\.py$")


def main(probe_dir, prescreen):
    files = sorted(p for p in Path(probe_dir).iterdir() if PAT.match(p.name))
    r8 = [p for p in files if PAT.match(p.name).group(1) == "8"]
    r17 = [p for p in files if 1 <= int(PAT.match(p.name).group(1)) <= 7]
    print(f"files {len(files)}: round 8 {len(r8)}, rounds 1-7 {len(r17)}")
    bad = 0
    for p in files:
        try:
            compile(p.read_text(encoding="utf-8"), str(p), "exec")
        except SyntaxError as e:
            bad += 1
            print(f"COMPILE FAIL {p.name}: {e}")
    print(f"compile failures: {bad} of {len(files)}")
    for label, group in (("round 8", r8), ("rounds 1-7", r17)):
        r = subprocess.run([sys.executable, "-B", prescreen, *map(str, group)], capture_output=True, text=True, check=False)
        lines = r.stdout.strip().splitlines()
        print(f"prescreen {label}: exit {r.returncode}; last line: {lines[-1] if lines else '<none>'}")
        for ln in lines[:-1]:
            print("   ", ln)
        if r.stderr.strip():
            print("   stderr:", r.stderr.strip()[:400])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
