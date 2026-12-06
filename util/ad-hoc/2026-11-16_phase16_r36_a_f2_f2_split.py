# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f2/f2_split.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 of Lane 16P-R36A (round 36): split `git cat-file --batch` output into <root>/<commit>/<path>.

Usage: python3 -B f2_split.py <list of commit:path lines> <batch.bin> <root>
Writes only under <root>.
"""

import sys
from pathlib import Path


def main():
    listing, batch, root = sys.argv[1:4]
    entries = [ln.split(":", 1) for ln in Path(listing).read_text(encoding="utf-8").splitlines() if ln.strip()]
    data = Path(batch).read_bytes()
    pos = 0
    for commit, name in entries:
        nl = data.index(b"\n", pos)
        head = data[pos:nl].decode()
        if head.endswith(" missing"):
            print(f"missing {commit}:{name}")
            pos = nl + 1
            continue
        _sha, _kind, size = head.split()
        size = int(size)
        dest = Path(root) / commit / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data[nl + 1 : nl + 1 + size])
        pos = nl + 1 + size + 1
        print(f"{commit} {size} {name}")


if __name__ == "__main__":
    main()
