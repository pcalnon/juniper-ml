# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/open_prs_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""From a "bypr" open-PR path file (lines "<PR> <path>") count PRs, paths by PR and distinct paths, and, given
#2360's path list, the PRs sharing a path with it and the shared paths (Lane 16P-R32A, f_facts). Also prints the PR
numbers, so two files' sets can be compared.

Usage: python3 -B open_prs_count.py <bypr file> [<#2360 paths file>] [--vs <other bypr file>]
"""

import sys
from pathlib import Path


def load(p):
    rows = []
    for ln in Path(p).read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        n, path = ln.split(" ", 1)
        rows.append((int(n), path))
    return rows


def main():
    args = sys.argv[1:]
    vs = None
    if "--vs" in args:
        i = args.index("--vs")
        vs = args[i + 1]
        del args[i : i + 2]
    rows = load(args[0])
    prs = sorted({n for n, _ in rows})
    print(f"{args[0]}: PRs {len(prs)}; paths by PR {len(rows)}; distinct {len({p for _, p in rows})}; 2360 among them: {2360 in prs}")
    if len(args) > 1:
        p2360 = {ln for ln in Path(args[1]).read_text(encoding="utf-8").splitlines() if ln.strip()}
        share = sorted({n for n, p in rows if p in p2360 and n != 2360})
        paths = sorted({p for n, p in rows if p in p2360 and n != 2360})
        print(f"  #2360 paths {len(p2360)}; PRs sharing {len(share)}; shared paths {len(paths)}: {paths}")
    if vs:
        other = sorted({n for n, _ in load(vs)})
        print(f"  only in first: {sorted(set(prs) - set(other))}; only in --vs: {sorted(set(other) - set(prs))}")


if __name__ == "__main__":
    main()
