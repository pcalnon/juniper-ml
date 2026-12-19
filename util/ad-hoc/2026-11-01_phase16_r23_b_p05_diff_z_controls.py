#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23B (adversarial on round 22's changes: O13's pulls, the relaunch bar, the trio-stop copies' retention and who cites them, the legs' control stream, the outputs rule's new drivers, the banners, the demo copies, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_diff_z_controls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23B probe 05: known-answer controls for GNU `diff -q -Z` (and plain `diff -Z`, and `cmp`).

Writes pairs under <dir>/dz23/ (a control directory, not a probe), then runs, for each pair and in both orders,
`diff -q -Z a b`, `diff -Z a b` (exit code only) and `diff -q -Z --strip-trailing-cr`? no -- only -q -Z and -Z.
Prints one line per case: the trailing text on the line (repr), which file holds it, and each command's exit code.
Usage: python3 p05_diff_z_controls.py <scratch_dir>
"""

import os
import subprocess
import sys

CASES = {
    "sp1": "x \n",
    "sp2": "x  \n",
    "sp3": "x   \n",
    "tab1": "x\t\n",
    "tab2": "x\t\t\n",
    "sp_tab": "x \t\n",
    "tab_sp": "x\t \n",
    "nonl": "x",
    "mid_sp2": "x  y\n",
    "sp2_two_lines": "x  \ny\n",
    "cr": "x\r\n",
    "sp_cr": "x \r\n",
}
BASE = {"mid_sp2": "x y\n", "sp2_two_lines": "x\ny\n"}


def run(cmd):
    return subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode


def main():
    d = os.path.join(sys.argv[1], "dz23")
    os.makedirs(d, exist_ok=True)
    ver = subprocess.run(["diff", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    print("VERSION", ver)
    for name, text in CASES.items():
        a = os.path.join(d, f"{name}.txt")
        b = os.path.join(d, f"{name}.base.txt")
        with open(a, "w", newline="") as fh:
            fh.write(text)
        with open(b, "w", newline="") as fh:
            fh.write(BASE.get(name, "x\n"))
        r_ab_q = run(["diff", "-q", "-Z", a, b])
        r_ba_q = run(["diff", "-q", "-Z", b, a])
        r_ab = run(["diff", "-Z", a, b])
        r_ba = run(["diff", "-Z", b, a])
        print(f"{name:14s} text={text!r:12s} | -q -Z (case first)={r_ab_q} (case second)={r_ba_q} | -Z (case first)={r_ab} (case second)={r_ba}")


if __name__ == "__main__":
    main()
