#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'forkF2/f2_marker_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 (Lane 16P-R36B): for each extracted hand-edited probe in x_hand/, print each line its G5 marker names and
whether that line holds Path.home() (or "~/" for a docstring path), and the line before it, so that a marker's line
number can be judged post- or pre-insertion.  Lines holding '@' are masked.  Writes nothing.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent / "x_hand"
# file -> line numbers its marker names as the edited line (as written in the marker)
CITED = {
    "r09_p04.py": [32],
    "r11_p13.py": [30],
    "r17_o_bcb.py": [24],
    "r20_b_p05.py": [15, 12],
    "r20_o_bcb.py": [22],
    "r22_o_bcb.py": [45],
    "r23_a_p08.py": [20, 18],
    "r33_a_reflogs.py": [9, 18],
    "r34_replay_move.py": [29, 30],
    "r34_setup_testroot.py": [73, 74],
    "r34_o_bcb.py": [44, 139, 143],
    "r35_ctl_refusals.py": [30, 29],
    "r35_t6_mutation.py": [23, 22],
}


def show(s):
    s = s.rstrip("\n")
    return "<masked @>" if "@" in s else s[:150]


def main():
    for name, nums in CITED.items():
        lines = (HERE / name).read_text(encoding="utf-8").split("\n")
        print(f"== {name} ({len(lines)} lines)")
        for n in nums:
            t = lines[n - 1] if n - 1 < len(lines) else ""
            mark = "Path.home()" in t or "~/" in t or re.search(r"\bfrom pathlib import|import Path", t)
            print(f"  :{n} {'HOLDS' if mark else 'no'}: {show(t)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
