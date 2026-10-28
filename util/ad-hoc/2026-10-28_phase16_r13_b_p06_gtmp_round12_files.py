#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13B (adversarial on round 12's changes: the trio's stop or restart with its own guard directory, C1 and A9's copy step, the G-TMP step now that #2360 is DIRTY, the leg restart's log copy) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_gtmp_round12_files.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13B probe p06: gate G-TMP counts, at cc2bd0ba, of the in-scope paths round 12 changed.

Inputs: r12_diff_names.txt (`git diff --name-status 4dcd0cd7 cc2bd0ba`), mt/lstree_cc2b.txt and
mt/gtmp_blobs.batch (p01). Counts with juniper-ml#2360's checker at 96c54b9f (tools/). Prints counts and line
numbers only.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gtmp", HERE / "tools" / "tmp_path_literal_check_96c54b9f.py")
gtmp = importlib.util.module_from_spec(spec)
sys.modules["gtmp"] = gtmp
spec.loader.exec_module(gtmp)

data = (HERE / "mt" / "gtmp_blobs.batch").read_bytes()
blobs, i = {}, 0
while i < len(data):
    nl = data.index(b"\n", i)
    oid, _typ, size = data[i:nl].decode().split()
    blobs[oid] = data[nl + 1 : nl + 1 + int(size)]
    i = nl + 1 + int(size) + 1
oids = dict(reversed(l.split(" ", 1)) for l in (HERE / "mt" / "lstree_cc2b.txt").read_text(encoding="utf-8").splitlines())
tot_files = tot_lines = 0
for line in (HERE / "r12_diff_names.txt").read_text(encoding="utf-8").splitlines():
    status, path = line.split("\t", 1)
    if not gtmp.in_scope(path):
        continue
    hits = gtmp.literal_lines(blobs[oids[path]])
    if hits:
        tot_files += 1
        tot_lines += len(hits)
        print(f"{status} {path}: {len(hits)} at {[n for n, _ in hits]}")
print(f"round 12's in-scope paths with literal lines: {tot_files} files, {tot_lines} lines")
