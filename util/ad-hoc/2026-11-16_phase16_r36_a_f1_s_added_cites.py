# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/added_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: root -> _root.
"""Fork F1 probe: line cites in the added lines of a `git diff -U0` output, for the named files, with 100 characters of
context before each (joined across a hunk's consecutive added lines). Skips a file range given as <path>:<a>-<b>.

Usage: python3 -B added_cites.py <diff file> <tree root of target> <path> [<path> ...] [--skip <path>:<a>-<b> ...]
Writes nothing.
"""

import re
import sys
from pathlib import Path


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
    diff, _root, wanted = Path(args[0]).read_text(encoding="utf-8").split("\n"), Path(args[1]), set(args[2:])
    path, hunks, new_no, cur = None, {}, 0, None
    for ln in diff:
        if ln.startswith("+++ "):
            path = ln[6:] if ln.startswith("+++ b/") else None
        elif ln.startswith("@@ "):
            new_no = int(ln.split(" ")[2][1:].split(",")[0])
            cur = None
        elif ln.startswith("+") and path in wanted:
            if any(a <= new_no <= b for a, b in skip.get(path, [])):
                new_no += 1
                continue
            if cur is None:
                cur = [new_no, ""]
                hunks.setdefault(path, []).append(cur)
            cur[1] += ln[1:].strip() + " "
            new_no += 1
    rx = re.compile(r"`[^`]*?:(\d+)(?:-(\d+))?`|`:(\d+)(?:-(\d+))?`")
    for p in sorted(hunks):
        print(f"== {p}")
        for start, text in hunks[p]:
            for m in rx.finditer(text):
                ctx = text[max(0, m.start() - 100):m.start()]
                print(f"  hunk at {start}: {m.group(0)}  <- ...{ctx}")


if __name__ == "__main__":
    main()
