# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/g5_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: classify the "gate G5" lines in the files a git grep listed, to see how the G5 account is counted.

Usage: python3 -B g5_markers.py <git grep -l output (commit:path lines)> <tree root> [<round prefix regex>]
For each file: the lines holding "gate G5", reduced to a shape (digits and paths blanked). Prints shape counts, how many
files hold each shape set, and per-date-prefix counts of files whose marker says the G5 tool rewrote them or that a
hand edit was made. Prints no line in full beyond its first 150 characters of shape. Writes nothing.
"""

import collections
import re
import sys
from pathlib import Path


def shape(s):
    s = re.sub(r"`[^`]*`", "`X`", s)
    s = re.sub(r"\d+", "N", s)
    return s.strip()[:150]


def main():
    files = [ln.split(":", 1)[1] for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if ln.strip()]
    root = Path(sys.argv[2])
    shapes = collections.Counter()
    per_file = {}
    for f in files:
        lines = [ln for ln in (root / f).read_text(encoding="utf-8", errors="replace").splitlines() if "gate G5" in ln]
        sh = tuple(sorted(set(shape(ln) for ln in lines)))
        per_file[f] = (lines, sh)
        for s in sh:
            shapes[s] += 1
    print(f"{len(files)} files")
    for s, c in shapes.most_common():
        print(f"{c:4d}  {s}")
    combos = collections.Counter(v[1] for v in per_file.values())
    print(f"{len(combos)} distinct shape sets")
    return per_file


if __name__ == "__main__":
    main()
