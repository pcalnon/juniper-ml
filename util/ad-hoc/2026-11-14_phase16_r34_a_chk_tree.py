#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'chk_tree.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A: check an extracted `git archive` tree against `git ls-tree -r <rev>` output, blob by blob.

usage: chk_tree.py <lstree_full.txt> <extracted dir>
Prints counts of matching, differing and missing paths. Symlinks are compared by their target's blob hash.
"""
import hashlib
import os
import sys


def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main() -> int:
    listing, root = sys.argv[1], sys.argv[2]
    ok = bad = missing = other = 0
    bad_paths = []
    with open(listing, "rb") as fh:
        for raw in fh:
            meta, path = raw.rstrip(b"\n").split(b"\t", 1)
            mode, typ, sha = meta.decode().split()
            p = os.path.join(root.encode(), path)
            if typ != "blob":
                other += 1
                continue
            if mode == "120000":
                if not os.path.islink(p):
                    missing += 1
                    bad_paths.append(path.decode())
                    continue
                data = os.readlink(p)
            else:
                if not os.path.isfile(p):
                    missing += 1
                    bad_paths.append(path.decode())
                    continue
                with open(p, "rb") as f:
                    data = f.read()
            if blob_sha(data) == sha:
                ok += 1
            else:
                bad += 1
                bad_paths.append(path.decode())
    print(f"{root}: equal {ok}, differing {bad}, missing {missing}, non-blob {other}")
    for b in bad_paths[:20]:
        print("  ", b)
    return 0 if not (bad or missing) else 1


if __name__ == "__main__":
    sys.exit(main())
