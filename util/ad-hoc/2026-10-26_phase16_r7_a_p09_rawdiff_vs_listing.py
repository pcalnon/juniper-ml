#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p09_rawdiff_vs_listing.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R7A probe: compare `git diff --raw --no-abbrev -z <empty> <rev>` output with an ls-tree listing.

The listing lines are "<objectname> <path>" (ls-tree --format='%(objectname) %(path)'). Compares the multiset of
(objectname, path) pairs, and reports set equality of blob ids, and line-order identity after sorting by path.

usage: p09_rawdiff_vs_listing.py <rawdiff.bin> <listing.txt>
"""

import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def parse_raw(data):
    parts = data.split(b"\0")
    out = []
    i = 0
    while i < len(parts) - 1:
        meta = parts[i].decode()
        path = parts[i + 1].decode("utf-8", "surrogateescape")
        i += 2
        if not meta.startswith(":"):
            raise SystemExit(f"bad meta {meta!r}")
        f = meta[1:].split()
        # :old_mode new_mode old_sha new_sha status
        out.append((f[3], path))
    return out


def main():
    raw = parse_raw(_p16_read(sys.argv[1], "rb"))
    with open(sys.argv[2], encoding="utf-8", errors="surrogateescape") as fh:
        lst = [tuple(ln.rstrip("\n").split(" ", 1)) for ln in fh if ln.strip()]
    same_pairs = sorted(raw) == sorted(lst)
    same_ids = {a for a, _ in raw} == {a for a, _ in lst}
    print(f"{sys.argv[2].rsplit('/', 1)[-1]}: raw={len(raw)} listing={len(lst)} pairs_equal={same_pairs} blob_id_sets_equal={same_ids}")
    if not same_pairs:
        a, b = set(raw), set(lst)
        print("  only in raw:", sorted(a - b)[:5])
        print("  only in listing:", sorted(b - a)[:5])
    return 0 if same_pairs else 1


if __name__ == "__main__":
    sys.exit(main())
