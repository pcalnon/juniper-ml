#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p02: count ci.yml's `python3 -m unittest` lines and AGENTS.md's stated suite count in the
files extracted to cnt/ (base ff6cc37d, #2360's head 0b256139, main 1c18106d and 0368c3a2, and the merge-tree's tree
f37be698 of 0b256139 with 1c18106d). Also prints any conflict markers left in the merged ci.yml/AGENTS.md."""
import re
import sys
from pathlib import Path

D = Path(__file__).resolve().parent / "cnt"


def main():
    for label in ("base", "head", "main0368", "main", "merged"):
        ci = (D / f"ci_{label}.yml").read_text(encoding="utf-8")
        ag = (D / f"agents_{label}.md").read_text(encoding="utf-8")
        n = len(re.findall(r"python3 -m unittest", ci))
        m = re.findall(r"full ordered list of (\d+)", ag)
        marks = sum(1 for ln in ci.splitlines() if ln.startswith(("<<<<<<<", ">>>>>>>", "=======")))
        amarks = sum(1 for ln in ag.splitlines() if ln.startswith(("<<<<<<<", ">>>>>>>")))
        print(f"{label:9s} ci.yml unittest={n:4d} conflict-marker-lines={marks}  AGENTS.md count={m} markers={amarks}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
