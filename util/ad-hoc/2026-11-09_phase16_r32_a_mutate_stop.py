# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'mutate_stop.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Deliberate control for Lane 16P-R32A item 2: copy a builder with one stop label mutated.

Usage: python3 -B mutate_stop.py <in builder> <out builder> <old label> <new label>
The old label must occur exactly once as a quoted string ("<old>") in the builder.
"""

import sys
from pathlib import Path


def main():
    src, dst, old, new = sys.argv[1:5]
    text = Path(src).read_text(encoding="utf-8")
    q_old, q_new = f'"{old}"', f'"{new}"'
    n = text.count(q_old)
    print(f"occurrences of {q_old}: {n}")
    if n != 1:
        sys.exit("not exactly one occurrence; nothing written")
    Path(dst).write_text(text.replace(q_old, q_new, 1), encoding="utf-8")
    print(f"wrote {dst} with {q_old} -> {q_new}")


if __name__ == "__main__":
    main()
