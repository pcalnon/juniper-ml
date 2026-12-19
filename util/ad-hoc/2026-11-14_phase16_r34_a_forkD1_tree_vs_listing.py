#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD1/tree_vs_listing.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Fork D1 (Lane 16P-R34A): compare every file of a kept reference tree with a commit's blob listing
(`git ls-tree -r <rev>` written to a file by a plain git command), by git blob id computed from the file's bytes.

usage: tree_vs_listing.py <tree dir> <ls-tree listing> [<expected file count>]
Prints each file's blob id, whether the commit holds that blob at that path, and the totals.
"""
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


tree, listing = sys.argv[1], sys.argv[2]
want = {}
for raw in _p16_lines(listing, "rb"):
    meta, path = raw.rstrip(b"\n").split(b"\t", 1)
    want[path.decode()] = meta.decode().split()[2]
ok = bad = 0
for root, _d, files in os.walk(tree):
    for f in sorted(files):
        p = os.path.join(root, f)
        rel = os.path.relpath(p, tree)
        data = _p16_read(p, "rb")
        sha = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        same = want.get(rel) == sha
        ok += same
        bad += not same
        print(f"{'EQUAL ' if same else 'DIFFER'} {sha[:8]} {rel[-90:]}")
exp = f" (expected {sys.argv[3]})" if len(sys.argv) > 3 else ""
print(f"{tree}: {ok + bad} files{exp}; equal to the commit's blobs {ok}, differing {bad}")
