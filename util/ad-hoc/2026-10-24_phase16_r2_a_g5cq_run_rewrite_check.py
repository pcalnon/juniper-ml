#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/run_rewrite_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (fork g5cq): run the G5 rewrite's --check on the 70 probes at 3050eaec and at 486e05ba (scratch copies).

Also runs --reverse through the script's own CLI on each 486e05ba copy (subprocess, stdout captured) and compares it
byte for byte with the 3050eaec blob, so the CLI path (sys.stdout.write) is exercised, not only the function.
"""
import subprocess
import sys
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
RW = BASE / "rewrite.py"
seventy = [line.split("\t", 1)[1] for line in (BASE / "namestatus.txt").read_text().splitlines() if "2026-10-10_phase12_r" in line]
for label, tree in (("3050eaec", "t3050"), ("486e05ba", "t486")):
    r = subprocess.run([sys.executable, "-I", str(RW), "--check"] + [str(BASE / tree / p) for p in seventy], capture_output=True, text=True)
    out = r.stdout.strip().splitlines()
    print(f"--check on {label}: exit={r.returncode}; last line: {out[-1] if out else ''}")
    counts = {}
    for ln in out:
        if ln.endswith("change(s)"):
            n = int(ln.rsplit(":", 1)[1].split()[0])
            counts[n] = counts.get(n, 0) + 1
    if counts:
        print("   per-file change counts (assignments + import line):", dict(sorted(counts.items())), "sum", sum(k * v for k, v in counts.items()))
ok = 0
for p in seventy:
    r = subprocess.run([sys.executable, "-I", str(RW), "--reverse", str(BASE / "t486" / p)], capture_output=True)
    if r.returncode == 0 and r.stdout == (BASE / "t3050" / p).read_bytes():
        ok += 1
    else:
        print("CLI --reverse MISMATCH", p, r.returncode)
print("CLI --reverse byte-identical to 3050eaec:", ok, "of", len(seventy))
