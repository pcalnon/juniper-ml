#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'extract_changed.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Extract exactly the 296 changed paths (freeze_namestatus.txt) from freeze_dirs.tar into ./changed/,
and verify each extracted file's git blob hash equals the 3050eaec tree listing's blob."""
import hashlib
import os
import tarfile


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "changed")
want = []
for line in _p16_lines(os.path.join(D, "freeze_namestatus.txt")):
    st, p = line.rstrip("\n").split("\t", 1)
    want.append(p)
blobs = {}
for line in _p16_lines(os.path.join(D, "tree_3050eaec.txt")):
    meta, p = line.rstrip("\n").split("\t", 1)
    blobs[p] = meta.split()[2]
os.makedirs(OUT, exist_ok=True)
got = 0
bad = []
with tarfile.open(os.path.join(D, "freeze_dirs.tar")) as tf:
    names = set(tf.getnames())
    for p in want:
        if p not in names:
            bad.append(("missing in tar", p))
            continue
        data = tf.extractfile(p).read()
        h = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        if h != blobs.get(p):
            bad.append(("blob mismatch", p))
        dest = os.path.join(OUT, p)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as fh:
            fh.write(data)
        got += 1
print("extracted:", got, "of", len(want))
print("problems:", bad)
