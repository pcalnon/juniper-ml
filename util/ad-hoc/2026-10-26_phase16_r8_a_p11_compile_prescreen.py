#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_compile_prescreen.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 11: compile every extracted archived probe (compile() only, nothing executed), then run this
lane's scratch copy of the CodeQL prescreen (33d3605e's) over round 7's 20 and over rounds 1 to 6's 238, separately.

usage: p11_compile_prescreen.py <frozen probe dir> <prescreen>
"""

import re
import subprocess  # nosec B404 - runs a scratch copy of a repository script
import sys
from pathlib import Path


def main():
    d = Path(sys.argv[1])
    files = sorted(d.glob("*.py"))
    r7 = [f for f in files if "_phase16_r7_" in f.name]
    older = [f for f in files if f not in r7]
    bad = []
    for f in files:
        try:
            compile(f.read_text(encoding="utf-8"), str(f), "exec")
        except SyntaxError as e:
            bad.append((f.name, str(e)))
    print(f"compiled {len(files)} ({len(r7)} round 7, {len(older)} rounds 1-6); failures {len(bad)}")
    for b in bad:
        print("  FAIL", b)
    for label, group in (("round 7", r7), ("rounds 1-6", older)):
        r = subprocess.run([sys.executable, "-B", "-I", sys.argv[2], *map(str, group)], capture_output=True, text=True, check=False)  # nosec B603
        alerts = [ln for ln in r.stdout.splitlines() if re.match(r"^.+:\d+: [a-z-]+: ", ln)]
        last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
        print(f"{label}: exit {r.returncode}; {last!r}; alert lines {len(alerts)}")
        for a in alerts[:20]:
            print("   ", a)


if __name__ == "__main__":
    sys.exit(main())
