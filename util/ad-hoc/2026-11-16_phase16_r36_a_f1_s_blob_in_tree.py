# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/blob_in_tree.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: is a local file's content in a tree, whole (its git blob id) or below an archiver's three header lines?

Usage: python3 -B blob_in_tree.py <ls-tree -r output> <batch dir root or -> <file> [<file> ...]
For each file: its blob id and the tree paths with that id. With a batch root (a scratch tree of util/ad-hoc's blobs),
also any file there whose body below its first three lines equals the file. Writes nothing.
"""

import hashlib
import sys
from pathlib import Path


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main():
    tree = {}
    for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        meta, path = ln.split("\t", 1)
        tree.setdefault(meta.split()[2], []).append(path)
    root = None if sys.argv[2] == "-" else Path(sys.argv[2])
    bodies = {}
    if root is not None:
        for p in root.rglob("*.py"):
            b = p.read_bytes().split(b"\n", 3)
            if len(b) == 4:
                bodies.setdefault(b[3], []).append(str(p.relative_to(root)))
    for f in sys.argv[3:]:
        data = Path(f).read_bytes()
        bid = blob_id(data)
        print(f"{Path(f).name}: blob {bid[:12]} in tree at {tree.get(bid, [])}; below-header copies {bodies.get(data, [])}")


if __name__ == "__main__":
    main()
