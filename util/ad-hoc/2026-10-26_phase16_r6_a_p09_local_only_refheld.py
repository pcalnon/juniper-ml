#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p09_local_only_refheld.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 09: cited canopy commits held by a local ref but by no remote-tracking ref or tag.

Usage: p09_local_only_refheld.py <file.md> <refs.txt> <remotes_tags.txt>
Prints each such commit (a candidate local-only commit), with the lines citing it; GitHub decides the rest.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

TOK = re.compile(r"(?<![0-9A-Za-z])([0-9a-f]{7,40})(?![0-9A-Za-z])")


def main() -> int:
    md, refs_f, rt_f = sys.argv[1:4]
    refs = sorted(set(Path(refs_f).read_text().split()))
    rt = set(Path(rt_f).read_text().split())
    lines = Path(md).read_text(encoding="utf-8").splitlines()
    cites = defaultdict(set)
    for no, ln in enumerate(lines, 1):
        for m in TOK.finditer(ln):
            t = m.group(1)
            if re.search(r"[a-f]", t):
                cites[t].add(no)
    hits = defaultdict(set)
    for t, nos in cites.items():
        ms = [c for c in refs if c.startswith(t)]
        if len(ms) == 1 and ms[0] not in rt:
            hits[ms[0]].update(nos)
    print(f"ref-held cited commits not on any remote-tracking ref or tag: {len(hits)}")
    for c, nos in sorted(hits.items(), key=lambda x: min(x[1])):
        ns = sorted(nos)
        print(f"  {c} lines={ns[:10]}{' ...' if len(ns) > 10 else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
