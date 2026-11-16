# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: list every line cite (`:N` or `:N-M` in a code span) in a line range of a file, with the 110
characters before it (joined across line breaks), so each can be checked against the file and commit it names.

Usage: python3 -B cites.py <file> <first line> <last line>
Writes nothing.
"""

import re
import sys
from pathlib import Path


def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    a, b = int(sys.argv[2]), int(sys.argv[3])
    text = ""
    starts = []
    for k in range(a, b + 1):
        starts.append((len(text), k))
        text += lines[k - 1].strip() + " "
    for m in re.finditer(r"`[^`]*?:(\d+)(?:-(\d+))?`|`:(\d+)(?:-(\d+))?`", text):
        at = max(k for pos, k in starts if pos <= m.start())
        ctx = text[max(0, m.start() - 110):m.start()].replace("\n", " ")
        print(f"{at}: {m.group(0)}  <- ...{ctx[-110:]}")


if __name__ == "__main__":
    main()
