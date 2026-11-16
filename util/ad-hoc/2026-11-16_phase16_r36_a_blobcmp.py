# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'blobcmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: compare files under a directory with the blob ids `git ls-tree` printed.

Usage: python3 -B blobcmp.py <ls-tree output> <root dir>
For each `<mode> blob <sha> <path>` line, hash <root>/<path> as git hashes a blob (sha1 of "blob <len>\\0" + bytes)
and print whether it equals the listed id. Reads nothing else; writes nothing.
"""

import hashlib
import sys
from pathlib import Path


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def main():
    listing, root = Path(sys.argv[1]), Path(sys.argv[2])
    bad = 0
    for line in listing.read_text(encoding="utf-8").splitlines():
        meta, path = line.split("\t", 1)
        sha = meta.split()[2]
        f = root / path
        if not f.is_file():
            print(f"MISSING {path}")
            bad += 1
            continue
        got = blob_id(f.read_bytes())
        ok = got == sha
        bad += not ok
        print(f"{'same' if ok else 'DIFF'} {sha[:8]} {got[:8]} {path}")
    print(f"{bad} differ or missing")


if __name__ == "__main__":
    main()
