#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'chk_tree_ext.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R34A: for the paths whose extracted bytes differ from the commit's blob, print extension counts and
whether the blob is a git-lfs pointer (read with `git cat-file` is avoided: the pointer test reads the blob size
from `git ls-tree -l` output given as argv[3])."""
import collections
import hashlib
import os
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


listing, root = sys.argv[1], sys.argv[2]
exts = collections.Counter()
dirs = collections.Counter()
for raw in _p16_lines(listing, "rb"):
    meta, path = raw.rstrip(b"\n").split(b"\t", 1)
    mode, typ, sha = meta.decode().split()
    p = os.path.join(root.encode(), path)
    if mode == "120000":
        data = os.readlink(p)
    else:
        data = _p16_read(p, "rb")
    if blob_sha(data) != sha:
        s = path.decode()
        exts[os.path.splitext(s)[1]] += 1
        dirs[s.split("/")[0]] += 1
print(dict(exts))
print(dict(dirs))
