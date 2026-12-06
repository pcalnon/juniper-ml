# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_probe_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24A probe: count archived probes in a tree's util/ad-hoc/: 2026-10-10's (header "# ARCHIVED VERBATIM,
2026-10-10") and Phase 16's (header "# Archived <date>: Phase 16 review, round N, ..."), the latter by round and lane.

Usage: python3 p09_probe_counts.py <tree root> [<tree root> ...]
"""

import re
import sys
from collections import Counter
from pathlib import Path

P16 = re.compile(r"^# Archived (\d{4}-\d\d-\d\d): Phase 16 review, round (\d+), .*\(lane '([a-z])'\)\.?\s*$")


def main():
    for root in sys.argv[1:]:
        v1010 = 0
        p16 = Counter()
        other = []
        for f in sorted((Path(root) / "util/ad-hoc").rglob("*")):
            if not f.is_file():
                continue
            head = f.read_text(encoding="utf-8", errors="replace").split("\n")[:6]
            if any(x.startswith("# ARCHIVED VERBATIM, 2026-10-10") for x in head):
                v1010 += 1
                continue
            hit = [P16.match(x) for x in head if x.startswith("# Archived ")]
            hit = [h for h in hit if h]
            if hit:
                p16[(int(hit[0].group(2)), hit[0].group(3))] += 1
            elif any(x.startswith("# Archived ") for x in head):
                other.append(f.name)
        total16 = sum(p16.values())
        print(f"== {root}: 2026-10-10 verbatim {v1010}; Phase 16 {total16}; total {v1010 + total16}; unparsed Archived headers {len(other)}")
        by_round = Counter()
        for (r, _l), n in p16.items():
            by_round[r] += n
        print("   by round:", dict(sorted(by_round.items())))
        print("   round 23:", {k: v for k, v in p16.items() if k[0] == 23})
        for o in other[:10]:
            print("   other:", o)


if __name__ == "__main__":
    main()
