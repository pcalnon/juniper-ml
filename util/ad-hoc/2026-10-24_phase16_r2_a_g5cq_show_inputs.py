#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/show_inputs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (fork g5cq): print each fixed probe's docstring and every line that names an input (argv, D-joins, open)."""
import re
import sys
from pathlib import Path

AD = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq/t486/util/ad-hoc")
for name in sys.argv[1:]:
    f = AD / f"2026-10-24_phase16_r1_{name}.py"
    src = f.read_text(encoding="utf-8")
    print("=" * 10, f.name, len(src.splitlines()), "lines")
    m = re.search(r'"""(.*?)"""', src, re.S)
    if m:
        print("   doc:", " ".join(m.group(1).split())[:400])
    for i, ln in enumerate(src.splitlines(), 1):
        if re.search(r"sys\.argv|os\.path\.join\(D|_p16_|subprocess|\bD = |\bS = |/tmp/|Path\(", ln) and not ln.startswith(("def _p16", "    with open", "        return fh")):
            print(f"   {i}: {ln.strip()[:200]}")
