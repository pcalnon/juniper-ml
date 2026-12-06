# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'batch_tree.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: write a `git cat-file --batch` output into a scratch tree at the objects' own paths.

Usage:
  python3 -B batch_tree.py list <commit> <path list> <out list>     write "<commit>:<path>" lines for the batch
  python3 -B batch_tree.py split <out list> <batch.bin> <root>       write each object to <root>/<path>
Writes only the out list and under <root>.
"""

import sys
from pathlib import Path


def main():
    if sys.argv[1] == "list":
        commit, plist, out = sys.argv[2:5]
        paths = [ln.strip() for ln in Path(plist).read_text(encoding="utf-8").splitlines() if ln.strip()]
        Path(out).write_text("".join(f"{commit}:{p}\n" for p in paths), encoding="utf-8")
        print(f"{len(paths)} names")
        return
    listing, batch, root = sys.argv[2:5]
    names = [ln.split(":", 1)[1] for ln in Path(listing).read_text(encoding="utf-8").splitlines() if ln.strip()]
    data = Path(batch).read_bytes()
    pos, written, missing = 0, 0, 0
    for name in names:
        nl = data.index(b"\n", pos)
        head = data[pos:nl].decode()
        if head.endswith(" missing"):
            missing += 1
            pos = nl + 1
            continue
        _sha, _kind, size = head.split()
        size = int(size)
        dest = Path(root) / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data[nl + 1 : nl + 1 + size])
        pos = nl + 1 + size + 1
        written += 1
    print(f"{written} written, {missing} missing")


if __name__ == "__main__":
    main()
