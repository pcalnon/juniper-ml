# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'sub_comments.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A item 1: print each substitution's comment in full, with its file constant, to check its named source.

Usage: python3 -B sub_comments.py pass_r32.py
"""

import sys
from pathlib import Path


def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    k = 0
    for i, ln in enumerate(lines):
        if ln.startswith("    # ===="):
            const = lines[i + 2].strip().rstrip(",")
            print(f"[{k}] :{i + 1} {const}: {ln[11:]}")
            k += 1


if __name__ == "__main__":
    main()
