#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/body_below_header.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare archived scripts with their sources below the archiver's header lines.

Usage: body_below_header.py <archived dir> <source dir> <archived prefix> <source prefix> <n header lines>
For each archived file named <archived prefix><name>.py, compares its lines after the first n with the source
<source prefix><name>.py; prints EQUAL/DIFFER, the header lines' first 100 characters (email shapes masked) and, for
a DIFFER, the first differing line number in the body.
"""
import re
import sys
from pathlib import Path

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def main():
    adir, sdir, apre, spre, n = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5])
    bad = 0
    files = sorted(adir.glob(apre + "*.py"))
    for a in files:
        name = a.name[len(apre):]
        s = sdir / (spre + name)
        al = a.read_text(encoding="utf-8").splitlines(keepends=True)
        sl = s.read_text(encoding="utf-8").splitlines(keepends=True)
        body = al[n:]
        if body == sl:
            print(f"EQUAL  {name}: {len(sl)} source lines; header: " + " | ".join(EMAIL.sub("<email>", h.rstrip())[:100] for h in al[:n]))
        else:
            bad += 1
            first = next((i + 1 for i, (x, y) in enumerate(zip(body, sl)) if x != y), min(len(body), len(sl)) + 1)
            print(f"DIFFER {name}: body {len(body)} vs source {len(sl)} lines, first differing body line {first}")
    print(f"{len(files)} archived files, {bad} differ")


if __name__ == "__main__":
    main()
