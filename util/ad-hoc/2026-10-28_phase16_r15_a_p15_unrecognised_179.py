#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p15_unrecognised_179.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p15: classify round 14's 179 excluded files that no listing recognised
(tmp/phase16-round14/r14_excluded_by_content.txt) by git blob id: an exact copy of a file at c77b7be5, else at #2360's
head 96c54b9f (gitobj/lstree_*.txt, from git ls-tree -r), else of one of lane a's own probes
(tmp/phase16-round14/lane16PR14A/p*.py), else no copy. Read-only on round 14's sources. Writes nothing.
"""

import hashlib
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parent.parent.parent
R14 = WT / "tmp" / "phase16-round14"
LANE = {"a": R14 / "lane16PR14A", "b": R14 / "lane16PR14B"}


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def ids(path):
    return {line.split(" ", 1)[0] for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}


def main():
    c77 = ids(HERE / "gitobj" / "lstree_c77b7be5.txt")
    h96 = ids(HERE / "gitobj" / "lstree_96c54b9f.txt")
    own = {blob_id(p.read_bytes()): p.name for p in LANE["a"].glob("p*.py")}
    rows = []
    for line in (R14 / "r14_excluded_by_content.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if ":" not in line or line.startswith(("recognised", "not recognised")):
            continue
        lane, rel = (s.strip() for s in line.split(":", 1))
        data = (LANE[lane] / rel).read_bytes()
        b = blob_id(data)
        if b in c77:
            cls = "c77b7be5"
        elif b in h96:
            cls = "96c54b9f"
        elif b in own:
            cls = "lane a's own probe"
        else:
            cls = "no copy"
        top = rel.split("/", 1)[0]
        rows.append((lane, top, cls, rel))
    print("files:", len(rows))
    print("by class:", dict(Counter(r[2] for r in rows)))
    print("by lane/dir/class:", dict(Counter((r[0], r[1], r[2]) for r in rows)))
    for r in rows:
        if r[2] in ("no copy", "96c54b9f"):
            print("   ", r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
