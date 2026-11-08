# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'run_fill.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run an archived fill tool in a scratch root with the KEY=value args recovered by fill_values.py (after its 'ARGS:'
line), with no shell, and print its output.

Usage (cwd = the scratch root): python3 -I run_fill.py <fill tool> <fill_values.txt>
"""

import subprocess  # nosec B404 - fixed argv
import sys
from pathlib import Path


def main():
    tool, values = sys.argv[1], Path(sys.argv[2]).read_text(encoding="utf-8").splitlines()
    args = values[values.index("ARGS:") + 1:]
    r = subprocess.run([sys.executable, "-B", tool, *args], capture_output=True, text=True, check=False)  # nosec B603
    print(r.stdout.strip(), r.stderr.strip(), f"exit {r.returncode}")


if __name__ == "__main__":
    main()
