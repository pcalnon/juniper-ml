#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkC/pr_sets.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A fork C: the open-PR sets of the kept reads (first token of each line of
orch/pass_facts/r34_open_pr_paths_bypr_<read>.txt is a PR number), their sizes, path counts and set differences."""
import sys
from pathlib import Path

facts = Path(sys.argv[1])
reads = sys.argv[2:]
sets = {}
for r in reads:
    rows = [ln.split(" ", 1) for ln in facts.joinpath(f"r34_open_pr_paths_bypr_{r}.txt").read_text().split("\n") if ln.strip()]
    prs = {int(n) for n, _p in rows}
    paths = {p for _n, p in rows}
    sets[r] = prs
    print(f"{r:16s}: {len(prs)} PRs, {len(rows)} paths counted by PR, {len(paths)} distinct")
for a, b in zip(reads, reads[1:]):
    print(f"{a} -> {b}: gone {sorted(sets[a] - sets[b])}; new {sorted(sets[b] - sets[a])}")
