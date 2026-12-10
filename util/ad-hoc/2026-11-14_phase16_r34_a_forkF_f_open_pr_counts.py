#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/f_open_pr_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 3 open() closed.
"""Fork F (Lane 16P-R34A): recount NPR, PRBYPR and PRDIST from the final read's kept by-PR file, and the overlap of the
open PRs' paths with the branch's paths (a path list given as argv[3], one per line).

usage: f_open_pr_counts.py <bypr file> <distinct file> <branch paths file>
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


bypr = [ln.rstrip("\n").split(" ", 1) for ln in _p16_lines(sys.argv[1], encoding="utf-8") if ln.strip()]
prs = sorted({int(n) for n, _ in bypr})
paths = [p for _, p in bypr]
distinct = sorted(set(paths))
kept_distinct = [ln.rstrip("\n") for ln in _p16_lines(sys.argv[2], encoding="utf-8") if ln.strip()]
branch = {ln.rstrip("\n") for ln in _p16_lines(sys.argv[3], encoding="utf-8") if ln.strip()}
print(f"PRs {len(prs)}; paths by PR {len(paths)}; distinct {len(distinct)}; kept distinct file {len(kept_distinct)} (same set: {set(kept_distinct) == set(distinct)})")
print(f"branch paths {len(branch)}; shared {len(set(distinct) & branch)}")
print("PR numbers:", " ".join(str(n) for n in prs))
