# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/marker_norm.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32A fork f_windows: compare a filled source (with the wrap tools' line markers ``N|``, ``=|``) and its
wrapped output as words, the markers stripped. Usage: python3 -B marker_norm.py <src> <wrapped>"""

import re
import sys
from pathlib import Path

MARK = re.compile(r"^(?:=\||\d+\|)+")


def words(path, strip):
    out = []
    for w in Path(path).read_text(encoding="utf-8").split():
        if strip:
            w = MARK.sub("", w)
        if w:
            out.append(w)
    return out


def main():
    a, b = words(sys.argv[1], True), words(sys.argv[2], False)
    print(f"{Path(sys.argv[1]).name}: {len(a)} words (markers stripped) vs {len(b)}: equal {a == b}")
    if a != b:
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y:
                print("first difference at word", i, repr(a[i - 3:i + 3]), repr(b[i - 3:i + 3]))
                break


if __name__ == "__main__":
    main()
