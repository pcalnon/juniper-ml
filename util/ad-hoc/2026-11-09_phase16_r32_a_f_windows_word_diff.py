# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/word_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32A fork f_windows: word diff of two text files (whitespace-split), with context, for checking that a
wrap moved no word. Usage: python3 -B word_diff.py <a> <b> [ctx]"""

import difflib
import sys
from pathlib import Path


def main():
    a = Path(sys.argv[1]).read_text(encoding="utf-8").split()
    b = Path(sys.argv[2]).read_text(encoding="utf-8").split()
    ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    n = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        n += 1
        print(f"{op}: …{' '.join(a[max(0, i1 - ctx):i1])} [-{' '.join(a[i1:i2])}-] {{+{' '.join(b[j1:j2])}+}} {' '.join(a[i2:i2 + ctx])}…")
    print(f"{n} differences; words {len(a)} vs {len(b)}")


if __name__ == "__main__":
    main()
