# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/new_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: the line cites a diff introduces: per file, cite tokens (with the code span that precedes them in the
same sentence, if a path) found in added lines more often than in removed lines. Each is printed with 120 characters
of the added text before it. Skips ranges given as <path>:<a>-<b> (new-side lines).

Usage: python3 -B new_cites.py <diff file> [--skip <path>:<a>-<b> ...]
Writes nothing.
"""

import collections
import re
import sys
from pathlib import Path

RX = re.compile(r"`[^`]*?:(\d+)(?:-(\d+))?`|`:(\d+)(?:-(\d+))?`")


def main():
    args = sys.argv[1:]
    skip = {}
    if "--skip" in args:
        k = args.index("--skip")
        for s in args[k + 1:]:
            p, r = s.rsplit(":", 1)
            a, b = map(int, r.split("-"))
            skip.setdefault(p, []).append((a, b))
        args = args[:k]
    diff = Path(args[0]).read_text(encoding="utf-8").split("\n")
    path, new_no = None, 0
    plus, minus = collections.defaultdict(str), collections.defaultdict(str)
    for ln in diff:
        if ln.startswith("+++ "):
            path = ln[6:] if ln.startswith("+++ b/") else None
        elif ln.startswith("--- "):
            continue
        elif ln.startswith("@@ "):
            new_no = int(ln.split(" ")[2][1:].split(",")[0])
        elif ln.startswith("+") and path:
            if not any(a <= new_no <= b for a, b in skip.get(path, [])):
                plus[path] += ln[1:].strip() + " "
            new_no += 1
        elif ln.startswith("-") and path:
            minus[path] += ln[1:].strip() + " "
    for p in sorted(plus):
        if p.startswith("util/") or "/consensus/" in p or "/drafts/lane16" in p:
            continue
        mc = collections.Counter(m.group(0) for m in RX.finditer(minus[p]))
        seen = collections.Counter()
        out = []
        for m in RX.finditer(plus[p]):
            tok = m.group(0)
            seen[tok] += 1
            if seen[tok] > mc[tok]:
                out.append(f"  {tok}  <- ...{plus[p][max(0, m.start() - 120):m.start()]}")
        if out:
            print(f"== {p}")
            print("\n".join(out))


if __name__ == "__main__":
    main()
