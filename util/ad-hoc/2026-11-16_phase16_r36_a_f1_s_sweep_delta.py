# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/sweep_delta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: the ask sweep's call headers ("=== <time> session <id> ...") in two runs, and the headers the later run
adds, with whether each added call shows an answer line. Prints headers' time, session and line only (no question or
answer text). Writes nothing.

Usage: python3 -B sweep_delta.py <earlier sweep> <later sweep>
"""

import re
import sys
from pathlib import Path

HDR = re.compile(r"^=== (\S+) session (\S+) \(([^)]*)\) line (\d+)")


def calls(path):
    out, cur = [], None
    for ln in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        m = HDR.match(ln)
        if m:
            cur = [m.group(1), m.group(2), m.group(4), None]
            out.append(cur)
        elif cur is not None and cur[3] is None:
            a = re.search(r"answer(?:ed)?\D{0,20}(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})", ln, re.I)
            if a:
                cur[3] = a.group(1)
            elif re.match(r"^\s*(no answer|unanswered|NO ANSWER)", ln, re.I):
                cur[3] = "none"
    return out


def main():
    a, b = calls(sys.argv[1]), calls(sys.argv[2])
    ka = {(t, s, n) for t, s, n, _ in a}
    print(f"earlier {len(a)} calls, later {len(b)} calls")
    for t, s, n, ans in b:
        if (t, s, n) not in ka:
            print(f"  added: {t} session {s[:8]} line {n}; answer marker: {ans}")
    gone = ka - {(t, s, n) for t, s, n, _ in b}
    for g in sorted(gone):
        print(f"  header gone (moved or reworded): {g[0]} session {g[1][:8]} line {g[2]}")


if __name__ == "__main__":
    main()
