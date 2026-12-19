# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/fmt_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print cites_out.txt compactly: source, cite, dating, the last N characters of context and what follows (Lane
16P-R33A, shape fork). Usage: python3 -B fmt_cites.py <cites_out.txt> <N> [<skip-prefix> ...]
"""

import sys
from pathlib import Path


def main():
    n = int(sys.argv[2])
    skip = tuple(sys.argv[3:])
    for k, row in enumerate(Path(sys.argv[1]).read_text(encoding="utf-8").splitlines(), 1):
        src, key, dated, ctx = row.split("\t", 3)
        if skip and src.startswith(skip):
            continue
        before, _, after = ctx.partition("<<" + key + ">>")
        print(f"{k:3d} {src[:12]:12s} {key:16s} [{dated}] ...{before[-n:]}<<{key}>>{after}")


if __name__ == "__main__":
    main()
