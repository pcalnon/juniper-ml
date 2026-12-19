# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/added_ranges.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print each path's added line ranges from a saved unified diff, as ``path<TAB>a-b,c-d`` (Lane 16P-R33A, shape fork).

Usage: python3 -B added_ranges.py <diff file> [<path substring> ...]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from added_widths import parse  # noqa: E402


def main():
    added = parse(Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace"))
    subs = sys.argv[2:]
    for path in sorted(added):
        if subs and not any(s in path for s in subs):
            continue
        nums = [n for n, _t in added[path]]
        ranges, start, prev = [], None, None
        for n in nums:
            if start is None:
                start = prev = n
            elif n == prev + 1:
                prev = n
            else:
                ranges.append((start, prev))
                start = prev = n
        if start is not None:
            ranges.append((start, prev))
        print(path + "\t" + ",".join(f"{a}-{b}" for a, b in ranges))


if __name__ == "__main__":
    main()
