#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p09_pr_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p09: compare two by-PR path lists (number<space-or-tab>path per line).

Usage: p09_pr_diff.py <old> <new> <pr2360_paths.txt>. Prints the PRs only in each list with their paths, and, for each
list, the PRs that share a path with #2360 (excluding #2360)."""
import re
import sys
from pathlib import Path


def load(p):
    rows = {}
    for ln in Path(p).read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(\d+)\s+(\S.*)$", ln)
        if m:
            rows.setdefault(int(m.group(1)), set()).add(m.group(2).strip())
    return rows


def main(argv):
    old, new = load(argv[1]), load(argv[2])
    p2360 = {ln.strip() for ln in Path(argv[3]).read_text(encoding="utf-8").splitlines() if ln.strip()}
    for label, a, b in (("only in old", old, new), ("only in new", new, old)):
        for n in sorted(set(a) - set(b)):
            print(f"{label}: #{n}: {sorted(a[n])}")
    for label, rows in (("old", old), ("new", new)):
        share = {n: sorted(ps & p2360) for n, ps in rows.items() if n != 2360 and ps & p2360}
        print(f"{label}: {len(rows)} PRs, {sum(len(v) for v in rows.values())} paths by PR; sharing with #2360: {len(share)}")
        for n, ps in sorted(share.items()):
            print(f"   #{n}: {ps}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
