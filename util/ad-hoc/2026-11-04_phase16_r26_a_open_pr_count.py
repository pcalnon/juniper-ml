# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'open_pr_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26A: count open PRs, their paths by PR and distinct, those that share a path with #2360, and those among
the branch's paths; from round 25's by-PR list (``<n> <path>`` lines) and from a fresh ``gh pr list`` TSV.

Usage: python3 open_pr_count.py <round-25 by-PR list> <fresh TSV> <branch paths>
"""

import sys
from pathlib import Path


def summarise(by_pr, branch, label):
    prs = sorted(by_pr)
    n_paths = sum(len(v) for v in by_pr.values())
    distinct = set().union(*by_pr.values()) if by_pr else set()
    own = by_pr.get(2360, set())
    shared = {n: sorted(v & own) for n, v in by_pr.items() if n != 2360 and v & own}
    shared_paths = set().union(*map(set, shared.values())) if shared else set()
    in_branch = sorted(distinct & branch)
    print(f"{label}: {len(prs)} open PRs (#2360 included: {2360 in by_pr}); {n_paths} paths by PR, {len(distinct)} distinct; "
          f"{len(shared)} share a path with #2360, {len(shared_paths)} paths in all: {sorted(shared_paths)}; among the branch's paths: {in_branch}")
    return set(prs)


def main():
    old = {}
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        if line.strip():
            n, path = line.split(" ", 1)
            old.setdefault(int(n), set()).add(path)
    new = {}
    for line in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines():
        if line.strip():
            parts = line.split("\t")
            new[int(parts[0])] = set(p for p in parts[3].split(",") if p) if len(parts) > 3 else set()
    branch = set(Path(sys.argv[3]).read_text(encoding="utf-8").split())
    a = summarise(old, branch, "round 25 (14:41Z)")
    b = summarise(new, branch, "now")
    print(f"closed or merged since: {sorted(a - b)}; opened since: {sorted(b - a)}")
    changed = sorted(n for n in a & b if old[n] != new[n])
    print(f"same PRs with changed paths: {changed}")


if __name__ == "__main__":
    main()
