# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/hb_intersect.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Intersect a hand_breaks.py output with round 31's added lines (Lane 16P-R32A fork, item 7 (3)).

Usage: python3 -B hb_intersect.py <git diff -U0 file> <hand_breaks output> <path>

Reads the hand-break line numbers the archived ``hand_breaks.py`` printed for one file and prints those that round 31
added (or that sit right before an added line).
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from short_added import added_lines  # noqa: E402


def main():
    added = added_lines(sys.argv[1]).get(sys.argv[3], set())
    text = Path(sys.argv[2]).read_text(encoding="utf-8")
    nums = [int(x) for x in re.findall(r"`:(\d+)`", text.split("\n")[0])]
    hit = [n for n in nums if n in added or (n + 1) in added]
    print(f"{sys.argv[3]}: {len(nums)} hand breaks in the file; touching round 31's added lines: {hit}")


if __name__ == "__main__":
    main()
