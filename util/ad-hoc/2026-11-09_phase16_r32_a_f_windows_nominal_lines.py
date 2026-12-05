# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/nominal_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32A fork f_windows: for every EXACT block of round 31's spec, how many of its old lines come back
unchanged at the start and at the end of its new text (a window's nominal, unchanged part), and how many lines in
between actually change.

Usage: python3 -B nominal_lines.py   (from this directory)
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_windows as cw  # noqa: E402


def main():
    spec = cw.parse_spec(HERE / "r31_spec.txt")
    printed = cw.parse_stdout(HERE / "r31_build_stdout.txt")
    for k, (sb, pr) in enumerate(zip(spec, printed), 1):
        o, n = sb["old"], sb["new"]
        head = 0
        while head < min(len(o), len(n)) and o[head] == n[head]:
            head += 1
        tail = 0
        while tail < min(len(o), len(n)) - head and o[-1 - tail] == n[-1 - tail]:
            tail += 1
        a = pr.get("a")
        rng = f"{a}-{pr.get('end')}" if a else "EXACT"
        print(f"[{k:2d}] {pr['const']:12s} {rng:12s} old {len(o):2d} new {len(n):2d}: same at start {head:2d}, same at end {tail:2d}, changed old lines {len(o) - head - tail:2d}")


if __name__ == "__main__":
    main()
