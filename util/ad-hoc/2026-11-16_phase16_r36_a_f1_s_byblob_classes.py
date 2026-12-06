# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/byblob_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: classify round 35's by-blob output (r35_unrecognised_by_blob*.txt) and the per-lane cmp outputs.

Usage: python3 -B byblob_classes.py <round35 dir>
Prints counts only (lane, class), the non-"NOT A COPY" lines' class tails, and the cmp outputs' class counts.
Writes nothing.
"""

import collections
import re
import sys
from pathlib import Path


def main():
    root = Path(sys.argv[1])
    lines = [ln for ln in (root / "r35_unrecognised_by_blob.txt").read_text(encoding="utf-8").splitlines() if ln.strip()]
    cls = collections.Counter()
    other = []
    for ln in lines:
        m = re.match(r"^([ab]): (.*?): (.*)$", ln)
        if not m:
            cls[("?", "unparsed")] += 1
            print("UNPARSED", ln[:160])
            continue
        lane, path, tail = m.groups()
        if tail == "NOT A COPY":
            cls[(lane, "NOT A COPY")] += 1
        else:
            cls[(lane, "copy")] += 1
            other.append((lane, path, tail))
    for k, v in sorted(cls.items()):
        print(k, v)
    print("total lines", len(lines))
    tails = collections.Counter()
    for lane, path, tail in other:
        # reduce the tail to its source kind
        t = re.sub(r"util/ad-hoc/\S+", "util/ad-hoc/<f>", tail)
        tails[(lane, t[:140])] += 1
    for k, v in sorted(tails.items()):
        print("   ", v, k)
    for lane in "ab":
        p = root / f"r35_unrecognised_by_blob_{lane}.txt"
        sub = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
        c = collections.Counter("NOT A COPY" if ln.endswith("NOT A COPY") else "copy" for ln in sub)
        print(f"by_blob_{lane}: {len(sub)} lines {dict(c)}")
    for lane in "ab":
        p = root / f"r35_unrecognised_cmp_{lane}.txt"
        sub = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
        c = collections.Counter()
        for ln in sub:
            m = re.match(r"^\s*(\S+)", ln)
            c[m.group(1) if m else "?"] += 1
        print(f"cmp_{lane}: {len(sub)} lines, first-token counts {dict(c)}")
        for ln in sub[-6:]:
            print("    tail:", ln[:200])


if __name__ == "__main__":
    main()
