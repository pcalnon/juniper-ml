# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/bypr_stats.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Summarise "N path" by-PR files: PR count, paths by PR, distinct, per-PR count of a chosen PR, and the PR-set
differences between files (Lane 16P-R33A facts fork). Usage: python3 -B bypr_stats.py <file> [<file> ...] [--pr N]
"""

import sys
from pathlib import Path


def load(p):
    rows = []
    for ln in Path(p).read_text(encoding="utf-8").splitlines():
        if ln.strip():
            n, f = ln.split(" ", 1)
            rows.append((int(n), f))
    return rows


def main():
    args = sys.argv[1:]
    pr = None
    if "--pr" in args:
        i = args.index("--pr")
        pr = int(args[i + 1])
        args = args[:i] + args[i + 2:]
    sets = []
    for p in args:
        rows = load(p)
        prs = sorted({n for n, _f in rows})
        distinct = {f for _n, f in rows}
        extra = f"; #{pr}: {sum(1 for n, _f in rows if n == pr)} paths" if pr else ""
        print(f"{Path(p).name}: PRs {len(prs)}, by PR {len(rows)}, distinct {len(distinct)}{extra}")
        sets.append((Path(p).name, set(prs)))
    for (a, sa), (b, sb) in zip(sets, sets[1:]):
        print(f"{a} -> {b}: added {sorted(sb - sa)}, removed {sorted(sa - sb)}")


if __name__ == "__main__":
    main()
