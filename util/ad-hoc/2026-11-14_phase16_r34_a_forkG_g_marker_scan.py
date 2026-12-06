#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkG/g_marker_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A, fork G: does any file round 33 added hold one of pre-commit's detect-private-key markers whole?

The markers are read at run time, by ast, from pre-commit's cached copy of pre-commit-hooks v6.0.0
(pre_commit_hooks/detect_private_key.py, its BLACKLIST), so this file holds none of them; the hook's own test is
applied (a marker's bytes anywhere in the file's bytes). Only file names and counts are printed, never a marker and
never a matched line. A self-check builds one marker by concatenation and requires the scan to see it.

usage: g_marker_scan.py <cached hook source> <ref root> <name-status diff list>
"""
import ast
import sys
from pathlib import Path

hook, root, names = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
markers = None
for node in ast.parse(hook.read_text(encoding="utf-8")).body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "BLACKLIST":
        markers = ast.literal_eval(node.value)
assert markers is not None, "no BLACKLIST in the hook source"
print(f"hook source: {hook}; markers read: {len(markers)}; all bytes: {all(isinstance(m, bytes) for m in markers)}; lengths {sorted(len(m) for m in markers)}")
# self-check: a marker built here by concatenation must be seen by the same test
probe = b"BEGIN RSA " + b"PRIVATE " + b"KEY"
print("self-check (a marker built by concatenation is one of the list, and the test sees it):", probe in markers, any(m in (b"x " + probe + b" y") for m in markers))

added, modified = [], []
for ln in names.read_text(encoding="utf-8").splitlines():
    st, _, p = ln.partition("\t")
    (added if st == "A" else modified).append(p)
for label, group in (("added", added), ("modified", modified)):
    hits = 0
    by_dir = {}
    for p in group:
        data = (root / p).read_bytes()
        n = sum(1 for m in markers if m in data)
        top = p.split("/")[0] + "/" + (p.split("/")[1] if "/" in p else "")
        by_dir[top] = by_dir.get(top, 0) + 1
        if n:
            hits += 1
            print(f"  HIT {p}: {n} marker(s) whole")
    print(f"{label}: {len(group)} files scanned ({by_dir}); files holding a marker whole: {hits}")
