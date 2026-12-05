#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'mk_tree.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R34A: copy named files from an extracted reference tree into a scratch root at the same relative paths.

usage: mk_tree.py <ref dir> <dest root> <path> [<path> ...]
The reference trees (ref_1e5a, ref_4963, ref_36ef) are `git archive` extractions that chk_tree.py compared with
`git ls-tree -r` blob by blob (every text file equal). Prints each file's git blob sha so a reader can compare it with
the commit's.
"""
import hashlib
import os
import shutil
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


ref, dest = sys.argv[1], sys.argv[2]
for rel in sys.argv[3:]:
    src = os.path.join(ref, rel)
    dst = os.path.join(dest, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    print(blob_sha(_p16_read(dst, "rb"))[:8], rel)
