# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/split_multi.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: split a `git cat-file --batch` output whose list holds "<commit>:<path>" lines from several commits.

Usage: python3 -B split_multi.py <list> <batch.bin> <root>
Writes each object to <root>/<commit>/<path>. Writes nothing else.
"""

import sys
from pathlib import Path


def main():
    listing, batch, root = sys.argv[1:4]
    names = [ln for ln in Path(listing).read_text(encoding="utf-8").splitlines() if ln.strip()]
    data = Path(batch).read_bytes()
    pos, written, missing = 0, 0, 0
    for name in names:
        commit, path = name.split(":", 1)
        nl = data.index(b"\n", pos)
        head = data[pos:nl].decode()
        if head.endswith(" missing"):
            missing += 1
            print("MISSING", name)
            pos = nl + 1
            continue
        _sha, _kind, size = head.split()
        size = int(size)
        dest = Path(root) / commit / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data[nl + 1 : nl + 1 + size])
        pos = nl + 1 + size + 1
        written += 1
    print(f"{written} written, {missing} missing")


if __name__ == "__main__":
    main()
