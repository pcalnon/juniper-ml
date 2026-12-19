#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_pr_py_outside_probes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p08: list the branch's .py paths (git diff --name-only f694a450 216b4985, in
branch_paths_216.txt) that are outside the 630 archived lane and orchestrator probes, grouped, to see whether any
natural set of them brings the count to round 14's "656 archived probes". Writes nothing.
"""

import fnmatch
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def is_probe(n):
    return fnmatch.fnmatch(n, "util/ad-hoc/2026-10-10_phase12_r[0-9]*_*.py") or re.match(r"util/ad-hoc/2026-10-2\d_phase16_r\d+_[a-z]_.*\.py$", n) is not None


def main():
    paths = [p for p in (HERE / "branch_paths_216.txt").read_text(encoding="utf-8").splitlines() if p.endswith(".py")]
    probes = [p for p in paths if is_probe(p)]
    rest = [p for p in paths if not is_probe(p)]
    print("branch .py:", len(paths), " probes:", len(probes), " other:", len(rest))
    groups = {}
    for p in rest:
        name = p.split("/")[-1]
        if "ledger_round" in name:
            k = "round passes"
        else:
            k = name[:10]
        groups.setdefault(k, []).append(name)
    for k, v in sorted(groups.items()):
        print(f"{k}: {len(v)}")
        for n in v:
            print("    ", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
