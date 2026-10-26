# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10B (adversarial on round 9's changes: the leg restart, what ends the /tmp writes, the reaper check, the G-TMP landing step and O13) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p08_changed_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Group the branch's changed paths (git diff --name-status f694a450 <freeze>) as h1025's and the PR draft's Changed
lists count them (Lane 16P-R10B, round 10 of Phase 16's review).

Usage: python3 -I p08_changed_census.py <name-status file>
"""

import re
import sys
from collections import Counter


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()



def group(st, p):
    name = p.rsplit("/", 1)[-1]
    if p.startswith("util/ad-hoc/"):
        if re.match(r"2026-10-10_phase12_ledger_round\d+_corrections\.py$", name) or re.match(r"2026-10-10_.*corrections", name):
            return "ad-hoc 10-10 passes"
        if re.match(r"2026-10-10_phase12_r\d+_", name) or re.match(r"2026-10-10_phase12_lane", name):
            return "ad-hoc 10-10 lane probes"
        if re.match(r"2026-10-2\d_phase16_ledger_round\d+_corrections\.py$", name):
            return "ad-hoc Phase 16 round passes"
        if re.match(r"2026-10-2\d_phase16_r\d+_[ab]_", name):
            return "ad-hoc Phase 16 round probes"
        if re.match(r"2026-10-26_phase16_orchestrator_", name):
            return "ad-hoc orchestrator helpers"
        if name.startswith("2026-10-10_"):
            return f"ad-hoc other 10-10 ({st})"
        return f"ad-hoc other ({st}): {name}"
    if p.startswith("reports/e2e-canopy-2026-09-02/pacer-merged-live/"):
        return "pacer-merged-live"
    if p.startswith("reports/e2e-canopy-2026-09-02/phase16-port/"):
        return "phase16-port"
    if p.startswith("reports/e2e-canopy-2026-09-02/drafts/"):
        if name.startswith("lane16P"):
            return "drafts lane16P briefs"
        return f"drafts other: {name}"
    if p.startswith("reports/e2e-canopy-2026-09-02/consensus/"):
        return "consensus " + ("phase16" if "phase16" in name else "10-10")
    return f"{st} {p}"


def main():
    rows = [line.rstrip("\n").split("\t", 1) for line in _p16_lines(sys.argv[1], encoding="utf-8")]
    c = Counter(group(st, p) for st, p in rows)
    for k, v in sorted(c.items()):
        print(f"{v:4d}  {k}")
    print(f"total {len(rows)}")


if __name__ == "__main__":
    main()
