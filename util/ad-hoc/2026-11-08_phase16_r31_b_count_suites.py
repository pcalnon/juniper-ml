#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31B (adversarial on round 30's changes: the G5 account, the G-TMP step and the count #2360 owes, the sweep's selection, item 29, the primaries since the freeze, the banners and r30f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'count_suites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count ci.yml's `python3 -m unittest` lines and AGENTS.md's stated suite count in the extracted copies.

Lane 16P-R31B probe. Reads only the copies under this script's `count/` directory.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent / "count"


def ci_count(path):
    n = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if "python3 -m unittest" in line:
            n += 1
    return n


def agents_counts(path):
    text = path.read_text(encoding="utf-8")
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        for m in re.finditer(r"full ordered list of (\d+)", line):
            out.append((i, m.group(1), "full ordered list"))
        for m in re.finditer(r"\b(\d{3})\s+`python3 -m unittest`", line):
            out.append((i, m.group(1), "N python3 -m unittest"))
        if "<<<<<<<" in line or ">>>>>>>" in line or line.startswith("======="):
            out.append((i, line[:40], "conflict marker"))
    return out


def main():
    for tag in sys.argv[1:]:
        ci = HERE / f"ci_{tag}.yml"
        ag = HERE / f"agents_{tag}.md"
        if ci.exists():
            print(f"{tag}: ci.yml unittest lines = {ci_count(ci)}")
        if ag.exists():
            for i, val, kind in agents_counts(ag):
                print(f"{tag}: AGENTS.md :{i} {kind}: {val}")


if __name__ == "__main__":
    main()
